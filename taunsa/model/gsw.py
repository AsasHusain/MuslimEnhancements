# 38 years of water on the Indus, JRC Global Surface Water 1984 to 2021
import os,rasterio,numpy as np; from rasterio.windows import from_bounds; from rasterio.warp import reproject,Resampling; from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
X0,X1,Y0,Y1=652000,712000,3316000,3482000; R=30; W,H=(X1-X0)//R,(Y1-Y0)//R; T=from_origin(X0,Y1,R,R)
for n in('occurrence','change','transitions','seasonality','recurrence','extent'):
    o=np.zeros((H,W),'u1')
    for t in('70E_40N','70E_30N'):
        try:
            with rasterio.open(f'/vsicurl/https://storage.googleapis.com/global-surface-water/downloads2021/{n}/{n}_{t}v1_4_2021.tif') as s: reproject(rasterio.band(s,1),o,dst_transform=T,dst_crs=32642,resampling=Resampling.nearest,init_dest_nodata=False)
        except Exception as e: print(n,t,e)
    np.save(f'ts/data/gsw_{n}.npy',o); print(n,np.unique(o)[:20],(o>0).mean())
