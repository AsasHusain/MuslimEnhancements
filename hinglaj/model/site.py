# site plan of the temple valley, real building outlines, contours from the 30 m height model
import sys; sys.path.insert(0,'hg/src'); import numpy as np,cv2,json,shapely,geo,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib import font_manager as fm; from matplotlib.patches import Polygon as MP,Circle,Rectangle,FancyArrowPatch; from matplotlib.collections import PatchCollection; from shapely.geometry import LineString,Point,box; from shapely import affinity as af; from scipy import ndimage as N; import glob,matplotlib.patheffects as pe
[fm.fontManager.addfont(f) for f in glob.glob('jl/fonts/*.ttf')]; plt.rcParams.update({'font.family':'STIX Two Text','font.size':9})
X0,X1,Y0,Y1=752790,753780,2824035,2824505; fx=lambda x:x-753000; E=753000; NN=2824000; P=lambda p:[(x+E,y+NN) for x,y in p]; rng=np.random.default_rng(3)
q=np.load('hg/data/hyd.npz')['dem']; c,r=slice(int((X0-735000)/20)-4,int((X1-735000)/20)+5),slice(int((2840000-Y1)/20)-4,int((2840000-Y0)/20)+5); d=N.zoom(N.gaussian_filter(q[r,c].astype('f8'),.8),20,order=3,grid_mode=True,mode='nearest'); ex=(735000+c.start*20,735000+c.stop*20,2840000-r.stop*20,2840000-r.start*20); d=cv2.GaussianBlur(d,(0,0),7)
ht=lambda x,y:float(d[int(ex[3]-y),int(x-ex[0])])
CR=LineString(P([(-230,95),(-200,118),(-150,156),(-100,192),(-40,226),(50,266),(120,268),(180,256),(240,262),(290,282),(340,328),(390,378),(450,409),(520,408),(580,376),(630,312),(668,232),(680,130),(706,30)])); CR=LineString(cv2.GaussianBlur(np.array(CR.segmentize(4).coords).astype('f8').reshape(1,-1,2),(31,1),9,borderType=cv2.BORDER_REPLICATE)[0]); bed=CR.buffer(8.5); NS=LineString(P([(820,372),(770,335),(735,305),(700,290),(655,262)])); bed=bed.union(NS.buffer(5)).buffer(6).buffer(-6)
f=plt.figure(figsize=(16.5,9.72)); a=f.add_axes([.012,.205,.976,.787]); a.set_xlim(X0,X1); a.set_ylim(Y0,Y1); a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([])
gy,gx=np.gradient(d); az=np.deg2rad(315); al=np.deg2rad(42); s=np.arctan(1.25*np.hypot(gx,gy)); asp=np.arctan2(-gx,gy); sh=np.sin(al)*np.cos(s)+np.cos(al)*np.sin(s)*np.cos(az-asp); sh=np.clip(sh,0,1); tx=cv2.GaussianBlur(rng.standard_normal(d.shape),(0,0),1.3); tx/=tx.std(); st=np.clip(np.hypot(gx,gy)/.5,0,1)
lo,hi=np.array([.80,.72,.60]),np.array([.965,.935,.865]); im=lo+(hi-lo)*(sh[...,None]**.85); flat=np.array([.945,.915,.845]); im=im*st[...,None]+(flat*(.9+.1*sh[...,None]))*(1-st[...,None]); im+= (.014*tx*(.4+st))[...,None]; a.imshow(np.clip(im,0,1),extent=ex,interpolation='bilinear',zorder=0)
gxs=np.arange(ex[0]+.5,ex[1]); gys=np.arange(ex[3]-.5,ex[2],-1); S=slice(None,None,4); a.contour(gxs[S],gys[S],d[S,S],np.arange(20,420,5),colors='#8b7355',linewidths=.28,zorder=1); cs=a.contour(gxs[S],gys[S],d[S,S],np.arange(25,425,25),colors='#7a6246',linewidths=.6,zorder=1); a.clabel(cs,fontsize=6.2,fmt='%d m',inline_spacing=3)
def poly(g,fc,ec='none',lw=.6,z=3,**k):
    for h in getattr(g,'geoms',[g]):
        if h.geom_type=='Polygon' and not h.is_empty: a.add_patch(MP(np.array(h.exterior.coords),fc=fc,ec=ec,lw=lw,zorder=z,**k))
