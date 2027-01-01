# building layouts, painted and furnished
import sys; sys.path[:0]=['hg/pt']; import fig as FG,brush as BR,cv2; DPI=int(sys.argv[1]) if len(sys.argv)>1 else 280
s=open('hg/src/plans.py').read(); s=s[:s.index("f.suptitle('Building layouts'")]
def sub(a,b): global s; assert a in s,a[:70]; s=s.replace(a,b)
sub("FL='#fbf5e6'; VER='#f0e3c6'; CO='#e6edd4'; WT='#a9cfd6'","FL='#f6e6c4'; VER='#e3b981'; CO='#a9c27a'; WT='#4fa3b4'; TREES=[]")
i=s.index("def tree("); j=s.index("def note(",i)
s=s[:i]+'''def tree(a,x,y,r,c='#5f8f57'): TREES.append((a,x,y,r,c))
def B_(a,x,y,w,h,c,z=3.2,ec='none',lw=.5,an=0,sh=.12): a.add_patch(R_((x+sh,y-sh),w,h,angle=an,fc='#5a3c34',alpha=.35,ec='none',zorder=z-.05)); a.add_patch(R_((x,y),w,h,angle=an,fc=c,ec=ec,lw=lw,zorder=z))
def O_(a,x,y,r,c,z=3.3,ec='none',lw=.5,sh=.08): a.add_patch(Circle((x+sh,y-sh),r,fc='#5a3c34',alpha=.35,ec='none',zorder=z-.05)); a.add_patch(Circle((x,y),r,fc=c,ec=ec,lw=lw,zorder=z))
def GRD(a,w,h,s):
    x0,x1=a.get_xlim(); y0,y1=a.get_ylim(); a.add_patch(R_((x0,y0),x1-x0,y1-y0,fc='#e3bd85',ec='none',zorder=.3)); g=np.random.default_rng(int(w*h)); (w,h)==(44,34) or a.add_patch(R_((.5*s**.5,-.9*s**.5),w,h,fc='#6a4438',alpha=.45,ec='none',zorder=.6))
    for k in range(26): u,v=g.uniform(x0,x1),g.uniform(y0,y1); a.add_patch(Ellipse((u,v),g.uniform(3,14)*s,g.uniform(1,4)*s,angle=g.uniform(-20,20),fc=g.choice(['#d3a66c','#efd09c','#cf9a66','#dcb885']),alpha=.55,ec='none',zorder=.4))
    n=0
    while n<16:
        u,v=g.uniform(x0+2*s,x1-2*s),g.uniform(y0+4*s,y1-2*s)
        if -2.5*s<u<w+2.5*s and -3.5*s<v<h+2.5*s: continue
        TREES.append((a,u,v,g.uniform(.45,1.25)*s,'#5f8f57')); n+=1
RC=['#b3261e','#d9772e','#1f5a78','#e2b13c','#7a2440','#2f6a50','#f1e6cc']
def rug(a,x,y,w,h,sd=0,z=3.1):
    r=np.random.default_rng(sd+int(x*7+y*3)); c=r.permutation(RC); B_(a,x,y,w,h,c[0],z); a.add_patch(R_((x+w*.1,y+h*.1),w*.8,h*.8,fc=c[1],ec='none',zorder=z+.01)); n=max(2,int(round(w/h*2)))
    for k in range(n): a.add_patch(MP([(x+w*(.15+.7*(k+.5)/n),y+h*.2),(x+w*(.15+.7*(k+1)/n),y+h*.5),(x+w*(.15+.7*(k+.5)/n),y+h*.8),(x+w*(.15+.7*k/n),y+h*.5)],fc=c[2],ec='none',zorder=z+.02))
def bed(a,x,y,w,h,c,up=True): B_(a,x,y,w,h,'#8a5a34',3.1); a.add_patch(R_((x+.1*w,y+.05*h),w*.8,h*.9,fc='#f7efdd',ec='none',zorder=3.15)); a.add_patch(R_((x+.1*w,y+(.05 if up else .32)*h),w*.8,h*.62,fc=c,ec='none',zorder=3.2)); a.add_patch(R_((x+.22*w,y+(.76 if up else .08)*h),w*.56,h*.15,fc='#fffaf0',ec='#c9b48c',lw=.3,zorder=3.2))
def person(a,x,y,c,r=.42,z=3.8): a.add_patch(Ellipse((x+.25,y-.25),r*2.1,r*1.5,fc='#4a3038',alpha=.4,ec='none',zorder=z-.1)); a.add_patch(Ellipse((x,y),r*2,r*1.45,fc=c,ec='#5a2a1c',lw=.3,zorder=z)); a.add_patch(Circle((x,y+.03),r*.45,fc='#2a1c18',ec='none',zorder=z+.1))
'''+s[j:]
sub("import Rectangle as R_,Circle","import Ellipse,Rectangle as R_,Circle")
# tile on every floor
sub("    for s,p,l in(door or []):","    for u in np.arange(x+1,x+w-.1,1.): a.plot([u,u],[y,y+h],color='#b98d58',lw=.35,alpha=.55,zorder=2.05)\n    for u in np.arange(y+1,y+h-.1,1.): a.plot([x,x+w],[u,u],color='#b98d58',lw=.35,alpha=.55,zorder=2.05)\n    for s,p,l in(door or []):")
furn={
"# 2 craft court":'''
for x in(1,3.2,5.4): [rug(a,x+.1,22.2,1.7,.9,1),rug(a,x+9.3,22.2,1.7,.9,2)]
for x in np.arange(19.6,27.4,1.3): B_(a,x,26.5,1.1,1,'#7a4526'); B_(a,x+.1,26.65,.9,.7,RC[int(x*3)%6],3.25)
for y in np.arange(7.2,20.8,1.5): B_(a,.3,y,.9,1.3,'#7a4526'); [a.add_patch(R_((.4,y+.1+k*.28),.7,.22,fc=RC[(k+int(y*2))%7],ec='none',zorder=3.25)) for k in range(4)]
for y in(9,18.3): B_(a,2.3,y,2.2,1,'#a8693a'); B_(a,2.7,y+.2,.6,.5,'#fbf3df',3.3)
for y in(11.6,12.9,19.6,20.6): B_(a,26.7,y,1,.7,'#8a5a34'); O_(a,27.2,y+.35,.24,'#d9a13c')
for y in(1,2.6,7.6,8.8): B_(a,26,y,1.5,.8,'#a8693a')
for x in(.7,3,5.3,7.6): rug(a,x,.5,1.6,1,4)
B_(a,18.5,.6,2.4,1,'#a8693a'); [person(a,x,y,c) for x,y,c in((12.3,2.4,'#b3261e'),(14.4,4.6,'#f4ecda'),(9.6,18.4,'#d9772e'),(21,16,'#f4ecda'),(20.9,12.6,'#8f1f1c'),(11.2,11.4,'#f4ecda'),(12.2,10.9,'#b3261e'),(16.2,11.2,'#d9772e'))]
''',
"# 3 yatri niwas":'''
for i in range(6): rug(a,i*4+.5,17.75,1.4,.95,i,3.1); rug(a,i*4+2.1,17.75,1.4,.95,i+9,3.1)
[O_(a,.6+k*.75,.9,.26,'#d8dce0') for k in range(4)]; [O_(a,4.6+k*.72,.8,.25,'#c4683a') for k in range(5)]; [O_(a,4.9+k*.72,1.4,.2,'#a8502c') for k in range(4)]; [B_(a,16.6+k*1.05,.5,.8,.7,RC[k]) for k in range(3)]; [O_(a,20.7+k*.95,.9,.4,'#c9a25a',ec='#7a5426') for k in range(4)]
[B_(a,.4,5.2+k*1.05,1,.8,RC[k%7]) for k in range(3)]; [B_(a,.4,11.6+k*.85,1,.65,RC[(k+2)%7]) for k in range(3)]; B_(a,21.2,5.2,2.2,1,'#a8693a'); B_(a,21.2,13,2.2,.9,'#a8693a')
for x in(7.4,14.4): B_(a,x,7.35,2.1,1.1,'#8a5a34'); rug(a,x+.2,7.5,1.7,.8,int(x)); B_(a,x,10.9,2.1,.8,'#8a5a34'); rug(a,x+.2,10.98,1.7,.6,int(x)+5)
[person(a,x,y,c,.4) for x,y,c in((6.9,6.6,'#b3261e'),(13.6,7.6,'#f4ecda'),(17.1,7.6,'#d9772e'),(10.2,11.3,'#f4ecda'),(13.7,11.3,'#b3261e'),(11.3,2.2,'#f4ecda'),(12.7,3.2,'#b3261e'),(5.2,13.4,'#d9772e'),(18.6,5.9,'#f4ecda'))]
''',
"# 4 bhandara":'''
for i in range(6): bed(a,i*6+2.7,17.5,1.25,2.2,RC[i%6]); bed(a,i*6+4.3,17.5,1.25,2.2,RC[(i+1)%6])
for i in(0,1,2,4,5): bed(a,i*6+2.7,.3,1.25,2.2,RC[(i+3)%6],False); bed(a,i*6+4.3,.3,1.25,2.2,RC[(i+4)%6],False)
B_(a,.4,6,1.6,1,'#a8693a'); bed(a,.5,11.6,1.3,2.5,'#f1e6cc'); B_(a,33.8,6,1.8,1,'#a8693a'); [O_(a,34.1+k*.6,13.6,.24,'#e8701c' if k<2 else '#c9a25a') for k in range(3)]
[person(a,x,y,c,.42) for x,y,c in((7,10.2,'#f4ecda'),(7.1,8.9,'#b3261e'),(15.3,13.9,'#f4ecda'),(21.5,6.1,'#d9772e'),(29.6,9.6,'#f4ecda'),(20.7,1.0,'#b3261e'))]
''',
"# 5 snan kund":'''
for i in range(7):
    for y in np.arange(3.6,20.2,1.05):
        for dx,c in((-.55,0),(1.65,1)):
            if rng.random()<.72: person(a,2+i*2.9+dx,y,rng.choice(['#f4ecda','#f4ecda','#b3261e','#d9772e','#8f1f1c']),.38)
        O_(a,2+i*2.9+.3,y,.17,'#dfe3e6',3.3); O_(a,2+i*2.9+.8,y,.17,'#dfe3e6',3.3)
for k in range(5): x=24.6+k*2.7; O_(a,x,22.2,.8,'#6a4030',3.2); O_(a,x,22.2,.62,'#e8661c',3.3); O_(a,x,22.2,.42,'#f7c04a' if k%2 else '#c9a25a',3.4)
B_(a,25.6,14.2,9,1.3,'#a8693a'); [O_(a,26.2+k*1.1,14.85,.33,RC[k%4]) for k in range(8)]; [O_(a,23.9+u*1.5,6.4+v*1.2,.55,'#cfae76','none' and 3) for u in range(5) for v in(0,)]; [O_(a,31.8+u*.8,6.4,.3,'#dfe3e6') for u in range(7)]; [B_(a,24+k*1.15,4.2,.7,.8,'#4fa3b4') for k in range(12)]
[person(a,x,y,c,.45) for x,y,c in((26,20.4,'#b3261e'),(30,20.2,'#f4ecda'),(33.6,20.6,'#d9772e'))]
''',
"# 6 camp block":'''
for k in range(60): u,v=rng.uniform(16.2,27.4),rng.uniform(12,22); w=rng.uniform(.8,2.2); a.plot(u+np.linspace(-w,w,12),v+.16*np.sin(np.linspace(0,6,12)),color=rng.choice(['#bfe4e6','#2f7f96','#86c6cf']),lw=1,zorder=2.7)
for k in range(260): u,v=rng.uniform(10.3,33.7),rng.uniform(30.2,33.2); a.plot([u,u+rng.normal(0,.15)],[v,v+rng.uniform(.4,.9)],color=rng.choice(['#3f7a3c','#5f9648','#2f6236','#a8b45a']),lw=1,zorder=2.5)
for k in range(44):
    t=rng.integers(4); e=rng.uniform(11,33) if t<2 else rng.uniform(7.2,26.8); m=rng.uniform(.6,4.6); u,v=[(e,6+m),(e,28-m),(10+m,e),(34-m,e)][t]; person(a,u,v,rng.choice(['#f4ecda','#f4ecda','#b3261e','#d9772e','#7a2440']),.5)
for x,y in((.6,6),(.6,20),(42.2,6),(42.2,20)): [B_(a,x,y+k*1.3,1.1,1,'#4fa3b4' if k%2 else '#d8c9a6') for k in range(3)]
''',
"f.suptitle":'''
for j in range(5):
    for x in(3,33):
        a.add_patch(R_((x,18+j*9.6),24,3.6,fc='#d99a55',ec='none',zorder=2.05)); a.add_patch(R_((x,21.6+j*9.6),24,3.6,fc='#f6d9a0',ec='none',zorder=2.05)); a.plot([x,x+24],[21.6+j*9.6]*2,color='#8a5a2b',lw=.9,zorder=2.15); a.add_patch(R_((x+.8,16.6+j*9.6),24,1.5,fc='#5a3c44',alpha=.35,ec='none',zorder=1.9))
for k in range(46):
    y=rng.choice([26.5,36.1,45.7,55.3,65])+rng.uniform(-.6,.6); person(a,rng.uniform(3,57),y,rng.choice(['#f4ecda','#f4ecda','#b3261e','#d9772e']),.75)
for k in range(260): u,v=rng.uniform(3.4,56.6),rng.uniform(1.2,4); a.plot([u,u+rng.normal(0,.3)],[v,v+rng.uniform(.6,1.4)],color=rng.choice(['#3f7a3c','#5f9648','#2f6236']),lw=1,zorder=2.5)
'''}
s+="\nf.suptitle(0)"
for k,v in furn.items():
    i=s.index(k); s=s[:i]+v.strip('\n')+"\n"+s[i:]
