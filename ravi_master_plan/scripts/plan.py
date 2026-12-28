"""RAVI ALTERNATIVE MASTER PLAN - spatial design model (EPSG:32643). Hand-authored design coordinates are km (E, N-3400).
All area zones are one exclusive 10 m partition, vectorised with coverage_simplify => no overlaps/gaps by construction."""
import geopandas as gpd,numpy as np,shapely,pandas as pd,json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import polygonize,unary_union,substring
from scipy import ndimage as ni
from rasterio.features import rasterize,shapes
from rasterio.transform import from_origin
X0,Y0,X1,Y1=405000,3468000,460000,3516000; H,W=4800,5500; tr=from_origin(X0,Y1,10,10); AC=4046.8564224
def chk(p,n=2,closed=True):
    p=np.array(p,float)
    for _ in range(n):
        q=np.roll(p,-1,0) if closed else p[1:]; a=p if closed else p[:-1]
        r=np.empty((2*len(a),2)); r[0::2]=.75*a+.25*q; r[1::2]=.25*a+.75*q
        p=r if closed else np.vstack([p[:1],r,p[-1:]])
    return p
km=lambda p:np.array(p,float)*1000+[0,3400000]
def PG(p,s=2): return Polygon(chk(km(p),s) if s else km(p)).buffer(0)
def LN(p,s=3): return LineString(chk(km(p),s,False))
def R(gs): 
    gs=[g for g in (gs if isinstance(gs,(list,tuple)) else [gs]) if g is not None and not g.is_empty]
    return rasterize([(g,1) for g in gs],(H,W),transform=tr).astype(bool) if gs else np.zeros((H,W),bool)
