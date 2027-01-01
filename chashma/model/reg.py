import json,urllib.request,rasterio,numpy as np,os
from rasterio.warp import reproject,Resampling; from rasterio.transform import from_origin; from concurrent.futures import ThreadPoolExecutor
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4')
X0,X1,Y0,Y1=640000,770000,3340000,3650000; R=80; W,H=(X1-X0)//R,(Y1-Y0)//R; T=from_origin(X0,Y1,R,R)
F=[]
for t in('42RXV','42RYV','42RYU','42RXU','42SXA','42SYA','42SXB','42SYB'):
    r={"collections":["sentinel-2-l2a"],"datetime":"2026-09-15T00:00:00Z/2026-11-30T00:00:00Z","limit":60,"query":{"eo:cloud_cover":{"lt":3},"grid:code":{"eq":"MGRS-"+t}}}
    f=json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search',json.dumps(r).encode(),{'Content-Type':'application/json'}),timeout=60))['features']; f.sort(key=lambda f:(f['properties'].get('s2:nodata_pixel_percentage',0)>25,abs(int(f['properties']['datetime'][5:7])*30+int(f['properties']['datetime'][8:10])-304))); Q_=f[:2]+[q for q in f[2:] if q['properties'].get('s2:nodata_pixel_percentage',0)>25][:0]; seen={q['id'][:3]+str(round(q['properties'].get('s2:nodata_pixel_percentage',0)/8)) for q in Q_}; Q_=Q_+[q for q in f[2:] if (k:=str(round(q['properties'].get('s2:nodata_pixel_percentage',0)/8))) not in {s[3:] for s in seen}][:3]; F+=Q_; print(t,[g['id'] for g in Q_])
def g(z):
    f,k=z; o=np.zeros((H,W),'f4')
    with rasterio.open(f['assets'][k]['href'],overview_level=1) as s: reproject(rasterio.band(s,1),o,src_nodata=0,dst_nodata=0,dst_transform=T,dst_crs=32642,resampling=Resampling.average)
    return o
O=np.zeros((4,H,W),'f4'); J=[(f,k) for f in F for k in('red','green','blue','nir')]
with ThreadPoolExecutor(12) as p: A=list(p.map(g,J))
for i in range(len(F)):
    r=np.stack(A[4*i:4*i+4]); v=(r[0]>0); ov=v&(O[0]>0); 
    if ov.sum()>5000: r=r*np.array([np.clip(np.median(O[k][ov])/np.median(r[k][ov]),.8,1.25) for k in range(4)])[:,None,None]
    m=v&(O[0]==0); O[:,m]=r[:,m]
np.save('ch/hr/reg.npy',O.astype('u2')); print((O[0]>0).mean())
