# 5 m picture from several October passes: register, average, sharpen
import json,urllib.request,numpy as np,rasterio,os,cv2; from rasterio.windows import from_bounds; from rasterio.warp import reproject,Resampling; from rasterio.transform import from_origin; from skimage.registration import phase_cross_correlation as pcc; from concurrent.futures import ThreadPoolExecutor as TP
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4')
B=(710000,3587000,738000,3616000); W,H=2800,2900
r={"collections":["sentinel-2-l2a"],"datetime":"2026-10-15T00:00:00Z/2026-12-31T00:00:00Z","limit":200,"query":{"eo:cloud_cover":{"lt":1.5}}}
def find(t): return [f for f in json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search',json.dumps({**r,"query":{**r["query"],"grid:code":{"eq":"MGRS-"+t}}}).encode(),{'Content-Type':'application/json'}),timeout=60))['features'] if f['properties'].get('s2:nodata_pixel_percentage',0)<60]
by={}
for t in('42SXA','42SYA','42SXB','42SYB'):
    for f in find(t): by.setdefault(f['properties']['datetime'][:10],{})[t]=f
D_=sorted([d for d in by if len(by[d])==4],reverse=True)[:4]; print(D_); F=[by[d] for d in D_]
def rd(a):
    fs,b=a; o=np.zeros((H,W),'f4')
    for f in fs.values():
        with rasterio.open(f['assets'][b]['href']) as s: q=s.read(1,window=from_bounds(*B,s.transform),boundless=True,fill_value=0); m=(o==0)&(q>0); o[m]=q[m]
    return o
hp=lambda a:a-cv2.GaussianBlur(a,(0,0),10); sh=None; O=np.zeros((4,H*2,W*2),'u2')
for i,b in enumerate(('red','green','blue','nir')):
    with TP(5) as p: A=list(p.map(rd,[(f,b) for f in F])); 
    A=[a.astype('f4') for a in A]
    if sh is None: s=(slice(900,1900),slice(1000,2000)); sh=[pcc(hp(A[0])[s],hp(a)[s],upsample_factor=20)[0] for a in A]; sh=np.array(sh); sh=sh-np.median(sh,0); sh[np.abs(sh)>.7]=0; print(sh.round(2).tolist())
    md=A[0]; S=[]
    for a,q in zip(A,sh):
        z=a>0; p=np.polyfit(a[::19,::9].ravel(),md[::19,::9].ravel(),1); M=np.float32([[2,0,.5+2*q[1]],[0,2,.5+2*q[0]]]); S.append(cv2.warpAffine(a*p[0]+p[1],M,(W*2,H*2),flags=cv2.INTER_CUBIC))
    y=(S[0]*.5+np.median(S,0)*.5).clip(1); del S; u=y.clip(1).copy(); y=u.copy(); sg=1.15*2/2.355*1.5
    for _ in range(10): u*=cv2.GaussianBlur(y/cv2.GaussianBlur(u,(0,0),sg),(0,0),sg)
    O[i]=u.clip(0,65535)
np.save('ch/hr/ch_sr.npy',O); print(O.shape)
