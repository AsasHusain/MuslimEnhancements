# simple layouts of six buildings, and the camp
import numpy as np,glob,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib import font_manager as fm; from matplotlib.patches import Rectangle as R_,Circle,Polygon as MP,Wedge; from PIL import Image
[fm.fontManager.addfont(f) for f in glob.glob('jl/fonts/*.ttf')]; plt.rcParams.update({'font.family':'STIX Two Text','font.size':9}); rng=np.random.default_rng(5)
INK='#2b2018'; FL='#fbf5e6'; VER='#f0e3c6'; CO='#e6edd4'; WT='#a9cfd6'
f,ax=plt.subplots(2,3,figsize=(16.5,10.2)); f.subplots_adjust(.012,.01,.988,.925,.05,.09)
def setup(a,w,h,t,s,bar):
    W,H=62,46; cx,cy=w/2,h/2; a.set_xlim(cx-W/2*s,cx+W/2*s); a.set_ylim(cy-H/2*s,cy+H/2*s); a.set_aspect('equal'); a.axis('off'); a.set_title(t,loc='left',fontsize=13.5,pad=5); x=cx-W/2*s+1*s; y=cy-H/2*s+.6*s; a.plot([x,x+bar],[y,y],color=INK,lw=1.6); a.text(x+bar+.8*s,y,f'{bar} m',va='center',fontsize=9)
def room(a,x,y,w,h,n='',fc=FL,lw=2.6,fs=9,door=None,rot=0):
    a.add_patch(R_((x,y),w,h,fc=fc,ec=INK,lw=lw,zorder=2)); a.text(x+w/2,y+h/2,n,ha='center',va='center',fontsize=fs,zorder=6,rotation=rot,linespacing=1.15)
    for s,p,l in(door or []):
        A={'s':((x+p,y),(x+p+l,y)),'n':((x+p,y+h),(x+p+l,y+h)),'w':((x,y+p),(x,y+p+l)),'e':((x+w,y+p),(x+w,y+p+l))}[s]; a.plot([A[0][0],A[1][0]],[A[0][1],A[1][1]],color=fc,lw=lw+1.2,zorder=3,solid_capstyle='butt'); th={'s':(90,180),'n':(180,270),'w':(0,90),'e':(90,180)}[s]; c={'s':A[1],'n':A[1],'w':A[0],'e':A[0]}[s]; a.add_patch(Wedge(c,l,*th,fc='none',ec=INK,lw=.5,zorder=3))
def cols(a,P,s=.28): [a.add_patch(R_((x-s,y-s),2*s,2*s,fc=INK,ec='none',zorder=5)) for x,y in P]
def tree(a,x,y,r,c='#5f8f57'):
    t=np.linspace(0,2*np.pi,61)[:-1]; q=r*(1+.07*np.sin(5*t+rng.random()*6)+.05*np.sin(9*t+rng.random()*6)); a.add_patch(Circle((x+.2*r,y-.2*r),r,fc='#3a2e20',alpha=.2,lw=0,zorder=4)); a.add_patch(MP(np.c_[x+q*np.cos(t),y+q*np.sin(t)],fc=c,ec='#2f4a2c',lw=.5,zorder=4.5))
def note(a,s,x,y,fs=8.6,**k): a.text(x,y,s,ha='center',va='center',fontsize=fs,style='italic',zorder=7,color='#3a2d22',**k)
# 1 pathshala
a=ax[0,0]; setup(a,28,28,'8  Pathshala and library',.72,10); room(a,0,0,28,28,fc=VER); a.add_patch(R_((8,8),12,12,fc=CO,ec=INK,lw=1,zorder=2.5)); tree(a,14,14,3,'#3f6f46'); note(a,'bargad',14,9.2)
for x,y,w,h,n,dr in((0,21.5,9,6.5,'Class',[('s',6,1.4)]),(9,21.5,10,6.5,'Class',[('s',4,1.4)]),(19,21.5,9,6.5,'Manuscripts\nand sound',[('s',1.5,1.4)]),(0,6.5,6,15,'Library\nand\nreading',[('e',11,1.4)]),(22,11,6,10.5,'Shrine\nhistory\nroom',[('w',1,1.4)]),(22,0,6,11,'Teachers',[('w',8.6,1.4)]),(0,0,10,6.5,'Guide and priest\ntraining',[('n',7.6,1.4)]),(17,0,5,6.5,'Office',[('n',1.5,1.4)])): room(a,x,y,w,h,n,door=dr)
a.plot([10.6,16.4],[0,0],color=VER,lw=4,zorder=3); note(a,'way in',13.5,-1.1); note(a,'verandah',13.5,7.2); cols(a,[(x,y) for x in(8,11,14,17,20) for y in(8,20)]+[(x,y) for x in(8,20) for y in(11,14,17)])
# 2 craft court
a=ax[0,1]; setup(a,24,19,'9  Hunar Bazaar, craft court',.62,10); room(a,0,0,24,19,fc=VER); 
for i in range(6): room(a,i*4,14.5,4,4.5,['Ralli','Ralli','Ajrak','Block\nprint','Khes','Shawls'][i],lw=1.8,fs=8.6); a.plot([i*4+.6,i*4+3.4],[14.5]*2,color=FL,lw=3.2,zorder=3)
for i in range(6):
    if i in(2,3): continue
    room(a,i*4,0,4,4.5,{0:'Silver',1:'Clay\nlamps',4:'Leather\nfree bags',5:'Palm\nbaskets'}[i],lw=1.8,fs=8.6); a.plot([i*4+.6,i*4+3.4],[4.5]*2,color=FL,lw=3.2,zorder=3)
