# the opening picture: the gorge from above the river, in late light
import sys; sys.path[:0]=['hg/pt']; from scene import *; SC=float(sys.argv[1]) if len(sys.argv)>1 else .5; W,H=int(3600*SC),int(2100*SC); cam=(756650,2822820,430,753200,2824250,-14,62); c,h,D,P,k,sky,az,ez,BR,f,t0,LIT=gorge('front',cam,W,H,scale=SC,sun=(-.30,-.95)); rng=np.random.default_rng(3)
cls=np.load('hg/tmp/cls.npy'); q=(17200/cls.shape[1]); X=[];Y=[];R=[];T=[]
for ks,den,hh,pal in(((1,8),1/5,(5,9),0),((2,),1/9,(4,7),1),((3,7),1/7,(2.5,4),2),((14,),1/60,(3,5),1),((4,),1/260,(1.6,2.8),1)):
    a=np.argwhere(np.isin(cls,ks)); a=a[rng.choice(len(a),int(len(a)*den),replace=False)]+rng.random((int(len(a)*den),2)); x=745300+a[:,1]*q; y=2830500-a[:,0]*q; u,v,fw=project(x,y,cam,az,ez,W,H,f,2); g=(fw>120)&(u>0)&(u<W)&(v>0)&(v<H); u,v,fw=u[g],v[g],fw[g]; vis=fw<D[v.astype(int),u.astype(int)]*1.03+25; r_=rng.uniform(*hh,len(u))*f/fw; m=vis&(r_>.9*SC**.5); X.append(u[m]);Y.append(v[m]-r_[m]*.7);R.append(r_[m]);T.append(np.full(m.sum(),pal))
X,Y,R,T=map(np.concatenate,(X,Y,R,T)); print('trees',len(X)); LT=LIT[Y.clip(0,H-1).astype(int),X.astype(int)]; D_=D[Y.clip(0,H-1).astype(int),X.astype(int)]
for lo,hi in((6000,2e4),(3000,6000),(1600,3000),(800,1600),(0,800)):
    for p,co,sd in [(p,co,sd) for sd in(0,1) for p,co in enumerate((['#5b7f45','#466b3c','#7d9450','#4f7a52','#8a9a4c'],['#7c8448','#6b7642','#929050'],['#98905a','#8a8452','#aa9a68']))]:
        m=(D_>=lo)&(D_<hi)&(T==p)&((LT>.35)==sd); tn=np.array([1.12,1.02,.82]) if sd else np.array([.60,.66,.88]); fg=.6*(1-np.exp(-lo/6000)); BR.crowns(c,h,X[m],Y[m],R[m],[BR.hx(z)*tn*(1-fg)+np.array([.74,.66,.66])*fg for z in co],seed=p+int(lo),n=22 if lo<1600 else 11,size=.34)
h=np.where(sky,cv2.GaussianBlur(h,(0,0),1.2)*.45,h).astype('f4'); c=BR.grade(BR.light(c,h,.6),1.06,1.04); BR.save(c,'hg/tmp/front.png' if SC<1 else 'hg/art/front.png'); print(round(time.time()-t0) if 'time' in dir() else '')
