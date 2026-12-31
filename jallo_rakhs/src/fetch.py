import os,numpy as np,rasterio,time,pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,pyarrow.parquet as pq
from rasterio.warp import reproject,Resampling; from rasterio.transform import from_bounds as fb; from concurrent.futures import ThreadPoolExecutor
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='2')
B=(444000,3478000,470000,3508000); W,H=2600,3000; T=fb(*B,W,H)
U='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/43/{a}/{b}/{y}/{m}/{i}/{k}.tif'
J=[('S2C','20260215'),('S2B','20260501'),('S2C','20261003'),('S2B','20261117')]; K=['B02','B03','B04','B08','B11']
def one(a):
    (s,d),k=a; o=np.zeros((H,W),'f4')
    for z,b in(('S','DR'),('R','DQ')):
        u=U.format(a=z,b=b,y=d[:4],m=int(d[4:6]),i=f'{s}_43{z}{b}_{d}_0_L2A',k=k)
        with rasterio.open(u) as r:
            t=np.zeros_like(o); reproject(rasterio.band(r,1),t,dst_transform=T,dst_crs='EPSG:32643',resampling=Resampling.bilinear); o=np.where(o==0,t,o)
    return d,k,o
t0=time.time()
with ThreadPoolExecutor(10) as x: R=list(x.map(one,[(j,k) for j in J for k in K]))
np.savez_compressed('jl/data/s2.npz',**{f'{d}_{k}':o.astype('u2') for d,k,o in R}); print('s2',time.time()-t0,{f'{d}_{k}':int(np.median(o)) for d,k,o in R},flush=True)
s=fs.S3FileSystem(anonymous=True,region='us-west-2'); b=(74.40,31.42,74.70,31.72)
f=(pc.field('bbox','xmin')<b[2])&(pc.field('bbox','xmax')>b[0])&(pc.field('bbox','ymin')<b[3])&(pc.field('bbox','ymax')>b[1])
for th,ty in(('base','water'),('base','land_use'),('base','land'),('base','infrastructure'),('transportation','segment'),('buildings','building'),('divisions','division'),('divisions','division_area'),('divisions','division_boundary'),('places','place')):
    try:
        d=ds.dataset(f'overturemaps-us-west-2/release/2026-12-16.0/theme={th}/type={ty}/',filesystem=s,format='parquet'); t=d.to_table(filter=f); pq.write_table(t,f'jl/data/{ty}.parquet'); print(ty,t.num_rows,round(time.time()-t0),flush=True)
    except Exception as e: print(ty,repr(e)[:200],flush=True)