room(a,0,4.5,4,10,'Cloth\nloan and\nsewing',lw=1.8,fs=8.4,door=[('e',7.8,1.2)]); room(a,20,4.5,4,10,'Co-op\noffice\nand till',lw=1.8,fs=8.6,door=[('w',7.8,1.2)]); a.add_patch(R_((7,7),10,5,fc='#efd9ae',ec=INK,lw=.8,zorder=2.6)); note(a,'working floor: makers at\ntheir looms and frames',12,9.5); cols(a,[(x,y) for x in(6,10,14,18) for y in(6.2,12.9)],.2); a.plot([8.4,15.6],[0,0],color=VER,lw=4,zorder=3); note(a,'way in',12,-.9)
# 3 yatri niwas
a=ax[0,2]; setup(a,36,20,'14  Yatri Niwas, for elders and disabled pilgrims',.8,10); room(a,0,0,36,20,fc=VER); a.add_patch(R_((8.5,7),19,6,fc=CO,ec=INK,lw=1,zorder=2.5)); [tree(a,x,10,1.9) for x in(12,18,24)]
for i in range(6): room(a,i*6,14.8,6,5.2,f'2 beds',lw=1.8,door=[('s',3.8,1.3)],fs=8.6); a.add_patch(R_((i*6+.25,18.1),2,1.6,fc=WT,ec=INK,lw=.7,zorder=3))
for i in range(6):
    if i==3: continue
    room(a,i*6,0,6,5.2,f'2 beds',lw=1.8,door=[('n',3.8,1.3)],fs=8.6); a.add_patch(R_((i*6+.25,.3),2,1.6,fc=WT,ec=INK,lw=.7,zorder=3))
