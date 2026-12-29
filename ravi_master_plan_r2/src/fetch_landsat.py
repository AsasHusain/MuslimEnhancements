"""Dry-season Landsat 5 scenes (public GCS archive, Collection 1) for river planform history: NIR, green, SWIR, red, clipped to 30 m study grid."""
import numpy as np,rasterio,os,json,urllib.request as u
from rasterio.vrt import WarpedVRT
from rasterio.transform import from_origin
from concurrent.futures import ThreadPoolExecutor
T=from_origin(405000,3516000,30,30); W,H=1834,1600; Bk='https://storage.googleapis.com/gcp-public-data-landsat/'
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4')
P=[]; t=''
while 1:
    d=json.load(u.urlopen(f'https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o?prefix=LT05/01/149/038/&delimiter=/&maxResults=1000'+(f'&pageToken={t}' if t else ''),timeout=60)); P+=d.get('prefixes',[]); t=d.get('nextPageToken')
    if not t: break
P=[p.split('/')[-2] for p in P if '_$folder$' not in p]
def meta(s):
    try: m=u.urlopen(f'{Bk}LT05/01/149/038/{s}/{s}_MTL.txt',timeout=60).read().decode(); return float(m.split('CLOUD_COVER = ')[1].split()[0])
    except Exception: return 999
def want(y0,m): return [s for s in P if s.split('_')[3][:4] in y0 and s.split('_')[3][4:6] in m and s.endswith('T1')]
out={}
for era,ys in {'1990':('1989','1990','1991'),'2000':('1999','2000','2001'),'2010':('2009','2010','2011')}.items():
    c=want(ys,('10','11','12')); cl=list(ThreadPoolExecutor(12).map(meta,c)); o=sorted(zip(cl,c))[:4]; print(era,o,flush=True)
    s=o[0][1]; b={}
    for n in (2,3,4,5):
        with rasterio.open(f'/vsicurl/{Bk}LT05/01/149/038/{s}/{s}_B{n}.TIF') as r, WarpedVRT(r,crs=32643,transform=T,width=W,height=H) as v: b[f'b{n}']=v.read(1)
    np.savez_compressed(f'r2/data/raw/ls5_{era}.npz',scene=s,**b); print(era,s,{k:int(np.median(v)) for k,v in b.items()},flush=True)