s=s.replace("\nf.suptitle(0)",""); sub("fc='#efe4cd',ec=INK","fc='#e9c793',ec=INK"); sub("['#efe2c8','#e8d9bb','#e0cfae','#d8e0d4','#bfd9da',WT]","['#f3dcb0','#e6c48e','#d8ad74','#a9c0a8','#6fb0ba','#2f8fa6']"); sub("'Cloth\\nloan and\\nsewing'","'Temple\\ndress and\\nsewing'"); sub("W,H=62,46","W,H=59,44"); sub("a.axis('off'); a.set_title","a.axis('off'); GRD(a,w,h,s); a.set_title")
sub("fc='#d6e8ea'","fc='#a9d2d6'"); sub("fc='#e3cfa4',ec='#9b8665'","fc='#b5432c',ec='#7a2a1c'")
# lettering gets a soft light ground so it reads over the paint
import re; exec(s)
import matplotlib.patheffects as pe; from matplotlib.text import Text
for x in ax.flat:
    for t in x.texts: t.set_path_effects([pe.withStroke(linewidth=2.6,foreground='#fff6e0',alpha=.95)])
f.suptitle('Building layouts',x=.012,y=.99,ha='left',fontsize=18)
def after(c,h,f,axs,dpi,H):
    for n,(x,u,v,r,co) in enumerate(TREES):
        X,Y=FG.topx(x,f,dpi,H,[u],[v]); R=abs(FG.topx(x,f,dpi,H,[u+r],[v])[0][0]-X[0]); rs=np.random.default_rng(n); BR.crowns(c,h,np.r_[X,X+rs.uniform(-.45,.45,5)*R],np.r_[Y,Y+rs.uniform(-.45,.45,5)*R],np.r_[R,np.full(5,R*.6)],['#3c7a46','#4f8a44','#6a9a4a'] if r>2.5 else ['#4f8a44','#6a9a4a','#7fa858'],n=60 if r>2.5 else 34,size=.2,seed=n)
q=DPI/280; FG.compose(f,DPI,'hg/art/plans',list(ax.flat),lambda x:x.get_zorder()>=6,rag=5,sizes=tuple(v*q for v in(26,13,7,3.8,2)),after=after,line=.55,ground='#d9a767',w=.5,fid=(0,.04,.045,.05,.06))