room(a,0,5.2,5,9.6,'Nurse',lw=1.8,door=[('e',7,1.3)]); room(a,31,5.2,5,9.6,'Kitchen\nand\nmeals',lw=1.8,door=[('w',7,1.3)],fs=8.4); a.plot([18.4,23.6],[0,0],color=VER,lw=4,zorder=3); note(a,'level way in',21,2.4); note(a,'blue: bath in each room, wide door, no step',18,-1.3); cols(a,[(x,y) for x in(8.5,13.2,18,22.8,27.5) for y in(7,13)],.2)
# 4 bhandara
a=ax[1,0]; setup(a,38,24,'4  Bhandara hall and kitchen',.84,10); room(a,0,0,38,23.5,fc=VER); room(a,0,0,23,23.5,fc=FL)
for i in range(7): a.add_patch(R_((2+i*2.9,3),1.1,17.5,fc='#e3cfa4',ec='#9b8665',lw=.7,zorder=3))
note(a,'mats in rows: all castes side by side, 400 at a sitting',11.5,22,7.2); cols(a,[(x,y) for x in(7.6,15.5) for y in(1.2,22.9)],.22) if 0 else None
room(a,23,13,15,10.5,'Kitchen:\nsmokeless hearths',door=[('w',1,1.6)]); room(a,23,5.5,8,7.5,'Cold store\nand grain',lw=1.8,fs=8.6,door=[('n',1.2,1.3)]); room(a,31,5.5,7,7.5,'Steel plates\nwashed here',lw=1.8,fs=8.2,door=[('n',1.2,1.3)]); room(a,23,0,15,5.5,'Hand washing, 24 taps',lw=1.8,fc='#d6e8ea',door=[('w',1.6,1.6)]); a.plot([3,8],[0,0],color=FL,lw=4,zorder=3); note(a,'way in',5.5,-1.2); a.plot([14,19],[0,0],color=FL,lw=4,zorder=3); note(a,'way out',16.5,-1.2)
# 5 snan kund
a=ax[1,1]; setup(a,44,34,'Sangam Snan Kund, the bathing tank',.9,10)
for i in range(6): a.add_patch(R_((10+i*1.1,6+i*1.1),24-2.2*i,22-2.2*i,fc=['#efe2c8','#e8d9bb','#e0cfae','#d8e0d4','#bfd9da',WT][i],ec='#7a6a4f',lw=.9,zorder=2+i*.1))
note(a,'1.1 m deep at most',22,17); room(a,0,5,8,11,'Women:\nchange\nand wash',lw=2,door=[('e',8.6,1.3)]); room(a,0,18,8,11,'Families,\nhelpers',lw=2,door=[('e',8.6,1.3)]); room(a,36,5,8,11,'Men:\nchange\nand wash',lw=2,door=[('w',8.6,1.3)]); room(a,36,18,8,11,'Pump and\nsand filter',lw=2,door=[('w',8.6,1.3)]); a.add_patch(R_((10,30),24,4,fc=CO,ec='#4f7a45',lw=1,zorder=2)); note(a,'reed bed: water goes round again',22,32); room(a,18,3.2,8,2,'lifeguard',lw=1.4,fs=8); [tree(a,x,y,1.7) for x,y in((2,2),(42,2),(2,32),(42,32))]
# 6 camp block
a=ax[1,2]; setup(a,60,80,'Camp block for 500 people',1.98,20); a.add_patch(R_((0,0),60,80,fc='#efe4cd',ec=INK,lw=1.2,zorder=1))
for j in range(5):
    for x in(3,33): a.add_patch(R_((x,18+j*9.6),24,7.2,fc='#f7ecd6',ec='#8a5a2b',lw=1.1,zorder=2)); [a.plot([x+u,x+u],[18+j*9.6,25.2+j*9.6],color='#c9a877',lw=.5,zorder=2.1) for u in range(4,24,4)]
