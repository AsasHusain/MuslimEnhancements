"""Water balance, cross-sections, comparison with official scheme, forest fragmentation -> out/analysis.json + CSVs"""
import geopandas as gpd,numpy as np,pandas as pd,shapely,json,rasterio
from scipy import ndimage as ni
AC=4046.8564224; o='out/ravi_plan.gpkg'; rd=lambda f,l=None:gpd.read_file(f,layer=l)
Q=rd(o,'landuse_zones'); PK=rd(o,'park_boundary').geometry; L=rd(o,'engineering_lines'); riv=gpd.read_file('data/river2026.gpkg').geometry[0]
RU=rd('data/georef/ruda.gpkg','authority_boundary').union_all(); OC=rd('data/georef/ruda.gpkg','official_channel_full').union_all(); C1=rd('data/georef/ruda.gpkg','official_channel_phase1').union_all(); EN=rd('data/base.gpkg','flood_envelope_2025_jrc').union_all().buffer(0)
z=lambda c:Q[Q.code.isin(c)].area.sum()
# ---- monthly balance (EIA tables 5.1, 5.3; Hargreaves ET0)
tx=np.array([18.9,22.1,27.2,34.1,38.9,39.4,35.7,34.7,34.5,32.2,27.2,21.5]); tn=np.array([5.4,8.8,13.9,19.0,24.0,26.6,26.6,26.3,23.9,17.7,11.2,6.3])
rain=np.array([8.3,30.66,17.74,43.84,55.6,94.84,178.42,233.36,205.28,11.66,4.64,9.44]); days=np.array([31,28,31,30,31,30,31,31,30,31,30,31]); J=np.cumsum(days)-15; phi=np.radians(31.55)
dr=1+.033*np.cos(2*np.pi*J/365); de=.409*np.sin(2*np.pi*J/365-1.39); ws=np.arccos(-np.tan(phi)*np.tan(de)); Ra=24*60/np.pi*.082*dr*(ws*np.sin(phi)*np.sin(de)+np.cos(phi)*np.cos(de)*np.sin(ws))
et=.0023*.408*Ra*((tx+tn)/2+17.8)*np.sqrt(tx-tn)*days; ev=et*1.05
wet=z([3,4,5]); tr=z([16]); off=OC.area; res={}; T=pd.DataFrame(dict(month='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(),ET0_mm=et.round(0),open_water_evap_mm=ev.round(0),rain_mm=rain))
for s in(5,10,20):
    T[f'park_demand_m3s_seep{s}']=((ev-rain+s*days)/1000*(wet+tr)/(days*86400)).clip(0).round(2); T[f'official_pond_m3s_seep{s}']=((ev-rain+s*days)/1000*off/(days*86400)).clip(0).round(2)
T.to_csv('out/water_balance_monthly.csv',index=False); print(T.to_string()); print('annual ET0',et.sum().round(),'wetland ha',round(wet/1e4),'treat ha',round(tr/1e4),'official channel ha',round(off/1e4))
# ---- treatment wetland check: hydraulic loading
res['treat_wetland_capacity_m3d_at_40mm_d']=round(tr*.04); res['treat_wetland_ha']=tr/1e4
# ---- comparison
env_r=EN.intersection(RU).area/AC; new=[21,22,23,24,25,26]; urb=Q[Q.code.isin(new)].union_all(); Fz=Q[Q.code==7].union_all(); F0=rd('data/baseline.gpkg','forest_wetland'); F0=F0[F0['class'].isin(['forest','wood'])&(F0.area>4e4)]; RF=F0[F0.intersects(RU.union(PK[0]))].union_all()
cmp=[('RUDA authority area digitised (acres)',RU.area/AC),('RUDA official area (acres)',102074),('Flood envelope inside RUDA (acres)',env_r),('River 2026 low-flow length (km)',riv.length/1000),
('Official channel area digitised, Fig 4.5 (acres)',OC.area/AC),('Official channel overlap with mapped forest (acres)',OC.union(C1).intersection(RF).area/AC),('Plan: new urban land (acres)',urb.area/AC),('Plan: new urban land inside flood envelope (acres)',urb.intersection(EN).area/AC),('Mapped reserved/other forest in RUDA+park (acres)',RF.area/AC),('  of which inside park (acres)',RF.intersection(PK[0]).area/AC),('Flood envelope inside park (acres)',EN.intersection(PK[0]).area/AC),('Tier 1 core (acres)',PK[1].area/AC),('Outer park (acres)',PK[0].area/AC),('Farmland kept: agreement + protected + flood-fringe (acres)',z([10,29,30])/AC),('Existing settlement retained in framework (acres)',z([20])/AC)]
C=pd.DataFrame(cmp,columns=['metric','value']); C['value']=C.value.round(1); C.to_csv('out/comparison.csv',index=False); print(C.to_string())
# fragmentation
def frag(g): 
    p=[q for q in getattr(g,'geoms',[g]) if q.area>1e4]; a=np.array([q.area for q in p])/AC; return dict(patches=len(p),total_ac=round(a.sum()),mean_ac=round(a.mean(),1),largest_ac=round(a.max()),effective_mesh_ac=round((a**2).sum()/(PK[0].area/AC),1))
P0=rd('data/baseline.gpkg','forest_wetland'); g10=np.load('data/g10.npz'); pl=np.load('data/plan10.npz'); from rasterio.features import shapes; from rasterio.transform import from_origin; t=from_origin(405000,3516000,10,10)
tree=ni.binary_opening(ni.binary_closing((g10['wc']==10)&pl['park'],iterations=2),iterations=2); ex=shapely.union_all([shapely.geometry.shape(q) for q,v in shapes(tree.astype('u1'),tree,transform=t)]); res['fragmentation']=dict(existing_tree_cover=frag(ex),proposed_forest_zone=frag(Fz)); print(res['fragmentation'])
# ---- cross sections (DEM sampled; 30 m GLO-30 surface model)
with rasterio.open('data/raster/dem.tif') as s: dem=s.read(1); dt=s.transform
from pyproj import Transformer; TT=Transformer.from_crs(32643,4326,always_xy=True)
XS=[('A-A\'','Syphon shoals',(446.0,108.75),(448.6,107.2)),('B-B\'','Dandian Loop and RUDA cut',(436.4,105.3),(442.0,101.6)),('C-C\'','Shahdara heritage front',(433.3,99.2),(435.9,97.3)),('D-D\'','Saggian urban reach',(429.6,94.8),(432.3,93.0)),('E-E\'','Korotana to Shahpur lakes',(419.3,85.4),(427.6,83.9)),('F-F\'','Rakh Jhok',(415.9,79.9),(420.2,76.8))]
S=[]
for n,nm,a,b in XS:
    ln=shapely.LineString([(a[0]*1000,3400000+a[1]*1000),(b[0]*1000,3400000+b[1]*1000)]); d=np.arange(0,ln.length,20); p=np.array([ln.interpolate(k).coords[0] for k in d]); 
    pr=[]
    for off_ in(-60,-30,0,30,60):
        u=np.array([-(p[-1]-p[0])[1],(p[-1]-p[0])[0]])/ln.length; lo,la=TT.transform(*(p+u*off_).T); c=(lo-dt.c)/dt.a-.5; r=(la-dt.f)/dt.e-.5; pr.append(ni.map_coordinates(dem,[r,c],order=1))
    e=ni.median_filter(np.median(pr,0),5); e=ni.gaussian_filter1d(e,1.5); i=((3516000-p[:,1])//10).astype(int); j=((p[:,0]-405000)//10).astype(int)
    xl=[dict(id=r.id,type=r.type,status=r.status,d=float(ln.project(q))) for r in L.itertuples() for q in getattr(ln.intersection(r.geometry),'geoms',[ln.intersection(r.geometry)]) if not q.is_empty]
    ot=[float(ln.project(shapely.Point(q))) for g in getattr(ln.intersection(OC.union(C1)),'geoms',[ln.intersection(OC.union(C1))]) if g.length>0 for q in(g.coords[0],g.coords[-1])]
    S.append(dict(id=n,name=nm,geom=ln,km=round(riv.project(ln.intersection(riv) if ln.intersects(riv) else ln.centroid)/1000,1),d=d.tolist(),z=e.round(2).tolist(),code=pl['z'][i,j].tolist(),lines=xl,official=ot)); print(n,nm,'km',S[-1]['km'],'L',round(ln.length),[(q['id'],round(q['d'])) for q in xl],'official',np.round(ot))
gpd.GeoDataFrame([{k:v for k,v in s.items() if k in('id','name','km')} for s in S],geometry=[s['geom'] for s in S],crs=32643).to_file(o,layer='cross_section_lines')
for s in S: s.pop('geom')
res['sections']=S; json.dump(res,open('out/analysis.json','w'),default=float)
