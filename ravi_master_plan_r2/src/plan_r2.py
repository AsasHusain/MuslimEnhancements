"""Revision 2 land-use partition and scenario masks. One exclusive 10 m partition; vectorised as a topological coverage."""
import numpy as np,geopandas as gpd,pandas as pd,shapely,yaml,os
from rasterio.features import rasterize,shapes; from rasterio.transform import from_origin; from scipy import ndimage as ni
Dc=yaml.safe_load(open('r2/config/districts.yaml')); Pc=yaml.safe_load(open('r2/config/plan.yaml')); N=Dc['names']; AC=4046.8564224; A=100/AC; H,W=4800,5500; T=from_origin(405000,3516000,10,10)
rd=lambda f,l=None:gpd.read_file(f,layer=l) if l else gpd.read_file(f); up=lambda a:np.repeat(np.repeat(a,2,0),2,1)
def R(g): g=[q for q in g if q is not None and not q.is_empty]; return rasterize([(q,1) for q in g],(H,W),transform=T).astype(bool) if g else np.zeros((H,W),bool)
F=np.load('r2/data/processed/flood_v2.npz'); scr,prec,conf,RU=[up(F[k]) for k in('screening','precautionary','confirmed','ruda')]; P=np.load('data/plan10.npz'); z1=P['z']; b=np.load('r2/data/processed/buildings10.npz')
S=np.load('r2/data/processed/suit20.npz'); G=rd('r2/data/processed/cells.gpkg'); lab=up(S['lab']); g10=np.load('data/g10.npz'); tree=g10['wc']==10
ru=rd('data/georef/ruda.gpkg','authority_boundary').union_all(); RU=R([ru]); rz=rd('data/georef/hs03.gpkg','zones')
z=z1.copy(); old=(z1==31)
z[old&~scr]=29; z[old&scr]=30; park0=(z1>0)&(z1<20); log={}
# 1 treatment works: adopt RUDA's sites where they pass; Babu Sabu land is already acquired by WASA
w=rz[rz.zone=='wwtp'].explode().geometry; cen=np.array([[q.centroid.x/1000,q.centroid.y/1000-3400] for q in w]); near=lambda p:w.iloc[int(np.hypot(*(cen-np.array(p)).T).argmin())]
tr=[near(p) for p in Dc['treatment']['adopt_centroids']]; o1=R([near(p) for p in Dc['treatment']['adopt_outside_park']])&~scr
for p in Dc['treatment']['new_cells_near']:
    c=G[G.cand_F&(G.dev_acres>45)]; tr.append(c.geometry.iloc[int(np.hypot(c.centroid.x/1000-p[0],c.centroid.y/1000-3400-p[1]).argmin())])
WW=(R(tr)|o1)&(z1!=1)&(RU|park0); log['park_given_to_treatment']=(WW&park0).sum()*A
# 2 buildings found inside the R1 park become enclaves, not displacement
e=Dc['enclave']; bn=b['n']; inpk=park0&~np.isin(z1,[1,12])&~WW; k=int(e['link_m']/20); disk=lambda r:np.hypot(*np.ogrid[-r:r+1,-r:r+1])<=r
m=ni.binary_dilation((bn>0)&inpk,disk(k)); l,_=ni.label(m); cnt=np.bincount(l.ravel(),(bn*inpk).ravel()); cnt[0]=0; enc=ni.binary_dilation((bn>0)&inpk&(cnt[l]>=e['min_buildings']),disk(int(e['buffer_m']/10+.5))); enc=ni.binary_closing(enc,disk(4))&inpk
log.update(bld_in_R1_park=int(bn[park0].sum()),enclave_acres=enc.sum()*A)
# 3 ecology: tree planting removed from the mobile river belt; land there follows the river
oc=np.load('r2/data/processed/planform30.npz')['occ']; oc=np.repeat(np.repeat(oc,3,0),3,1)[:H,:W]; dyn=ni.binary_closing(oc>0,disk(5)); toG=(z1==7)&~ni.binary_closing(tree|P['forest'],disk(2))&dyn; z[toG]=8; log['planting_to_grassland']=toG.sum()*A
# 4 land outside the park: clear R1 city, rebuild from flood tiers
out=RU&~park0; city=np.isin(z1,[21,22,23,24,25,26]); z[out&(city|np.isin(z1,[29,30]))]=29; z[out&prec&(z==29)]=36; z[out&scr&np.isin(z,[29,36])]=30
z[out&up(S['built'])&np.isin(z,[28,29,30,36])]=20
# 5 optimised development set F: robust cells, tidied into towns
C=G.copy(); C['x'],C['y']=C.centroid.x/1000,C.centroid.y/1000-3400; C['town']=''
for t,v in Dc['towns'].items(): q=v['box']; C.loc[(C.town=='')&C.x.between(q[0],q[1])&C.y.between(q[2],q[3]),'town']=t
C.loc[(C.x>429.5)&(C.x<431.6)&(C.y<98.3),'town']='T5'
F_=C.cand_F&(C.robust>=Pc['optimised']['robust_frequency'])&(C.town!='')
for it in range(3):
    u=C[F_]; clus=gpd.GeoSeries([shapely.union_all(u.geometry.buffer(60))],crs=32643).explode(ignore_index=True); a=[u.dev_acres[u.intersects(q)&u.representative_point().within(q)].sum() for q in clus]; keep=[q for q,v in zip(clus,a) if v>=Dc['min_cluster_acres']]; K=shapely.union_all(keep)
    F_=F_&C.representative_point().within(K); fill=C.cand_F&~F_&(C.robust>=.35)&(C.town!='')&((C.geometry.buffer(40).intersection(shapely.union_all(C[F_].geometry.buffer(40))).area/C.geometry.buffer(40).area)>.45)&C.boundary.intersection(shapely.union_all(C[F_].geometry.buffer(40))).length.gt(.6*C.length); F_=F_|fill
