# wide relief for the pilgrim road map, 120 m, EPSG:32642
import rasterio,numpy as np; from rasterio.warp import reproject,Resampling; from rasterio.transform import from_origin; from concurrent.futures import ThreadPoolExecutor as T
B=(-15000,2690000,420000,2880000); c=150; W=(B[2]-B[0])//c; H=(B[3]-B[1])//c; out=np.full((H,W),np.nan,'f4')
def f(k):
    n=f'Copernicus_DSM_COG_10_N{k[0]}_00_E{k[1]:03d}_00_DEM'; d=np.full((H,W),np.nan,'f4')
    try:
        with rasterio.open(f'https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif') as s:
            z=s.read(1,out_shape=(720,720)); t=s.transform*s.transform.scale(5,5); reproject(z,d,src_transform=t,src_crs=4326,dst_transform=from_origin(B[0],B[3],c,c),dst_crs=32642,resampling=Resampling.bilinear,dst_nodata=np.nan)
    except Exception as e: print(k,str(e)[:60])
    return d
with T(8) as p:
    for d in p.map(f,[(a,o) for a in(24,25) for o in range(64,69)]): out=np.where(np.isnan(out),d,out)
np.save('hg/data/wide.npy',np.nan_to_num(out)); print(out.shape,np.nanmax(out))
