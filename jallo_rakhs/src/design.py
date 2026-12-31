import sys; sys.path.insert(0,'jl/src'); from base import *; from plots import R
from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import linemerge
from shapely import affinity
from rasterio import features; from rasterio.transform import from_bounds as fb; from scipy import ndimage as nd
from skimage.graph import route_through_array
import json
W,H=2600,3000; T=fb(*B,W,H); acre=4046.86; Rz=lambda gs,v=1:features.rasterize(((g,v) for g in gs if not g.is_empty),(H,W),transform=T,dtype='u1')
PL=gpd.read_file('jl/gis/plots0.gpkg'); b=rd('building'); b=b[b.intersects(box(*B))].copy(); b['a']=b.area
seg=rd('segment'); w=rd('water'); wl=w[w.geom_type.str.contains('Line')]; bl=rd('division_boundary').query("subtype=='country'").geometry.union_all()
RP=gpd.read_file('jl/gis/outl.gpkg').set_index('res').geometry.to_dict()
# homes stay: every building of 40 sq m or more, with its yard, is cut out of every plot (except inside the park)
hb=b[(b.a>=40)&b.intersects(shapely.union_all(list(RP.values())).buffer(60))]; homes=hb.geometry.buffer(20).union_all().buffer(-6).difference(RP['JF'])
PL['full']=PL.acres; PL['geometry']=[g if r=='JF' else g.difference(homes) for g,r in zip(PL.geometry,PL.res)]
PL['geometry']=[shapely.union_all([p for p in shapely.get_parts(g) if p.geom_type=='Polygon' and p.area>1500]) for g in PL.geometry]
PL['acres']=PL.area/acre; PL['stay']=PL.full-PL.acres
drop=PL[(PL.acres<1.5)|(PL.stay/PL.full>.6)]; print('left out as village:',list(drop.id)); PL=PL.drop(drop.index).reset_index(drop=True)
land={k:PL[PL.res==k].geometry.union_all() for k in RP}
rng=np.random.default_rng(7)
def noise(s): n=nd.gaussian_filter(rng.standard_normal((H,W)),s); return (n/n.std()).astype('f4')
n1,n2,n3,nf=noise(13),noise(13),noise(13),noise(4)
yy,xx=np.mgrid[0:H,0:W]; X=B[0]+(xx+.5)*10; Y=B[3]-(yy+.5)*10
def el(cx,cy,l,wd,a):
    t=np.radians(a); u=(X-cx)*np.cos(t)+(Y-cy)*np.sin(t); v=-(X-cx)*np.sin(t)+(Y-cy)*np.cos(t); v=v-.00055*u*u*(1 if (int(cx)//10)%2 else -1); return np.sqrt((u/(l/2))**2+(v/(wd/2))**2)
PO={'RT':[(451230,3492080,520,150,20),(450620,3492330,430,130,-10),(449900,3491950,400,130,35),(450250,3491520,420,140,10),(449250,3491250,280,95,60)],
 'RD':[(453820,3488900,420,140,5),(453950,3488280,430,140,70),(453330,3487900,250,90,20)],
 'LP':[(456980,3493180,430,130,15),(456930,3494060,240,110,0),(457640,3494090,230,120,80),(456480,3493640,260,90,50)],
 'MN':[(456790,3489500,520,120,92),(456930,3489960,430,130,75),(457090,3490340,340,130,50),(457420,3490700,380,120,45),(457300,3489650,320,110,20)],
 'PD':[(459620,3491380,330,110,-8),(459250,3490750,240,85,60)],
 'IC':[(451230,3505720,560,150,62),(451390,3506220,520,150,70),(451900,3505800,420,110,30),(452250,3506230,300,90,-20)]}
ISL=[(451230,3492080,130,40,20),(456930,3489960,120,38,75),(451390,3506220,140,42,70),(453950,3488280,110,36,70)]
RC=dict(JF=[(449420,3493060,520,330),(451620,3493150,260,330)],RT=[(448800,3492330,300,260),(450150,3492780,520,130),(449700,3490870,330,170)],RD=[(453130,3489330,360,240)],LP=[(456180,3494240,240,200)],MN=[(457060,3489130,220,150)],PD=[(459250,3490390,230,160)],IC=[(452480,3506020,200,180)],HD=[(460420,3483500,240,130)])
OR=dict(RT=[(449330,3492330,560,420),(451960,3492330,360,620),(450650,3491230,480,170)],RD=[(453550,3487580,620,200),(454380,3487650,240,380)],LP=[(457250,3493950,330,260),(456330,3493380,260,300)],MN=[(457650,3489750,220,480)],PD=[(459950,3490330,480,230),(459000,3491500,260,260)],IC=[(452600,3505750,360,420)],HD=[(460250,3483250,300,300)])
QU=[('RT',450760,3491830,1050,640),('RD',453850,3488480,700,620),('MN',457180,3490260,560,620),('IC',451330,3505950,560,900),('LP',457350,3493200,560,420)]
WT=dict(RT=(-.35,.45,.45),RD=(-.9,.05,1.1),LP=(.75,.15,.1),MN=(.35,-.3,.35),PD=(.95,.15,-.1),IC=(.15,-.4,.75),HD=(.35,.1,.2),JF=(.8,.25,-.6))
lc=np.load('jl/data/lc.npz')['lc']; O=np.zeros((H,W),'u1'); near=lambda L,k:np.minimum.reduce([el(cx,cy,a,c,0) for cx,cy,a,c in L.get(k,[(0,0,1,1)])])
for k,g in land.items():
    m=Rz([g])==1
    if k=='WS': O[m]=8; continue
    a=WT[k]; s=np.stack([a[0]+.6*n1,a[1]+.6*n2,a[2]+.6*n3]); 
    if k=='JF': s[0]+=np.where(lc==1,.4,-.2)
    o=s.argmax(0).astype('u1')+1; pd_=np.minimum.reduce([el(*p) for p in PO.get(k,[(0,0,1,1,0)])])+.13*nf
    o[near(OR,k)+.12*nf<1]=6; o[near(RC,k)+.12*nf<1]=7; o[(pd_<1.75+.25*n1)]=4; o[pd_<1]=5
    O[m]=o[m]
for i in ISL: O[(el(*i)+.12*nf<1)&(O==5)]=9
# Jallo lake as it is today
lk=w[(w.en=='Boating Lake')|w.en.isin(['Water reservoir'])]; O[(Rz(lk.geometry.buffer(6))==1)&(O>0)]=5
# Hudiara cells: reed beds and settling ponds fitted to the plot grid along the drain
hp=land['HD']; dr=wl[wl.en=='Hudiara Drain'].geometry.union_all(); cells=[]
for r in PL[PL.res=='HD'].itertuples():
    c=r.geometry.centroid
    if c.distance(dr)<620 and r.id not in('HD-08',): 
        for p in shapely.get_parts(r.geometry.buffer(-14).buffer(-10).buffer(10)): 
            if p.area>5000: cells.append((p,'settle' if c.distance(dr)<260 else 'reed'))
for p,t in cells: O[Rz([p])==1]=10 if t=='reed' else 11
bz=np.where(Rz([bl.buffer(1000)])==1,1,0)
from scipy.ndimage import generic_filter
for v in(1,2,3,4):  # clear specks below about 0.7 acre
    lab,n=nd.label(O==v); sz=nd.sum(O==v,lab,range(1,n+1)); bad=np.isin(lab,np.where(np.array(sz)<28)[0]+1); idx=nd.distance_transform_edt(bad|(O==0),return_distances=False,return_indices=True); O[bad]=O[idx[0],idx[1]][bad]
NM={1:'Broadleaf woodland',2:'Rakh thorn woodland',3:'Grassland with scattered trees',4:'Wet meadow and reeds',5:'Pond',6:'Village orchard and nursery',7:'Visitor meadow',8:'Hay meadow and low-spray farming',9:'Nesting island',10:'Reed bed (cleaning)',11:'Settling pond (cleaning)'}
for i,r in PL.iterrows():
    m=features.geometry_mask([r.geometry],(H,W),T,invert=True); v=O[m]; v=v[v>0]; c=np.bincount(v,minlength=12)/max(1,len(v))
    for k in NM: PL.loc[i,f'h{k}']=round(100*c[k],1)
    dom=int(c.argmax()); PL.loc[i,'main']=NM[dom]
    ch=c[[1,2,4,5,7,9,10,11]].sum()
    PL.loc[i,'tenure']='Already public' if r.res=='JF' else 'Stays private, yearly payment' if r.res=='WS' else 'Owner keeps, planting agreement' if c[6]>=.5 else 'Buy, or swap for equal land' if ch>=.5 or r.res=='HD' else "Owner's choice: sell or lease"
    q=shapely.box(0,0,0,0); cx=r.geometry.centroid; PL.loc[i,'quiet']=any(k==r.res and ((cx.x-a)/(l/2))**2+((cx.y-y)/(h/2))**2<1 for k,a,y,l,h in QU); PL.loc[i,'border_km']=round(r.geometry.distance(bl)/1000,2)
# links
def line(names,clip): return shapely.intersection(wl[wl.en.isin(names)].geometry.union_all(),clip)
stream=line(['Ichogil Canal','ایچوگل نہر','Manhala Defence Canal'],box(451000,3481000,460000,3507900)); brb=line(['Banbawali Ravi Bedian Canal','BRB Canal'],box(452000,3487250,453500,3493900)); rail=seg[seg.subtype=='rail'].geometry.union_all().intersection(box(449000,3493000,456080,3494500)); hud=line(['Hudiara Drain'],box(459600,3481200,461700,3484500))
fw=shapely.union_all([g for g in shapely.get_parts(rail) if g.length>400])
LK=[('Old stream',stream,60),('BRB canal belt',brb,45),('Railway hedge',fw,30),('Hudiara Drain bank',hud,40),('Padday hedge',LineString([(457800,3490350),(458250,3490330),(458900,3490480)]),25),('Tirrah crossing',LineString([(452080,3492200),(452420,3492180),(452680,3492150)]),25)]
allb=b[b.intersects(shapely.union_all([g.buffer(80) for _,g,_ in LK]))].geometry.buffer(6).union_all(); res=shapely.union_all(list(land.values()))
lk=gpd.GeoDataFrame([dict(name=n,km=g.length/1000 if n!='Railway hedge' else g.envelope.boundary.length/2000*.96,strip_ac=(s:=g.buffer(d).difference(allb).difference(res)).area/acre,geometry=s) for n,g,d in LK],crs=C)
# farm belt
bd_=nd.uniform_filter(np.load('jl/data/lc.npz')['bf'].astype('f4'),15); fz=(Rz([res.buffer(500)])|Rz([stream.buffer(250)]))==1; pk=np.zeros((H,W),bool); farm=fz&(bd_<.045)&np.isin(lc,[1,2,3])&(O==0)&(Rz(lk.geometry)==0)&(Rz([bl.buffer(350)])==0)&(Y<3507900)
side=Rz([Polygon(list(shapely.get_parts(shapely.line_merge(bl))[np.argmax([g.length for g in shapely.get_parts(shapely.line_merge(bl))])].intersection(box(440000,3470000,480000,3512000)).coords)+[(440000,3470000),(440000,3512000)])]) if False else None
farm=nd.binary_opening(nd.binary_closing(farm,iterations=2),iterations=4)&(O==0)
# keep the Pakistani side only: flood fill from Jallo across a raster cut by the border
wall=Rz([bl.buffer(15)])==1; lab,_=nd.label(~wall); pk=lab==lab[int((B[3]-3493000)/10),int((450000-B[0])/10)]; farm&=pk; print('PK side share',pk.mean())
# trails on tracks that already exist
trk=seg[seg.subtype=='road'].geometry; ti=shapely.STRtree(trk.values); qz=shapely.union_all([affinity.rotate(affinity.scale(Point(a,y).buffer(1,64),l/2,h/2),0) for k,a,y,l,h in QU]); TR=[]; PND=shapely.union_all([shapely.geometry.shape(g) for g,v in features.shapes(np.isin(O,[5,9,10,11]).astype('u1'),mask=np.isin(O,[5,9,10,11]),transform=T)]).buffer(12)
for k,g in land.items():
    if k in('WS',): continue
    pg=RP[k].buffer(8); c=shapely.union_all([trk.values[i] for i in ti.query(pg,'intersects')]).intersection(pg).difference(qz.buffer(20)).difference(PND); c=shapely.union_all([x for x in shapely.get_parts(shapely.line_merge(c)) if x.length>60]); TR.append(dict(res=k,kind='path in reserve',km=c.length/1000,geometry=c))
cost=np.full((H,W),14.,'f4'); cost[Rz(trk.buffer(9))==1]=1; cost[Rz(list(lk.geometry))==1]=1.6; cost[(lc==5)&(cost>2)]=60; cost[~pk]=1e4; cost[bz==1]*=1.0; cost[Rz([qz])==1]*=6
ij=lambda p:(int((B[3]-p[1])/10),int((p[0]-B[0])/10))
def rt(*P):
    o=[]
    for a,c in zip(P[:-1],P[1:]): p,_=route_through_array(cost,ij(a),ij(c)); o+=[(B[0]+x*10+5,B[3]-y*10-5) for y,x in p]
    out=[]; pos={}
    for q_ in o:   # drop out-and-back spurs
        if q_ in pos and len(out)-pos[q_]<140 and pos[q_]<len(out) and out[pos[q_]]==q_: out=out[:pos[q_]]
        pos[q_]=len(out); out.append(q_)
    o=out; q=np.array(o); s=nd.gaussian_filter1d(q,3,axis=0,mode='nearest'); s[0],s[-1]=q[0],q[-1]; return LineString(s).simplify(3)
RO=dict(loop=('Rakh circuit',[(452250,3493770),(451300,3493000),(449700,3492720),(449300,3491500),(450050,3491050),(451900,3491750),(452650,3492150),(452800,3489500),(453700,3489250),(455400,3488890),(456560,3489280),(456860,3490500),(457750,3491300),(458000,3492700),(457900,3494000),(456200,3494250),(455150,3494230),(452800,3493850),(452250,3493770)]),
 north=('Stream path north',[(457850,3494600),(457700,3495350),(458150,3495900),(457250,3496750),(456400,3498000),(455150,3500000),(454900,3501700),(454900,3503700),(453100,3505200),(452600,3506250)]),
 south=('Stream path south',[(456980,3489000),(456950,3487500),(456450,3485700),(457900,3483850),(459050,3482150),(459700,3481750),(460600,3482350),(460450,3483450)]),
 east=('Padday spur',[(457750,3490350),(458900,3490500),(459300,3490400)]))
for k,(n,p) in RO.items(): g=rt(*p); TR.append(dict(res=k,kind=n,km=g.length/1000,geometry=g))
tr=gpd.GeoDataFrame(TR,crs=C)
GT=gpd.GeoDataFrame([dict(name=n,kind=k,note=t,geometry=Point(x,y)) for n,k,t,x,y in[
('Jallo station gate','main','Existing railway station; main visitor gate',451080,3493560),('Botanical Garden gate','gate','Existing garden and butterfly house',451500,3493330),('Tirrah gate','gate','Village gate, ball games, market',448640,3492300),('Mandian Wala gate','gate','South gate, picnic meadow',449700,3490790),('BRB gate','gate','Canal belt, grassland, campsite',453000,3489420),('Taqipur station gate','gate','Existing railway stop; pond walks',456060,3494310),('Manhala gate','gate','Boardwalk, bird hides, food street',457030,3489060),('Padday gate','gate','Grove walks, village guesthouses',459230,3490340),('Wagah gate','gate','For people coming from the flag ceremony',457750,3496480),('Ichogil gate','gate','Small quiet gate; permit rules near the border',452560,3506180),('Clean Water Centre','gate','School visits; guided access only',460420,3483560)]],crs=C)
hd=[('Jallo hide',451120,3492240),('Pond hide 2',449750,3491830),('Grassland hide',453620,3488800),('Manhala hide 1',456900,3489560),('Manhala hide 2',456990,3490130),('Ichogil hide',451560,3506080)]
np.savez_compressed('jl/data/design.npz',O=O,farm=farm,pk=pk,pop=0)
f='jl/gis/jallo.gpkg'; import os
if os.path.exists(f): os.remove(f)
PL.to_file(f,layer='plots'); lk.to_file(f,layer='links'); tr.to_file(f,layer='trails'); GT.to_file(f,layer='gates'); gpd.GeoDataFrame([dict(name=n,geometry=Point(x,y)) for n,x,y in hd],crs=C).to_file(f,layer='hides'); gpd.GeoDataFrame([dict(res=k,name=R[k][0],geometry=g) for k,g in land.items()],crs=C).to_file(f,layer='reserves'); gpd.GeoDataFrame(dict(geometry=[qz]),crs=C).to_file(f,layer='quiet'); gpd.GeoDataFrame(dict(geometry=[homes]),crs=C).to_file(f,layer='homes_kept')
s=[dict(h=NM[k],v=k,geometry=shapely.geometry.shape(g)) for k in NM for g,v in features.shapes((O==k).astype('u1'),mask=O==k,transform=T)]; gpd.GeoDataFrame(s,crs=C).to_file(f,layer='habitats')
print(PL.groupby('res')[['acres','stay']].sum().round(0).join(PL.groupby('res').size().rename('n'))); print(PL.groupby('tenure').acres.agg(['size','sum']).round(0)); ha={NM[k]:round((O==k).sum()*100/acre) for k in NM}; print(ha,sum(ha.values())); print(lk[['name','km','strip_ac']].round(1)); print(tr[['kind','res','km']].round(1)); print('farm ac',round(farm.sum()*100/acre)); print('homes inside outlines',len(hb[hb.within(res.buffer(80))&~hb.intersects(RP['JF'])]))