rd=lambda f,l=None:gpd.read_file(f,layer=l) if l else gpd.read_file(f)
RUDA=rd('data/georef/ruda.gpkg','authority_boundary').union_all(); riv=rd('data/river2026.gpkg').geometry[0]
G=np.load('data/g10.npz'); g2=np.load('data/grids.npz'); up=lambda a:np.kron(a,np.ones((2,2),a.dtype)) if a.dtype!=bool else np.kron(a.astype('u1'),np.ones((2,2),'u1')).astype(bool)
env=up(g2['env']); rel=ni.zoom(g2['rel'],2,order=1); wetsep=up(g2['wet']); wc=G['wc']; nd=G['ndvi']; mw=G['mndwi']
rdist=ni.distance_transform_edt(~R([riv.buffer(6)]))*10
def big(m,ha): l,n=ni.label(m); z=np.bincount(l.ravel()); z[0]=0; return m&(z[l]>=ha*100)
# built-up 2026, denoised: WorldCover built always; S2-detected growth only if >=6 ha and off the river bed
grow=G['built']&(wc!=50)&(rdist>1100); built=ni.binary_opening(ni.binary_closing(((wc==50)&(rdist>350))|big(grow,6),iterations=3),iterations=2); built=big(built,1.5)
# ---------------------------------------------------------------- PARK OUTLINE (clockwise from Syphon right bank)
right=[(449.72,109.98),(448.9,109.98),(448.3,109.8),(447.75,109.45),(447.2,108.9),(446.5,108.35),(445.8,108.05),(445.1,107.75),(444.4,107.6),(443.95,107.4),(443.2,107.0),(442.3,106.65),(441.3,106.15),(440.4,105.85),(439.6,106.02),(438.9,106.15),(438.35,105.95),(438.1,105.62),(437.75,105.2),(437.35,104.9),(437.05,104.2),(436.95,103.5),(437.1,102.9),(437.4,102.4),(437.5,101.95),(437.12,101.55),(436.4,100.75),(435.75,100.05),(435.2,99.75),(434.95,99.3),(434.35,99.12),(433.2,99.05),(433.18,98.5),(433.6,98.42),(434.2,98.35),(433.85,97.95),(433.3,97.72),(432.75,97.45),(431.95,96.95),(431.5,96.45),(431.0,96.0),(430.55,95.5),(430.35,94.8),(430.15,94.15),(429.55,93.75),(429.35,93.0),(428.95,92.5),(428.45,92.0),(428.05,91.6),(427.5,91.05),(426.8,90.4),(426.0,89.85),(425.1,89.75),(424.35,89.6),(423.6,88.95),(423.05,88.3),(422.95,87.6),(422.2,87.45),(421.35,87.7),(420.5,87.0),(420.5,86.2),(421.5,86.15),(422.2,85.7),(421.6,85.25),(420.7,85.15),(419.55,85.15),(419.25,84.2),(419.45,83.35),(419.9,82.7),(419.3,82.0),(418.75,81.25),(417.6,81.05),(416.6,80.45),(416.4,79.2),(416.6,78.35),(416.0,77.6),(415.2,77.0),(414.3,76.6),(413.6,76.1),(413.45,75.35)]
left=[(413.5,74.75),(414.4,74.3),(415.3,74.0),(416.6,74.05),(417.45,74.5),(417.72,75.4),(417.85,76.2),(418.2,76.9),(418.5,77.7),(419.2,78.35),(420.1,78.5),(421.0,78.75),(421.5,78.35),(422.15,78.6),(422.15,79.2),(421.35,79.45),(421.15,79.95),(421.95,80.05),(422.45,80.2),(421.95,80.8),(421.4,80.65),(421.7,81.15),(422.35,82.0),(422.75,82.75),(423.35,82.6),(423.7,82.2),(424.5,82.25),(425.0,82.95),(425.95,83.0),(426.1,84.0),(426.45,85.0),(426.55,85.85),(427.5,85.95),(427.35,86.45),(428.35,86.45),(428.75,87.2),(428.55,88.3),(428.95,89.2),(429.1,90.1),(428.95,90.75),(429.35,91.35),(429.7,92.0),(430.35,92.4),(430.8,93.0),(431.15,93.6),(431.45,94.35),(431.85,95.1),(432.4,95.7),(432.75,96.4),(433.3,97.1),(434.0,97.5),(434.9,97.75),(435.6,97.9),(436.4,98.1),(437.1,98.55),(437.9,98.95),(438.5,99.0),(438.75,98.75),(439.6,99.0),(440.4,98.95),(441.45,98.55),(441.3,99.55),(440.4,99.85),(439.3,99.97),(438.4,100.15),(438.15,100.7),(438.75,101.4),(439.4,101.95),(440.3,101.65),(441.45,101.65),(441.4,102.5),(442.3,102.75),(443.15,103.15),(443.95,103.95),(444.3,104.8),(444.22,105.5),(444.85,106.2),(445.8,106.15),(446.8,106.3),(447.45,106.75),(447.8,107.4),(448.5,108.2),(449.1,108.6),(449.72,109.1)]
OUT=PG(right+left,1)
settle=big(built&ni.binary_erosion(R(OUT),iterations=2),2); settle&=~R(PG([(433.1,99.1),(434.4,99.15),(434.6,98.3),(433.1,98.35)],0))
park=R(OUT)
# ---------------------------------------------------------------- HABITAT RULES (evidence rasters) 
water=big(ni.binary_closing(mw>4,iterations=1),.3)&park
main=water&(ni.distance_transform_edt(~R(riv.buffer(60)))*10<450)
l,n=ni.label(water); touch=np.unique(l[R(riv.buffer(30))]); main=np.isin(l,touch[touch>0])&(rdist<900)
loopzone=R(PG([(436.9,102.4),(437.0,104.6),(437.9,105.6),(438.8,106.1),(439.6,105.7),(440.9,104.7),(439.8,104.35),(438.8,103.45),(437.95,102.55)],0))
main&=~loopzone; still=water&~main
bright=ni.uniform_filter(G['red'].astype('f4'),3)
sand=ni.binary_opening((nd<15)&(bright>np.percentile(bright[main|R(riv.buffer(500))],66))&(rdist<1000)&~loopzone&park&~water,iterations=1); sand=big(sand&(big(ni.binary_dilation(sand|main,iterations=4),200)),1.2)
tree=big(ni.binary_opening(ni.binary_closing((wc==10)&park,iterations=2),iterations=2),1.0)
F=rd('data/baseline.gpkg','forest_wetland'); FO=F[F['class'].isin(['forest','wood'])&F.intersects(OUT)]; forest=(R(list(FO.geometry))&(nd>18))|tree; forest=big(ni.binary_closing(forest&park&~water,iterations=3),1)
pools=big(up(g2['wet'])&park&~water&(rdist>250)&(mw<0)&(ni.uniform_filter(up(g2['wet']).astype('f4'),41)<.35),.2); lp,_=ni.label(pools); zz=np.bincount(lp.ravel()); zz[0]=0; pools&=(zz[lp]<=400); pools=ni.binary_dilation(ni.binary_opening(pools,iterations=2),iterations=2)
# designated polygons
D=dict(
 heritage=[PG([(433.2,99.03),(434.35,99.1),(434.6,98.9),(434.55,98.45),(433.55,98.45),(433.2,98.55)],0),PG([(432.35,96.75),(432.95,97.3),(433.1,97.05),(432.6,96.45)],1)],
 parkland=[PG([(434.6,98.3),(435.5,98.85),(435.75,99.6),(435.3,99.75),(434.9,99.2),(434.55,98.8)],1),PG([(433.7,97.45),(434.6,97.72),(435.6,97.92),(436.1,98.2),(435.5,98.5),(434.6,97.95)],1),PG([(431.2,96.1),(432.4,97.25),(431.95,96.95),(430.9,95.95),(430.4,95.2),(430.3,94.4),(430.75,94.6),(430.85,95.3)],1),PG([(430.5,92.6),(431.2,93.6),(431.9,95.0),(432.6,95.9),(432.2,95.9),(431.5,95.1),(430.9,94.0),(430.2,92.8)],1),PG([(429.3,93.7),(430.2,94.1),(430.0,93.6),(429.4,92.9),(428.9,92.45),(428.95,93.0)],1)],
 treat=[PG([(436.0,98.15),(436.9,98.55),(437.1,98.95),(436.75,98.98),(436.3,98.6),(435.85,98.35)],1),PG([(434.75,99.05),(435.05,99.65),(435.35,99.72),(435.2,99.3),(434.95,98.95)],1),PG([(427.75,89.25),(428.5,89.2),(429.0,89.7),(429.0,90.45),(428.45,90.35),(427.9,89.85)],1),PG([(424.9,82.95),(425.85,83.05),(425.85,83.75),(425.35,83.75),(424.95,83.4)],1),PG([(413.75,74.75),(414.7,74.35),(415.6,74.1),(416.7,74.15),(417.3,74.55),(417.3,75.05),(416.3,75.0),(415.2,74.98),(414.4,74.95)],1)],
 recreation=[PG([(441.6,105.6),(442.6,106.1),(442.75,105.5),(442.2,105.0),(441.5,105.1)],1),PG([(448.3,109.0),(449.6,109.35),(449.65,109.12),(448.9,108.65),(448.2,108.3)],1),PG([(438.3,100.35),(438.85,101.3),(438.5,101.25),(438.05,100.75)],1),PG([(424.2,84.0),(424.9,84.3),(424.7,85.1),(424.0,85.0)],1),PG([(417.8,76.4),(418.3,77.3),(418.1,77.35),(417.6,76.5)],1),PG([(427.0,90.45),(428.1,91.5),(428.2,91.3),(427.4,90.3)],1)],
 research=[PG([(441.05,105.7),(441.45,105.95),(441.6,105.7),(441.2,105.45)],0),PG([(416.55,79.15),(416.85,79.2),(416.9,78.8),(416.6,78.75)],0),PG([(424.35,85.35),(424.7,85.5),(424.8,85.2),(424.45,85.1)],0)],
 lakes=[PG([(424.7,85.75),(425.5,85.6),(426.05,85.2),(426.05,84.3),(425.4,83.75),(424.95,84.1),(424.95,84.9)],2),PG([(423.55,82.45),(423.6,83.1),(424.15,83.5),(424.55,83.15),(424.5,82.4)],2),PG([(426.2,86.0),(426.35,86.55),(427.25,86.6),(427.3,86.15),(426.9,86.0)],2)],
 restore=[PG([(444.0,107.2),(443.3,106.6),(442.95,105.6),(442.85,104.7),(442.4,104.3),(441.8,104.2),(440.9,104.3),(441.2,104.9),(442.1,105.0),(442.7,105.8),(443.0,106.75)],1),PG([(418.7,78.75),(419.7,79.55),(420.9,79.35),(420.9,78.85),(419.7,78.6)],1),PG([(420.9,79.1),(421.45,78.45),(422.1,78.65),(422.05,79.15),(421.3,79.4)],1),PG([(439.9,102.95),(440.8,103.1),(442.3,102.9),(441.3,102.55),(440.3,102.6)],1),PG([(427.2,86.6),(427.0,87.2),(427.6,88.4),(428.3,88.7),(428.4,87.3),(428.0,86.7)],1)],
 plant=[PG([(437.9,99.0),(436.9,98.85),(436.7,99.05),(437.5,99.75),(438.2,100.0)],1),PG([(420.6,86.2),(421.6,86.15),(422.2,85.75),(421.6,85.3),(420.6,85.2),(420.2,85.5)],1),PG([(422.9,87.5),(423.6,88.8),(424.6,89.2),(424.6,88.5),(423.6,87.7),(423.2,87.2)],1),PG([(418.9,80.9),(419.4,81.7),(420.2,82.4),(420.9,82.4),(420.2,81.4),(419.3,80.6)],1),PG([(441.2,101.75),(439.4,102.0),(439.6,102.7),(441.2,102.5)],0)],
 grass=[PG([(440.8,104.6),(442.7,104.5),(442.7,105.9),(441.5,105.9),(440.6,105.4),(440.2,105.2)],1),PG([(422.6,82.9),(422.7,84.0),(423.9,85.4),(424.4,84.4),(423.5,83.3)],1),PG([(446.6,107.0),(447.5,107.4),(448.1,108.4),(447.3,108.3),(446.8,107.7)],1)])
