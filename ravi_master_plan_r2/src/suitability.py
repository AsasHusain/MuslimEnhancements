"""Multi-criteria suitability on real street blocks, with Monte Carlo weights. Writes cells layer + rasters."""
import numpy as np,geopandas as gpd,pandas as pd,shapely,yaml,rasterio,pyarrow.parquet as pq
from rasterio.features import rasterize; from rasterio.transform import from_origin; from rasterio.vrt import WarpedVRT; from rasterio.enums import Resampling
from scipy import ndimage as ni; from shapely.ops import polygonize,unary_union
C=yaml.safe_load(open('r2/config/plan.yaml')); T=from_origin(405000,3516000,20,20); H,W=2400,2750; AC=4046.8564224; A=400/AC
rd=lambda f,l=None:gpd.read_file(f,layer=l) if l else gpd.read_file(f)
def R(g,v=1,dt='uint8'): g=[q for q in g if q is not None and not q.is_empty]; return rasterize([(q,v) for q in g],(H,W),transform=T,dtype=dt) if g else np.zeros((H,W),dt)
D=lambda m:ni.distance_transform_edt(~m.astype(bool))*.02
S=lambda a,lo,hi:np.clip((a-lo)/(hi-lo),0,1)
F=np.load('r2/data/processed/flood_v2.npz'); g=np.load('data/grids.npz'); b=np.load('r2/data/processed/buildings10.npz'); P=np.load('data/plan10.npz'); dn=lambda a,f=np.mean:f(a.reshape(H,2,W,2),axis=(1,3))
z1=P['z'][::2,::2]; cov=ni.uniform_filter(dn(b['area'],np.sum)/400,3); m=ni.binary_closing(cov>.07,iterations=2); l,_=ni.label(m); nb=np.bincount(l.ravel(),dn(b['n'],np.sum).ravel()); nb[0]=0; sett=m&(nb[l]>=8)
ru=rd('data/georef/ruda.gpkg','authority_boundary').union_all(); RU=F['ruda']; park=(z1>0)&(z1<20); built=(z1==20)|sett
rz=rd('data/georef/hs03.gpkg','zones'); zn={q.zone:R([q.geometry]).astype(bool) for q in rz.itertuples()}
rm=rd('data/base.gpkg','roads_main'); road=R(rm[rm['class'].isin(['motorway','trunk','primary'])].geometry.buffer(15))
st=C['stations']; stn=np.zeros((H,W),bool)
for s in st: stn[int((3516000-(3400000+s[2]*1000))//20),int((s[1]*1000-405000)//20)]=1
fo=rd('data/baseline.gpkg','forest_wetland'); fr=R(fo[fo['class'].isin(['forest','wood'])].geometry)|park
def warp(f,b=1,rs=Resampling.average):
    with rasterio.open(f) as r,WarpedVRT(r,crs=32643,transform=T,width=W,height=H,resampling=rs) as v: return v.read(b).astype('f4')
nd=[]
for d in('20181025','20250910','20261117'):
    r,n=warp(f'data/raster/s2_{d}.tif',3),warp(f'data/raster/s2_{d}.tif',4); nd.append((n-r)/(n+r+1e-6))
nd=np.nanmean(nd,0); print('ndvi pct',np.nanpercentile(nd[RU],[5,25,50,75,95]).round(2))
soc,ph,clay=[warp(f'r2/data/raw/soil_{k}.tif',rs=Resampling.bilinear) for k in('soc','phh2o','clay')]; bad=soc<=0
def fill(a): i=ni.distance_transform_edt(bad,return_distances=False,return_indices=True); return a[tuple(i)]
soc,ph,clay=map(fill,(soc,ph,clay)); soil=(S(soc,60,200)+S(clay,120,300)+1-S(ph,78,86))/3; agri=.7*S(nd,.25,.6)+.3*soil
w=rz[rz.zone=='wwtp'].geometry.iloc[0]; ww=R([w])
L=dict(flood_margin=S(g['rel'],.5,4),transit=1-S(D(stn),.8,6),road=1-S(D(road),.3,4),contiguity=1-S(D(built),.1,2),commitment=np.where(zn['infill']|zn['industrial'],1,np.where(zn['brown'],.5,0)),farmland=1-agri,ecology=S(D(fr),.1,1.5),servicing=1-S(D(ww),1,8))
# planning cells: street blocks, with oversized blocks divided on their own long axis
sg=rd('data/base.gpkg','seg_ruda'); cut=sg[sg['class'].isin(['motorway','trunk','primary','secondary','tertiary','unclassified'])|(sg.subtype=='rail')]; dr=rd('data/baseline.gpkg','drains')
B=[q for q in polygonize(unary_union(list(cut.geometry)+[ru.boundary]+list(dr[dr.intersects(ru)].geometry))) if q.representative_point().within(ru) and q.area>1.2e4]
def split(q,mx=90*AC):
    if q.area<=mx: return [q]
    r=shapely.minimum_rotated_rectangle(q); c=np.array(r.exterior.coords)[:4]; e=[c[1]-c[0],c[2]-c[1]]; k=int(np.hypot(*e[1])>np.hypot(*e[0])); o,u,v=c[0] if k==0 else c[1],e[k],-e[0] if k else e[1]
    o=c[0] if k==0 else c[1]; mid=o+u/2; far=max(np.hypot(*u),np.hypot(*v))*2; dv=v/np.hypot(*v); ln=shapely.LineString([mid-dv*far,mid+dv*far]); return [x for p in shapely.ops.split(q,ln).geoms for x in split(p)]
import shapely.ops
B=[x for q in B for x in split(q)]; G=gpd.GeoDataFrame({'id':range(1,len(B)+1)},geometry=B,crs=32643); lab=rasterize([(q,i) for i,q in zip(G.id,G.geometry)],(H,W),transform=T,dtype='int32'); n=np.bincount(lab.ravel(),minlength=len(G)+1); fr_=lambda a:(np.bincount(lab.ravel(),np.nan_to_num(a.astype('f8')).ravel(),minlength=len(G)+1)/np.maximum(n,1))[1:]
for k in L: G[k]=fr_(L[k])
fixed=built|(z1==27)|(z1==31)|(z1==32)|(ww>0)|zn['landfill']|zn['utility']; odour=(D(ww)<C['constraints']['odour_buffer_m']/1000)
G['f_conf'],G['f_scr'],G['f_prec']=fr_(F['confirmed']),fr_(F['screening']),fr_(F['precautionary']); G['f_built'],G['f_park'],G['f_fix'],G['agri']=fr_(built),fr_(park),fr_(fixed),fr_(agri)
dev=~fixed&~park&~F['screening']&~zn['forest']&RU&~odour; G['dev_acres']=fr_(dev)*n[1:]*A; G['gross_acres']=n[1:]*A; k=C['constraints']
ok=(G.f_scr<=k['max_screening_flood'])&(G.f_built<=k['max_built'])&(G.f_park<.1)&(G.dev_acres>1.5); G['cand_E']=ok&(G.f_prec<=k['max_precautionary_flood_E']); G['cand_F']=ok&(G.f_prec<=k['max_precautionary_flood_F'])
X=G[list(L)].to_numpy()
for nm,wt in C['weights'].items(): assert abs(sum(wt.values())-1)<1e-9; G['s_'+nm]=X@np.array([wt[q] for q in L])
def pick(s,c,t): o=np.argsort(-np.where(c,s,-9)); o=o[c[o]]; a=np.cumsum(G.dev_acres.to_numpy()[o]); r=np.zeros(len(G),bool); r[o[:np.searchsorted(a,t)+1]]=1; return r
mc=C['monte_carlo']; rng=np.random.default_rng(mc['seed']); base=np.array([C['weights']['balanced'][q] for q in L]); fq=np.zeros(len(G)); cf=G.cand_F.to_numpy()
for wt in rng.dirichlet(base*mc['concentration'],mc['runs']): fq+=pick(X@wt,cf,C['optimised']['mc_target_acres'])
G['robust']=fq/mc['runs']
sb=G.s_balanced.to_numpy(); ce=G.cand_E.to_numpy()
for q,t in C['scenarios'].items(): G['sel_'+q]=pick(sb,cf if q!='E' else ce,t)
print('cells',len(G),'dev acres cand_F',round(G.dev_acres[cf].sum()),'cand_E',round(G.dev_acres[ce].sum()))
for t in(.3,.5,.6,.7,.8,.9): print('robust>=',t,round(G.dev_acres[G.robust>=t].sum()))
for q in C['weights']: print(q,'overlap with balanced at 20k',round(G.dev_acres[pick(G['s_'+q].to_numpy(),cf,20000)&pick(sb,cf,20000)].sum()/20000,2))
G.to_file('r2/data/processed/cells.gpkg',layer='cells'); np.savez_compressed('r2/data/processed/suit20.npz',lab=lab,built=built,agri=agri.astype('f4'),ndvi=nd.astype('f4'),soil=soil.astype('f4'),dev=dev,score=(np.r_[0,sb][lab]).astype('f4'),robust=np.r_[0,G.robust.to_numpy()][lab].astype('f4'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,ax=plt.subplots(1,3,figsize=(27,10))
for a,c in zip(ax,('s_balanced','robust','agri')): G.plot(ax=a,column=c,cmap='viridis',legend=True); G[~G.cand_F].plot(ax=a,color='#ddd'); [a.plot(s[1]*1000,3400000+s[2]*1000,'r^') for s in st]; a.set_title(c)
G[G.sel_E].boundary.plot(ax=ax[2],color='k',lw=.4); G[G.sel_D].plot(ax=ax[2],color='red',alpha=.5); f.savefig('r2/qa/suit.jpg',dpi=65,bbox_inches='tight')