def rect(cx,cy,w,h,an): return af.rotate(box(cx+E-w/2,cy+NN-h/2,cx+E+w/2,cy+NN+h/2),an)
b_=geo.rd('building'); B=[g for g in b_.geometry if box(X0,Y0,X1,Y1).intersects(g)]
W=.012
flood=CR.buffer(21).union(NS.buffer(10)); poly(flood,'#7fb0c0','none',z=1.6,alpha=.28); [a.plot(*np.array(h.exterior.coords).T,color='#3f7d92',lw=.8,ls=(0,(5,3)),zorder=1.7) for h in getattr(flood,'geoms',[flood])]
poly(bed,'#ddd2bd','#a08e70',.5,z=2)
for _ in range(1500):
    t=rng.random()*CR.length; p=CR.interpolate(t); a.add_patch(Circle((p.x+rng.normal(0,4),p.y+rng.normal(0,4)),.35+.5*rng.random(),fc='#b8a98c',ec='none',zorder=2.05))
wl=LineString([(p.x+2*np.sin(p.x/17),p.y+2*np.cos(p.x/13)) for p in [CR.interpolate(t) for t in np.arange(0,CR.length,4)]]); poly(wl.buffer(1.5),'#6fa3ad','none',z=2.1)
# ways
road=LineString(P([(752,20),(745,100),(734,180),(716,240),(704,290),(706,338),(676,372),(640,394),(573,431),(474,439),(430,428),(388,408),(345,385),(303,353),(255,330),(212,313),(160,303),(83,304),(20,277),(-30,250),(-64,240)])); road=LineString([road.interpolate(t) for t in np.arange(0,road.length,10)]+[road.coords[-1]])
out=LineString(P([(-66,232),(-48,215),(-20,212),(20,228),(70,247),(120,243),(163,252),(205,248),(250,243),(300,256),(345,296),(392,347),(440,380),(500,388),(548,372),(586,334),(606,292),(640,262),(676,268),(700,290)])); out=LineString(cv2.GaussianBlur(np.array(out.segmentize(5).coords).reshape(1,-1,2),(21,1),5,borderType=cv2.BORDER_REPLICATE)[0])
poly(road.buffer(3.6,cap_style=2),'#f4ead6','#8c7a5e',.7,z=2.5); poly(out.buffer(2.4,cap_style=2),'#f7efdf','#8c7a5e',.6,z=2.5)
def arrows(L,col,step,o=0):
    for t in np.arange(25,L.length-10,step):
        p,q_=L.interpolate(t),L.interpolate(t+9); a.annotate('',(q_.x,q_.y),(p.x,p.y),arrowprops=dict(arrowstyle='-|>,head_width=.16,head_length=.32',color=col,lw=.9,shrinkA=0,shrinkB=0),zorder=6)
arrows(LineString(road.coords[30:]),'#a3261e',52); arrows(out,'#2c5f86',52)
def bridge(x,y,an,l=26): poly(rect(x,y,l,5,an),'#d9c7a4','#4a3a26',.9,z=4); [a.plot(*np.array(af.rotate(LineString([(x+E+u,y+NN-2.5),(x+E+u,y+NN+2.5)]),an,origin=(x+E,y+NN)).coords).T,color='#4a3a26',lw=.35,zorder=4.1) for u in np.arange(-l/2,l/2,2)]
bridge(205,256,82,34); bridge(405,394,-46,40); bridge(643,283,30,36); bridge(-52,219,-62,26)
# courts
def paving(g,s=4,an=0,fc='#efe2c8'):
    poly(g,fc,'#8c7a5e',.6,z=2.7); x0,y0,x1,y1=g.bounds; R=max(x1-x0,y1-y0); cx,cy=(x0+x1)/2,(y0+y1)/2
    for u in np.arange(-R,R,s):
        for l in(LineString([(cx+u,cy-R),(cx+u,cy+R)]),LineString([(cx-R,cy+u),(cx+R,cy+u)])):
            k=af.rotate(l,an,origin=(cx,cy)).intersection(g)
            for h in getattr(k,'geoms',[k]):
                if h.geom_type=='LineString' and not h.is_empty: a.plot(*np.array(h.coords).T,color='#bfae8d',lw=.22,zorder=2.75)
