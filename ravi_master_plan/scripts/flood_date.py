"""Cloud-masked MNDWI water for one 2025 flood date over the corridor (10 m)."""
import sys,rasterio,numpy as np
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from concurrent.futures import ThreadPoolExecutor
d,sat=sys.argv[1:3]; X0,Y0,X1,Y1=405000,3468000,460000,3516000; W,H=(X1-X0)//10,(Y1-Y0)//10
T=[('R','DQ'),('R','CQ'),('S','DR'),('S','CR')]
def rd(a):
    (l,s),b=a; u=f'/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/43/{l}/{s}/{d[:4]}/{int(d[4:6])}/{sat}_43{l}{s}_{d}_0_L2A/{b}.tif'
    try:
        with rasterio.open(u) as q: return (l+s,b),q.read(1,window=from_bounds(X0,Y0,X1,Y1,q.transform),out_shape=(H,W),boundless=True,fill_value=0,resampling=Resampling.nearest if b=='SCL' else Resampling.bilinear)
    except Exception as e: print(l+s,b,e); return (l+s,b),np.zeros((H,W))
with ThreadPoolExecutor(8) as ex: D=dict(ex.map(rd,[(t,b) for t in T for b in('B03','B11','SCL')]))
wet=np.zeros((H,W),bool);ok=wet.copy()
for t in('RDQ','RCQ','SDR','SCR'):
    g,m,c=(D[(t,b)].astype('f4') for b in('B03','B11','SCL')); v=(g>0)&~np.isin(c,[0,1,3,8,9,10])
    w=v&((g-m)/(g+m+1)>0.05)&(m<1500); wet|=w; ok|=v
np.savez_compressed(f'data/raster/flood_{d}.npz',wet=wet,ok=ok); print(d,'clear %',round(ok.mean()*100),'water km2',round(wet.sum()/1e4,1))
