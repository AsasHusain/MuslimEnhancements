# A brush engine. Every mark is one stroke: a path that follows a direction field, a loaded brush with bristles, and a ridge of paint.
import numpy as np,cv2,numba as nb; from concurrent.futures import ThreadPoolExecutor as TP
@nb.njit(cache=True,fastmath=True,nogil=True)
def _lay(C,H,S,ref,th,mask,ys,xs,R,L,jit,hv,aspect,dry,seed,fid,stop,wob,off,rel,bris):
    np.random.seed(seed); h,w=ref.shape[:2]; n=0
    bri=np.empty(64); col=np.empty(3); px=np.empty(400); py=np.empty(400); pd=np.empty(400)
    for k in range(len(ys)):
        y0=ys[k]; x0=xs[k]; iy=int(y0); ix=int(x0)
        if iy<0 or ix<0 or iy>=h or ix>=w or not mask[iy,ix]: continue
        d=0.
        for c in range(3): d+=(C[iy,ix,c]-ref[iy,ix,c])**2
        if d<fid*fid: continue
        r=R*(.7+.6*np.random.random()); r=max(r,.8); lg=L*(.55+.9*np.random.random())
        v=np.random.normal()*jit; a=np.random.normal()*hv; b=np.random.normal()*hv
        col[0]=ref[iy,ix,0]*(1+v)+a; col[1]=ref[iy,ix,1]*(1+v)-.35*a-.2*b; col[2]=ref[iy,ix,2]*(1+v)+b
        # path both ways from the seed
        m=0; sgn=1. if np.random.random()<.5 else -1.; x=x0; y=y0; t=th[iy,ix]+np.random.normal()*wob; dx=np.cos(t)*sgn; dy=np.sin(t)*sgn; cur=0.; stp=max(1.,r*.35)
        while cur<lg and m<400:
            px[m]=x; py[m]=y; pd[m]=cur; m+=1
            x+=dx*stp; y+=dy*stp; cur+=stp; jx=int(x); jy=int(y)
            if jx<0 or jy<0 or jx>=w or jy>=h or not mask[jy,jx]: break
            e=0.
            for c in range(3): e+=(ref[jy,jx,c]-ref[iy,ix,c])**2
            if e>stop*stop: break
            t=th[jy,jx]; ax=np.cos(t); ay=np.sin(t)
            if ax*dx+ay*dy<0: ax=-ax; ay=-ay
            dx=.55*dx+.45*ax; dy=.55*dy+.45*ay; q=np.sqrt(dx*dx+dy*dy)+1e-6; dx/=q; dy/=q
        if m<2: continue
        tot=pd[m-1]+1e-3; n+=1
        for i in range(64): bri[i]=np.random.random()
        ph=np.random.random()*10
        for i in range(m-1):
            sx=px[i+1]-px[i]; sy=py[i+1]-py[i]; sl=np.sqrt(sx*sx+sy*sy)+1e-6; tx=sx/sl; ty=sy/sl; ns=int(sl/.6)+1
            for s in range(ns):
                f=s/ns; cx=px[i]+sx*f; cy=py[i]+sy*f; u=(pd[i]+sl*f)/tot
                wd=r*aspect*min(1.,np.sqrt(min(1.,u*5)+.12))*(1.-.45*max(0.,u-.55)/.45); nw=int(wd/.6)+1
                for j in range(-nw,nw+1):
                    z=j/nw; X=int(cx-ty*z*wd+.5); Y=int(cy+tx*z*wd+.5)
                    if X<0 or Y<0 or X>=w or Y>=h or not mask[Y,X] or S[Y,X]==k+1+off: continue
                    S[Y,X]=k+1+off; g=(z+1)*.5*min(40.,4+r*2.2)+ph; gi=int(g); gf=g-gi; bb=bri[gi%64]*(1-gf)+bri[(gi+1)%64]*gf
                    al=1-max(0.,abs(z)-.72)/.28*.55; al*=1-dry*max(0.,u-.45)*1.7*(1.15-bb); al=min(1.,max(0.,al))*.95
                    lt=(bb-.5)*bris
                    for c in range(3): C[Y,X,c]=C[Y,X,c]*(1-al)+(col[c]+lt*(.5+col[c]))*al
                    ed=abs(z)**3*.55+bb*.6+(.35 if u<.08 else 0.); H[Y,X]=H[Y,X]*(1-al)+(ed*min(r,9.)*rel+.2)*al
    return n
