# side view of a planted land bridge, drawn from a height field in true proportion
import numpy as np,cv2,sys; sys.argv=['x']; sys.path.insert(0,'ls/src'); from lrend import *
R=.07; el=np.radians(24); Wm,Dm=230,150; nx=int(Wm/R); r=np.random.default_rng(8); x=(np.arange(nx)-nx/2)*R; NZ=lambda a,b,s:cv2.resize(r.standard_normal((max(3,int(a/s)),max(3,int(b/s)))).astype('f4'),(b,a),interpolation=cv2.INTER_CUBIC)
H=int((Dm*np.sin(el)+26)/R); im=np.zeros((H,nx,3),'f4'); 
sk=np.linspace(0,1,H)[:,None,None]; im[:]=np.array([.80,.87,.90])*(1-sk)+np.array([.97,.94,.86])*sk
dy=.12; ny=int(Dm/dy); Y=np.arange(ny)*dy-62; half,neck,ends=100,60,150; lim=lambda a:neck/2+(ends-neck)/2*np.clip(np.abs(a)/half,0,1)**2.2
t=np.clip((half-np.abs(x))/(half-15),0,1); deck=7.2*t*t*(3-2*t); und=NZ(ny,nx,260)*.18; tx=NZ(ny,nx,40)*.5+NZ(ny,nx,9)*.35+NZ(ny,nx,150)*.7; fine=r.standard_normal((ny,nx)).astype('f4')
gy0=lambda y,z:H-1-((y+62)*np.sin(el)+z*np.cos(el))/R-10; G1=np.array([.84,.75,.55]); G2=np.array([.66,.65,.40]); G3=np.array([.87,.80,.63]); bot=np.full(nx,H,int); cols=np.arange(nx)
NZW=NZ(ny,nx,34)*.4+cv2.resize(r.standard_normal((ny//5,nx//60)).astype('f4'),(nx,ny),interpolation=cv2.INTER_CUBIC)*.5; trees=[]; 
for _ in range(330):
    a=r.uniform(-Wm/2,Wm/2); b=r.uniform(-58,Dm-64)
    if -27<a<27 and abs(b)>=lim(a): continue
    on=abs(b)<lim(a) and abs(a)<half; 
    if on and abs(b)<lim(a)*.45 and r.random()<.92: continue
    if b<-20 and abs(a)<48: continue
    trees.append((b,a,on,r.uniform(2.2,4.6) if not on else r.uniform(1.6,3.0),r.random()<.04 and not on))
trees.sort(key=lambda q:-q[0]); 
def tree(a,b,z,h,fl):
    X=int(a/R+nx/2); B=gy0(b,z); q=h/R; w=q*1.05
    if B-1.6*q<0 or X-w<0 or X+w>=nx: return
    cv2.line(im,(X,int(B)),(X+int(r.uniform(-.1,.1)*q),int(B-.8*q)),(.33,.27,.20),max(2,int(.07*q)),cv2.LINE_AA); c0=np.array([.80,.42,.20]) if fl else np.array([.30,.43,.23])+r.uniform(-.04,.05,3)
    for i in range(70):
        u=r.normal(0,.42); v=r.uniform(0,1); u*=np.sqrt(max(.05,1-(v*2-1)**2))*1.2; k=.74+.42*v-.12*u+r.uniform(-.07,.07); cv2.circle(im,(int(X+u*w),int(B-.62*q-v*.85*q)),int(q*r.uniform(.10,.19)),tuple(float(e) for e in np.clip(c0*k,0,1)),-1,cv2.LINE_AA)
def shad(a,b,z,h): X=int(a/R+nx/2+h*.5/R); B=int(gy0(b,z)+.05*h/R); o=im.copy(); cv2.ellipse(o,(X,B),(int(h*.9/R),int(h*.33/R)),0,0,360,(.30,.31,.18),-1,cv2.LINE_AA); w0=[max(0,B-int(h/R)),B+int(h/R)]; im[w0[0]:w0[1]]=im[w0[0]:w0[1]]*.62+o[w0[0]:w0[1]]*.38
def rhino(a,b,z,L,fl=1,c=(.37,.36,.34)):
    P=np.array([(-.50,.62),(-.46,.72),(-.30,.80),(-.05,.77),(.12,.80),(.22,.86),(.30,.78),(.36,.80),(.38,.90),(.41,.79),(.50,.66),(.555,.80),(.565,.60),(.60,.50),(.565,.42),(.47,.42),(.38,.44),(.28,.36),(.27,.02),(.16,.02),(.14,.32),(-.20,.30),(-.24,.02),(-.36,.02),(-.38,.34),(-.47,.44)])*np.array([1,.60]); X=a/R+nx/2; B=gy0(b,z); q=L/R; p=np.c_[X+fl*P[:,0]*q,B-P[:,1]*q]; cv2.ellipse(im,(int(X+.05*q),int(B)),(int(.55*q),int(.09*q)),0,0,360,(.36,.34,.2),-1,cv2.LINE_AA); cv2.fillPoly(im,[(p*16).astype('i4')],c,cv2.LINE_AA,4)
    for k in(-.22,.16): cv2.line(im,(int(X+fl*k*q),int(B-.44*q)),(int(X+fl*(k-.03)*q),int(B-.2*q)),(.27,.26,.25),max(1,int(.012*q)),cv2.LINE_AA)
    cv2.line(im,(int(X-fl*.3*q),int(B-.47*q)),(int(X+fl*.1*q),int(B-.46*q)),(.50,.49,.46),max(1,int(.02*q)),cv2.LINE_AA)
def deer(a,b,z,L,fl=1,c=(.60,.40,.22)):
    P=np.array([(-.46,.62),(-.40,.72),(-.1,.74),(.24,.74),(.36,1.02),(.40,1.12),(.44,1.05),(.56,.97),(.54,.92),(.44,.92),(.36,.62),(.27,.48),(.26,.0),(.21,.0),(.18,.46),(-.26,.46),(-.33,.0),(-.38,.0),(-.38,.44)]); X=a/R+nx/2; B=gy0(b,z); q=L/R; p=np.c_[X+fl*P[:,0]*q,B-P[:,1]*q]; cv2.ellipse(im,(int(X),int(B)),(int(.5*q),int(.07*q)),0,0,360,(.36,.34,.2),-1,cv2.LINE_AA); cv2.fillPoly(im,[(p*16).astype('i4')],c,cv2.LINE_AA,4)
    for d in(.0,.07): cv2.polylines(im,[np.array([(X+fl*(.40+d)*q,B-1.1*q),(X+fl*(.32+d)*q,B-1.3*q),(X+fl*(.38+d)*q,B-1.45*q)],'i4')],False,(.35,.26,.17),2,cv2.LINE_AA)
An=[(-33,-14,3.7,1,'r'),(-26,-11,2.1,1,'r'),(8,2,3.6,1,'r'),(38,-14,2.,-1,'d'),(42,-11,1.8,-1,'d'),(46,-15,1.9,1,'d'),(33,-9,1.7,-1,'d')]; ti=0
bot[:]=0
for j in range(ny-1,-1,-1):
    y=Y[j]; on=(np.abs(y)<lim(x))&(np.abs(x)<half); z=np.where(on,deck,0)+und[j]; road=(np.abs(x-16.5)<3.6); sh=(np.abs(x-16.5)<5.5); wat=(np.abs(x+7)<11.5); bank=(np.abs(x+7)<14)
    n=np.clip(.5+.35*tx[j],0,1)[:,None]; col=G1*(1-n)+G2*n; col=np.where((tx[j]<-1.1)[:,None],G3,col); sl=np.gradient(z,R); col=col*(1+np.clip(sl*1.4,-.2,.16)[:,None]+.06*fine[j][:,None])
    col=np.where((sh&~on)[:,None],np.array([.72,.67,.55])*(1+.03*fine[j][:,None]),col); col=np.where((road&~on)[:,None],np.array([.47,.46,.44])*(1+.02*fine[j][:,None]),col); 
    col=np.where((bank&~on)[:,None],np.array([.74,.71,.64])*(1+.03*fine[j][:,None]),col); wv=NZW[j]; col=np.where((wat&~on)[:,None],np.array([.36,.50,.52])*(1+.10*wv[:,None])+.10*np.clip(wv,0,1)[:,None]**3,col)
    if int((y+90)/4)%2: col=np.where(((np.abs(x-16.5)<.12)&~on)[:,None],.93,col)
    fen=((np.abs(x+27)<.1)|(np.abs(x-27)<.1))&~on
    a=gy0(y,z).astype(int); b_=gy0(y-dy*1.6,np.where(on,z,z)).astype(int)+2
    front=on&~((np.abs(y-dy)<lim(x)))   # last row of the deck towards the viewer: draw the wall below it
    for k in range(0,int((b_-a).max())+1):
        yy=a+k; g=(yy<=b_)&(yy>=0)&(yy<H); im[yy[g],cols[g]]=col[g]
    if front.any() and y<0:
        c=cols[front]; top=a[front]; low=gy0(y,und[j][front]).astype(int); xx=x[front]; hh=(low-top)
        for k in range(0,int(hh.max())+1):
            yy=top+k; g=(yy<=low)&(yy<H); zz=(low[g]-yy[g])*R/np.cos(el); xg=xx[g]; ax=np.abs(xg); a1=np.abs(xg+7); a2=np.abs(xg-16.5); A_=lambda u,h,z: (u<h)&(z<5.6*np.sqrt(np.clip(1-(u/h)**4.5,0,1))); arch=A_(a1,14.6,zz)|A_(a2,6.2,zz); w=np.array([.80,.77,.69])*(1-.05*((zz/1.1).astype(int)%2))[:,None]*(1-.10*np.clip(ax/60,0,1))[:,None]*(1+.02*r.standard_normal(g.sum()))[:,None]; ins=np.array([.17,.16,.15])+np.array([.16,.15,.13])*np.clip(1-zz/3.5,0,1)[:,None]; ins=np.where(((a1<11.5)&(zz<.5))[:,None],np.array([.20,.29,.31]),ins); rim=(~arch)&(A_(a1,15.5,zz-.7)|A_(a2,7.1,zz-.7)); w=np.where(rim[:,None],np.array([.93,.90,.82]),w); im[yy[g],c[g]]=np.where(arch[:,None],ins,w)
        for k in range(int(1.3/R)): yy=top-k; g=yy>=0; im[yy[g],c[g]]=np.array([.94,.91,.83])*(.86 if k<5 else 1)
    back=on&~(np.abs(y+dy)<lim(x))
    if back.any() and y>0: 
        c=cols[back]; top=a[back]
        for k in range(int(1.2/R)): im[np.clip(top-k,0,H-1),c]=np.array([.86,.83,.75])
    if fen.any() and j%14==0:
        for c in cols[fen][::3]: B=int(gy0(y,0)); cv2.line(im,(int(c),B),(int(c),B-int(2.4/R)),(.42,.20,.15),2,cv2.LINE_AA)
    if fen.any():
        for c in (cols[fen][0],cols[fen][-1]):
            B=int(gy0(y,0))
            for zf in(.8,1.6,2.3): im[max(0,B-int(zf/R)):B-int(zf/R)+1,c-1:c+1]=(.5,.28,.22)
    while ti<len(trees) and trees[ti][0]>=y:
        b,a_,o,h,fl=trees[ti]; ti+=1; zz=float(np.interp(a_,x,deck)) if o else 0.; shad(a_,b,zz,h); tree(a_,b,zz,h,fl)
    for q in An:
        if abs(q[1]-y)<dy/2: (rhino if q[4]=='r' else deer)(q[0],q[1],float(np.interp(q[0],x,deck)),q[2],q[3])
lo=int(gy0(-58,0)); im=im[int(gy0(Dm-64,0))-int(6/R):lo]; im=cv2.resize(np.clip(im,0,1),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA); P=Image.fromarray((im*255).astype('u1')); print(P.size); P.save('ls/tmp/view.png')