C['use_F']=0
wwd=ni.distance_transform_edt(~WW)*10; C['dww']=(np.bincount(lab.ravel(),wwd.ravel(),minlength=len(C)+1)/np.maximum(np.bincount(lab.ravel(),minlength=len(C)+1),1))[1:]
for t,v in Dc['towns'].items():
    u=C[F_&(C.town==t)]; tot=u.dev_acres.sum(); left=dict.fromkeys(u.index)
    if not len(u): continue
    for c,sh,x,y in v['uses']:       # centres first, then jobs, then homes; each takes its nearest free cells
        r=u.loc[list(left)]; d=np.hypot(r.x-x,r.y-y)
        if c in(21,22,33,26): d=d+np.where(r.dww<450,5,0)
        need=sh*tot
        for i in d.sort_values().index:
            if need<=0: break
            C.loc[i,'use_F']=c; need-=C.dev_acres[i]; left.pop(i)
    for i in left: C.loc[i,'use_F']=33
    log[t]=round(tot)
usel=np.r_[0,C.use_F.to_numpy()][lab]; dv=out&~WW&~scr&np.isin(z,[29,36])&(usel>0); z[dv]=usel[dv]; gap=out&(usel>0)&np.isin(z,[30,36]); z[gap]=28
z[enc]=20; z[WW]=31; z[~(RU|park0)]=0; z[(z==0)&RU]=29
# drains keep their corridor
dr=rd('data/baseline.gpkg','drains'); z[R(list(dr[dr.intersects(ru)].geometry.buffer(45)))&out&np.isin(z,[21,22,23,24,25,26,33,34,29,30,36])]=28
def clean(z,ha,skip):
    for c in np.unique(z):
        if c==0 or c in skip: continue
        m=z==c; l,_=ni.label(m); s=np.bincount(l.ravel()); s[0]=10**9; z=np.where(m&(s[l]<ha*100),255,z)
    i=ni.distance_transform_edt(z==255,return_distances=False,return_indices=True); return z[tuple(i)]
dom=z>0; fix=(WW,enc); zz=clean(z,.5,(6,15,31,32)); best=np.zeros((H,W),'f4'); y=np.zeros((H,W),'uint8')
for c in np.unique(zz):
    if c: s=ni.gaussian_filter((zz==c).astype('f4'),1.3 if c in(1,2,3,5,6,15,20) else 1.8); q=s>best; y[q]=c; best[q]=s[q]
y[~dom]=0; z=clean(y,.35,()); z[~dom]=0; z[scr&np.isin(z,[21,22,23,24,25,26,33,34])]=28
z[(z==28)&park0&~RU]=8
np.savez_compressed('r2/data/processed/plan_r2.npz',z=z,dyn=dyn,enc=enc,ww=WW,z1=z1)
C.to_file('r2/data/processed/cells_f.gpkg',layer='cells')
Pz=[(shapely.segmentize(shapely.geometry.shape(q),10),int(v)) for q,v in shapes(z,z>0,transform=T)]; ge=shapely.coverage_simplify(np.array([p[0] for p in Pz],object),14); print('coverage valid',shapely.coverage_is_valid(ge))
Q=gpd.GeoDataFrame({'code':[p[1] for p in Pz]},geometry=ge,crs=32643); Q['zone']=Q.code.map(N); Q=Q.dissolve('code',as_index=False); Q['acres']=(Q.area/AC).round(1); Q['system']=np.where(Q.code<20,'Ravi National Park','City and farmland framework')
Q['status']=Q.code.map(lambda c:{20:'existing',27:'committed construction'}.get(c,'alternative proposal')); Q['confidence']=Q.code.map(lambda c:'medium' if c in(1,7,20,29) else 'planning')
print(Q[['code','zone','acres']].to_string()); print({k:round(v) if v>2 else v for k,v in log.items()}); f='r2/data/processed/plan_r2.gpkg'
if os.path.exists(f): os.remove(f)
Q.to_file(f,layer='landuse_primary')
pk=(z>0)&(z<20); core=pk&~np.isin(z,[10,16]); print('park',round(pk.sum()*A),'core',round(core.sum()*A),'R1',round(park0.sum()*A),'new urban',round(np.isin(z,[21,22,23,24,25,26,33,34]).sum()*A),'bld in park now',int(bn[pk].sum()),'bld in new urban',int(bn[np.isin(z,[21,22,23,24,25,26,33,34])].sum()))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sys; sys.path.insert(0,'r2/src'); from palette import COL
fg,ax=plt.subplots(figsize=(17,17)); Q.plot(ax=ax,color=[COL[c] for c in Q.code]); gpd.GeoSeries([ru]).boundary.plot(ax=ax,color='k',lw=.8); [ax.plot(s[1]*1000,3400000+s[2]*1000,'r^',mec='w') for s in Pc['stations']]; fg.savefig('r2/qa/plan.jpg',dpi=80,bbox_inches='tight')
