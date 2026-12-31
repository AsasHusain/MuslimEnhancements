import sys; sys.path.insert(0,'ls/src'); import numpy as np,geopandas as gpd,shapely,rasterio,pyarrow.parquet as pq
from rasterio.transform import from_origin; from rasterio.features import rasterize; from rasterio.warp import reproject,Resampling
import look
X0,X1,Y0,Y1=186000,252000,3204000,3274000; W,H=6600,7000; T=from_origin(X0,Y1,10,10)
PK=gpd.read_file('ls/data/park.gpkg').geometry[0].buffer(0); AC=4046.86
def rd(t): return look.rd(t).to_crs(32643)
def ras(gs,v=1): return rasterize([(g,v) for g in gs if g is not None and not g.is_empty],(H,W),transform=T)
def s2(n,mm=None): return np.load(f'ls/data/s2_{n}.npy',mmap_mode=mm)
nd=lambda a:(a[3].astype('f4')-a[0])/np.clip(a[3].astype('f4')+a[0],1,None)
mw=lambda a:(a[1].astype('f4')-a[4])/np.clip(a[1].astype('f4')+a[4],1,None)
def warp(p,m=Resampling.nearest,d='f4'):
    o=np.zeros((H,W),d)
    with rasterio.open(p) as s: reproject(rasterio.band(s,1),o,dst_transform=T,dst_crs=32643,resampling=m)
    return o