Z=np.zeros((H,W),'uint8')
def put(m,c,over=None): 
    t=m&park if c<20 else m
    Z[t if over is None else t&np.isin(Z,over)]=c
near=(rdist<750)|loopzone; lowveg=park&((rel<1.9)&(rdist<1500)|near)
put(park,10); put(park&lowveg&~((wc==40)&(rdist>600)),8); put(R(D['grass']),8); put(R(D['plant']),7); put(R(D['restore']),11); put(forest,7)
put(R(D['parkland']),13); put(R(D['recreation']),14); put(pools,6,[8,10,11]); put(loopzone&~sand&~forest,8)
put(R(D['lakes']),4); oxz=still&(loopzone|(rdist>250)); put(still&(ni.uniform_filter(still.astype('f4'),21)>.75),4)
oxline=[LN([(439.75,104.15),(439.3,104.55),(439.1,105.2),(438.85,105.7),(438.4,105.75),(437.95,105.3),(437.55,104.85),(437.4,104.2),(437.15,103.6),(437.35,102.9),(437.8,102.5)]),LN([(428.4,88.4),(428.35,87.9),(427.95,87.45),(428.5,87.0),(428.35,86.5),(427.6,86.7),(426.8,86.6),(426.25,86.35),(426.1,85.9),(426.45,85.4),(426.3,84.9),(426.4,84.4),(426.1,84.15)])]
ox=big(oxz,.4)|R([q.buffer(38) for q in oxline]); put(ox&(Z!=4),3)
put(sand,2); reed=ni.binary_dilation(np.isin(Z,[3,4]),iterations=6)&~np.isin(Z,[3,4,2,13,14]); put(reed,5); put(R(D['treat']),16); put(main,1); put(R(D['heritage'])&~main,12); put(R(D['research']),15)
# ---------------------------------------------------------------- URBAN (blocks from real street network)
ruda=R(RUDA); S0=rd('data/base.gpkg','seg_ruda'); cut=S0[S0['class'].isin(['motorway','trunk','primary','secondary','tertiary','unclassified'])|(S0.subtype=='rail')]
DR=rd('data/baseline.gpkg','drains'); B=gpd.GeoDataFrame(geometry=list(polygonize(unary_union(list(cut.geometry)+[RUDA.boundary]+list(DR[DR.intersects(RUDA)].geometry)))),crs=32643); B=B[B.representative_point().within(RUDA)&(B.area>1.5e4)].reset_index(drop=True)
lab=rasterize([(g,i+1) for i,g in enumerate(B.geometry)],(H,W),transform=tr,dtype='int32'); cnt=np.bincount(lab.ravel(),minlength=len(B)+1); f=lambda m:np.bincount(lab[m],minlength=len(B)+1)[1:]/np.maximum(cnt[1:],1)
B['flood']=f(env); B['built']=f(built); B['park']=f(park); B['rel']=(np.bincount(lab.ravel(),rel.ravel(),minlength=len(B)+1)/np.maximum(cnt,1))[1:]
UD=[('Kala Shah Kaku interchange district',21,[(433.9,109.0),(436.9,109.9),(436.9,107.2),(434.0,106.6)]),('GT Road north employment corridor',23,[(431.3,107.7),(434.0,108.9),(434.0,106.6),(431.2,106.6)]),
('Ferozewala industrial estate (consolidation)',25,[(424.2,105.2),(427.9,106.1),(427.9,103.1),(424.9,103.1)]),('Ferozewala technology and research district',24,[(427.9,106.1),(430.5,106.9),(430.5,103.7),(427.9,103.7)]),('Rangian affordable housing',22,[(427.9,103.7),(431.4,103.7),(431.4,99.3),(427.9,99.8)]),('Rangian neighbourhood centre',21,[(424.9,103.1),(427.9,103.1),(427.9,99.8),(425.0,100.2)]),
('Faizpur M-2/M-3 mixed-use centre',21,[(425.6,95.9),(428.0,95.9),(428.2,93.6),(426.0,93.2)]),('Saggian commercial gateway',23,[(428.0,97.4),(430.4,97.4),(430.4,94.4),(428.2,93.6)]),('Burj Attari affordable housing',22,[(422.3,93.4),(425.6,95.9),(426.0,93.2),(424.0,91.2)]),
('Lakhodair affordable housing',22,[(445.3,100.6),(449.4,100.6),(449.6,97.9),(446.0,97.9)]),('Mehmood Booti interchange district',21,[(441.9,99.4),(445.3,99.4),(446.0,97.6),(441.9,97.2)]),('Handu-Natt health and education campus',26,[(446.0,97.9),(450.6,98.2),(450.6,95.5),(446.2,95.3)]),
('Chung-Mohlanwal infill',21,[(417.9,75.9),(421.4,78.4),(422.8,79.6),(424.7,80.0),(420.2,74.0),(418.2,73.9)]),('Kala Khatai health and education campus',26,[(436.9,109.9),(438.7,110.7),(438.9,109.2),(437.0,108.2)])]
B['use']=29; B['district']=''
for nm,c,p in UD:
    m=B.representative_point().within(PG(p,0))&(B.flood<.3)&(B.park<.3); B.loc[m,'use']=c; B.loc[m,'district']=nm
