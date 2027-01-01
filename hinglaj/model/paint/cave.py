# the cave, painted. Same measured drawing as before; rock in folded layers, lamps, pilgrims in temple dress
import sys; sys.path[:0]=['hg/pt']; import fig as FG,numpy as np,cv2,brush as BR; import time; t0=time.time()
s=open('hg/src/cave.py').read()
RK='''
def nz_(sh,sx,sy,seed): r=np.random.default_rng(seed); q=cv2.GaussianBlur(r.standard_normal(sh).astype('f4'),(0,0),sigmaX=sx,sigmaY=sy); return q/q.std()
def strata(x0,x1,y0,y1,ang,seed,R=44,ox=0,oy=0):
    "folded layers of hard and soft rock with light from the upper left"
    H,W=int((y1-y0)*R),int((x1-x0)*R); yy,xx=np.mgrid[0:H,0:W].astype('f4')/R; X=xx+x0; Y=y1-yy; t=np.radians(ang); v=-X*np.sin(t)+Y*np.cos(t)+.16*np.sin(X*.55+seed)+.07*np.sin(X*1.3)+.07*nz_((H,W),60,24,seed)+.025*nz_((H,W),14,5,seed+1)
    bed=.55*np.sin(v*5.1)+.3*np.sin(v*11.7+1)+.22*np.sin(v*23+2); led=np.maximum(bed,-.25)**1; jt=nz_((H,W),4,26,seed+2); joint=np.clip(np.abs(jt)*3.2,0,1); hgt=led*.5+.18*nz_((H,W),16,8,seed+3)+.09*nz_((H,W),5,3,seed+4)+.12*joint; hgt=cv2.GaussianBlur(hgt,(0,0),1.5)
    gy=cv2.Sobel(hgt,-1,0,1)/8; gx=cv2.Sobel(hgt,-1,1,0)/8; l=np.clip(-(gx*.5+gy*.9)*6.5,-1,1)[...,None]; u=np.clip(.5+.38*np.sin(v*5.1+.6)+.18*nz_((H,W),40,8,seed+5),0,1)[...,None]
    c=np.array([.66,.46,.32])*(1-u)+np.array([.90,.73,.52])*u; rs=np.clip(nz_((H,W),80,18,seed+6),0,1.5)[...,None]; c=c*(1-.22*rs)+np.array([.79,.50,.40])*.22*rs; c=np.where(l>0,c*(1+.3*l)+l*.05,c*(1+.62*l)-l*np.array([.03,.03,.09])); return np.clip(c*(.90+.1*joint[...,None]),0,1)
def rock(a,g,ang,seed,z=1,img=None,**k):
    x0,y0,x1,y1=g.bounds; im=strata(x0,x1,y0,y1,ang,seed) if img is None else img; I=a.imshow(im,extent=(x0,x1,y0,y1),origin='upper',zorder=z,interpolation='bilinear',aspect='equal',**k)
    V=[];Cd=[]
    for h in getattr(g,'geoms',[g]):
        for r in [h.exterior]+list(h.interiors): q=np.array(r.coords); V.append(q); Cd+= [1]+[2]*(len(q)-2)+[79]
    I.set_clip_path(PathPatch(Path(np.vstack(V),Cd),transform=a.transData)); return I
PAL=[('#f3ead6','#b3261e'),('#b02a22','#f0dca8'),('#f5efe2','#c8402c'),('#efe4ca','#d9772e'),('#b8352a','#efe0bd'),('#f4ecd8','#8f1f1c')]; PK=[0]
def man(a,x,y,h=1.68,c=None,w=1,z=8):
    s=h/1.7; f=PK[0]%2; b,t=(PAL[PK[0]%len(PAL)] if f else ('#f4ecda',['#b3261e','#d9772e','#c8402c'][PK[0]%3])); PK[0]+=1; sk=['#8a5a3a','#7a4c30','#9a6a46'][PK[0]%3]; P=lambda p,fc,zz=0: a.add_patch(MP([(x+u*s,y+v*s) for u,v in p],fc=fc,ec='none',zorder=z+zz))
    P([(.05,0),(.55,-.03),(.6,.02),(.2,.06)],'#3a2c3a',-.1)
    if f: P([(-.17,1.36),(.17,1.36),(.2,.95),(.26,.02),(-.26,.02),(-.2,.95)],b); P([(-.17,1.38),(.02,1.38),(.2,.7),(.16,.3),(.02,.72)],t,.1); P([(-.13,1.62),(0,1.72),(.13,1.62),(.17,1.3),(-.17,1.3)],b,.05)
    else: P([(-.2,1.38),(.2,1.38),(.23,.8),(.19,.45),(.16,.04),(.03,.04),(0,.4),(-.03,.04),(-.16,.04),(-.19,.45),(-.23,.8)],b); P([(-.21,1.4),(.03,1.4),(.22,.9),(.2,.78),(-.2,1.2)],t,.1)
    a.add_patch(Ellipse((x+.01*s,y+1.54*s),.19*s,.23*s,fc=sk,ec='none',zorder=z+.15)); P([(-.1,1.58),(-.07,1.67),(.05,1.68),(.1,1.6),(.04,1.63)],'#241a16' if not f else b,.2); P([(.1,.02),(.16,.9),(.24,1.2),(.25,.8),(.2,.02)],'#6b5560' if f else '#b9ab9a',.05) if 0 else None
def diya(a,x,y,z=9,s=1): a.add_patch(Ellipse((x,y),.16*s,.06*s,fc='#8a4a24',ec='none',zorder=z)); a.add_patch(MP([(x-.03*s,y+.02*s),(x+.03*s,y+.02*s),(x,y+.15*s)],fc='#ffe9a0',ec='#f3a93c',lw=.6,zorder=z+.1))
'''
i=s.index("f=plt.figure("); s=s[:i]+RK+s[i:]
# front
s=s.replace("a.add_patch(R_((-12.6,-.05),25.6,8.65,fc=ROCK,ec='none',zorder=1))","rock(a,cl,-7,3)")
s=s.replace("tex(a,cl.difference(M.buffer(.05)),1800,ang=7,L=(.3,1.6))","0")
i=s.index("yy,xx=np.mgrid[0:6.4:400j"); j=s.index("I=a.imshow(im,extent=(-8.2,8.2",i)
s=s[:i]+"""R0=strata(-8.2,8.2,0,6.4,-8,21,R=56)[::-1]; H0,W0=R0.shape[:2]; yy,xx=np.mgrid[0:6.4:H0*1j,-8.2:8.2:W0*1j]; r1=np.hypot((xx+.1)/1.5,yy-2.1); gl=np.exp(-r1/1.15)+.30*np.exp(-((yy-1.3)/.8)**2)*np.exp(-(xx/6.2)**4); eg=np.array(M.exterior.coords); mk=np.zeros((H0,W0),'u1'); cv2.fillPoly(mk,[np.c_[(eg[:,0]+8.2)/16.4*W0,eg[:,1]/6.4*H0].astype('i4')],1); dd=cv2.distanceTransform(mk,cv2.DIST_L2,5)/56; day=np.exp(-dd/.38)*.55+.10*np.clip(1-yy/6,0,1); im=np.clip(R0*(np.array([.17,.13,.17])+gl[...,None]*np.array([1.35,.86,.42])+day[...,None]*np.array([.85,.80,.78]))+gl[...,None]**2*np.array([.42,.21,.05]),0,1)
"""+s[j:]
s=s.replace("a.plot(*mouth.T,color='#3a2818',lw=1.9,zorder=2)","a.plot(*mouth.T,color='#2c1c18',lw=2.6,zorder=2)")
s=s.replace("tex(a,M.buffer(-.15),260,c='#f0dcb8',L=(.3,1.4),ang=10,z=1.7,al=.28)","[diya(a,x,1.2,6.9,1.25) for x in(-6.5,-5.9,-4.1,-2.3,-1.75,1.45,3.2,4.2,5.0,6.3)]; [diya(a,x,1.72,7.3,1.1) for x in(-1.05,-.85,.68,.9)]; [a.add_patch(Ellipse((x,y),.15,.11,fc=c,ec='none',zorder=7.4)) for x,y,c in zip(rng.uniform(-1.1,1.0,26),rng.uniform(1.66,1.76,26),rng.choice(['#f2a52c','#d9402c','#f7d55a','#e87a24'],26))]")
s=s.replace("fc='#e9dcc1',ec='none',zorder=3))","fc='#d9bd93',ec='none',zorder=3))")
s=s.replace("for x,h in((-4.6,1.6),(1.9,1.68),(2.6,1.55),(5.6,1.7))","for x,h in((-6.3,1.58),(-4.6,1.62),(-2.5,1.55),(1.9,1.68),(2.6,1.55),(5.6,1.7))").replace("for x,h in((-8.5,1.66),(8.6,1.7),(9.3,1.2))","for x,h in((-11.2,1.66),(-10.5,1.58),(-8.5,1.66),(8.6,1.7),(9.3,1.2),(10.9,1.64),(11.5,1.7))")
s=s.replace("fc='#c99a5b' if (i*2+r)%5==0 else 'none',ec='#cdbb98',lw=.3,alpha=.75","fc='#c08a50' if (i*2+r)%5==0 else '#ead9b6',ec='#b79f78',lw=.5,alpha=.9")
# from above
s=s.replace("a.add_patch(R_((-10.2,-8.4),21.2,17,fc=ROCK,ec='none',zorder=1))","rock(a,shapely.box(-10.2,-8.4,11,8.6),-9,8)")
import re
s=re.sub(r"tex\(a,Polygon\(\[\(-10\.2,-8\.4\).*?,ang=7\)","0",s)
s=s.replace("py(yard,'#efe2c8'); py(cav,'#dcc8a4')","rock(a,yard,-2,31,z=2,img=np.clip(strata(*[yard.bounds[q] for q in(0,2,1,3)],-2,31)*.18+np.array([.76,.63,.46]),0,1)); py(cav,'#dca877')")
s=s.replace("py(Ub,'#5b4634',INK,1.1,4.2,alpha=.8)","py(Ub,'#3d2a26',INK,1.1,4.2,alpha=.9)").replace("[a.add_patch(Ellipse((-.1+d,2.7)","[a.add_patch(Circle((-.1,2.7),rr_,fc='#f4b24a',ec='none',alpha=.10,zorder=4.4)) for rr_ in np.linspace(.6,2.4,9)]; [a.add_patch(Ellipse((-.1+d,2.7)")
s=s.replace("a.add_patch(Circle((x+rng.normal(0,.06),-3.9-i*1.05+rng.normal(0,.05)),.17,fc=rng.choice(['#b3261e','#d98e4a','#7a5a8a','#3f6f80','#5c5346','#c7a24a']),ec='none',alpha=.8,zorder=3.5))","sit(a,x+rng.normal(0,.06),-3.9-i*1.05+rng.normal(0,.05))")
s=s.replace("PAL=[","def sit(a,x,y): c=rng.choice(['#f4ecd8','#b3261e','#f2e6cc','#c8402c','#efe0bd','#d9772e']); a.add_patch(Ellipse((x+.07,y-.09),.5,.34,fc='#5a4238',ec='none',alpha=.55,zorder=3.4)); a.add_patch(Ellipse((x,y),.46,.32,fc=c,ec='#6a3a28',lw=.35,zorder=3.5)); a.add_patch(Circle((x,y+.05),.105,fc=rng.choice(['#2c1e1a','#3a2620',c]),ec='none',zorder=3.6))\nPAL=[",1)
# section
s=s.replace("a.add_patch(MP(np.array(rk.exterior.coords),fc=ROCK,ec='none',zorder=1)); tex(a,rk.buffer(-.05),1700,ang=-9,L=(.4,1.8))","SK=np.linspace(0,1,300)[:,None,None]; a.imshow(np.array([.62,.74,.84])*(1-SK)+np.array([.98,.90,.76])*SK+np.zeros((300,4,3)),extent=(-7.4,12.4,-4.2,12.2),zorder=.5); iv=Polygon([(-1.5,6.2),(7,6.2),(7,0),(.3,0),(-.6,2.6)]); rock(a,iv,-4,44,z=.9,img=strata(-1.5,7,0,6.2,-4,44)*np.array([.40,.31,.33])); rock(a,rk,9,15); gq=np.exp(-np.hypot(*np.meshgrid((np.linspace(-7.4,12.4,500)-2.7)/1.3,np.linspace(12.2,-4.2,400)-2.1))/1.3); G4=np.zeros((400,500,4)); G4[...,:3]=(1,.66,.24); G4[...,3]=gq*.75; a.imshow(G4,extent=(-7.4,12.4,-4.2,12.2),zorder=1.5)")
s=s.replace("fc='#6b5b49',ec='none',zorder=5)); a.plot(","fc=['#b3261e','#d9772e','#8f1f1c','#c8402c'][i],ec='none',zorder=5)); a.plot(").replace(".115,fc='#6b5b49',ec='none',zorder=5))",".115,fc='#6a4430',ec='none',zorder=5.2))")
s=s.replace("for s_ in(.4,.9): q=","for s_ in(): q=").replace("[x+dx-.2*s,x+dx,x+dx+.2*s],[y+.6*s,y+.665*s,y+.6*s]","[x+dx-.15*s,x+dx,x+dx+.15*s],[y+.585*s,y+.645*s,y+.585*s]")
i=s.index("f.savefig('hg/doc/fig/cave.png'"); s=s[:i]
exec(s)
from matplotlib.lines import Line2D
LT=lambda a: a.get_zorder()>=11 or (isinstance(a,Line2D) and (a.is_dashed() or a.get_color()==GRN and a.get_linewidth()>1))
def ext(H,W,B_):
    yy,xx=np.mgrid[0:H,0:W].astype('f4'); return (.12*np.sin(xx/340)+.07*np.sin(yy/120+xx/500)+np.where((yy>H*.5)&(xx<W),.12,.14)*np.where(xx>W*.52,np.where(yy>H*.5,-1,1),1)).astype('f4')
DPI=int(sys.argv[1]) if len(sys.argv)>1 else 240
im=FG.compose(f,DPI,'hg/art/cave',f.axes[:3],LT,sizes=tuple(v*DPI/240 for v in(30,16,9,5,2.4)),ext=ext,line=.5,ground='#a8663f',w=.75); print(round(time.time()-t0))
