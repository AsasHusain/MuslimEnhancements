# the camp, painted: canvas halls with a lit and a shaded side, courts, windbreak trees
import sys; sys.path[:0]=['hg/pt']; import fig as FG,brush as BR; DPI=int(sys.argv[1]) if len(sys.argv)>1 else 280
t=open('hg/src/plans.py').read(); i=t.index("# camp master plan"); s=t[:t.index("f,ax=plt.subplots(2,3")]+t[i:t.index("f.savefig('hg/doc/fig/camp.png'")]
def sub(a,b): global s; assert a in s,a[:70]; s=s.replace(a,b)
sub("im=np.clip((im*.5+g*.5)*np.array([1.03,.99,.92])*.45+.52,0,1)","g=(g-g.mean())/g.std(); im=np.clip(np.array([.80,.63,.46])*(1+.17*np.clip(g,-2.2,2.2))+np.clip(-g,0,2)*np.array([-.02,-.01,.03]),0,1).astype('f4')")
sub("poly(C.buffer(18),'#efe1c4'","poly(C.buffer(18),'#eccb95'"); sub("poly(ways,'#fbf3e0'","poly(ways,'#f9e6c0'"); sub("poly(b,'#f7ecd6','#8a5a2b',.9,3)","poly(af.translate(b,3,-3),'#6a4a48','none',0,2.9,alpha=.4); poly(b,'#f3d9a8','#8a5a2b',.9,3)")
sub("for x in(x0+3,x0+33): poly(rt(box(x,y0+18+j*9.6,x+24,y0+25.2+j*9.6)),'#b5433a' if b in SE else '#e3a25b','#8a4f1c',.35,4)","for x in(x0+3,x0+33): poly(rt(box(x+1,y0+16.6+j*9.6,x+25,y0+18+j*9.6)),'#5a3c44','none',0,3.9,alpha=.45); poly(rt(box(x,y0+18+j*9.6,x+24,y0+21.6+j*9.6)),'#8f2a26' if b in SE else '#c8803c','none',0,4); poly(rt(box(x,y0+21.6+j*9.6,x+24,y0+25.2+j*9.6)),'#d4584a' if b in SE else '#f4c27a','none',0,4)")
sub("'#8fb6c4','#3f6f80',.35,4","'#5fa4b8','#2f5f70',.35,4"); sub("'#9dbb84','#4f7a45',.35,4","'#6f9e50','#3f6a35',.35,4")
sub("for dx,dy in((-6,-5),(6,4),(-3,7)): a.add_patch(Circle((p.x+dx,p.y+dy),4.2,fc='#7fa066',ec='#3f5a33',lw=.4,zorder=4.3))","TR.extend((p.x+dx,p.y+dy,4.6) for dx,dy in((-6,-5),(6,4),(-3,7)))")
sub("def court(","TR=[]\ndef court(")
i=s.index("r=rng.uniform(4,7.5); a.add_patch("); j=s.index("n+=1",i); s=s[:i]+"TR.append((x,y,rng.uniform(4.5,9))); "+s[j:]
sub("[poly(rt(box(755782-90+u*48,2819900-62","[poly(rt(box(755782-87+u*48,2819900-67,755782-87+u*48+36,2819900-43)),'#5a3c44','none',0,4.4,alpha=.5) for u in range(4)]; poly(rt(box(755782-56,2819900+9,755782+64,2819900+60)),'#5a3c44','none',0,4.4,alpha=.5); [poly(rt(box(755782-90+u*48,2819900-62")
sub("'#d98e4a','#3a1d0c',1,4.5)","'#d2702f','#3a1d0c',1,4.5); poly(rt(box(755782-60,2819900+40,755782+60,2819900+65)),'#f09a52','#3a1d0c',.5,4.55)")
sub("poly(sq,'#fdf5e2'","poly(sq,'#f4d6a2'"); sub("color='#fffdf6',lw=5","color='#e9d3ac',lw=5")
exec(s); roof=shapely.union_all([rt(box(755782-94,2819900-70,755782+94,2819900-34)),rt(box(755782-64,2819900+6,755782+66,2819900+69))]); rs=np.random.default_rng(6); PPL=[]
while len(PPL)<1500:
    x,y=rs.uniform(754900,756750),rs.uniform(2819330,2820500); p=Point(x,y)
    if roof.contains(p): continue
    if ways.contains(p) or (sq.contains(p) and rs.random()<.8): PPL.append((x,y))
def after(c,h,f,axs,dpi,H):
    k=dpi*16.5*.976/2010; X,Y=FG.topx(a,f,dpi,H,*np.array(PPL).T); pal=np.array([BR.hx(v) for v in('#f7efdd','#b3261e','#d9772e','#8f1f1c')])[rs.choice(4,len(X),p=(.5,.22,.18,.1))]; BR.dabs(c,h,X+1.5,Y+1.5,np.full(len(X),2.0*k),np.tile([.35,.24,.26],(len(X),1)),np.zeros(len(X)),alpha=.5); BR.dabs(c,h,X,Y,np.full(len(X),1.7*k),pal,np.full(len(X),1.57),ln=2.6)
    G=sorted(TR,key=lambda t:-t[1]); X,Y=FG.topx(a,f,dpi,H,[t[0] for t in G],[t[1] for t in G]); BR.crowns(c,h,X,Y,np.array([t[2] for t in G])*k,['#5d8a42','#4c7c40','#7c9a4a','#6a9458'],n=24,size=.32,seed=7)
LT=lambda x:x.get_zorder()>=8 or x.get_linestyle() not in('-','solid') if hasattr(x,'get_linestyle') else x.get_zorder()>=8
q=DPI/280; FG.compose(f,DPI,'hg/art/camp',[a],LT,sizes=tuple(v*q for v in(34,17,9,4.6,2.1)),after=after,line=.5,ground='#a9683f',w=.55,fid=(0,.045,.05,.055,.065))
