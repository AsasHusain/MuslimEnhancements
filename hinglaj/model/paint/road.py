# the pilgrim road, painted relief, sea laid in long swells
import sys; sys.path[:0]=['hg/pt']; import fig as FG,brush as BR; DPI=int(sys.argv[1]) if len(sys.argv)>1 else 270
s=open('hg/src/road.py').read(); s=s[:s.index("f.savefig('hg/doc/fig/road.png'")]
def sub(a,b): global s; assert a in s,a[:70]; s=s.replace(a,b)
sub("f=plt.figure(figsize=(16.5,10.9))","""zz=cv2.GaussianBlur(z.astype('f4'),(0,0),1.1); gy,gx=np.gradient(zz,62); gs=np.hypot(gx,gy); l=np.clip((-(gx*.7+gy*.7)*9),-1,1)[...,None]; hh=np.clip(zz/1000,0,1)[...,None]; im=np.array([.93,.78,.55])*(1-hh)+np.array([.70,.45,.33])*hh; im=np.where(l>0,im*(1+.22*l)+l*np.array([.06,.03,0]),im*(1+.55*l)-l*np.array([.06,.05,.13])); im=np.clip(im,0,1).astype('f4')
f=plt.figure(figsize=(16.5,10.9))""")
sub("color='#b9d3d6',ec='#6d9aa2',lw=.7,zorder=1","color='#3f8fa3',ec='#f4e2b8',lw=2.2,zorder=1"); s=s.replace("'#8fb9c2'","'#3f93a8'").replace("color='#7fadb8',lw=.7","color='#3f93a8',lw=1.1")
sub("20,'#4c7c86',[]","20,'#f3f6ea',[]"); sub("color='#8d8271',lw=1.7","color='#7a5a44',lw=1.9"); sub("color='#b5a78e',lw=.6","color='#a5825c',lw=.8"); sub("'#6b5238'","'#4a3024'"); sub("13,'#35707c'","13,'#1f5866'")
sub("a.set_xlabel(''); a.set_ylabel('')","sea_=shapely.union_all(se.geometry.make_valid()); shapely.prepare(sea_); a.set_xlabel(''); a.set_ylabel('')")
sub("[2721500]*2,color='#1c1c1c'","[2721500]*2,color='#f6f3e4'"); sub("va='bottom',fontsize=11); a.annotate","va='bottom',fontsize=11,color='#f6f3e4'); a.annotate")
exec(s)
# depth of colour in the sea
yy,xx=np.mgrid[V[1]:V[3]:137j,V[0]:V[2]:280j]; sm=shapely.contains_xy(sea_,xx,yy).astype('u1'); dd=cv2.distanceTransform(np.pad(sm,60,mode='edge'),cv2.DIST_L2,5)[60:-60,60:-60]; SEA={}
def pre(ref,B_):
    x0,y0,x1,y1=B_[0]; w,h=x1-x0,y1-y0; D=cv2.resize(dd[::-1].astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC); r=ref[y0:y1,x0:x1]; m=(np.abs(r-BR.hx('#3f8fa3')).sum(-1)<.05); m=cv2.GaussianBlur(m.astype('f4'),(0,0),1.2)[...,None]; t=np.clip(D/42,0,1)[...,None]; Y,X=np.mgrid[0:h,0:w]; n=FGn(h,w); q=(D/3.2+n*.8+X/900); wv=np.sin(q*2*np.pi/2.3)[...,None]*np.clip(1-t*.55,0,1); c=np.array([.45,.72,.70])*(1-t**.6)+np.array([.10,.33,.47])*t**.6; c=c*(1+.10*wv)+.05*np.clip(wv-.55,0,1)*np.array([1,1,.9]); ref[y0:y1,x0:x1]=r*(1-m)+c*m; SEA['m']=(m[...,0]>.5,D+n*2.2,(y0,y1,x0,x1)); return ref
def FGn(h,w): g=cv2.GaussianBlur(np.random.default_rng(3).standard_normal((h//8+1,w//8+1)).astype('f4'),(0,0),sigmaX=16,sigmaY=9); return cv2.resize(g/g.std(),(w,h))
def ext(H,W,B_):
    m,D,(y0,y1,x0,x1)=SEA['m']; h,w=m.shape; g1,g2=[cv2.resize(cv2.GaussianBlur(q.astype('f4'),(0,0),2),(w,h)) for q in(gy,gx)]; D=cv2.GaussianBlur(D,(0,0),12); d1=cv2.Sobel(D,-1,0,1); d2=cv2.Sobel(D,-1,1,0); o=np.zeros((H,W),'f4'); o[y0:y1,x0:x1]=np.where(m,np.arctan2(d2,-d1),np.arctan2(g1,g2)); return o
q=DPI/270; FG.compose(f,DPI,'hg/art/road',[a],lambda x:x.get_zorder()>=2.95,wax=[],pre=pre,ext=ext,w=.9,sizes=tuple(v*q for v in(36,19,10,5.5,2.8)),line=.35,ground='#a9683f',k=.6)
