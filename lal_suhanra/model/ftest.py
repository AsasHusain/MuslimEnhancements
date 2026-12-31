# before-and-after test of the 2022 fence, October passes, dune ground only, 500 m blocks
import sys,json,os,urllib.request; sys.path.insert(0,'ls/src'); from geo import *; from rasterio.windows import from_bounds; from concurrent.futures import ThreadPoolExecutor as TP
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4')
Z=gpd.read_file('ls/data/zones.gpkg').set_index('name').geometry; B=(203000,3231000,231000,3250000); w,h=1400,950; TT=from_origin(B[0],B[3],20,20); R=lambda g:rasterize([(g,1)],(h,w),transform=TT)>0
O=np.load('ls/hr/patch_ls.npz')['o']; sub=O[int((3268000-B[3])/5):int((3268000-B[1])/5),int((B[0]-196000)/5):int((B[2]-196000)/5)][2::4,2::4]
f22,f15=Z['2022 fence'],Z['2015 fence']; both=f22.union(f15); ctl=both.buffer(3300,join_style=2).difference(both.buffer(200)).intersection(shapely.box(203000,3233000,231000,3247500)).intersection(Z['Shared Rohi'].union(Z['Invited']).union(Z['South Forest']))
M=dict(new=R(f22.buffer(-200)),old=R(f15.buffer(-200)),out=R(ctl)); N=(sub!=10)&(sub!=2)&(sub!=1)&(sub!=9); N&=sub>0
yy,xx=np.mgrid[0:h,0:w]; bl=(yy//25)*1000+xx//25
def get(y):
    r={"collections":["sentinel-2-l2a"],"bbox":[72.05,29.2,72.15,29.3],"datetime":f"{y}-10-08T00:00:00Z/{y}-10-25T00:00:00Z","limit":100,"query":{"eo:cloud_cover":{"lt":3}}}
    F=[f for f in json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search',json.dumps(r).encode(),{'Content-Type':'application/json'}),timeout=60))['features'] if '43RBN' in f['id']]
    if not F: return y,None
    f=min(F,key=lambda f:abs(int(f['properties']['datetime'][8:10])-15)); o=[]
    for k in('red','nir'):
        with rasterio.open(f['assets'][k]['href']) as s: a=s.read(1,window=from_bounds(*B,s.transform),out_shape=(h,w),resampling=Resampling.average).astype('f4'); of=0 if f['properties'].get('earthsearch:boa_offset_applied',True) or y<2022 else 1000; o.append((a-of)/1e4)
    return y,(f['id'],o)
with TP(5) as p: D=dict(p.map(get,range(2017,2027)))
rg=np.random.default_rng(1); out=[]
def bm(v,m): b=bl[m]; u,i=np.unique(b,return_inverse=True); n=np.bincount(i); return (np.bincount(i,v[m])/n)[n>200]
for y,z in D.items():
    if z is None: print(y,'none'); continue
    i,(r,n)=z; v=(n-r)/(n+r); q={k:(bm(v,m&N),bm(r,m&N)) for k,m in M.items()}; row=dict(y=y,id=i)
    for k in('new','old'):
        for j,nm in((0,'nd'),(1,'red')):
            a,c=q[k][j],q['out'][j]; bs=[a[rg.integers(0,len(a),len(a))].mean()/c[rg.integers(0,len(c),len(c))].mean()-1 for _ in range(600)]; row[k+nm]=[a.mean()/c.mean()-1,*np.percentile(bs,[5,95])]
    row['nd']={k:float(q[k][0].mean()) for k in q}; row['blocks']={k:len(q[k][0]) for k in q}; out.append(row); print(y,i[:16],{k:round(x,3) for k,x in row['nd'].items()},'new fence greener %+.0f%% (%.0f,%.0f)'%tuple(100*np.array(row['newnd'])),'old %+.0f%%'%(100*row['oldnd'][0]),'darker new %+.0f%% old %+.0f%%'%(100*row['newred'][0],100*row['oldred'][0]),row['blocks'])
json.dump(out,open('ls/data/ftest.json','w'),default=float)