def field(ref,s=3.,ext=None,w=None):
    "direction of strokes: along edges of the picture, or along a field that is given (w = trust in it)"
    g=cv2.cvtColor(ref.astype('f4'),cv2.COLOR_RGB2GRAY); gx=cv2.Scharr(g,-1,1,0); gy=cv2.Scharr(g,-1,0,1); B=lambda a:cv2.GaussianBlur(a,(0,0),s); xx,yy,xy=B(gx*gx),B(gy*gy),B(gx*gy); coh=np.sqrt((xx-yy)**2+4*xy**2); c2,s2=-(xx-yy),-2*xy; n=coh+1e-9; c2/=n; s2/=n; tr=np.clip(coh/(np.percentile(coh,92)+1e-9),0,1)
    if ext is not None: k=(1-tr)*(1 if w is None else w); k=np.maximum(k,.15); c2=c2*(1-k)+np.cos(2*ext)*k; s2=s2*(1-k)+np.sin(2*ext)*k
    else: c2=cv2.GaussianBlur(c2*tr,(0,0),s*3)+c2*tr+1e-5; s2=cv2.GaussianBlur(s2*tr,(0,0),s*3)+s2*tr
    return (np.arctan2(s2,c2)/2).astype('f4')
def paint(ref,ground=(.72,.55,.38),sizes=(26,13,7,3.5,2),ext=None,w=None,mask=None,jit=.055,hv=.022,length=7.,fid=(0,.05,.055,.06,.065),aspect=1.,dry=.5,seed=3,C=None,H=None,detail=None,wob=.12,dens=1.5,log=False,rel=.13,bris=.13,shrink=.7):
    h,wd=ref.shape[:2]; rng=np.random.default_rng(seed); ref=ref.astype('f4'); fresh=C is None
    if fresh: C=np.empty((h,wd,3),'f4'); C[:]=ground
    if H is None: H=np.zeros((h,wd),'f4')
    mk=np.ones((h,wd),bool) if mask is None else mask; S=np.zeros((h,wd),'i4'); tot=0
    for q,R in enumerate(sizes):
        b=cv2.GaussianBlur(ref,(0,0),max(.5,R*.42)); th=field(b,max(4.,R*1.1),ext,w); st=max(1.2,R*1.25/dens); gy,gx=np.mgrid[0:h:st,0:wd:st]; ys=(gy+rng.uniform(-.6,.6,gy.shape)*st).ravel(); xs=(gx+rng.uniform(-.6,.6,gx.shape)*st).ravel(); ys=np.clip(ys,0,h-1); xs=np.clip(xs,0,wd-1)
        if detail is not None and q>=2: k=rng.random(len(ys))<detail[ys.astype(int),xs.astype(int)]; ys,xs=ys[k],xs[k]
        o=rng.permutation(len(ys)); ys,xs=ys[o],xs[o]; S[:]=0; ns=max(1,int(h/max(140,R*length*2.4))); ns=ns if ns%2==0 or ns==1 else ns-1; bn=np.minimum((ys/h*ns).astype(int),ns-1); jj=shrink**q; n=0
        job=lambda s:(lambda i:_lay(C,H,S,b,th,mk,ys[i],xs[i],float(R),float(R*length),jit*jj,hv*jj,aspect,dry,seed+q*97+s,float(fid[min(q,len(fid)-1)]),.17 if q else .25,wob,int(i[0]) if len(i) else 0,rel,bris) if len(i) else 0)(np.nonzero(bn==s)[0])
        with TP(4) as p:
            for par in(0,1): n+=sum(p.map(job,range(par,ns,2)))
        tot+=n
        if log: print('brush',R,'strokes',n,flush=True)
    return C,H,tot
def light(C,H,k=.55,canvas=.012,seed=1,gloss=.25):
    "raking light over the ridges of paint, and a little cloth"
    g=cv2.GaussianBlur(H,(0,0),.7); dx=cv2.Sobel(g,-1,1,0)/4; dy=cv2.Sobel(g,-1,0,1)/4; l=np.clip(-(dx*.7+dy*.7),-.35,.35); h,w=H.shape; y,x=np.mgrid[0:h,0:w]; t=(np.sin(x*2*np.pi/4.2)*np.sin(y*2*np.pi/4.2)).astype('f4')*canvas
    o=C*(1+k*l[...,None]+t[...,None])+gloss*np.clip(l-.08,0,1)[...,None]; return np.clip(o,0,1)