ch=shapely.Polygon(P([(112,281),(150,278),(222,283),(226,300),(196,306),(150,300),(114,298)])); paving(ch,4,8); ar=shapely.Polygon(P([(602,328),(640,322),(690,318),(698,340),(672,366),(636,388),(598,404),(588,372)])).difference(CR.buffer(21)).buffer(-.1); paving(ar,5,-15); fc=shapely.Polygon(P([(-122,214),(-104,213),(-76,226),(-58,233),(-60,256),(-88,253.5),(-104,250),(-118,244)])).difference(CR.buffer(21)).buffer(-.1); paving(fc,3,10)
# buildings
USE={}; rem=[]; keep=[]
for g in B:
    (rem if g.area<500 and g.distance(CR)<14 and g.centroid.x<753700 else keep).append(g)
def at(x,y): return min(keep,key=lambda g:g.centroid.distance(Point(x+E,y+NN)))
RE={4:at(160,342),5:at(159,317),8:at(243,310),9:at(269,317),11:min(B,key=lambda g:g.centroid.distance(Point(186+E,227+NN))),12:at(197,369),13:at(100,311)}
def house(g,fc,ec='#2b2018',z=4,sh=2.6,hip=True,lw=.9):
    poly(af.translate(g,sh,-sh),'#3a2e20','none',z=z-.3,alpha=.35); poly(g,fc,ec,lw,z=z)
    if hip:
        m=g.minimum_rotated_rectangle; c_=np.array(m.exterior.coords)[:4]; e=np.hypot(*(c_[1]-c_[0])),np.hypot(*(c_[2]-c_[1])); 
        if e[0]<e[1]: c_=np.roll(c_,1,0); e=e[::-1]
        u=(c_[1]-c_[0])/e[0]; A_=(c_[0]+c_[3])/2+u*e[1]/2; B_=(c_[1]+c_[2])/2-u*e[1]/2
        for s_,t_ in((A_,B_),(c_[0],A_),(c_[3],A_),(c_[1],B_),(c_[2],B_)): a.plot([s_[0],t_[0]],[s_[1],t_[1]],color=ec,lw=.35,zorder=z+.05)
for g in keep: house(g,'#cfc6b6','#5c5346')
for g in RE.values(): house(g,'#d98e4a','#3a1d0c',z=4.5)
for g in rem: poly(g,'none','#b3261e',1.,z=4.5,ls=(0,(3,2)))
def shrine(x,y,s=7,an=0,z=5,c='#b3261e'):
    poly(af.translate(rect(x,y,s*1.5,s*1.5,an),1.6,-1.6),'#3a2e20',z=z-.2,alpha=.35); poly(rect(x,y,s*1.5,s*1.5,an),'#f1e2c0','#4a3018',.7,z=z); [poly(rect(x,y,s*k,s*k,an),c if k>.6 else '#d9542b' if k>.3 else '#f3c14b','#4a1208',.4,z=z+.1*(2-k)) for k in(.95,.62,.28)]
SH=[]
for t in(1023,1046,1069,1092,1115):
    p_,q_=road.interpolate(t),road.interpolate(t+2); u=np.array([q_.x-p_.x,q_.y-p_.y]); u/=np.hypot(*u); SH.append((p_.x+u[1]*10.5-E,p_.y-u[0]*10.5-NN,np.degrees(np.arctan2(u[1],u[0])))); shrine(*SH[-1][:2],6.2,SH[-1][2])
