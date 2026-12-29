"""Sentinel-1 RTC (Planetary Computer) VV+VH to the 10 m Ravi grid. Pre-flood reference and flood dates, both orbits."""
import json,urllib.request as u,numpy as np,rasterio,sys,os
from rasterio.vrt import WarpedVRT
from rasterio.transform import from_origin
from rasterio.enums import Resampling
from concurrent.futures import ThreadPoolExecutor
B=(405000,3468000,460000,3516000); T=from_origin(B[0],B[3],20,20); W,H=2750,2400
def post(b): return json.load(u.urlopen(u.Request('https://planetarycomputer.microsoft.com/api/stac/v1/search',json.dumps(b).encode(),{'content-type':'application/json'}),timeout=90))
tok=json.load(u.urlopen('https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel1euwestrtc/sentinel1-grd-rtc',timeout=60))['token']
its=[]
for d in ("2025-06-01/2025-06-30","2025-08-20/2025-09-20"): its+=post({"collections":["sentinel-1-rtc"],"bbox":[74.05,31.38,74.48,31.76],"datetime":d,"limit":60})['features']
g={}
for f in its: g.setdefault((f['properties']['datetime'][:10].replace('-',''),f['properties']['sat:orbit_state'][:3],f['properties'].get('sat:relative_orbit')),[]).append(f)
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tiff',GDAL_HTTP_MAX_RETRY='4')
def one(k):
    o={}
    for p in('vv','vh'):
        a=np.full((H,W),np.nan,'f4')
        for f in g[k]:
            with rasterio.open(f['assets'][p]['href']+'?'+tok) as r, WarpedVRT(r,crs=32643,transform=T,width=W,height=H,resampling=Resampling.average) as v: b=v.read(1,masked=True).filled(np.nan)
            b[b<=0]=np.nan; a=np.where(np.isnan(a),b,a)
        o[p]=10*np.log10(a)
    n='_'.join(map(str,k)); np.savez_compressed(f'r2/data/raw/s1_{n}.npz',**{q:o[q].astype('f2') for q in o}); return n,float(np.isfinite(o['vv']).mean())
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(one,sorted(g,key=str)): print(*r,flush=True)