B.loc[(B.use==29)&(B.flood>.45),'use']=30
U=np.zeros((H,W),'uint8'); m=lab>0; U[m]=B.use.values[lab[m]-1]; inD=R([PG(u[2],0).buffer(250) for u in UD]); U[(U>=21)&(U<=26)&~inD]=29; U[(U==0)&ruda]=29; U[ruda&env&(U!=30)&(U!=29)]=28; U[ruda&env&(U==29)]=30
gc=DR[DR.intersects(RUDA)].geometry.buffer(45); wa=rd('data/baseline.gpkg','river_osm')
U[R(list(gc))&ruda]=28; U[built&ruda]=20
comm=[PG([(422.0,81.35),(422.9,82.45),(423.9,82.1),(423.0,80.9),(422.2,80.9)],0),PG([(421.3,80.0),(423.6,80.0),(423.6,79.0),(422.2,79.0),(421.4,79.5)],0),PG([(414.0,78.0)]*3,0)]
C=[g for g in comm if g.area>0]; U[R(C)&ruda&((nd<28))&~park]=27
import pyarrow.parquet as pq
lu=pq.read_table('data/overture/land_use.parquet',columns=['class','names','geometry']).to_pandas(); lu['n']=lu.names.map(str); lu=gpd.GeoDataFrame(lu[['class','n']],geometry=shapely.from_wkb(lu.geometry.values),crs=4326).to_crs(32643); lu=lu[lu.geom_type!='Point']
U[R(list(lu[(lu['class']=='greenfield')&lu.n.str.contains('Chahar Bagh')].geometry))&ruda&~park]=27; LF=R(list(lu[lu['class']=='landfill'].geometry))&ruda&~park; U[LF]=32
UT=dict(W1=[(437.35,98.72),(437.95,98.98),(438.2,98.78),(437.75,98.5)],W2=[(435.35,99.85),(435.8,100.2),(436.1,100.1),(435.65,99.7)],W3=[(428.95,88.95),(428.72,88.4),(429.05,88.25),(429.35,88.9)],W4=[(426.62,84.62),(427.18,84.62),(427.18,85.18),(426.62,85.18)],W5=[(417.5,74.25),(418.2,74.3),(418.2,73.85),(417.5,73.8)])
ut=R([PG(p,0) for p in UT.values()])
Zf=np.where(park,Z,np.where(ruda,U,0)); Zf[settle]=20; Zf[ut&(park|ruda)]=31
# clean: majority filter small slivers
def clean(z,ha):
    for c in np.unique(z):
        if c in(0,6,15,31,32):continue
        m=z==c; l,n=ni.label(m); s=np.bincount(l.ravel()); s[0]=10**9; bad=m&(s[l]<ha*100)
        z=np.where(bad,255,z)
    i=ni.distance_transform_edt(z==255,return_distances=False,return_indices=True); return z[tuple(i)]