def grade(c,sat=1.15,con=1.06): g=c.mean(-1,keepdims=True); return np.clip((g+(c-g)*sat-.5)*con+.5,0,1)
def save(c,p,q=92): from PIL import Image; Image.fromarray((np.clip(c,0,1)*255+.5).astype('u1')).save(p,quality=q)
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],'f4')/255

def dabs(C,H,x,y,r,col,ang,seed=1,asp=.55,ln=2.2,jit=.1,hv=.03,alpha=1.):
    "one short stroke at each x,y, of half width r, colour col, direction ang"
    if len(x): _dabs(C,H,np.asarray(x,'f8'),np.asarray(y,'f8'),np.asarray(r,'f8'),np.asarray(col,'f8'),np.asarray(ang,'f8'),seed,asp,ln,jit,hv,alpha)
@nb.njit(cache=True,fastmath=True,nogil=True)
def _dabs(C,H,xs,ys,rs,col,ang,seed,asp,ln,jit,hv,alpha):
    np.random.seed(seed); h,w=H.shape; bri=np.empty(32); q=np.empty(3)
    for k in range(len(xs)):
        r=rs[k]*(.75+.5*np.random.random()); v=np.random.normal()*jit; a=np.random.normal()*hv
        q[0]=col[k,0]*(1+v)+a; q[1]=col[k,1]*(1+v)+a*.3; q[2]=col[k,2]*(1+v)-a
        for i in range(32): bri[i]=np.random.random()
        c=np.cos(ang[k]); s=np.sin(ang[k]); L=r*ln*.5; W=max(.7,r*asp); R=int(L+W+2); cx=xs[k]; cy=ys[k]
        for Y in range(max(0,int(cy)-R),min(h,int(cy)+R+1)):
            for X in range(max(0,int(cx)-R),min(w,int(cx)+R+1)):
                u=(X-cx)*c+(Y-cy)*s; z=-(X-cx)*s+(Y-cy)*c; e=(u/L)**2+(z/W)**2
                if e>1.25: continue
                al=min(1.,(1.25-e)*3)*alpha; bb=bri[int((z/W+1.2)*min(13.,2+W*1.5))%32]; lt=(bb-.5)*.13
                for g in range(3): C[Y,X,g]=C[Y,X,g]*(1-al)+min(1.,max(0.,q[g]+lt*(.4+q[g])))*al
                H[Y,X]=H[Y,X]*(1-al)+(.25+.35*bb+.35*min(1.,e))*al*min(1.6,.5+W*.14)
SUN=np.array([-.62,-.78])
def crowns(C,H,x,y,r,cols,seed=2,n=26,size=.3,ground=True,lit=(1.3,1.27,1.02),dark=(.5,.56,.68)):
    "tree crowns seen from above or the side; x,y,r in pixels"
    rng=np.random.default_rng(seed); X=[];Y=[];R=[];K=[];A=[]; cols=np.array([hx(c) if isinstance(c,str) else c for c in cols]); o=np.argsort(y)
    for i in o:
        c=cols[rng.integers(len(cols))]; m=max(5,int(n*min(1.6,.5+r[i]/14))); rr=r[i]
        if ground:
            k=max(3,m//4); t=rng.uniform(0,6.28,k); d=np.sqrt(rng.random(k))*rr*.95; X+=list(x[i]+.45*rr+d*np.cos(t)); Y+=list(y[i]+.5*rr+d*np.sin(t)*.9); R+=[rr*.42]*k; K+=[np.array([.20,.17,.24])]*k; A+=list(rng.normal(.75,.3,k))
        for s in range(3):
            k=[m//2,m,m//2][s]; t=rng.uniform(0,6.28,k); d=np.sqrt(rng.random(k))*rr*[.98,.95,.66][s]; dx,dy=d*np.cos(t),d*np.sin(t)
            if s==2: dx+=SUN[0]*rr*.34; dy+=SUN[1]*rr*.34
            f=(dx*SUN[0]+dy*SUN[1])/rr; f=f+rng.normal(0,.22,k)
            X+=list(x[i]+dx); Y+=list(y[i]+dy); R+=[rr*size*[1.15,.9,.66][s]]*k; A+=list(t+1.57+rng.normal(0,.5,k))
            for g in f: g=np.clip(g*1.25+[-.55,0,.35][s],-1,1); K.append(c*(1+g*(np.array(lit)-1)) if g>0 else c*(1+g*(1-np.array(dark))))
    dabs(C,H,X,Y,R,np.array(K),A,seed)
