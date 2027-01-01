# the national map, painted
import sys; sys.path[:0]=['hg/pt']; import fig as FG,brush as BR,cv2; DPI=int(sys.argv[1]) if len(sys.argv)>1 else 300
s=open('hg/src/nation.py').read(); s=s[:s.index("f.savefig('hg/doc/fig/nation.png'")]
def sub(a,b): global s; assert a in s,a[:70]; s=s.replace(a,b)
sub("f=plt.figure(figsize=(11.2,9.5))","""zz=cv2.GaussianBlur(z.astype('f4'),(0,0),1.0); gy,gx=np.gradient(zz,c); l=np.clip(-(gx*.7+gy*.7)*7.5,-1,1)[...,None]; hv=np.clip(zz,0,7000); st=np.array([0,90,260,900,2200,3800,5000,7000.]); P_=np.array([[.86,.77,.52],[.80,.76,.48],[.90,.77,.54],[.82,.60,.42],[.66,.47,.38],[.60,.52,.53],[.86,.87,.92],[1,1,1]]); im=np.stack([np.interp(hv,st,P_[:,k]) for k in range(3)],-1); im=np.where(l>0,im*(1+.2*l)+l*np.array([.06,.035,0]),im*(1+.52*l)-l*np.array([.05,.05,.14])); im=np.clip(im,0,1).astype('f4')
f=plt.figure(figsize=(11.2,9.5))""")
sub("color='#f6f3ea',alpha=.66","color='#f3ead6',alpha=.62"); sub("np.full_like(z,.725),np.full_like(z,.827),np.full_like(z,.839)","np.full_like(z,.16),np.full_like(z,.45),np.full_like(z,.55)"); sub("17,'#4c7c86'","17,'#f3f6ea'"); sub("color='#6b5d45',lw=1,zorder=2.1","color='#4a2f22',lw=1.5,zorder=2.1"); sub("color='#a99d86',lw=.8","color='#8a6a4c',lw=1")
exec(s)
rv=None
def pre(ref,B_):
    x0,y0,x1,y1=B_[0]; h,w=y1-y0,x1-x0; m=cv2.resize(sea.astype('u1'),(w,h),interpolation=cv2.INTER_NEAREST); D=cv2.GaussianBlur(cv2.distanceTransform(m,cv2.DIST_L2,5),(0,0),3); t=np.clip(D/(w*.14),0,1)[...,None]; n=cv2.GaussianBlur(np.random.default_rng(3).standard_normal((h//8+1,w//8+1)).astype('f4'),(0,0),sigmaX=14,sigmaY=8); n=cv2.resize(n/n.std(),(w,h)); wv=np.sin((D/(w*.011)+n*.7)*6.28)[...,None]; c_=np.array([.45,.72,.70])*(1-t**.6)+np.array([.10,.33,.47])*t**.6; c_=c_*(1+.09*wv); r=ref[y0:y1,x0:x1]; isse=(np.abs(r-np.array([.16,.45,.55])).sum(-1)<.06); M_=cv2.GaussianBlur((isse).astype('f4'),(0,0),1)[...,None]; ref[y0:y1,x0:x1]=r*(1-M_)+c_*M_; global S_; S_=(m>0,D+n*w*.008,(y0,y1,x0,x1)); return ref
def ext(H,W,B_):
    m,D,(y0,y1,x0,x1)=S_; h,w=m.shape; g1,g2=[cv2.resize(cv2.GaussianBlur(q.astype('f4'),(0,0),1.6),(w,h)) for q in(gy,gx)]; D=cv2.GaussianBlur(D.astype('f4'),(0,0),10); o=np.zeros((H,W),'f4'); o[y0:y1,x0:x1]=np.where(m,np.arctan2(cv2.Sobel(D,-1,1,0),-cv2.Sobel(D,-1,0,1)),np.arctan2(g1,g2)); return o
q=DPI/300; FG.compose(f,DPI,'hg/art/nation',[a],lambda x:x.get_zorder()>=2.95 or (x.get_zorder()>=2 and x.get_zorder()<2.2),pre=pre,ext=ext,w=.9,sizes=tuple(v*q for v in(34,18,9.5,5,2.6)),line=.35,ground='#a9683f',k=.6)
