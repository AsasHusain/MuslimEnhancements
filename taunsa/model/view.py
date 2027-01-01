# side view of a planted land bridge, drawn from a height field in true proportion
import numpy as np,cv2,sys; sys.argv=['x']; sys.path.insert(0,'ts/src'); from lrend import *
R=.07; el=np.radians(15); Wm,Dm=230,150; nx=int(Wm/R); r=np.random.default_rng(8); x=(np.arange(nx)-nx/2)*R; NZ=lambda a,b,s:cv2.resize(r.standard_normal((max(3,int(a/s)),max(3,int(b/s)))).astype('f4'),(b,a),interpolation=cv2.INTER_CUBIC)
H=int((Dm*np.sin(el)+24)/R); im=np.zeros((H,nx,3),'f4'); 
sk=np.linspace(0,1,H)[:,None,None]; im[:]=np.array([.80,.87,.90])*(1-sk)+np.array([.97,.94,.86])*sk
dy=.12; ny=int(Dm/dy); Y=np.arange(ny)*dy-62; und=NZ(ny,nx,260)*.18; tx=NZ(ny,nx,40)*.5+NZ(ny,nx,9)*.35+NZ(ny,nx,150)*.7; fine=r.standard_normal((ny,nx)).astype('f4')
# a long oval mound: 5 m above the flood, side slopes one in four, a ramp at each end at one in eight
XX=x[None]; YY=Y[:,None]; rad=np.hypot(XX/1.9,YY)*1.0; wob=NZ(ny,nx,170)*1.1+NZ(ny,nx,60)*.5; e=np.maximum(np.abs(XX)-38,0); dd=np.hypot(e/1.75,np.maximum(np.abs(YY)-9,0)); HG=np.clip(4.6-np.maximum(dd-9+wob,0)/3.4,-1.4,4.6); HG+=und*np.clip((4.7-HG)/3,0.15,1); WL=.6; wat_=HG<WL; HG=np.maximum(HG,WL)
gy0=lambda y,z:H-1-((y+62)*np.sin(el)+z*np.cos(el))/R-10; G1=np.array([.72,.70,.42]); G2=np.array([.52,.60,.33]); G3=np.array([.80,.72,.50]); cols=np.arange(nx)
NZW=NZ(ny,nx,34)*.4+cv2.resize(r.standard_normal((ny//5,nx//60)).astype('f4'),(nx,ny),interpolation=cv2.INTER_CUBIC)*.5; trees=[]; zat=lambda a,b:float(HG[int(np.clip((b+62)/dy,0,ny-1)),int(np.clip(a/R+nx/2,0,nx-1))])
for _ in range(900):
    a=r.uniform(-Wm/2,Wm/2); b=r.uniform(-50,Dm-66); z=zat(a,b); top=z>4.0
    if z<=WL+.25:
        if b>34 and r.random()<.22: trees.append((b,a,False,r.uniform(3.5,7.),False))   # flooded forest behind
        continue
    if b<6 and abs(a)<66 and r.random()<.95: continue
    if r.random()<.42: trees.append((b,a,True,r.uniform(3.,6.4),False))
trees.sort(key=lambda q:-q[0])
def tree(a,b,z,h,fl):
    X=int(a/R+nx/2); B=gy0(b,z); q=h/R; w=q*1.05
    if B-1.6*q<0 or X-w<0 or X+w>=nx: return
    cv2.line(im,(X,int(B)),(X+int(r.uniform(-.1,.1)*q),int(B-.8*q)),(.33,.27,.20),max(2,int(.07*q)),cv2.LINE_AA); c0=np.array([.80,.42,.20]) if fl else np.array([.30,.43,.23])+r.uniform(-.03,.03)+r.uniform(-.015,.015,3)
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
An=[(-30,-6,3.7,1,'r'),(-21,-2,2.3,1,'r'),(-44,2,3.6,-1,'r'),(14,-7,1.9,1,'d'),(18,-3,1.7,1,'d'),(23,-8,1.9,-1,'d'),(29,-4,1.5,-1,'d'),(34,0,1.9,1,'d'),(40,-6,1.6,1,'d'),(7,1,2.9,-1,'b'),(1,-4,2.8,1,'b'),(-5,2,2.2,1,'b')]; ti=0
def buf(a,b,z,L,fl=1): rhino(a,b,z,L,fl,(.20,.19,.20)); X=a/R+nx/2; B=gy0(b,z); q=L/R; [cv2.ellipse(im,(int(X+fl*.40*q),int(B-.50*q)),(int(.20*q),int(.13*q)),0,190,330,(.33,.31,.28),max(2,int(.03*q)),cv2.LINE_AA) for _ in(0,)]
for j in range(ny-1,-1,-1):
    y=Y[j]; z=HG[j]; w=wat_[j]; n=np.clip(.5+.35*tx[j],0,1)[:,None]; col=G1*(1-n)+G2*n; col=np.where((tx[j]<-1.25)[:,None],G3,col); sx=np.gradient(z,R); sy=(HG[min(j+4,ny-1)]-HG[max(j-4,0)])/(8*dy); col=col*(1+np.clip(-sx*.55+np.clip(sy,0,.3)*-1.25,-.34,.2)[:,None]+.07*fine[j][:,None]); wet=np.clip(1-(z-WL)/.5,0,1)[:,None]; col=col*(1-wet*.45)+np.array([.55,.47,.34])*wet*.45
    wv=NZW[j]; fo=1-np.clip((y+62)/Dm,0,1)*.0; col=np.where(w[:,None],np.array([.60,.55,.43])*(1+.045*wv[:,None])+.05*np.clip(wv,0,1)[:,None]**2+np.array([.10,.13,.15])*np.clip((y+40)/130,0,1),col)
    a=gy0(y,z).astype(int); b_=gy0(y-dy*1.6,z).astype(int)+3
    for k in range(0,int((b_-a).max())+1):
        yy=a+k; g=(yy<=b_)&(yy>=0)&(yy<H); im[yy[g],cols[g]]=col[g]
    while ti<len(trees) and trees[ti][0]>=y:
        b,a_,o,h,fl=trees[ti]; ti+=1; zz=zat(a_,b)-(1.4 if not o else 0); (shad(a_,b,zz,h) if o else None); tree(a_,b,zz,h,fl)
    for q in An:
        if abs(q[1]-y)<dy/2: (rhino if q[4]=='r' else buf if q[4]=='b' else deer)(q[0],q[1],zat(q[0],q[1]),q[2],q[3])

def boat(a,b,L):
    X=a/R+nx/2; B=gy0(b,WL); q=L/R; p=np.array([(-.5,.13),(-.42,.05),(-.25,-.02),(.25,-.02),(.42,.06),(.52,.17),(.40,.12),(0,.075),(-.36,.10)]); cv2.ellipse(im,(int(X),int(B+.03*q)),(int(.46*q),int(.045*q)),0,0,360,(.40,.36,.29),-1,cv2.LINE_AA); cv2.fillPoly(im,[(np.c_[X+p[:,0]*q,B-p[:,1]*q]*16).astype('i4')],(.34,.23,.15),cv2.LINE_AA,4); cv2.polylines(im,[(np.c_[X+p[4:,0]*q,B-p[4:,1]*q]).astype('i4')],False,(.62,.47,.30),3,cv2.LINE_AA)
    t=np.array([(-.22,.09),(-.20,.24),(-.10,.285),(.02,.24),(.04,.09)]); cv2.fillPoly(im,[(np.c_[X+t[:,0]*q,B-t[:,1]*q]*16).astype('i4')],(.80,.70,.50),cv2.LINE_AA,4)
    for k in np.linspace(-.18,.02,7): cv2.line(im,(int(X+k*q),int(B-.10*q)),(int(X+k*q),int(B-.25*q)),(.66,.55,.38),2,cv2.LINE_AA)
    h=.19; u=X+.30*q; v=B-.09*q; cv2.line(im,(int(u),int(v)),(int(u),int(v-h*.72*q)),(.22,.33,.42),int(.045*q),cv2.LINE_AA); cv2.circle(im,(int(u),int(v-h*.88*q)),int(.022*q),(.34,.24,.18),-1,cv2.LINE_AA); cv2.line(im,(int(u+.05*q),int(v-.24*q)),(int(u+.16*q),int(v+.16*q)),(.45,.34,.22),3,cv2.LINE_AA)
boat(66,-38,9.5)
lo=int(gy0(-58,0)); im=im[int(gy0(Dm-64,0))-int(6/R):lo]; im=cv2.resize(np.clip(im,0,1),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA); P=Image.fromarray((im*255).astype('u1')); print(P.size); P.save('ts/tmp/view.png')

W=Image.new('RGB',(P.width,P.height+250),'#fff'); W.paste(P,(0,150)); d=ImageDraw.Draw(W); f=F('Regular',38)
def note(t,tx,ty,x,y,a='mm'): d.text((tx,ty),t,font=f,fill='#1c1c1c',anchor=a); up=ty<150; d.line((tx if a=='mm' else tx+10,ty+(26 if up else -26),x,y),fill='#1c1c1c',width=3); d.ellipse((x-7,y-7,x+7,y+7),fill='#1c1c1c')
k=P.height/464; yy=lambda v:150+v*k
note('Shade trees, planted ten years ahead',560,60,700,yy(140)); note('Flat top, 6 m above the plain',1330,60,1275,yy(250)); note('Gentle ramp at each end',2080,60,1930,yy(262))
Y=W.height-40; note('Flood water 2 m deep',420,Y,330,yy(400)); note('Side slope sown with dub grass',1180,Y,1160,yy(345)); note('Ranger and boatman on watch',1960,Y,1940,yy(395))
W.save('ts/doc/fig/mound.png',dpi=(330,330)); W.resize((1500,int(1500*W.height/W.width))).save('ts/tmp/f_mound.png')
