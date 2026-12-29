"""Habitat suitability now and proposed, and least-cost connectivity between strict reserves."""
import numpy as np,geopandas as gpd,yaml,json,pandas as pd,shapely
from scipy import ndimage as ni; from skimage.graph import MCP_Geometric; from rasterio.features import rasterize; from rasterio.transform import from_origin
C=yaml.safe_load(open('r2/config/habitat.yaml')); T=from_origin(405000,3516000,20,20); H,W=2400,2750; A=400/4046.8564224; g=np.load('data/grids.npz'); z=np.load('r2/data/processed/plan_r2.npz')['z'][::2,::2]; S=np.load('r2/data/processed/suit20.npz'); P=np.load('data/plan10.npz'); f=np.load('r2/data/processed/flood_v2.npz'); N=['none','water','sand','wetland','forest','grass','crop','built']
wc=g['wc']; now=np.full((H,W),6,'u1'); now[wc==10]=4; now[np.isin(wc,[20,30])]=5; now[(wc==90)]=3; now[wc==80]=1; now[P['main'][::2,::2]]=1; now[P['sand'][::2,::2]]=2; now[S['built']|(wc==50)]=7; now[(f['cls']==1)&(now!=1)]=3; enc=np.load('r2/data/processed/plan_r2.npz')['enc'][::2,::2]; now[enc]=7   # farm hamlets already there count in both cases
mp={1:1,2:2,3:3,4:3,5:3,6:3,16:3,7:4,8:5,11:5,12:5,13:5,14:5,28:5,10:6,29:6,30:6,36:6}; fut=now.copy(); pk=z>0
for c,v in mp.items(): fut[(z==c)]=v
fut[np.isin(z,[15,20,21,22,23,24,25,26,27,31,32,33,34])]=7
fut[np.isin(now,[1,3])&np.isin(fut,[4,5,6])&pk]=3      # water that exists today stays
park=rasterize([(q,1) for q in gpd.read_file('out/ravi_plan.gpkg',layer='park_boundary').geometry[:1]],(H,W),transform=T).astype(bool)|((z>0)&(z<20)); D=lambda m:ni.distance_transform_edt(~m)*20; rows=[]; maps={}
def suit(L,q):
    s=np.zeros((H,W),'f4'); 
    for k,v in q['cls'].items(): s[L==N.index(k)]=v
    if q['water']: s*=np.exp(-D(np.isin(L,[1,3]))/q['water']/1.5)
    if q['quiet']: s*=np.clip(D(L==7)/q['quiet'],.1,1)
    m=s>=C['threshold']; l,_=ni.label(m); a=np.bincount(l.ravel()); a[0]=0; s[m&(a[l]*A<q['patch'])]*=.5; return s
for n,q in C['guilds'].items():
    a,b=suit(now,q),suit(fut,q); maps[n]=b; rows.append(dict(guild=n,now_ac=round((a[park]>=C['threshold']).sum()*A),plan_ac=round((b[park]>=C['threshold']).sum()*A)))
t=pd.DataFrame(rows); t.to_csv('r2/data/processed/habitat.csv',index=False); print(t.to_string())
rm=gpd.read_file('data/base.gpkg',layer='roads_main'); RO=rasterize([(q,1) for q in rm[rm['class'].isin(['motorway','trunk','primary'])].geometry],(H,W),transform=T,all_touched=True).astype(bool); ov=gpd.read_file('out/ravi_plan.gpkg',layer='conservation_overlays'); sr=ov[ov['type'].str.contains('strict')]; R=C['resistance']
def cost(L): c=np.ones((H,W),'f4'); [c.__setitem__(L==N.index(k),v) for k,v in R.items() if k!='road']; c[RO]=np.maximum(c[RO],R['road']); return c
br=RO&np.isin(now,[1,2]); cn,cf=cost(now),cost(fut); ci=cf.copy(); ci[ni.binary_dilation(br,iterations=3)&RO]=3      # road bridges over the river with dry ledges and dark underpasses
pt=[(int((3516000-q.y)//20),int((q.x-405000)//20)) for q in sr.representative_point()]; pr=[]; LS=[]; order=np.argsort([p[0] for p in pt])
for a,b in zip(order[:-1],order[1:]):
    r=dict(a=sr.iloc[a].note,b=sr.iloc[b].note)
    for nm,c in(('now',cn),('plan',cf),('plan_with_underpasses',ci)): m=MCP_Geometric(c[::2,::2]); d,_=m.find_costs([(pt[a][0]//2,pt[a][1]//2)],[(pt[b][0]//2,pt[b][1]//2)]); r[nm]=round(float(d[pt[b][0]//2,pt[b][1]//2])*40/1000,1)
    w=np.array(m.traceback((pt[b][0]//2,pt[b][1]//2))); pr.append(r); LS.append(shapely.LineString(np.c_[405000+(w[:,1]+.5)*40,3516000-(w[:,0]+.5)*40]).simplify(40))
q=gpd.GeoDataFrame(pr,geometry=LS,crs=32643); q.to_file('r2/data/processed/connect.gpkg'); print(pd.DataFrame(pr).to_string()); np.savez_compressed('r2/data/processed/habitat20.npz',now=now,fut=fut,rich=sum((m>=C['threshold']).astype('u1') for m in maps.values()),**{f's{i}':(m*100).astype('u1') for i,m in enumerate(maps.values())})
