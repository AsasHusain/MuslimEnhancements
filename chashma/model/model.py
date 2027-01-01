import sys,json,numpy as np; sys.path[:0]=['ls/src']; from pva import run
def herd(add,K,yrs,ad,j1,j2,b,a1,mx,n=1000,seed=3,pred=0.,pf=1/12,fl=(.10,.25),start=0):
    r=np.random.default_rng(seed); F=np.zeros((n,mx+1),int); M=F.copy(); out=np.zeros((n,yrs+1),int); s=np.full(mx+1,ad); s[0]=j1; s[1]=j2; s[-1]=0; ix=np.arange(n)
    for _ in range(start): (F if r.random()<.6 else M)[ix,r.integers(1,6,n)]+=1
    for y in range(yrs+1):
        for yy,f,m in add:
            if yy==y:
                for _ in range(f): F[ix,r.integers(2,5,n)]+=1
                for _ in range(m): M[ix,r.integers(2,5,n)]+=1
        N_=F.sum(1)+M.sum(1)
        for i in np.flatnonzero(N_>K):
            d=N_[i]-K; keep=max(3,F[i,a1:].sum()//4)
            while d>0:
                if M[i,2:].sum()>keep: a=2+np.flatnonzero(M[i,2:])[-1]; M[i,a]-=1
                elif r.random()<.5 and M[i].sum()>keep: a=np.flatnonzero(M[i])[0]; M[i,a]-=1
                else: a=np.flatnonzero(F[i])[0]; F[i,a]-=1
                d-=1
        out[:,y]=F.sum(1)+M.sum(1); fd=(r.random(n)<pf)[:,None]; q=np.ones((n,mx+1)); q=np.where(fd,1-fl[0],1.); q=np.repeat(q,mx+1,1); q[:,0]=np.where(fd[:,0],1-fl[1],1.)
        F2=r.binomial(F,s*q*(1-pred)); M2=r.binomial(M,s*q*.97*(1-pred)); d=out[:,y]/K; b_=b*np.clip(1.25-.5*d,.4,1)*(M2[:,a1:].sum(1)>0); ba=r.poisson(F2[:,a1:].sum(1)*b_); bf=r.binomial(ba,.5); F=np.roll(F2,1,1); M=np.roll(M2,1,1); F[:,0]=bf; M[:,0]=ba-bf
    return out
P=dict(hog=dict(ad=.87,j1=.62,j2=.82,b=1.1,a1=1,mx=13),bara=dict(ad=.94,j1=.74,j2=.88,b=.82,a1=3,mx=18),buf=dict(ad=.945,j1=.74,j2=.88,b=.44,a1=4,mx=24),uri=dict(ad=.91,j1=.65,j2=.85,b=1.0,a1=2,mx=12),chi=dict(ad=.88,j1=.62,j2=.82,b=1.2,a1=1,mx=12))
PL=dict(hog=([(3,30,12),(4,30,12),(6,20,8)],850,.03,0,(.18,.40)),bara=([(6,14,7),(7,14,7),(9,8,4)],250,.01,0,(.08,.22)),buf=([(7,7,3),(9,5,2)],45,0,0,(.04,.12)),uri=([(3,18,8),(5,18,8)],220,.02,0,(.08,.25)),chi=([(3,16,6),(5,10,4)],100,.04,0,(.08,.25)))
q=lambda o:[int(v) for v in np.percentile(o,[10,50,90])]; pk=lambda o,**k:dict(p10=np.percentile(o,10,0).tolist(),p50=np.percentile(o,50,0).tolist(),p90=np.percentile(o,90,0).tolist(),lost=float((o[:,-1]<2).mean()),**k); R={}
t=herd([],400,33,**P['buf'],n=400,start=63,pf=1/12,fl=(.04,.12)); print('Koshi test, 63 in 1976, model 2009',q(t[:,33]),'counted 219'); R['ktest']=q(t[:,33])
for k,(a,K,pr,st,fl) in PL.items():
    o=herd(a,K,40,**P[k],pred=pr,start=st,fl=fl); R[k]=pk(o,K=K,n=sum(f+m for _,f,m in a)); print(k,{y:q(o[:,y]) for y in(10,20,40)},R[k]['lost'])
for k,fl in(('hog_nomound',(.45,.75)),): a,K,pr,st,_=PL['hog']; o=herd(a,K,40,**P['hog'],pred=pr,start=st,fl=fl); R[k]=pk(o,K=K); print(k,{y:q(o[:,y]) for y in(10,20,40)},R[k]['lost'])
K0=round(850*.76); o=herd(PL['hog'][0],K0,40,**P['hog'],pred=.03,start=0,fl=(.18,.40)); R['hog_core']=pk(o,K=K0); print('hog core only',q(o[:,20]),q(o[:,40]))
def rh(F,K): o=run([(y-8,f,m) for y,f,m in F],K,32,500,ci=3.6,ex=5,fl=1/12); return np.hstack([np.zeros((len(o),8),int),o])
F=[(8,4,2),(10,3,1),(12,3,1),(14,2,0)]; o=rh(F,60); R['rhino']=pk(o,K=60,n=16); print('rhino',{y:q(o[:,y]) for y in(12,20,40)},R['rhino']['lost']); o=rh(F[:3],45); R['rhino_core']=pk(o,K=45,n=14); print('rhino core',{y:q(o[:,y]) for y in(20,40)})
# gharial: 30 young a year for ten years, a third to a half lost in the first two years (Chitwan telemetry 25 to 50 per cent)
r=np.random.default_rng(1); n=1000; G=np.zeros((n,41),int); A=np.zeros((n,61),int); ad=np.zeros((n,41),int)
for y in range(41):
    if 5<=y<15: A[:,4]+=30
    s1=r.uniform(.70,.87,n)[:,None]; S=np.ones((n,61))*.96; S[:,0]=r.uniform(.02,.06,n); S[:,1:4]=.7; S[:,4:6]=s1; S[:,-1]=0; A=r.binomial(A,S); G[:,y]=A[:,2:].sum(1); ad[:,y]=A[:,12:].sum(1); nest=r.binomial(r.binomial(A[:,13:].sum(1),.55),.6); A=np.roll(A,1,1); A[:,0]=np.minimum(nest,25)*30
R['gha']=pk(G,K=250,n=300); R['gha_ad']=pk(ad,K=0); print('gharial',{y:q(G[:,y]) for y in(10,20,40)},'adults',q(ad[:,20]),q(ad[:,40]))
json.dump(R,open('ch/data/herd.json','w'))
