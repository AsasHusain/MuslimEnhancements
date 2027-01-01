s=open('ts/src/sr.py').read()
s=s.replace("B=(196000,3228000,240000,3268000); W,H=4400,4000","B=(664000,3372000,688000,3418000); W,H=2400,4600")
a=s.index('r={"coll'); b=s.index("hp=lambda")
s=s[:a]+'''r={"collections":["sentinel-2-l2a"],"datetime":"2026-10-15T00:00:00Z/2026-12-31T00:00:00Z","limit":200,"query":{"eo:cloud_cover":{"lt":1.5}}}
def find(t): return [f for f in json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search',json.dumps({**r,"query":{**r["query"],"grid:code":{"eq":"MGRS-"+t}}}).encode(),{'Content-Type':'application/json'}),timeout=60))['features'] if f['properties'].get('s2:nodata_pixel_percentage',0)<5]
by={}
for t in('42RXU','42RXV'):
    for f in find(t): by.setdefault(f['properties']['datetime'][:10],{})[t]=f
D_=sorted([d for d in by if len(by[d])==2],reverse=True)[:4]; print(D_); F=[by[d] for d in D_]
def rd(a):
    fs,b=a; o=np.zeros((H,W),'f4')
    for f in fs.values():
        with rasterio.open(f['assets'][b]['href']) as s: q=s.read(1,window=from_bounds(*B,s.transform),boundless=True,fill_value=0); m=(o==0)&(q>0); o[m]=q[m]
    return o
'''+s[b:]
s=s.replace("s=(slice(1500,2500),slice(1500,2500))","s=(slice(2600,3600),slice(300,1300))").replace("[1000:3000:9,1000:4000:9]","[::19,::9]").replace("v=rw(b); p=np.polyfit(v[::9,450:900:9].ravel(),md[::9,450:900:9].ravel(),1); v2=cv2.resize(v*p[0]+p[1],(W*2,H*2),interpolation=cv2.INTER_CUBIC); x=np.clip((np.arange(W*2)-810)/30,0,1)[None].astype('f4'); y=y*x+v2*(1-x); ","").replace("ls/hr/ls_sr","ts/hr/ts_sr")
s=s.replace("y=np.median(S,0)","y=(S[0]*.5+np.median(S,0)*.5)")   # the river moves, so the latest picture leads
open('ts/src/sr.py','w').write(s)