note(a,'ten shade halls, 50 people each',30,68.6,9); room(a,3,71,24,6,'Water, 15 taps',lw=1.6,fc='#d6e8ea'); room(a,33,71,24,6,'Plates and food',lw=1.6); room(a,3,8,24,7,'Women, 14 toilets',lw=1.6); room(a,33,8,13,7,'Men, 8',lw=1.6); room(a,46,8,11,7,'Family, 3',lw=1.6,fs=8.6); a.add_patch(R_((3,1),54,4.5,fc=CO,ec='#4f7a45',lw=1,zorder=2)); note(a,'washing water to a planted bed',30,3.2,9); note(a,'fire lane',30,42,8.6,rotation=90)
f.suptitle('Building layouts',x=.012,y=.99,ha='left',fontsize=18); f.savefig('hg/doc/fig/plans.png',dpi=280)
# camp master plan
from shapely.geometry import Polygon,LineString,box,Point; from shapely import affinity as af; import shapely
RD=LineString([(755360,2819380),(754401,2819674),(754253,2819683),(753820,2819536),(753078,2819912),(752986,2820034),(752800,2820830),(753072,2821056),(753383,2821147),(753669,2821350),(753564,2821634),(753779,2821796),(754087,2821909),(754121,2822158),(754493,2822216),(754748,2822404),(755078,2822835),(755160,2823120)]); SH=RD.length; print('shuttle',SH); FT=LineString([(755160,2823120),(755229,2823254),(755107,2823439),(754662,2823326),(754368,2823445),(754308,2823568),(753758,2823921),(753703,2824351),(753474,2824439),(753303,2824352),(753085,2824300),(752930,2824240)]); print('walk',FT.length)
K=1000.; C=Polygon([(x*K,y*K) for x,y in((754.95,2819.62),(755.9,2819.36),(756.62,2819.62),(756.72,2820.1),(756.45,2820.5),(755.55,2820.28),(754.98,2819.98))]); f=plt.figure(figsize=(16.5,10.6)); a=f.add_axes([.012,.012,.976,.93]); a.set_xlim(754850,756860); a.set_ylim(2819270,2820560); a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([]); a.set_facecolor('#f3ead8')
import cv2; S=np.load('hg/hr/sr.npy',mmap_mode='r'); im=np.stack([S[i][(2834000-2820560)//5:(2834000-2819270)//5,(754850-745000)//5:(756860-745000)//5] for i in(0,1,2)],-1).astype('f4'); im=np.clip(im/np.percentile(im,99),0,1); g=im.mean(-1,keepdims=True); im=np.clip((im*.5+g*.5)*np.array([1.03,.99,.92])*.45+.52,0,1); a.imshow(im,extent=(754850,756860,2819270,2820560),interpolation='bicubic',zorder=0)
def poly(g,fc,ec,lw=.8,z=2,**k): [a.add_patch(MP(np.array(h.exterior.coords),fc=fc,ec=ec,lw=lw,zorder=z,**k)) for h in getattr(g,'geoms',[g]) if h.geom_type=='Polygon' and not h.is_empty]
an=-15; o=(755800,2819900); rt=lambda g:af.rotate(g,an,origin=o); road=LineString([(754700,2819582),(756263,2819103)]).parallel_offset(0); road=LineString([(754401,2819674),(756225,2819114)]); poly(C.buffer(18),'#efe1c4','#8a5a2b',1.6,1.5); main=rt(box(754700,2819880,757000,2819920)); cross=[rt(box(x,2819000,x+22,2821000)) for x in(755330,755760,756190)]; serve=rt(box(756640,2818900,756680,2821000))
ways=shapely.union_all([main]+cross).intersection(C); poly(ways,'#fbf3e0','#b79b6a',.7,2)
sq=rt(box(755782-110,2819900-85,755782+110,2819900+85)); gr=[rt(box(x,y,x+60,y+80)) for x in np.arange(754800,756900,70) for y in np.arange(2819330,2820700,92)]; blk=[b for b in gr if C.buffer(-8).contains(b) and not b.buffer(2).intersects(ways) and not b.buffer(8).intersects(sq) and not b.intersects(road.buffer(60))]; print('blocks that fit',len(blk)); blk=sorted(blk,key=lambda b:b.centroid.distance(sq.centroid)); N_=130; use=blk[:N_]; rest=blk[N_:]; print('used',len(use))
free=C.buffer(-14).difference(shapely.union_all([b.buffer(7) for b in use]+[ways.buffer(5),sq.buffer(10),road.buffer(45)])); ct=[]
for x in np.arange(754900,756800,6):
    for y in np.arange(2819400,2820600,6):
        g=rt(box(x,y,x+46,y+46))
        if free.contains(g) and all(not g.intersects(h.buffer(9)) for h in ct): ct.append(g)
ct.sort(key=lambda g:g.centroid.x); print('courts that fit',len(ct))
near=lambda p,n,S: sorted(S,key=lambda g:g.centroid.distance(Point(p)))[:n]
RM=near((756330,2820420),10,ct); SV=near((756420,2819700),6,[g for g in ct if g not in RM])
def court(g,fc,ec,rf):
    poly(g,fc,ec,.9,4); u=af.rotate(g,-an,origin=o).bounds; poly(rt(box(u[0]+8,u[1]+8,u[2]-8,u[3]-8)),'#f5ead0',ec,.7,4.1)
    for k in range(1,6): [a.plot(*rt(LineString(l)).xy,color=ec,lw=.45,zorder=4.2) for l in (((u[0]+k*7.67,u[1]),(u[0]+k*7.67,u[1]+8)),((u[0]+k*7.67,u[3]-8),(u[0]+k*7.67,u[3])),((u[0],u[1]+k*7.67),(u[0]+8,u[1]+k*7.67)),((u[2]-8,u[1]+k*7.67),(u[2],u[1]+k*7.67)))]
    p=g.centroid
    for dx,dy in((-6,-5),(6,4),(-3,7)): a.add_patch(Circle((p.x+dx,p.y+dy),4.2,fc='#7fa066',ec='#3f5a33',lw=.4,zorder=4.3))
[court(g,'#b86a6f','#5a1d2c',0) for g in RM]; [court(g,'#8a86ab','#2f2c52',0) for g in SV]; print('rooms',len(RM),'sevak',len(SV),[round(g.centroid.x-756000) for g in SV])
SE=use[:4]
for b in use:
    poly(b,'#f7ecd6','#8a5a2b',.9,3); c=af.rotate(b,-an,origin=o); x0,y0,x1,y1=c.bounds
    for j in range(5):
        for x in(x0+3,x0+33): poly(rt(box(x,y0+18+j*9.6,x+24,y0+25.2+j*9.6)),'#b5433a' if b in SE else '#e3a25b','#8a4f1c',.35,4)
    poly(rt(box(x0+3,y0+8,x1-3,y0+15)),'#8fb6c4','#3f6f80',.35,4); poly(rt(box(x0+3,y0+1,x1-3,y0+5.5)),'#9dbb84','#4f7a45',.35,4); poly(rt(box(x0+3,y0+71,x1-3,y0+77)),'#f3e3b8','#8a5a2b',.35,4)
[poly(b,'none','#8a5a2b',.7,3,ls=(0,(4,3))) for b in rest]
poly(sq,'#fdf5e2','#8a5a2b',1.2,3.5); [poly(rt(box(755782-90+u*48,2819900-62,755782-90+u*48+36,2819900-38)),'#c95b3a','#5a1d0c',.9,4.5) for u in range(4)]; poly(rt(box(755782-60,2819900+15,755782+60,2819900+65)),'#d98e4a','#3a1d0c',1,4.5)
stop=rt(box(755290,2819455,755520,2819535)).intersection(C.buffer(18)); stop=Polygon([(755235,2819490),(755470,2819418),(755490,2819478),(755255,2819552)]); poly(stop,'#dfe4ea','#3d5f8f',1.3,4); [poly(af.rotate(box(755262+i*42,2819492-i*12.9,755262+i*42+30,2819500-i*12.9),-17),'#3d5f8f','#1b2a5c',.5,5) for i in range(5)]
pk=Polygon([(755900,2819232+60),(756240,2819290-90+100),(756330,2819440),(756000,2819370)]); 
a.plot(*road.xy,color='#6f6b64',lw=7,zorder=2.5); a.plot(*road.xy,color='#fffdf6',lw=5,zorder=2.6)
bel=C.buffer(18).difference(C.buffer(-4)); n=0
while n<520:
    x,y=rng.uniform(754900,756800),rng.uniform(2819300,2820540); p=Point(x,y)
    if bel.contains(p) and not ways.buffer(6).contains(p) and not road.buffer(18).contains(p) and not stop.buffer(6).contains(p): r=rng.uniform(4,7.5); a.add_patch(Circle((x+2,y-2),r,fc='#3a2e20',alpha=.25,lw=0,zorder=5)); a.add_patch(Circle((x,y),r,fc=rng.choice(['#6f9158','#5f844e','#85a066']),ec='#3f5a33',lw=.4,zorder=5.1)); n+=1
def lb(s,x,y,tx,ty,**k): a.annotate(s,(x,y),(tx,ty),ha='center',va='center',fontsize=12.5,zorder=9,arrowprops=dict(arrowstyle='-',color='#1c1c1c',lw=.9),bbox=dict(fc='#fffdf5',ec='none',pad=2.5,alpha=.9))
lb('Mela square: bhandara, health post,\nlost children, temple dress store',755800,2819960,755690,2820445); lb('Four halls with walls and roofs,\nused all winter',*np.array(SE[-1].centroid.coords[0]),755250,2820420); lb('Family rooms, ten courts of 30',*np.array(RM[3].centroid.coords[0]),756020,2820500); lb('Sevak Nagar, homes\nfor the staff',*np.array(SV[0].centroid.coords[0]),756690,2819540); lb('Shuttle stop to the temple valley, '+f'{SH/1000:.1f}'+' km by road',755360,2819490,755420,2819320); lb('One block: 500 people, water,\n25 toilets, planted bed',755100,2819700,755000,2820110); lb('Jand and kikar windbreak',756350,2819485,756560,2819390); 
a.text(754990,2819530,'road from Aghor',rotation=-17,fontsize=10.5,style='italic',zorder=8,bbox=dict(fc='#f6efdd',ec='none',pad=1,alpha=.7)); a.plot([754900,755100],[2819305]*2,color='#1c1c1c',lw=2,zorder=9); a.text(755000,2819313,'200 m',ha='center',va='bottom',fontsize=11,zorder=9); a.annotate('',(756800,2820540),(756800,2820480),arrowprops=dict(arrowstyle='-|>',color='#1c1c1c',lw=1.6),zorder=9); a.text(756800,2820462,'N',ha='center',fontsize=13,zorder=9); f.text(.012,.962,'Yatri Nagar, the camp',fontsize=18); f.savefig('hg/doc/fig/camp.png',dpi=280)
for n in('plans','camp'): q=Image.open(f'hg/doc/fig/{n}.png').convert('RGB'); q.save(f'hg/doc/fig/{n}.jpg',quality=90); q.resize((2000,int(2000*q.height/q.width)),Image.LANCZOS).save(f'hg/tmp/{n}.png')
