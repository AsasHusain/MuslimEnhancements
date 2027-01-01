# the cave: front view, plan and section. Form from one open photograph and written accounts. Sizes judged from standing people.
import numpy as np,glob,cv2,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib import font_manager as fm; from matplotlib.patches import Rectangle as R_,Polygon as MP,Circle,Ellipse,FancyArrowPatch,PathPatch; from matplotlib.path import Path; from PIL import Image; import shapely; from shapely.geometry import Polygon,LineString,Point
[fm.fontManager.addfont(f) for f in glob.glob('jl/fonts/*.ttf')]; plt.rcParams.update({'font.family':'STIX Two Text','font.size':10}); rng=np.random.default_rng(11)
INK='#2b2018'; ROCK='#c9ae8a'; DK='#2e2118'; TL='#efe2c8'; RED='#b3261e'; BLU='#2c5f86'; GRN='#2c6b3c'
def rough(P,a=.16,n=.12,k=3):
    L=LineString(P); p=np.array([L.interpolate(t).coords[0] for t in np.arange(0,L.length,n)]+[P[-1]]); q=rng.standard_normal(p.shape); q=cv2.GaussianBlur(q.reshape(1,-1,2),(0,0),k)[0]; q2=cv2.GaussianBlur(rng.standard_normal(p.shape).reshape(1,-1,2),(0,0),1)[0]; q=q/q.std()*a+q2/q2.std()*a*.3; w=np.minimum(1,np.minimum(np.arange(len(p)),np.arange(len(p))[::-1])/6)[:,None]; return p+q*w
def spline(P,n=24):
    P=np.array(P,float); Q=np.vstack([P[0],P,P[-1]]); o=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return [tuple(x) for x in np.vstack(o+[P[-1:]])]
def tex(a,g,n,c='#8a6c48',L=(.3,1.1),ang=8,z=1.5,al=.5,lw=.5):
    shapely.prepare(g); x0,y0,x1,y1=g.bounds; i=0
    for _ in range(n*6):
        if i>=n: break
        x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
        if not g.contains(Point(x,y)): continue
        l=rng.uniform(*L); th=np.deg2rad(rng.normal(ang,7)); s=LineString(rough([(x-l/2*np.cos(th),y-l/2*np.sin(th)),(x+l/2*np.cos(th),y+l/2*np.sin(th))],.02,.06,2)).intersection(g); i+=1
        for h in getattr(s,'geoms',[s]):
            if h.geom_type=='LineString' and not h.is_empty: a.plot(*np.array(h.coords).T,color=c,lw=lw*rng.uniform(.5,1.4),alpha=al*rng.uniform(.5,1),zorder=z,solid_capstyle='round')
def man(a,x,y,h=1.68,c='#6b5b49',w=1,z=8):
    s=h/1.7; a.add_patch(Circle((x,y+1.57*s),.115*s,fc=c,ec='none',zorder=z)); a.add_patch(MP([(x-.21*s,y+1.38*s),(x+.21*s,y+1.38*s),(x+.24*s,y+.8*s),(x+.15*s,y+.72*s),(x+.13*s,y),(x+.02*s,y),(x,y+.62*s),(x-.02*s,y),(x-.13*s,y),(x-.15*s,y+.72*s),(x-.24*s,y+.8*s)],fc=c,ec='none',zorder=z))
def lab(a,s,x,y,tx,ty,ha='center',c=INK): a.annotate(s,(x,y),(tx,ty),ha=ha,va='center',fontsize=10.2,color=c,zorder=12,linespacing=1.15,arrowprops=dict(arrowstyle='-',color='#1c1c1c',lw=.7,shrinkA=2,shrinkB=0),bbox=dict(fc='#fffdf6',ec='none',pad=1.6,alpha=.92))
def bar(a,x,y,l): a.plot([x,x+l],[y,y],color=INK,lw=1.8,zorder=12); [a.plot([x+u]*2,[y,y+.14],color=INK,lw=1.1,zorder=12) for u in(0,l/2,l)]; a.text(x+l+.25,y,f'{l} m',va='center',fontsize=10,zorder=12)
def deva(a,x,y,s=1): # the two dressed stones
    for dx in(-.3,.3):
        a.add_patch(MP(np.array(spline([(x+dx-.3*s,y),(x+dx-.3*s,y+.34*s),(x+dx-.17*s,y+.62*s),(x+dx,y+.7*s),(x+dx+.17*s,y+.62*s),(x+dx+.3*s,y+.34*s),(x+dx+.3*s,y)],8)),fc='#b3201a',ec='#5a0f0a',lw=.8,zorder=7)); a.add_patch(Ellipse((x+dx,y+.44*s),.34*s,.36*s,fc='#e0702a',ec='#7a2a0c',lw=.7,zorder=7.1)); a.plot([x+dx-.2*s,x+dx,x+dx+.2*s],[y+.6*s,y+.665*s,y+.6*s],color='#e8c050',lw=1.5,zorder=7.2)
