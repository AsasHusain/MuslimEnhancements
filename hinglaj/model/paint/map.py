# the reserve, painted. Forms and colours come from the real land; strokes run down the true slopes and along the river
import sys,time; M=sys.argv[1]; CR=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else None; sys.path[:0]=['hg/pt']; import numpy as np,cv2,brush as BR
t0=time.time(); cls=np.load('hg/tmp/cls.npy'); b=(745300,2815700,762500,2830500); H_,W_=cls.shape
Q=np.load('hg/data/dem.npy').astype('f4'); S_=np.load('hg/hr/sr.npy',mmap_mode='r')
def cut(a,c): return a[int((2834000-b[3])/c):int((2834000-b[1])/c),int((b[0]-745000)/c):int((b[2]-745000)/c)]
z=cv2.resize(cut(Q,10),(W_,H_),interpolation=cv2.INTER_CUBIC); px=(b[2]-b[0])/W_; z=cv2.GaussianBlur(z,(0,0),12/px); gy,gx=np.gradient(z,px)
sl=np.hypot(gx,gy); z3=cv2.GaussianBlur(cv2.resize(z,(W_//8,H_//8)),(0,0),9); z3=cv2.resize(z3,(W_,H_),interpolation=cv2.INTER_CUBIC); g3y,g3x=np.gradient(z3,px); f_=np.clip(sl/.2,0,1); down=np.arctan2(gy*f_+g3y*(1-f_),gx*f_+g3x*(1-f_)).astype('f4'); sun=lambda az,al:np.clip(np.sin(np.radians(al))/np.sqrt(1+(1.6*sl)**2)+np.cos(np.radians(al))*1.6*(-gx*np.sin(np.radians(az))+gy*np.cos(np.radians(az)))/np.sqrt(1+(1.6*sl)**2),0,1)
L=sun(305,34); flat=np.sin(np.radians(34)); d=np.clip((L-flat)/.45,-1,1)[...,None]; P=np.stack([cv2.resize(np.array(cut(S_[k],5)),(W_,H_),interpolation=cv2.INTER_CUBIC) for k in(0,1,2)],-1).astype('f4'); P/=np.percentile(P,99); g=P.mean(-1); hp=np.clip((g-cv2.GaussianBlur(g,(0,0),90))*1.5,-.3,.3)[...,None]
# pigments, one for each kind of ground
C={1:'#2f5b3a',2:'#5f7a3c',3:'#8a8450',4:'#b08f5a',5:'#d0ad62',6:'#c6bf62',7:'#7f9f58',8:'#3f7a48',9:'#c08a62',10:'#e6c592',12:'#1f7f94',13:'#ecd3a0',14:'#8c8a4e'}
base=np.zeros((H_,W_,3),'f4'); wt=np.zeros((H_,W_,1),'f4')
for k in np.unique(cls):
    if k in C: a_=cv2.GaussianBlur((cls==k).astype('f4'),(0,0),2.2)[...,None]; base+=a_*BR.hx(C[k]); wt+=a_
base/=np.maximum(wt,1e-3); own=np.clip(wt,0,1); base=base*own+BR.hx('#d8b98c')*(1-own)
rs=np.random.default_rng(4); nz=lambda s:(lambda q:q/q.std())(cv2.resize(cv2.GaussianBlur(rs.standard_normal((H_//8,W_//8)).astype('f4'),(0,0),s/8),(W_,H_)))[...,None]
base=base*(1+.06*nz(60))+.018*nz(160)*np.array([1,-.2,-.9],'f4')
base=base*.86+base.mean(-1,keepdims=True)*.14; lit=base*(1+.30*np.clip(d,0,1))+np.clip(d,0,1)*np.array([.05,.03,0]); sh=base*(1+.60*np.clip(d,-1,0))+np.clip(-d,0,1)*np.array([.10,.085,.17]); r=np.where(d>0,lit,sh)+cv2.GaussianBlur(hp,(0,0),2.2)[...,None]*.75*np.array([1,.95,.88])
wat=np.isin(cls,(12,)); wz=cv2.GaussianBlur(wat.astype('f4'),(0,0),1.3)[...,None]; r=r*(1-wz)+(BR.hx('#1d7288')*(1+.12*nz(20))+hp*.3)*wz
out=cv2.GaussianBlur((cls==0).astype('f4'),(0,0),5)[...,None]; gg=r.mean(-1,keepdims=True); pale=(gg*.75+r*.25)*.55+np.array([.46,.43,.385]); r=r*(1-out)+pale*out
if M=='plan': gg=r.mean(-1,keepdims=True); r=(gg*.45+r*.55)*.6+np.array([.385,.365,.325])
r=np.clip(r,0,1).astype('f4')
# along the river the brush follows the water
rv=np.isin(cls,(12,7,8,13)); 
if CR: x_,y_,w_,h_=CR; r=r[y_:y_+h_,x_:x_+w_]; down=down[y_:y_+h_,x_:x_+w_]; sl=sl[y_:y_+h_,x_:x_+w_]; out=out[y_:y_+h_,x_:x_+w_]
c,h,n=BR.paint(r,ground=(.62,.42,.27),sizes=(36,19,10,5.5,3),ext=down,w=np.clip(.55+sl/.2,.0,1)*.97,jit=.07,hv=.026,length=8.5,fid=(0,.05,.055,.075,.1),dens=1.5,log=True,wob=.16)

# trees: one cluster of dabs for each patch of wood, from the planting classes
K_=cls[CR[1]:CR[1]+CR[3],CR[0]:CR[0]+CR[2]] if CR else cls; rs=np.random.default_rng(8)
for ks,den,rr,co in(((1,8),1/95,(3.5,7),['#3c7a46','#2f6a40','#5a9450','#4b8a5c','#6fa055']),((2,),1/120,(3.5,6.5),['#6a8a3e','#5a7a38','#86a04c']),((3,7),1/150,(2.6,4.6),['#8a8a4a','#77803f','#a09a5a','#6f8c4a']),((14,),1/420,(2.4,4.4),['#6c7c3c','#80883f']),((4,),1/1500,(1.8,3.2),['#7a8446','#8c8c4a']),((6,),1/2600,(3.,5.),['#4c7a3a'])):
    k_=np.isin(K_,ks); q_=np.argwhere(k_); n_=int(len(q_)*den)
    if n_: q_=q_[rs.choice(len(q_),n_,replace=False)]+rs.random((n_,2)); BR.crowns(c,h,q_[:,1],q_[:,0],rs.uniform(*rr,n_),co,seed=n_,n=13,size=.36)
if M=='plan': c=c*.72+c.mean(-1,keepdims=True)*.08+.17
c=BR.light(c,h,.62); c=BR.grade(c,1.04,1.02); print('strokes',n,round(time.time()-t0)); cv2.imwrite(f'hg/tmp/pt_{M}.png',(c[...,::-1]*255).astype('u1'))