NEW={1:rect(492,441,10,15,0),3:rect(345,404,34,8,35),6:rect(545,456,26,10,-6),14:rect(664,412,36,20,-30)}
for k in(1,3,6): house(NEW[k],'#e9b25f','#3a1d0c',z=4.6)
nv=NEW[14]; house(nv,'#e9b25f','#3a1d0c',z=4.6,hip=False); poly(af.scale(nv,.55,.42),'#cfdcb0','#3a1d0c',.6,z=4.8)
yj=rect(148,216,13,13,20); house(yj,'#e9b25f','#3a1d0c',z=4.6); poly(af.scale(yj,.35,.35),'#b3261e','#3a1d0c',.5,z=4.9); hp=rect(428,451,20,10,18); house(hp,'#e9b25f','#3a1d0c',z=4.6)
rb=rect(733,262,22,40,10); poly(rb,'#a9c08a','#4f7a45',.8,z=3); [a.plot([x+E,x+E+.6],[y+NN,y+NN+2.2],color='#4f7a45',lw=.5,zorder=3.1) for x,y in zip(rng.uniform(724,742,130),rng.uniform(244,280,130)) if rb.contains(Point(x+E,y+NN))]
cave=shapely.Polygon([(-96+E+x*C_+y*S_,252+NN-x*S_*-1+y*C_) for C_,S_ in[(.978,.208)] for x,y in [(-7.5,.2),(-7.9,1.7),(-7.1,3.5),(-5.3,4.5),(-3.1,5.9),(-.6,6.5),(1.9,6.2),(3.6,5.1),(5.7,4.5),(7.3,3.1),(7.9,1.3),(7.5,.1)]])
def cv(x,y): return (-96+E+x*.978-y*.208,252+NN+x*.208+y*.978)
cave=shapely.Polygon([cv(*p) for p in [(-7.5,.2),(-7.9,1.7),(-7.1,3.5),(-5.3,4.5),(-3.1,5.9),(-.6,6.5),(1.9,6.2),(3.6,5.1),(5.7,4.5),(7.3,3.1),(7.9,1.3),(7.5,.1)]])
def lip(P):
    L=LineString(cv2.GaussianBlur(np.array(LineString([cv(*p) for p in P]).segmentize(1).coords).reshape(1,-1,2),(9,1),2,borderType=cv2.BORDER_REPLICATE)[0]); q=np.array(L.coords)+np.c_[cv2.GaussianBlur(rng.standard_normal(len(L.coords)),(1,5),1)[:,0],cv2.GaussianBlur(rng.standard_normal(len(L.coords)),(1,5),1)[:,0]]*.9*np.r_[0,np.ones(len(L.coords)-2),0][:,None]; a.plot(*q.T,color='#3a2818',lw=1.9,zorder=3.5)
    for k in range(1,len(q)-1,2): n_=q[k+1]-q[k-1]; n_=np.array([-n_[1],n_[0]])/max(np.hypot(*n_),.1); l=rng.uniform(3,8); a.plot([q[k][0],q[k][0]+n_[0]*l],[q[k][1],q[k][1]+n_[1]*l],color='#5c4630',lw=.5,zorder=3.1)
lip([(-62,-14),(-46,-6),(-30,-7),(-17,-1.5),(-7.5,.2)]); lip([(7.5,.1),(16,-1),(27,3.5),(40,3),(56,7)]); poly(cave,'#4a3626','#1c120b',1.6,z=3.4); poly(cave.buffer(-1.1),'#dcc8a4','#3a2818',.6,z=3.5)
u_=cv2.GaussianBlur(np.array(LineString([cv(*p) for p in [(-5.1,-.5),(-5.1,1.5),(-4.5,2.9),(-2.8,4.1),(-.1,4.5),(2.3,4.1),(3.9,2.9),(4.6,1.5),(4.9,-.5)]]).segmentize(.3).coords).reshape(1,-1,2),(7,1),2,borderType=cv2.BORDER_REPLICATE)[0]; a.plot(*u_.T,color='#3a2818',lw=3,zorder=3.6); a.plot(*u_.T,color='#f3c14b',lw=.8,ls=(0,(2,1.2)),zorder=3.65); poly(Point(cv(0,2.3)).buffer(.95),'#d9542b','#7a1510',.8,z=3.7)
# trees: what stands now along the stream, then the new groves
solid=shapely.union_all([bed.buffer(-2),road.buffer(3.5),out.buffer(2.5),ch,ar,fc,rb.buffer(1),cave.buffer(3)]+[g.buffer(2.5) for g in keep]+[g.buffer(1) for g in rem]+[x.buffer(2.5) for x in NEW.values()]+[yj.buffer(3),hp.buffer(3)]+[Point(x+E,y+NN).buffer(9) for x,y,_ in SH]); shapely.prepare(solid); pts=[]
def sow(g,n,rr,cols,mi):
    x0,y0,x1,y1=g.bounds; shapely.prepare(g)
    for _ in range(n):
        x,y=rng.uniform(x0,x1),rng.uniform(y0,y1); r_=rng.uniform(*rr)
        if not (X0+4<x<X1-4 and Y0+4<y<Y1-4) or not g.contains(Point(x,y)) or solid.intersects(Point(x,y).buffer(r_*.55)) or any((x-u)**2+(y-v)**2<(mi*(r_+w))**2 for u,v,w in pts[-900:]): continue
        pts.append((x,y,r_)); cc=cols[rng.integers(len(cols))]; a.add_patch(Circle((x+r_*.45,y-r_*.45),r_,fc='#3a2e20',ec='none',alpha=.25,zorder=5.2)); an=np.linspace(0,2*np.pi,15)[:-1]; rad=r_*(1+.13*rng.standard_normal(14)); a.add_patch(MP(np.c_[x+rad*np.cos(an),y+rad*np.sin(an)],fc=cc,ec='#2f4a2c',lw=.3,zorder=5.3)); a.add_patch(Circle((x-r_*.25,y+r_*.25),r_*.45,fc='#ffffff',ec='none',alpha=.13,zorder=5.35))