f=plt.figure(figsize=(16.5,13.6)); f.text(.014,.984,'The cave of the Mother',fontsize=20,va='top'); f.text(.986,.974,'Shape and sizes judged from one photograph and written accounts. To be surveyed.',fontsize=10.5,style='italic',ha='right',va='center'); 
def ax(r,x0,x1,y0,y1,t): a=f.add_axes(r); a.set_xlim(x0,x1); a.set_ylim(y0,y1); a.set_aspect('equal',anchor='NW'); a.axis('off'); a.text(x0,y1+.12*(y1-y0)/9,t,fontsize=14,va='bottom'); return a
# ---- front view
a=ax([.014,.5,.972,.425],-12.6,13.0,-.9,8.6,'From the front')
cl=Polygon([(-12.6,-.05),(13,-.05),(13,8.6),(-12.6,8.6)]); a.add_patch(R_((-12.6,-.05),25.6,8.65,fc=ROCK,ec='none',zorder=1))
mouth=rough(spline([(-7.4,0),(-7.7,1.7),(-7.0,3.5),(-5.1,4.9),(-2.6,5.75),(.4,5.5),(2.9,5.95),(5.4,4.9),(7.3,3.7),(7.9,1.9),(7.5,0)]),.1,.08,5); M=Polygon(mouth).buffer(0); tex(a,cl.difference(M.buffer(.05)),1800,ang=7,L=(.3,1.6))
yy,xx=np.mgrid[0:6.4:400j,-8.2:8.2:900j]; D=np.clip((6.2-yy)/6.2*.6+.35-.02*np.abs(xx)**1.1,0,1); N_=cv2.GaussianBlur(rng.standard_normal(D.shape),(0,0),14); N_/=N_.std(); N2=cv2.GaussianBlur(rng.standard_normal(D.shape),(0,0),sigmaX=26,sigmaY=3); N2/=N2.std(); V=np.clip(.33+.30*(1-D)+.05*N_+.05*N2+.16*np.clip(-(xx+1)/7,0,1),.1,.85)[...,None]; im=np.array([.19,.13,.09])+(np.array([.86,.73,.55])-np.array([.19,.13,.09]))*V
I=a.imshow(im,extent=(-8.2,8.2,0,6.4),origin='lower',zorder=1.6,interpolation='bilinear'); I.set_clip_path(PathPatch(Path(mouth),transform=a.transData)); a.plot(*mouth.T,color='#3a2818',lw=1.9,zorder=2)
for s_ in(.4,.9): q=np.array(M.buffer(s_).exterior.coords); q=q[q[:,1]>.1]; a.plot(*rough([tuple(x) for x in q[::3]],.05,.1,4).T,color='#7a5c3c',lw=.55,alpha=.7,zorder=1.55)
tex(a,M.buffer(-.15),260,c='#f0dcb8',L=(.3,1.4),ang=10,z=1.7,al=.28)
# platform face, doors, steps
a.add_patch(R_((-7.0,0),14,1.12,fc=TL,ec=INK,lw=1.3,zorder=4)); a.add_patch(R_((-7.05,1.06),14.1,.12,fc='#fbf4e4',ec=INK,lw=.8,zorder=4.5))
for r in range(4):
    for i in range(47):
        x=-7+i*.3; 
        if x<6.85: a.add_patch(R_((x,.02+r*.26),min(.3,6.98-x),.26,fc='#c99a5b' if (i*2+r)%5==0 else 'none',ec='#cdbb98',lw=.3,alpha=.75,zorder=4.1))
for x,c in((-5.6,RED),(4.4,BLU)):
    a.add_patch(R_((x,0),.95,.86,fc=DK,ec='#1f5a50',lw=3,zorder=5))
