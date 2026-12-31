"""Today, RUDA as drawn at full build-out, and RUDA with the ecology measures. Physical habitat only; water quality is not in the model."""
import numpy as np,geopandas as gpd,yaml,pandas as pd,json
from scipy import ndimage as ni; from rasterio.features import rasterize; from rasterio.transform import from_origin
C=yaml.safe_load(open('r2/config/habitat.yaml')); T=from_origin(405000,3516000,20,20); H,W=2400,2750; A=400/4046.8564; N=['none','water','sand','wetland','forest','grass','crop','built','pond']
PS={'Fish (carps, catfishes)':.6,'Freshwater turtles':.3,'Terns, plovers, pratincoles':.1,'Waterbirds and waders':.4,'Amphibians':.1,'Bats':.5}
G='r3/gis/ruda_ecology.gpkg'; Z=gpd.read_file(G,layer='ruda_zoning_2024_corrected').set_index('zone').geometry; Q=gpd.read_file(G,layer='ecology_measures'); LN=gpd.read_file(G,layer='ecology_lines'); RF=gpd.read_file('data/georef/hs03.gpkg',layer='roads')
r=lambda g:rasterize([(x,1) for x in (g if hasattr(g,'__iter__') else [g]) if x is not None and not x.is_empty],(H,W),transform=T).astype(bool)
now=np.load('r2/data/processed/habitat20.npz')['now']; area=r(list(Z)); L=now.copy()
for k in('brown','infill','industrial','landfill','wwtp','utility','sports'): L[r(Z[k])]=7
L[r(Z['park'])]=5; L[r([Z['river'],Z['wooded island']])]=8
rd=r(RF[RF.cls=='primary'].buffer(45.7)); se=r(RF[RF.cls=='secondary'].buffer(33)); L[(rd|se)&~r(Z['river'])]=7; pb=r([Z['river']])&~r(LN[LN.kind=='centreline'].geometry.buffer(445)); L[pb]=7; ruda=L.copy()
E=ruda.copy(); q=lambda c:r(Q[Q.cls==c].geometry); O=np.load('r3/data/river10.npz')['O']; O=np.stack([O[::2,::2],O[1::2,::2],O[::2,1::2],O[1::2,1::2]]).max(0) if 0 else O[1::2,1::2]
bs=r([Z['river'],Z['wooded island']])&(O==0); E[bs]=7       # promenade band and barrage aprons
for c,v in {1:1,2:2,3:3,4:5,5:5,6:4,7:6,8:8,9:3,10:3,11:2}.items(): E[O==c]=v
E[(O==7)&(now==7)]=7
E[q('buffer')&(E==7)]=5; E[q('link')]=4; E[q('polish')]=3; fo=r(Q[Q.name=='Retained forest'].geometry); E[fo&np.isin(E,[5,6,7])]=4; E[se&fo]=7
D=lambda m:ni.distance_transform_edt(~m)*20
def suit(L,k,q):
    s=np.zeros((H,W),'f4')
    for c,v in q['cls'].items(): s[L==N.index(c)]=v
    s[L==8]=PS.get(k,0)
    if q['water']: s*=np.exp(-D(np.isin(L,[1,3,8]))/q['water']/1.5)
    if q['quiet']: s*=np.clip(D(L==7)/q['quiet'],.1,1)
    m=s>=C['threshold']; l,_=ni.label(m); a=np.bincount(l.ravel()); a[0]=0; s[m&(a[l]*A<q['patch'])]*=.5; return s>=C['threshold']
R=[]
for th in(.5,.7):
    C['threshold']=th; print('threshold',th,{k.split()[0]:[round((suit(x,k,q_)&area).sum()*A) for x in(now,ruda,E)] for k,q_ in C['guilds'].items()})
C['threshold']=.6
for k,q_ in C['guilds'].items(): R.append(dict(guild=k,**{n:round((suit(x,k,q_)&area).sum()*A) for n,x in(('today',now),('ruda',ruda),('ecology',E))}))
t=pd.DataFrame(R); t.to_csv('r3/data/habitat3.csv',index=False); print(t.to_string())
cov=pd.DataFrame({n:np.bincount(x[area],minlength=9)*A for n,x in(('today',now),('ruda',ruda),('ecology',E))},index=N).round(0); cov.to_csv('r3/data/cover3.csv'); print(cov)
np.savez_compressed('r3/data/hab3.npz',now=now,ruda=ruda,eco=E,area=area)
