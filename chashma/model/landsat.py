# one clear early winter Landsat picture for each year, 30 m, over the lake
import urllib.request,json,re,os,numpy as np,rasterio; from concurrent.futures import ThreadPoolExecutor as TP; from rasterio.warp import reproject,Resampling; from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='3'); B=(712000,3588000,738000,3616000); w,h=866,933; T=from_origin(B[0],B[3],30,30); R='https://storage.googleapis.com/gcp-public-data-landsat/'
def ls(p,d='/',n=6):
    o=[];t=''
    for _ in range(n):
        j=json.load(urllib.request.urlopen(f'https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o?prefix={p}&delimiter={d}&maxResults=1000'+(f'&pageToken={t}' if t else ''),timeout=40)); o+=j.get('prefixes',[]); t=j.get('nextPageToken')
        if not t: break
    return o
C={}
with TP(6) as p: L=sum(p.map(lambda a:ls(f'{a[0]}/01/{a[1]}/037/'),[(s,q) for s in('LT05','LC08','LE07') for q in('151','150')]),[])
for x in L:
    i=x.strip('/').split('/')[-1]; q=i.split('_'); d=q[3]; y=int(d[:4])-(d[4:6]=='01')
    if d[4:6] in('11','12','01') and q[-1] in('T1','T2') and not(q[0]=='LE07' and d>'20030530'): C.setdefault(y,[]).append((x,i,d))
def cl(z):
    try: t=urllib.request.urlopen(R+z[0]+z[1]+'_MTL.txt',timeout=30).read().decode(); return float(re.search(r'CLOUD_COVER = ([\d.-]+)',t)[1]),float((re.search(r'SUN_ELEVATION = ([\d.]+)',t))[1]),z
    except Exception: return 99,0,z
Y=sorted(C); print(Y)
def rd(a):
    z,b=a; o=np.zeros((h,w),'f4')
    with rasterio.open(R+z[0]+z[1]+f'_B{b}.TIF') as s: reproject(rasterio.band(s,1),o,src_nodata=0,dst_nodata=0,dst_transform=T,dst_crs=32642,resampling=Resampling.bilinear)
    return o
out={}
def one(y):
    with TP(6) as p: Q=sorted(p.map(cl,C[y]),key=lambda t:(t[0]>8,abs(int(t[2][2][4:])%1200-10 if t[2][2][4]=='1' else 110),t[0]))
    for c,se,z in Q[:5]:
        if c>25: continue
        l8=z[1].startswith('LC08'); bs=(4,3,2,5,6) if l8 else (3,2,1,4,5)
        a=np.stack([rd((z,b)) for b in bs])
        if (a[0]>0).mean()<.93: continue
        return y,z[2],c,a
    return y,None,None,None
with TP(6) as p: RZ=list(p.map(one,Y))
S=[r for r in RZ if r[1]]; print([(y,d,c) for y,d,c,a in S]); np.savez_compressed('ch/x/landsat.npz',y=[s[0] for s in S],d=[s[1] for s in S],a=np.stack([s[3] for s in S]).astype('u2'))
