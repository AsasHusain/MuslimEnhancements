import json,urllib.request,rasterio,numpy as np,os,sys
from rasterio.warp import reproject,Resampling; from rasterio.transform import from_origin
from concurrent.futures import ThreadPoolExecutor; from PIL import Image
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4')
nm,lo,hi=sys.argv[1:4]; b=(73.86,30.97,74.14,31.19)
def q(col):
    r={"collections":[col],"bbox":[70.72,30.48,71.0,30.9],"datetime":f"{lo}T00:00:00Z/{hi}T00:00:00Z","limit":100,"query":{"eo:cloud_cover":{"lt":int(sys.argv[4]) if len(sys.argv)>4 else 4}}}
    return json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search',json.dumps(r).encode(),{'Content-Type':'application/json'}),timeout=60))['features']
F=q('sentinel-2-l2a'); F.sort(key=lambda f:f['properties']['datetime'],reverse=True)
print(nm,[(f['id'],f['properties']['eo:cloud_cover'],f['properties'].get('s2:nodata_pixel_percentage')) for f in F[:8]])
# UTM 43N extent around the forest
X0,X1,Y0,Y1=662000,692000,3366000,3424000; W,H=(X1-X0)//10,(Y1-Y0)//10; T=from_origin(X0,Y1,10,10)
def g(z):
    f,k=z; o=np.zeros((H,W),'f4')
    with rasterio.open(f['assets'][k]['href']) as s: reproject(rasterio.band(s,1),o,dst_transform=T,dst_crs=32642,resampling=Resampling.bilinear)
    return o
B=['red','green','blue','nir','swir16']; O=np.zeros((5,H,W),'f4'); used=[]
for f in F[:9]:
    with ThreadPoolExecutor(5) as p: r=np.stack(list(p.map(g,[(f,k) for k in B])))
    m=(O[0]==0)&(r[0]>0); O[:,m]=r[:,m]; used.append(f['id']); 
    if (O[0]>0).mean()>.995: break
np.save(f'ts/data/s2_{nm}.npy',O.astype('u2')); print(nm,used,(O[0]>0).mean())
v=O[0]>0; st=lambda x:np.clip((x-np.percentile(x[v],1))/(np.percentile(x[v],99)-np.percentile(x[v],1)),0,1)**.8*255
Image.fromarray(np.dstack([st(O[i]) for i in(3,0,1)]).astype('u1')).save(f'ts/tmp/fc_{nm}.png'); Image.fromarray(np.dstack([st(O[i]) for i in(0,1,2)]).astype('u1')).save(f'ts/tmp/tc_{nm}.png')