GR=['#5f8f57','#6f9d5f','#4f7f4c','#7fa868']; sow(CR.buffer(27).difference(CR.buffer(8)),2600,(2.6,5.2),GR,.82); sow(NS.buffer(20),350,(2.4,4.6),GR,.82)
sow(Point(142+E,182+NN).buffer(34),260,(3,5),GR,.85); sow(shapely.union_all([box(60+E,385+NN,300+E,402+NN),box(-60+E,240+NN,60+E,262+NN)]),170,(3.2,5.4),['#3f6f46','#4b7d4c'],.9); sow(ar.buffer(18).difference(ar),240,(3.2,5.2),['#3f6f46','#4b7d4c'],.9)
# thohar cushions on the slopes
sl=np.hypot(gx,gy); n=0
while n<1500:
    x,y=rng.uniform(X0,X1),rng.uniform(Y0,Y1); z_=sl[min(int(ex[3]-y),d.shape[0]-1),int(x-ex[0])]
    if z_>.25 and rng.random()<(1 if gy[int(ex[3]-y),int(x-ex[0])]<0 else .35) and not solid.intersects(Point(x,y)): a.add_patch(Circle((x,y),rng.uniform(.7,1.6),fc='#8f9a68',ec='#6a7449',lw=.2,zorder=2.3)); n+=1
# high ground steps and siren
for x0,y0,x1,y1 in((125,385,112,425),(262,362,274,410),(440,455,428,488),(150,196,136,160)):
    L=LineString(P([(x0,y0),(x1,y1)])); poly(L.buffer(2.2,cap_style=2),'#fff6dc','#2c6b3c',.8,z=5.5); [a.plot(*np.array(af.rotate(LineString([(p.x-2.2,p.y),(p.x+2.2,p.y)]),np.degrees(np.arctan2(y1-y0,x1-x0))-90,origin=(p.x,p.y)).coords).T,color='#2c6b3c',lw=.5,zorder=5.6) for p in[L.interpolate(t) for t in np.arange(2,L.length,3)]]; a.add_patch(Circle((x1+E,y1+NN),5,fc='#2c6b3c',ec='w',lw=1,zorder=5.7))
def tag(x,y,t,tx=None,ty=None,c='#1c1c1c'):
    if tx is not None: a.plot([x+E,tx+E],[y+NN,ty+NN],color='#1c1c1c',lw=.7,zorder=7)
    tx,ty=(x,y) if tx is None else (tx,ty); a.add_patch(Circle((tx+E,ty+NN),8.2,fc='#fffdf5',ec=c,lw=1.1,zorder=8)); a.text(tx+E,ty+NN-.4,str(t),ha='center',va='center',fontsize=9.6,zorder=9,color=c,fontweight='medium')
for x,y,t,tx,ty in((497,448,1,505,478),(640,352,2,None,None),(345,404,3,332,432),(160,342,4,None,None),(159,317,5,138,None),(545,456,6,590,478),(165,290,7,205,293),(243,310,8,None,None),(272,318,9,300,388),(SH[2][0],SH[2][1],10,SH[2][0]-16,SH[2][1]+34),(186,227,11,None,None),(197,369,12,214,400),(100,311,13,80,348),(664,412,14,690,446),(148,216,15,100,212),(-100,255,16,-120,304),(-84,232,17,-128,180),(428,451,18,398,474),(733,262,19,758,300)):
    tag(x,y,t,None if ty is None else tx,ty)
