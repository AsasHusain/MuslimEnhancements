"""HRSL population, SoilGrids, JRC seasonality/recurrence/change, SRTM, Overture buildings; clipped windows cached to data/raw."""
import rasterio,os,sys,numpy as np
from rasterio.windows import from_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4')
BB=(73.8,31.12,74.78,31.88)
def clip(url,out,bb=BB):
    with rasterio.open('/vsicurl/'+url) as r:
        if r.crs.to_epsg()!=4326:
            from rasterio.warp import transform_bounds; bb=transform_bounds(4326,r.crs,*bb)
        w=from_bounds(*bb,r.transform).round_offsets().round_lengths(); a=r.read(1,window=w); p=r.profile; p.update(driver='GTiff',width=a.shape[1],height=a.shape[0],transform=r.window_transform(w),compress='deflate',tiled=False); [p.pop(k,None) for k in('blockxsize','blockysize')]
        with rasterio.open('r2/data/raw/'+out,'w',**p) as d: d.write(a,1)
        print(out,a.shape,np.nanmin(a),np.nanmax(a),r.nodata,flush=True)
J=[('https://dataforgood-fb-data.s3.amazonaws.com/hrsl-cogs/hrsl_general/hrsl_general-latest.vrt','hrsl.tif')]
J+=[(f'https://storage.googleapis.com/global-surface-water/downloads2021/{k}/{k}_70E_40Nv1_4_2021.tif',f'jrc_{k}.tif') for k in('seasonality','recurrence','change')]
J+=[(f'https://files.isric.org/soilgrids/latest/data/{v}/{v}_0-5cm_mean.vrt',f'soil_{v}.tif') for v in('clay','sand','soc','phh2o')]
from concurrent.futures import ThreadPoolExecutor
def run(j):
    try: clip(*j)
    except Exception as e: print('FAIL',j[1],repr(e)[:200],flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(run,J))
