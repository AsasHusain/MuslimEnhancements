"""Clip+mosaic Sentinel-2 L2A bands to study bbox (UTM 43N, 10 m). args: tag scene_id..."""
import sys,rasterio,numpy as np
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from concurrent.futures import ThreadPoolExecutor
tag,*ids=sys.argv[1:]
X0,Y0,X1,Y1=388000,3443000,478000,3527000   # EPSG:32643
B={'red':10,'green':10,'blue':10,'nir':10,'swir16':20}
W,H=(X1-X0)//10,(Y1-Y0)//10
def get(a):
    i,b=a; n=i.split('_'); z,l,sq=n[1][:2],n[1][2],n[1][3:]; d=n[2]
    u=f'/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/{z}/{l}/{sq}/{d[:4]}/{int(d[4:6])}/{i}/{ {"red":"B04","green":"B03","blue":"B02","nir":"B08","swir16":"B11"}[b]}.tif'
    with rasterio.open(u) as s:
        assert s.crs.to_epsg()==32643
        return b,s.read(1,window=from_bounds(X0,Y0,X1,Y1,s.transform),out_shape=(H,W),boundless=True,fill_value=0,resampling=Resampling.bilinear if b=='swir16' else Resampling.nearest)
out={b:np.zeros((H,W),'uint16') for b in B}
with ThreadPoolExecutor(5) as ex:
    for b,a in ex.map(get,[(i,b) for i in ids for b in B]):
        m=(out[b]==0)&(a>0); out[b][m]=a[m]
with rasterio.open(f'data/raster/s2_{tag}.tif','w',driver='GTiff',width=W,height=H,count=5,dtype='uint16',crs=32643,transform=from_origin(X0,Y1,10,10),compress='deflate',tiled=True) as d:
    for k,b in enumerate(B,1): d.write(out[b],k); d.set_band_description(k,b)
print(tag,ids,'coverage %',round((out['red']>0).mean()*100,1))
