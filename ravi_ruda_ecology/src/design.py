"""RUDA kept, ecology added: design layers inside RUDA's channel, barrages and zones."""
import numpy as np,geopandas as gpd,pandas as pd,shapely,json,shapely.ops as so
from skimage.morphology import skeletonize; from skimage.graph import MCP_Geometric; from rasterio.features import rasterize; from rasterio.transform import from_origin; from scipy.ndimage import gaussian_filter1d as gf
G='r3/gis/ruda_ecology.gpkg'; P='r2/gis/ravi_plan_r2.gpkg'; Zr=gpd.read_file(G,layer='ruda_zoning_2024_corrected'); Z=Zr.set_index('zone').geometry; ac=lambda g:g.area/4046.8564
ch=shapely.union_all([Z['river'],Z['river through forest'],Z['wooded island']]).buffer(80).buffer(-80); ch=max(shapely.get_parts(ch),key=lambda g:g.area); ch=shapely.Polygon(ch.exterior)
T=from_origin(405000,3516000,20,20); m=rasterize([(ch,1)],(2400,2750),transform=T).astype(bool); from scipy import ndimage as ni; D=ni.distance_transform_edt(m)*20
c=np.where(m,1+(500/np.maximum(D,20))**3,1e6); rc=lambda x,y:(int((3516000-y)//20),int((x-405000)//20)); pts=np.argwhere(m); a=pts[(pts[:,1]-pts[:,0]).argmax()]; 
S=(439600+4800,3505800); s0=pts[((pts[:,1]*20+405000)+(3516000-pts[:,0]*20)).argmax()]; s1=pts[((pts[:,1]*20+405000)*.6+(3516000-pts[:,0]*20)).argmin()]
M=MCP_Geometric(c); M.find_costs([tuple(s0)],[tuple(s1)]); w=np.array(M.traceback(tuple(s1))); xy=np.c_[405010+w[:,1]*20,3515990-w[:,0]*20].astype(float); xy=gf(xy,25,axis=0,mode='nearest'); L=shapely.LineString(xy).simplify(5); L=shapely.segmentize(L,20)
B=gpd.read_file(P,layer='ruda_facilities_2024'); B=B[B.kind=='Barrage'].geometry; bs=sorted(L.project(p) for p in B); print('length km',L.length/1000,'barrages at',np.round(bs,0)); fe=L.project(shapely.Point(418331,3478190)); fs=min(L.project(shapely.Point(q)) for q in Z['river through forest'].exterior.coords) if Z['river through forest'].geom_type=='Polygon' else min(L.project(shapely.Point(q)) for g in Z['river through forest'].geoms for q in g.exterior.coords); print('forest reach starts',fs,'flood works end near',fe,'below barrage 3',L.length-bs[2],'below flood works',L.length-fe)
X=np.arange(0,L.length,20); P0=np.array([L.interpolate(v).coords[0] for v in X]); d=np.gradient(P0,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]
off=lambda o:shapely.LineString(P0+N*np.asarray(o)[:,None]); seg=lambda a,b:(X>=a)&(X<=b)
rows=[]
def add(cls,name,g,reach,note=''):
    g=shapely.make_valid(g); 
    if g.area>2000: rows.append(dict(cls=cls,name=name,reach=reach,note=note,geometry=g))
def strip(o1,o2,k): a=P0[k]+N[k]*np.asarray(o1)[k][:,None]; b=P0[k]+N[k]*np.asarray(o2)[k][:,None]; return shapely.Polygon(np.r_[a,b[::-1]]).buffer(0)
one=np.ones_like(X); inner=ch.buffer(-90)     # RUDA's flood protection and promenade band, up to 300 ft, stays clear
# low-flow line follows the river of November 2026, held at least 90 m inside the flood bank
H_=np.load('r2/data/processed/habitat20.npz')['now']; hh=gpd.read_file(P,layer='river_history'); wt=hh[(hh.year.astype(str)=='2026')&(hh.kind=='water')].union_all().intersection(ch); wp=[g for g in shapely.get_parts(wt) if g.area>3e5]; wt=shapely.union_all(wp); shapely.prepare(wt); off0=np.arange(-480,481,20.); low=np.full(len(X),np.nan)
for i in range(len(X)):
    h=shapely.contains_xy(wt,P0[i,0]+N[i,0]*off0,P0[i,1]+N[i,1]*off0); l_,k_=ni.label(h)
    if k_: j=max(range(1,k_+1),key=lambda v:(l_==v).sum()); low[i]=off0[l_==j].mean()
low=gf(ni.median_filter(pd.Series(low).interpolate(limit_direction='both').values,31),9).clip(-330,330)
R2=seg(bs[0]+250,fs) ; r2=strip(500*one,-500*one,R2).intersection(ch)
lf=shapely.LineString((P0+N*low[:,None])[R2]).buffer(55,cap_style=2).intersection(inner); add('water','Low-flow channel',lf,'open river')
from rasterio.features import shapes
vec=lambda cls,mn:shapely.union_all([g for g in shapely.get_parts(shapely.union_all([shapely.geometry.shape(q) for q,v in shapes(np.isin(H_,cls).astype('u1'),np.isin(H_,cls)&m,transform=T)]).buffer(18).buffer(-34).buffer(16)) if g.area>mn])
bar=vec([2],2e4).intersection(r2).intersection(inner).difference(lf.buffer(10)); add('sand','Sandbanks kept bare',bar,'open river','Today’s banks; no vehicles, dogs or landing February to June')
bw=vec([1,3],1.2e4).intersection(r2).intersection(inner).difference(shapely.union_all([lf.buffer(20),bar]))
ex=[]; 
for a_ in np.arange(bs[0]+1500,fs-1500,1900):    # new backwaters on the side away from the low-flow channel
    i=np.abs(X-a_).argmin(); s_=-np.sign(low[i]) or 1; q=slice(i-28,i+28); ex.append(shapely.LineString((P0+N*(s_*(300+35*np.sin(X/210)))[:,None])[q]).buffer(34))
bw=shapely.union_all([bw,shapely.union_all(ex).intersection(inner).difference(shapely.union_all([lf.buffer(40),bar.buffer(10)]))]); bw=shapely.union_all([g for g in shapely.get_parts(bw) if g.area>1e4]); add('wetland','Backwaters and side channels',bw,'open river','Existing ones kept, new ones cut away from the main channel')
be=r2.intersection(inner).difference(shapely.union_all([lf,bar,bw])); add('grass','Flood berm, low grass and tamarisk',be,'open river','Cut or grazed low before July')
# pond reach above barrage 1: shelves and islands from the fill RUDA will place anyway
R1=seg(0,bs[0]-300); p1=strip(520*one,-520*one,R1).intersection(ch); sh=[]
for s,(a,b) in [(1,(700,3000)),(-1,(700,2400)),(-1,(3600,6000)),(1,(6400,8600)),(-1,(7000,9300)),(1,(9400,11400)),(-1,(10200,12000))]:
    k=seg(a,min(b,bs[0]-900)); 
    if k.sum()>10: sh.append(strip(s*(280+30*np.sin(X/170)),s*600*one,k))
sh=shapely.union_all(sh).intersection(inner.buffer(20)).buffer(-70).buffer(70); add('wetland','Reed shelves in the city pond',sh,'city pond','0 to 1 m deep at 695 ft')
isl=[]; 
for a,o in((4900,120),(8800,-60),(11700,80)): 
    p=L.interpolate(a); i=np.abs(X-a).argmin(); e=shapely.affinity.rotate(shapely.affinity.scale(shapely.Point(P0[i]+N[i]*o).buffer(1),420,85),np.degrees(np.arctan2(d[i][1],d[i][0]))) if a<bs[0]-600 else None
    if e is not None: isl.append(e)
isl=shapely.union_all(isl).difference(sh.buffer(40)); add('sand','Nesting islands in the city pond',isl,'city pond','Gravel and sand top, 1 m above pond level')
add('pond','City pond, open water',p1.intersection(inner.buffer(20)).difference(shapely.union_all([sh,isl])),'city pond')
# river forest below barrage 3
add('river reserve','Rakh Jhok river forest',shapely.union_all([Z['river through forest'],*[g for g in shapely.get_parts(Z['forest']) if g.centroid.y<3480500],ch.intersection(strip(520*one,-520*one,seg(fs-10,L.length)))]),'river forest','No embankment, no riverside road, no pond')
add('basin','Syphon floodplain reserve',Z['pond'],'Syphon')
# keep-out: forests outside the channel with 100 m buffers and links
fo=[g for g in shapely.get_parts(Z['forest']) if g.centroid.y>3480500 and g.area>1.2e5]
for g in fo: add('forest','Retained forest',g,'forest')
build=shapely.union_all([Z[k] for k in('brown','infill','industrial')]); buf=shapely.union_all([g.buffer(100) for g in fo]).difference(shapely.union_all(fo)).intersection(build); add('buffer','Forest buffer, 100 m',buf,'forest','No building')
def near(p): q=shapely.Point(p); return min(fo,key=lambda g:g.distance(q))
f=lambda x,y:near((x,y)); LK=[]
def link(a,b,n): p,q=so.nearest_points(a,b); LK.append((n,shapely.LineString([p,q])))
KO,RW,TK,AB,SH=f(420054,3483998),f(421084,3486474),f(421977,3487015),f(440648,3502236),f(439414,3499279); link(KO,ch,'Korotana to river'); link(RW,KO,'Rakh Wazir Khan to Korotana'); link(TK,RW,'Tukra Kahin to Wazir Khan'); link(TK,ch,'Tukra Kahin to river'); link(AB,ch,'Ainu Bhatti to river'); link(SH,AB,'Shahdara Forest to Ainu Bhatti'); link(SH,ch,'Shahdara Forest to river')
for n,l in LK:
    if l.length>30: add('link','Green link: '+n,l.buffer(60,cap_style=2).difference(shapely.union_all(fo)).difference(ch),'forest',f'120 m wide, {l.length/1000:.1f} km')
for g in shapely.get_parts(Z['wwtp']):   # quarter of each plot nearest the channel
    if ac(g)<60: continue
    lo,hi=0,6000; 
    for _ in range(30):
        md=(lo+hi)/2+0; A_=g.intersection(ch.buffer(md)).area
        if A_<.25*g.area: lo=md
        else: hi=md
    add('polish','Polishing wetland',g.intersection(ch.buffer(hi)),'treatment','Second stage after the works; never raw sewage')
Q=gpd.GeoDataFrame(rows,crs=32643); Q['acres']=ac(Q.geometry); Q.to_file(G,layer='ecology_measures')
# lines
ln=[]; 
for i,b in enumerate(bs): k=seg(b-450,b+550); s=1 if i==0 else -1; w_=s*(395+22*np.sin(X/45)); ln.append(dict(kind='fish bypass',name=f'Bypass at barrage {i+1}',geometry=shapely.LineString((P0+N*w_[:,None])[k]).segmentize(10)))
RF=gpd.read_file('data/georef/hs03.gpkg',layer='roads'); pr=RF[RF.cls=='primary']; cut=shapely.union_all([g for g in Q[Q.cls=='river reserve'].geometry]).buffer(150); dn=strip(1500*one,-1500*one,seg(bs[2],L.length))
dr=pr.geometry.intersection(cut).union_all(); dr=shapely.intersection(pr.geometry.union_all(),dn.union(cut)); dr=shapely.intersection(dr,strip(900*one,-900*one,seg(bs[2]+100,L.length))); ln.append(dict(kind='road dropped',name='300 ft riverside roads through Rakh Jhok',geometry=dr)); ln.append(dict(kind='centreline',name='RUDA channel centreline',geometry=L))
for e in(1,-1): ln.append(dict(kind='soft bank',name='Lower promenade planted, earth over stone',geometry=shapely.LineString((P0+N*(e*470))[seg(0,fs)])))
LN=gpd.GeoDataFrame(ln,crs=32643); LN['km']=LN.length/1000; LN.to_file(G,layer='ecology_lines'); print(LN[['kind','name','km']])
print(Q.groupby(['reach','cls','name']).acres.sum().round(0).to_string())
forz=shapely.union_all([Z['forest'],Z['river through forest']]); fx=gpd.read_file(P,layer='forest_wetland_existing'); fx=fx[fx.subtype=='forest'].union_all(); rb=dr.buffer(45.7)
J=dict(length_km=L.length/1000,barrage_km=[b/1000 for b in bs],forest_start_km=fs/1000,works_end_km=fe/1000,below_b3_km=(L.length-bs[2])/1000,road_km=dr.length/1000,road_forest_zone_ac=ac(rb.intersection(forz)),road_mapped_forest_ac=ac(rb.intersection(fx)),building_land_given_up=ac(shapely.union_all(list(Q[Q.cls.isin(['buffer','link'])].geometry)).intersection(build)),channel_ac=ac(ch)); json.dump(J,open('r3/data/design.json','w'),indent=1); print(json.dumps(J,indent=1))