ha=lambda s,x,y,an,sz,c='#2b2018',**k:a.text(x+E,y+NN,s,rotation=an,fontsize=sz,ha='center',va='center',style='italic',color=c,zorder=9,path_effects=[pe.withStroke(linewidth=2.4,foreground='#f6efdd',alpha=.85)],**k)
ha('way in, along the present road',612,449,-24,9,'#a3261e'); ha('way out, along the south bank',478,356,0,9.5,'#2c5f86'); ha('to Sangam stop, 2.3 km',722,120,-82,9); ha('stream bed, no building',300,218,0,10,'#2f6b80'); a.annotate('',(287+E,277+NN),(300+E,225+NN),arrowprops=dict(arrowstyle='-',color='#2f6b80',lw=.7),zorder=8); ha('upper gorge, closed to walkers',-148,108,38,9.5)
a.plot([X0+30,X0+130],[Y0+22]*2,color='#1c1c1c',lw=1.6,zorder=9); [a.plot([X0+30+u]*2,[Y0+22,Y0+26],color='#1c1c1c',lw=1.2,zorder=9) for u in(0,50,100)]; [a.text(X0+30+u,Y0+29,t,ha='center',va='bottom',fontsize=9,zorder=9) for u,t in((0,'0'),(50,'50'),(100,'100 m'))]
a.annotate('',(X1-35,Y0+62),(X1-35,Y0+22),arrowprops=dict(arrowstyle='-|>',color='#1c1c1c',lw=1.5),zorder=9); a.text(X1-35,Y0+66,'N',ha='center',fontsize=12,zorder=9)
k=f.add_axes([.012,.0,.976,.2]); k.set_xlim(0,100); k.set_ylim(0,20); k.axis('off'); k.text(0,17.6,'Mandir Ghati, site plan',fontsize=17,fontweight='medium',va='center')
KEY=['Singh Dwar: gate and foot washing','Arrival court, cart stop','Shoe and bag house','Bhandara hall and kitchen','Yatri office, lost children, cloth loans','Toilets and washing','Mandir Chowk, kept open','Pathshala and library','Hunar Bazaar, craft court','Five shrines on the way to the cave','Sabha hall for bhajan and katha','Rest rooms for elders and mothers','Pujari house and offering store','Yatri Niwas, 22 beds','Yajnashala, fire altar','Cave of the Mother','Forecourt, darshan without entering','Health post and control room','Reed bed for washing water']
for i,t in enumerate(KEY): x=(i//5)*18.6; y=14.1-(i%5)*3; k.add_patch(matplotlib.patches.Ellipse((x+.75,y),1.45,2.5,fc='#fffdf5',ec='#1c1c1c',lw=.9)); k.text(x+.75,y-.05,str(i+1),ha='center',va='center',fontsize=8.4); k.text(x+1.9,y,t,va='center',fontsize=9.4)
for i,(fc_,ec_,ls,t) in enumerate((('#d98e4a','#3a1d0c','-','Standing building, new use'),('#e9b25f','#3a1d0c','-','New building'),('#cfc6b6','#5c5346','-','Standing building, kept'),('none','#b3261e',(0,(3,2)),'Taken down, too near the stream'),('#7fb0c0','#3f7d92',(0,(5,3)),'Flood strip, 21 m each side'),('#fff6dc','#2c6b3c','-','Steps to high ground'))): y=17.1-i*3; k.add_patch(Rectangle((80.2,y-1),2.4,2,fc=fc_,ec=ec_,ls=ls,lw=1,alpha=.6 if i==4 else 1)); k.text(83.4,y,t,va='center',fontsize=9.4)
f.savefig('hg/doc/fig/site.png',dpi=290); import PIL.Image as I; q=I.open('hg/doc/fig/site.png').convert('RGB'); q.save('hg/doc/fig/site.jpg',quality=90); q.resize((2000,int(2000*q.height/q.width)),I.LANCZOS).save('hg/tmp/site.png')
n=lambda G:[(round(g.centroid.x),round(g.centroid.y),round(g.area)) for g in G]; print('in plan',len(B),'kept',len(keep),'removed',len(rem),n(rem),'sum',sum(g.area for g in rem)); print({k:round(g.area) for k,g in RE.items()},{k:round(g.area) for k,g in NEW.items()},'chowk',ch.area,'forecourt',fc.area,'arrival',ar.area,'in flood strip',sum(g.intersects(flood) for g in B)); print('sabha dist',RE[11].distance(CR),'strip overlap',RE[11].intersection(flood).area); print('way in m',round(road.length),'out',round(out.length))
