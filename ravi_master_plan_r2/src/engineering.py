"""River works: re-evaluated defences with what lies behind them, hydraulic arithmetic, sediment zones, sections, bridges."""
import numpy as np,geopandas as gpd,pandas as pd,shapely,rasterio,json
from rasterio.features import rasterize; from rasterio.transform import from_origin; from scipy import ndimage as ni
AC=4046.8564224; rd=lambda l:gpd.read_file('out/ravi_plan.gpkg',layer=l); riv=gpd.read_file('data/river2026.gpkg').geometry[0]; b=np.load('r2/data/processed/bpts.npz'); z=np.load('r2/data/processed/plan_r2.npz'); Z=z['z']; F=np.load('r2/data/processed/flood_v2.npz'); T10=from_origin(405000,3516000,10,10); T20=from_origin(405000,3516000,20,20); pop=np.load('r2/data/processed/scen20.npz')['pop']; BP=shapely.points(b['x'],b['y'])
E=rd('engineering_lines'); L=E[~E['type'].str.contains('ring')].copy(); own=rasterize([(riv.buffer(50),1)],(2400,2750),transform=T20).astype(bool)
from shapely.ops import substring
wk=gpd.read_file('r2/data/processed/plan_r2.gpkg'); wk=[g for g in shapely.get_parts(wk[wk.code==31].union_all().buffer(1).buffer(-1)) if g.area>4e4]
def around(l,gap):
    # carry a line round the river side of every treatment works it would cross
    for g in wk:
        if l.intersection(g).length<20: continue
        r=g.simplify(20).buffer(gap,join_style=1); i=[l.project(p) for p in shapely.points(shapely.get_coordinates(l.intersection(r.boundary)))]; a,b=min(i),max(i)
        if b-a<30: continue
        R=r.exterior; u,v=R.project(l.interpolate(a)),R.project(l.interpolate(b)); f=np.array(substring(R,min(u,v),max(u,v)).coords); h=np.vstack([np.array(substring(R,max(u,v),R.length).coords),np.array(substring(R,0,min(u,v)).coords)[1:]]); c=min((f,h),key=lambda q:np.mean([riv.distance(shapely.Point(p)) for p in q[::max(1,len(q)//30)]])); c=c if np.hypot(*(c[0]-np.array(l.interpolate(a).coords[0])))<np.hypot(*(c[-1]-np.array(l.interpolate(a).coords[0]))) else c[::-1]
        l=shapely.LineString(np.vstack([np.array(substring(l,0,a).coords)[:-1],c,np.array(substring(l,b,l.length).coords)[1:]]))
    return l
def unhook(l,far=700,near=520):
    # cut a hairpin: join two points that are close in the open but far apart along the line
    s=np.arange(0,l.length,40); p=shapely.points(shapely.get_coordinates(shapely.line_interpolate_point(l,s))); best=None; W=shapely.union_all(wk).buffer(45)
    for i in range(len(s)):
        for j in range(i+int(far/40),min(len(s),i+60)):
            t=p[i].distance(p[j])
            if t<near and (s[j]-s[i])-t>(best[0] if best else 260) and not shapely.LineString([p[i],p[j]]).intersects(W): best=((s[j]-s[i])-t,s[i],s[j])
    return l if not best else shapely.LineString(np.vstack([np.array(substring(l,0,best[1]).coords),np.array(substring(l,best[2],l.length).coords)]))
for k in('SB-2','SB-3','SB-4'): L.loc[L.id==k,'geometry']=unhook(around(L[L.id==k].geometry.iloc[0],60)) if k=='SB-3' else around(L[L.id==k].geometry.iloc[0],60)
sc=L[L.id=='SC-3'].geometry.iloc[0]; o=max(sc.project(p) for g in wk if sc.intersection(g).length>20 for p in shapely.points(shapely.get_coordinates(sc.intersection(g.buffer(130).boundary)))); L.loc[L.id=='SC-3','geometry']=substring(sc,o,sc.length)
TRL=rd('transport_lines'); TRL=TRL[~TRL.id.str.startswith('BRT')].copy(); TRL['geometry']=[unhook(around(g,95)) if i=='CY-1' else around(g,95) if i.startswith('CY') else g for i,g in zip(TRL.id,TRL.geometry)]; TRL['length_km']=(TRL.length/1000).round(2); print(TRL[['id','length_km']],{r.id:round(r.geometry.intersection(shapely.union_all(wk)).length) for r in pd.concat([L,TRL]).itertuples() if r.geometry.intersection(shapely.union_all(wk)).length>1})
rule={'EX-R1':('existing','Keep as defence. Opening it at N1 and N2 is conditional on SB-1 being complete and proved.','retained'),'EX-L1':('existing','Keep as primary left-bank defence.','retained'),'EX-L2':('existing','Keep: guide bund of the M-11 bridge.','retained'),'EX-L3':('existing','Keep in full service until SB-4 is complete. Only then consider notches N3 and N4.','retained'),
 'SB-1':('conditional engineering concept','Needed only if the Dandian Loop is reconnected. Build after hydraulic modelling.','gate 3'),'SB-2':('alternative proposal','First priority: protects Shahdara and the right-bank towns.','priority 1'),'SB-3':('alternative proposal','First priority: protects Lahore city edge, Babu Sabu works and Shahpur.','priority 1'),'SB-4':('alternative proposal','Second priority: protects Chung and Mohlanwal. Precondition for any change to EX-L3.','priority 2'),
 'SC-1':('conditional engineering concept','Dandian Loop reconnection: after SB-1 and model.','gate 3'),'SC-2':('alternative proposal','Reopen relict side channel by excavation of the entry sill only.','priority 2'),'SC-3':('conditional engineering concept','Runs only on treated effluent. No flow before Babu Sabu and Shahpur works meet standard.','gate 2'),'SC-4':('conditional engineering concept','Rakh Jhok flood runner: after SB-4.','gate 3')}
rows=[]
for q in L.itertuples():
    s,n,p=rule[q.id]; m=q.geometry.buffer(1000); side=None; bu=int(shapely.contains(m,BP).sum()) if False else int(shapely.contains_xy(m,b['x'],b['y']).sum()); r=rasterize([(m,1)],(2400,2750),transform=T20).astype(bool); rows.append(dict(id=q.id,type=q.type_ if hasattr(q,'type_') else E.loc[q.Index,'type'],status=s,stage=p,note=n,length_km=round(q.geometry.length/1000,2),buildings_1km=bu,residents_1km=round(float(pop[r].sum()),-2),geometry=q.geometry))
# ring bunds: every enclave with >=100 buildings; smaller groups get raised plinths and refuges
EDGE=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='ruda_jurisdiction').to_crs(32643).union_all().boundary
en=[shapely.geometry.shape(g) for g,v in rasterio.features.shapes(z['enc'].astype('u1'),z['enc'],transform=T10)]; en=[q for q in shapely.get_parts(shapely.union_all([q.buffer(60) for q in en]).buffer(-20))]; k=0; small=0; sb=0
ln=shapely.union_all(list(L[L['type'].str.contains('emb')].geometry)); P=[]
for q in sorted(en,key=lambda q:-q.centroid.y):
    n=int(shapely.contains_xy(q,b['x'],b['y']).sum())
    sbd=min(q.distance(g) for g in L[L.id.isin(['SB-2','SB-3','SB-4'])].geometry)
    if n>=100 and q.distance(EDGE)<60 and sbd>=120: P.append(dict(id=f'TE-{len(P)+1}',type='town edge defence, part of the continuous town',status='alternative proposal',note=f'{n} buildings; the town continues outside the RUDA boundary, so a ring bund would not close',geometry=q.representative_point()))
    elif n>=100 and sbd<120: P.append(dict(id=f'AL-{k}-{n}',type='setback alignment to pass on the river side of this settlement',status='alternative proposal',note=f'{n} buildings, no separate ring',geometry=q.representative_point()))
    elif n>=100: k+=1; e=shapely.Polygon(q.simplify(25).exterior).buffer(30).buffer(-20); rows.append(dict(id=f'RB-{k}',type='village ring bund',status='alternative proposal',stage='priority 1',note=f'{n} buildings inside',length_km=round(e.exterior.length/1000,2),buildings_1km=n,residents_1km=None,geometry=e.exterior))
    elif n: small+=1; sb+=n; P.append(dict(id=f'RP-{small}',type='raised refuge and plinths',status='alternative proposal',note=f'{n} buildings',geometry=q.representative_point()))
W=gpd.GeoDataFrame(rows,crs=32643); print(W.drop(columns=['geometry','note']).to_string()); print(W.groupby('type').length_km.sum(),'small enclaves',small,sb)
# points: structures
Q=rd('engineering_points'); keep=Q[~Q['type'].str.contains('WWTP|industrial eff')].copy(); nt=keep.set_index('id'); keep.loc[keep.id=='BW-1',['type','status','note']]=['seasonal adjustable weir (option)','conditional engineering concept','Not in the committed programme. Decision gate 3: only if inflow is clean, modelling is complete and low-water targets fail without it.']; keep.loc[keep.id.str.startswith('N'),'status']='conditional engineering concept'; keep.loc[keep.id.str.startswith('FP'),'status']='conditional engineering concept'; keep.loc[keep.id.str.contains('WQ|GW|SR-'),'status']='alternative proposal'; keep['note']=keep.note.where(~keep.id.isin(['N1','N2']),'Gated opening in EX-R1. Only after SB-1.').where(~keep.id.isin(['N3','N4']),'Opening in EX-L3. Only after SB-4.'); keep=pd.concat([keep,gpd.GeoDataFrame(P,crs=32643)])
rm=gpd.read_file('data/base.gpkg',layer='roads_main'); X=[]; 
for q in rm[rm['class'].isin(['motorway','trunk','primary','secondary'])|(rm.subtype=='rail')].itertuples():
    i=q.geometry.intersection(riv)
    if not i.is_empty: X+=[(riv.project(shapely.Point(p.coords[0])),q._asdict().get('subtype'),rm.loc[q.Index,'class']) for p in shapely.get_parts(i) if p.geom_type=='Point']
X=sorted(X); G=[]; 
for x in X:
    if not G or x[0]-G[-1][-1][0]>250: G.append([x])
    else: G[-1].append(x)
br=gpd.GeoDataFrame([dict(id=f'BR-{i+1}',type='existing bridge crossing',status='existing',river_km=round(np.mean([x[0] for x in g])/1000,2),note='/'.join(sorted({x[2] for x in g})),geometry=riv.interpolate(np.mean([x[0] for x in g]))) for i,g in enumerate(G)],crs=32643); print(br.drop(columns='geometry').to_string())
# areas: retention with honest arithmetic, sediment zones
A=rd('engineering_areas'); ar=A[A['type'].str.contains('retention')].copy(); ar['type']='flood storage and local drainage basin'; Qp=219770*.0283168; vol=ar.acres.sum()*AC*1.0; 
ch=np.isin(Z,[1,2]); poly=lambda m,ha=1:[q for q in (shapely.geometry.shape(g).simplify(8) for g,v in rasterio.features.shapes(m.astype('u1'),m,transform=T10)) if q.area>ha*1e4]; act=shapely.union_all(poly(ch,.3)); S=[]
def add(i,t,g,n): S.append(dict(id=i,type=t,note=n,acres=round(g.area/AC),geometry=g))
cr=shapely.union_all([p.buffer(350) for p in br.geometry]).intersection(act); add('SZ-1','bridge conveyance maintenance',cr,'Survey before each monsoon. Remove deposits only where the surveyed waterway falls below the bridge design section.')
nar=riv.interpolate(np.arange(20500,34000,50)); mid=shapely.LineString(nar).buffer(450).intersection(act).difference(cr); add('SZ-2','urban conveyance watch reach',mid,'Trigger-based: act on surveyed loss of section, not on a calendar.')
ov=rd('conservation_overlays'); res=ov[ov['type'].str.contains('strict')].union_all(); bars=shapely.union_all(poly(Z==2,.3)); ne=bars.intersection(res.buffer(400)); add('SZ-3','nesting bars, no extraction',ne,'No machinery March to July. No extraction at any time.'); add('SZ-4','natural deposition, leave alone',bars.difference(ne).difference(cr).difference(mid),'Bars, splays and point bars are left to form and move.')
sr=Q[Q.id.str.startswith('SR')]; add('SZ-5','contaminated sediment, test before moving',shapely.union_all([p.buffer(300) for p in sr.geometry]),'Sample to 2 m, classify, then cap, treat or remove to a lined cell. Never reuse untested.')
ar=pd.concat([ar,gpd.GeoDataFrame(S,crs=32643)]); print(ar[['id','type','acres']].to_string())
hyd=dict(peak_2025_m3s=Qp,basin_acres=float(A[A['type'].str.contains('retention')].acres.sum()),basin_volume_1m_Mm3=vol/1e6,minutes_of_peak=vol/Qp/60)
# eight sections on measured terrain
dm=rasterio.open('data/raster/dem.tif'); sec=[]; prof=[]
for i,(n,km,l,r) in enumerate([('Syphon',2.6,2200,2200),('Dandian Loop',14.8,3600,2600),('Shahdara',22.6,1800,1800),('Saggian and central',28.6,2000,2000),('Shahpur',38.6,3400,3400),('Chung to Mohlanwal',46.2,3200,3000),('Rakh Jhok',50.8,3000,3000),('Hudiara confluence',55.3,2600,2400)]):
    a,c,e=[np.array(riv.interpolate(km*1000+d).coords[0]) for d in(-900,0,900)]; u=(e-a)/np.hypot(*(e-a)); nrm=np.array([-u[1],u[0]]); o=np.arange(-r,l+1,20); XY=c+o[:,None]*nrm     # + = left bank looking downstream
    el=np.array([v[0] for v in dm.sample(XY)]) if dm.crs.to_epsg()==32643 else np.array([v[0] for v in dm.sample(np.c_[gpd.GeoSeries(shapely.points(XY),crs=32643).to_crs(dm.crs).x,gpd.GeoSeries(shapely.points(XY),crs=32643).to_crs(dm.crs).y])])
    I=((3516000-XY[:,1])//10).astype(int); J=((XY[:,0]-405000)//10).astype(int); fl=F['confirmed'][I//2,J//2]; sc=F['screening'][I//2,J//2]; w=fl.sum()*20; ws=sc.sum()*20; lab=chr(65+i); sec.append(dict(id=f"{lab}-{lab}'",name=n,river_km=km,flood_width_m=int(w),screening_width_m=int(ws),depth_at_1ms=round(Qp/1.0/max(w,1),1),depth_at_2ms=round(Qp/2.0/max(w,1),1),geometry=shapely.LineString([XY[-1],XY[0]])))
    prof.append(pd.DataFrame(dict(id=lab,offset_m=o,x=XY[:,0],y=XY[:,1],elev_m=np.round(el,2),zone=Z[I,J],confirmed=fl,screening=sc)))
SX=gpd.GeoDataFrame(sec,crs=32643); print(SX.drop(columns='geometry').to_string()); pd.concat(prof).to_csv('r2/data/processed/sections.csv',index=False)
f='r2/data/processed/eng.gpkg'; import os; os.path.exists(f) and os.remove(f)
W.to_file(f,layer='lines'); TRL.to_file(f,layer='trails'); keep.to_file(f,layer='points'); br.to_file(f,layer='bridges'); ar.to_file(f,layer='areas'); SX.to_file(f,layer='sections'); json.dump(hyd,open('r2/data/processed/hydraulics.json','w'),indent=1); print(hyd)