for i in range(4): a.add_patch(R_((-1.55+.0*i,0),3.1,1.12-i*.28,fc=['#f7eeda','#efe2c8','#e6d6b6','#dcc9a4'][i],ec=INK,lw=.9,zorder=5+i*.1))
deva(a,-.1,1.68,1.0); a.add_patch(R_((-1.3,1.18),2.5,.5,fc='#d8c3a0',ec=INK,lw=.9,zorder=6.5)); a.text(-.05,1.43,'mud and lime',fontsize=7.6,ha='center',va='center',style='italic',zorder=7)
a.plot([-3.3,-3.3],[1.18,4.5],color='#5a3a22',lw=1.7,zorder=6.6); a.add_patch(MP([(-3.3,4.5),(-1.9,4.05),(-3.3,3.6)],fc='#e0661f',ec='#8a3a0c',lw=.7,zorder=6.6))
for x,h in((-4.6,1.6),(1.9,1.68),(2.6,1.55),(5.6,1.7)): man(a,x,1.18,h,'#5d4c3d')
for x,h in((-8.5,1.66),(8.6,1.7),(9.3,1.2)): man(a,x,0,h,'#5d4c3d')
a.add_patch(R_((-12.6,-.9),25.6,.88,fc='#e9dcc1',ec='none',zorder=3)); a.plot([-12.6,13],[-.03,-.03],color=INK,lw=1.2,zorder=4.2); [a.plot([x,x+.03],[-.05,-.9],color='#bfae8d',lw=.5,zorder=3.1) for x in np.arange(-12.6,13,.9)]
lab(a,'Crawl in, low door',-5.1,.5,-9.3,2.6,c=RED); lab(a,'Crawl out, low door',4.9,.5,9.3,2.9,c=BLU); lab(a,'The Mother: stone, sindoor\nand red cloth. Left as she is',.15,2.1,3.1,4.55); lab(a,'Tile comes off if the priests\nagree and the old face is sound',-6.3,.95,-9.9,5.0); lab(a,'Natural rock lip. No roof,\nno gate, no paint',.3,5.6,7.9,7.5); lab(a,'Steps to the floor above,\nfor those who walk past',-1.2,.9,-5.6,7.5); bar(a,-12.2,-.55,4)
# ---- plan
a=ax([.014,.018,.49,.45],-10.2,11,-8.4,8.6,'From above'); a.add_patch(R_((-10.2,-8.4),21.2,17,fc=ROCK,ec='none',zorder=1))
fr=rough(spline([(-10.2,-1.1),(-8.6,-.5),(-7.5,.2)]),.07,.08,4); bk=rough(spline([(-7.5,.2),(-7.9,1.7),(-7.1,3.5),(-5.3,4.5),(-3.1,5.9),(-.6,6.5),(1.9,6.2),(3.6,5.1),(5.7,4.5),(7.3,3.1),(7.9,1.3),(7.5,.1)]),.12,.08,5); fl=rough(spline([(7.5,.1),(8.9,-.4),(11,-1.3)]),.07,.08,4)
yard=Polygon(list(map(tuple,np.vstack([fr,[[-7.5,.2],[7.5,.1]],fl])))+[(11,-8.4),(-10.2,-8.4)]).buffer(0); cav=Polygon(np.vstack([bk,[[-7.5,.2]]])).buffer(0); tex(a,Polygon([(-10.2,-8.4),(11,-8.4),(11,8.6),(-10.2,8.6)]).difference(yard.union(cav).buffer(.05)),1000,ang=7)
def py(g,fc,ec='none',lw=1,z=2,**k): [a.add_patch(MP(np.array(h.exterior.coords),fc=fc,ec=ec,lw=lw,zorder=z,**k)) for h in getattr(g,'geoms',[g]) if h.geom_type=='Polygon']
py(yard,'#efe2c8'); py(cav,'#dcc8a4'); [a.plot(*q.T,color='#3a2818',lw=2.1,zorder=6) for q in(fr,bk,fl)]
for d,al in((.25,.3),(.6,.18),(1.0,.1)): py(cav.difference(cav.buffer(-d)),DK,z=2.3,alpha=al)
pf=cav.intersection(shapely.box(-7,.3,7,7)); py(pf,'none',INK,1.2,2.6); a.plot([-7,7],[.3,.3],color=INK,lw=2,zorder=3)
for i in range(4): a.add_patch(R_((-1.55,-1.0+i*.32),3.1,.33,fc=['#dcc9a4','#e6d6b6','#efe2c8','#f7eeda'][i],ec=INK,lw=.9,zorder=4))
U=LineString(spline([(-5.1,-.1),(-5.1,1.5),(-4.5,2.9),(-2.8,4.15),(-.1,4.55),(2.3,4.1),(3.9,2.95),(4.6,1.5),(4.9,-.1)])); Ub=U.buffer(.5,cap_style=2); py(Ub,'#5b4634',INK,1.1,4.2,alpha=.8); [a.plot(*np.array(h.exterior.coords).T,color='#f6e7c8',lw=.9,ls=(0,(4,3)),zorder=4.3) for h in [Ub]]
for t in np.arange(.9,U.length-.9,1.35): p,q=U.interpolate(t),U.interpolate(t+.7); a.annotate('',(q.x,q.y),(p.x,p.y),arrowprops=dict(arrowstyle='-|>,head_width=.22,head_length=.4',color='#f3c14b',lw=1.3,shrinkA=0,shrinkB=0),zorder=5)
a.add_patch(R_((-1.35,2.05),2.5,1.3,fc='#d8c3a0',ec=INK,lw=1.1,zorder=4.5)); [a.add_patch(Ellipse((-.1+d,2.7),.5,.42,fc='#e0702a',ec='#7a1510',lw=2,zorder=5)) for d in(-.32,.32)]
for p0,p1,c in(((2.4,-.5),(1.3,1.35),'#4a3a2a'),): pass
W_=np.array(spline([(0,-2.1),(0,.5),(.9,1.25),(2.4,1.35),(5.9,1.2),(6.4,.3),(6.5,-1.2)])); a.plot(*W_.T,color=GRN,lw=1.7,zorder=5); a.annotate('',W_[-1],W_[-4],arrowprops=dict(arrowstyle='-|>',color=GRN,lw=1.7),zorder=5); a.add_patch(R_((5.75,-2.2),1.4,2.5,fc='#dcead6',ec=GRN,lw=1.1,zorder=3.6)); [a.plot([5.75,7.15],[y,y],color=GRN,lw=.5,zorder=3.7) for y in np.arange(-2,.3,.3)]
dr=np.array(rough(spline([(-7.6,-.6),(-5,-1.15),(-1.5,-1.45),(2,-1.3),(5.2,-1.0),(7.6,-.5)]),.06,.08,4)); a.plot(*dr.T,color='#3f7d92',lw=1.3,ls=(0,(1.5,2)),zorder=5)
for i in range(4): a.add_patch(R_((-6.2,-4.3-i*1.05),12.4,.82,fc='#f8efdc',ec='#9b8665',lw=.9,zorder=3))
for i in range(4):
    for x in np.arange(-5.8,6,.62):
        if rng.random()<.8: a.add_patch(Circle((x+rng.normal(0,.06),-3.9-i*1.05+rng.normal(0,.05)),.17,fc=rng.choice(['#b3261e','#d98e4a','#7a5a8a','#3f6f80','#5c5346','#c7a24a']),ec='none',alpha=.8,zorder=3.5))