dom=Zf>0; z=clean(Zf,.6); z[~dom]=0
oh=[c for c in np.unique(z) if c]; best=np.zeros((H,W),'f4'); zz=np.zeros((H,W),'uint8')
for c in oh:
    s=ni.gaussian_filter((z==c).astype('f4'),1.3 if c in(1,2,3,5,6,15) else 1.8); u=s>best; zz[u]=c; best[u]=s[u]
zz[~dom]=0; z=clean(zz,.4); z[~dom]=0
l,n=ni.label((z>0)&(z<20)); s=np.bincount(l.ravel()); s[0]=0; z[(l>0)&(l!=s.argmax())]=28
P=[(shapely.geometry.shape(q),int(v)) for q,v in shapes(z,z>0,transform=tr)]; geo=shapely.coverage_simplify(np.array([p[0] for p in P],object),16)
N={1:'Main river channel (fish habitat)',2:'Sandbanks and protected nesting islands',3:'Oxbow lakes and abandoned channels',4:'Permanent freshwater wetlands',5:'Reedbeds',6:'Seasonal amphibian breeding pools',7:'Native riverine forest',8:'Seasonal floodplain grassland',10:'Conservation agriculture',11:'Ecological restoration areas',12:'Heritage landscape',13:'Floodable public parks',14:'Low-impact recreation',15:'Scientific research stations',16:'Treatment and polishing wetlands',20:'Existing settlement (improvement in place)',21:'Compact mixed-use district',22:'Affordable housing',23:'Commercial and employment',24:'Technology and research',25:'Industrial (consolidated, serviced)',26:'Health, education and institutions',27:'Committed / under construction',28:'Urban green corridor',29:'Protected agriculture',30:'Flood-fringe agriculture (no urban building)',31:'Wastewater treatment works',32:'Landfill closure and remediation'}
Q=gpd.GeoDataFrame({'code':[p[1] for p in P]},geometry=geo,crs=32643).dissolve('code',as_index=False); Q['zone']=Q.code.map(N); 
parkz=(z>0)&park&(z<20); 
Q['system']=np.where(Q.code<20,'Ravi National Park','Ravi City framework'); Q['acres']=(Q.area/AC).round(1); Q['hectares']=(Q.area/1e4).round(1)
print(Q[['code','zone','acres']].to_string()); PK=Q[Q.code<20].union_all(); core=Q[(Q.code<20)&~Q.code.isin([10,16])].union_all(); print('TIER 1 statutory core acres',round(core.area/AC),'TIER 2 agreement+treatment',round((PK.area-core.area)/AC)); print('PARK acres',round(PK.area/AC),'parts',len(getattr(PK,'geoms',[PK])),'valid',Q.is_valid.all(),'| inside RUDA',round(PK.intersection(RUDA).area/AC),'| framework+park total',round(Q.acres.sum()))
ov=sum(Q.geometry.iloc[i].intersection(Q.geometry.iloc[j]).area for i in range(len(Q)) for j in range(i+1,len(Q))); print('overlap m2',round(ov,2)); print('envelope inside park %',round((env&park).sum()/env.sum()*100),'| park in envelope %',round((env&park).sum()/park.sum()*100))
o='out/ravi_plan.gpkg'; import os
if os.path.exists(o): os.remove(o)
Q.to_file(o,layer='landuse_zones'); gpd.GeoDataFrame({'name':['Ravi National Park (outer boundary)','Tier 1 statutory core'],'acres':[PK.area/AC,core.area/AC]},geometry=[PK,core],crs=32643).to_file(o,layer='park_boundary')
gpd.GeoDataFrame({'name':[u[0] for u in UD],'code':[u[1] for u in UD]},geometry=[PG(u[2],0) for u in UD],crs=32643).to_file(o,layer='urban_district_frames')
np.savez_compressed('data/plan10.npz',z=z,park=park,built=built,main=main,sand=sand,forest=forest,env=env)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
col={1:'#7fb2d6',2:'#f3e6b8',3:'#3f7fb0',4:'#5a9fc9',5:'#9dbf6a',6:'#6fd0c5',7:'#2f6b3a',8:'#cfdc9a',10:'#e9e2b0',11:'#c9a77a',12:'#b0704f',13:'#8cc78a',14:'#b7d86e',15:'#7a3fa0',16:'#54b0a0',20:'#bdb5ad',21:'#d9775f',22:'#f0b48c',23:'#c9405a',24:'#8a6fb5',25:'#8f7f9b',26:'#5f87c4',27:'#a08a80',28:'#a5cf9a',29:'#f4f0d2',30:'#dfe6c0',31:'#444444',32:'#77706a'}
f,ax=plt.subplots(figsize=(19,19)); Q.plot(ax=ax,color=[col[c] for c in Q.code]); gpd.GeoSeries([RUDA]).boundary.plot(ax=ax,color='k',lw=1); gpd.GeoSeries([PK]).boundary.plot(ax=ax,color='darkgreen',lw=1.6); ax.set_xlim(411500,451500); ax.set_ylim(3473000,3514500); f.savefig('prev/plan.png',dpi=95,bbox_inches='tight')