a.annotate('',(-5.1,-.15),(-5.1,-2.9),arrowprops=dict(arrowstyle='-|>',color=RED,lw=2),zorder=6); a.annotate('',(4.9,-2.9),(4.9,-.15),arrowprops=dict(arrowstyle='-|>',color=BLU,lw=2),zorder=6); wl=(8.9,-3.1); a.add_patch(Circle(wl,.62,fc='#e6d6b6',ec=INK,lw=1.4,zorder=5)); a.add_patch(Circle(wl,.4,fc='#3f7d92',ec=INK,lw=.8,zorder=5.1))
lab(a,'The Mother',-.1,3.0,-.1,7.5); lab(a,'Passage under the floor,\nhands and knees',-4.1,3.35,-7.3,7.3); lab(a,'Way past for those\nwho cannot crawl',3.6,1.3,7.6,6.6,c=GRN); lab(a,'In',-5.1,-2.6,-6.6,-2.6,c=RED); lab(a,'Out',4.9,-2.6,3.6,-2.6,c=BLU); lab(a,'Ramp',6.5,-1.9,7.7,-4.9 if 0 else -1.0,ha='left',c=GRN); lab(a,'Edge of the rock above',-3.2,-1.3,-3.0,-2.7); lab(a,'Well, place to be found',8.9,-3.5,8.4,-4.7); a.text(0,-8.05,'four of the five broad steps of the forecourt: sit and see her from here',ha='center',fontsize=9.6,style='italic',zorder=8); bar(a,-9.8,-7.75 if 0 else 8.1,4)
# ---- section
a=ax([.517,.018,.47,.45],-7.4,12.4,-4.2,12.2,'Cut through the middle')
roof=rough(spline([(-4.1,12.2),(-3.5,10.2),(-2.2,8.3),(-1.5,6.6),(-1.55,5.75),(-.3,5.35),(1.6,5.0),(3.4,4.3),(5.2,3.3),(6.3,2.3),(6.7,1.18)]),.1,.08,5); gr=rough([(12.4,-4.2),(-7.4,-4.2)],.0,.5,2)
rk=Polygon(list(map(tuple,roof))+[(6.7,0),(.3,0),(.3,-.35),(-7.4,-1.7),(-7.4,-4.2),(12.4,-4.2),(12.4,12.2)]).buffer(0); a.add_patch(MP(np.array(rk.exterior.coords),fc=ROCK,ec='none',zorder=1)); tex(a,rk.buffer(-.05),1700,ang=-9,L=(.4,1.8)); a.plot(*roof.T,color='#3a2818',lw=2.1,zorder=3)
a.add_patch(R_((.3,0),6.45,1.12,fc='#d9c29b',ec=INK,lw=1.2,zorder=3)); a.add_patch(R_((.24,1.06),6.35,.12,fc='#fbf4e4',ec=INK,lw=.8,zorder=3.2)); a.add_patch(R_((4.9,.06),1.0,.86,fc=DK,ec='#1f1610',lw=1.4,zorder=3.5)); a.add_patch(MP([(5.02,.3),(5.2,.55),(5.5,.6),(5.68,.5),(5.78,.42),(5.72,.3),(5.6,.3),(5.56,.08),(5.48,.08),(5.44,.3),(5.26,.3),(5.22,.08),(5.14,.08)],fc='#c9a877',ec='none',zorder=3.6))
for i in range(4): a.add_patch(R_((-1.0+i*.32,0),1.3-i*.32,.28*(i+1),fc='#efe2c8',ec=INK,lw=.9,zorder=3.3))
a.add_patch(R_((2.05,1.18),1.3,.5,fc='#d8c3a0',ec=INK,lw=1,zorder=4)); a.add_patch(MP(np.array(spline([(2.35,1.68),(2.37,2.05),(2.5,2.3),(2.7,2.38),(2.9,2.3),(3.03,2.05),(3.05,1.68)],8)),fc='#b3201a',ec='#5a0f0a',lw=.9,zorder=4.5)); a.add_patch(Ellipse((2.52,2.12),.2,.34,fc='#e0702a',ec='#7a2a0c',lw=.6,zorder=4.6)); man(a,4.35,1.18,1.66,'#5d4c3d')
# court steps, fall to the stream
a.add_patch(MP([(.3,-.0),(-1.0,0),(-1.9,0),(-1.9,-.28),(-3.0,-.28),(-3.0,-.56),(-4.05,-.56),(-4.05,-.84),(-5.1,-.84),(-5.1,-1.12),(-6.15,-1.12),(-6.15,-1.4),(-7.4,-1.4),(-7.4,-1.8),(.3,-.5)],fc='#efe2c8',ec=INK,lw=1,zorder=2.5))
for i,x in enumerate((-2.5,-3.55,-4.6,-5.65)): y=-.28*(i+1); a.add_patch(Circle((x,y+.8),.115,fc='#6b5b49',ec='none',zorder=5)); a.add_patch(MP([(x-.18,y),(x-.2,y+.64),(x+.14,y+.66),(x+.2,y+.24),(x+.42,y+.2),(x+.42,y)],fc='#6b5b49',ec='none',zorder=5)); a.plot([x+.14,2.35],[y+.82,2.05],color='#c9a23c',lw=.7,ls=(0,(4,3)),zorder=2.9)
a.plot([-1.52]*2,[0,5.7],color='#3f7d92',lw=1.1,ls=(0,(1.5,2)),zorder=2.8)
lab(a,'Passage, about a\nmetre high',5.4,.15,8.6,-1.5); lab(a,'The Mother',2.95,2.15,8.3,4.4); lab(a,'Rain falls clear of\nthe floor here',-1.52,3.9,-5.1,4.6); lab(a,'Seated pilgrims see her\nover the heads in front',-4.5,-.05,-4.7,2.4); lab(a,'Cliff, rising far above this drawing',-2.6,8.9,-3.9 if 0 else 5.2,10.8); lab(a,'Stream this way, lower down',-7.3,-1.9,-4.4,-3.3); bar(a,6.8,-3.7,4)
f.savefig('hg/doc/fig/cave.png',dpi=240); q=Image.open('hg/doc/fig/cave.png').convert('RGB'); q.save('hg/doc/fig/cave.jpg',quality=91); q.resize((2000,int(2000*q.height/q.width)),Image.LANCZOS).save('hg/tmp/cave.png')
