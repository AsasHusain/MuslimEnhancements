import sys,json,numpy as np,geopandas as gpd; sys.path.insert(0,'ls/src'); from pva import run
RAIN=np.array([232.8,119.2,440,205,65,86,43,510,340,360])   # mm a year, 2008 to 2017, PCRWR 2023, table 9
def rains(n,yrs,r):   # drawn in runs of three years so droughts stay together, as they do in the record
    o=np.zeros((n,yrs+3)); 
    for y in range(0,yrs+1,3): s=r.integers(0,10,n); [o.__setitem__((slice(None),y+k),RAIN[(s+k)%10]) for k in range(3)]
    return o[:,:yrs+1]
def herd(add,K,yrs,ad,j1,j2,b,a1,mx,dry=.8,n=1000,seed=3,pred=0.,open_=False):
    r=np.random.default_rng(seed); W=rains(n,yrs,r); F=np.zeros((n,mx+1),int); M=F.copy(); out=np.zeros((n,yrs+1),int); rem=out.copy(); s=np.full(mx+1,ad); s[0]=j1; s[1]=j2; s[-1]=0; ix=np.arange(n)
    for y in range(yrs+1):
        for yy,f,m in add:
            if yy==y: 
                for _ in range(f): F[ix,r.integers(2,5,n)]+=1
                for _ in range(m): M[ix,r.integers(2,5,n)]+=1
        N=F.sum(1)+M.sum(1)
        for i in np.flatnonzero(N>K):
            d=N[i]-K; rem[i,y]=d; keep=max(3,F[i,a1:].sum()//4)
            while d>0:
                if M[i,2:].sum()>keep: a=2+np.flatnonzero(M[i,2:])[-1]; M[i,a]-=1
                elif r.random()<.5 and M[i].sum()>keep: a=np.flatnonzero(M[i])[0]; M[i,a]-=1
                else: a=np.flatnonzero(F[i])[0]; F[i,a]-=1
                d-=1
        out[:,y]=F.sum(1)+M.sum(1); w=W[:,y]; q=np.where(w<70,dry,np.where(w<130,(1+dry)/2,1.))[:,None]; F2=r.binomial(F,s*q*(1-pred)); M2=r.binomial(M,s*q*.97*(1-pred)); d=out[:,y]/K; b_=b*np.clip(1.25-.5*d,.4,1)*(M2[:,a1:].sum(1)>0)*np.where(w<70,.65,np.where(w<130,.85,1)); ba=r.poisson(F2[:,a1:].sum(1)*b_); bf=r.binomial(ba,.5); F=np.roll(F2,1,1); M=np.roll(M2,1,1); F[:,0]=bf; M[:,0]=ba-bf
    return out,rem
P=dict(chi=dict(ad=.88,j1=.66,j2=.83,b=1.35,a1=2,mx=13,dry=.93),bb=dict(ad=.88,j1=.68,j2=.84,b=1.35,a1=2,mx=14,dry=.90),nil=dict(ad=.90,j1=.68,j2=.85,b=1.25,a1=3,mx=16,dry=.92),khur=dict(ad=.95,j1=.78,j2=.90,b=.58,a1=4,mx=24,dry=.95),hog=dict(ad=.88,j1=.68,j2=.84,b=1.1,a1=1,mx=13,dry=.97),bara=dict(ad=.94,j1=.76,j2=.89,b=.82,a1=3,mx=18,dry=.97))
PL=dict(chi=([(1,30,12),(2,30,12)],700,.05),bb=([(1,60,25),(2,60,25)],900,.04),nil=([(1,20,8),(3,15,7)],350,.02),khur=([(5,9,4),(7,8,3)],120,0),hog=([(3,20,9),(4,20,9)],400,.02),bara=([(7,13,7),(8,13,7)],150,.01))
q=lambda o:[int(v) for v in np.percentile(o,[10,50,90])]
if __name__=='__main__':
    # test: the Little Rann count, 720 in 1976 to 7,672 in 2024, with room left open
    t,_=herd([(0,360,360)],30000,48,**{**P['khur'],'dry':.95},n=200); print('khur test: 720 in 1976; model 1983, 2014, 2024',q(t[:,7]),q(t[:,38]),q(t[:,48]),'counted 1989, 4451, 7672'); R={'test':dict(p10=np.percentile(t,10,0).tolist(),p50=np.percentile(t,50,0).tolist(),p90=np.percentile(t,90,0).tolist())}
    for k,(a,K,pr) in PL.items():
        o,m=herd(a,K,40,**P[k],pred=pr); R[k]=dict(p10=np.percentile(o,10,0).tolist(),p50=np.percentile(o,50,0).tolist(),p90=np.percentile(o,90,0).tolist(),lost=float((o[:,-1]<2).mean()),sur=float(m[:,20:].mean()),K=K,n=sum(f+m_ for _,f,m_ in a)); print(k,{y:q(o[:,y]) for y in(10,20,40)},'lost %.3f'%R[k]['lost'],'surplus %.0f'%R[k]['sur'])
    # wild ass on village land as well
    o,m=herd(PL['khur'][0]+[(9,8,3)],450,40,**P['khur']); R['khur_open']=dict(p10=np.percentile(o,10,0).tolist(),p50=np.percentile(o,50,0).tolist(),p90=np.percentile(o,90,0).tolist(),K=450); print('khur with village land',{y:q(o[:,y]) for y in(10,20,40)})
    F=[(8,4,2),(10,3,1),(12,2,1),(14,1,0)]; o=run([(y-8,f,m) for y,f,m in F],35,32,600,ci=3.6,ex=4); o=np.hstack([np.zeros((len(o),8),int),o]); R['rhino']=dict(p10=np.percentile(o,10,0).tolist(),p50=np.percentile(o,50,0).tolist(),p90=np.percentile(o,90,0).tolist(),lost=float((o[:,-1]<2).mean()),K=35,n=14); print('rhino',{y:q(o[:,y]) for y in(12,20,40)},R['rhino']['lost'])
    json.dump(R,open('ls/data/herd.json','w'))
    # grass on Panjkot. mean of dry and wet season grass over 20 Cholistan sites, scaled with rain, half of it eaten
    Z=gpd.read_file('ls/data/zones.gpkg').set_index('name'); ha=Z.ac*.404686; g0=(263.22+370.22)/2; use=.5; gr=lambda z,rn:ha[z]*g0*np.clip(rn/RAIN.mean(),.25,1.6)*use/1000
    eat=dict(chi=(700,.22),bb=(900,.37),nil=(120,1.6),khur=(120,2.0)); E={k:a*b for k,(a,b) in eat.items()}; dem=sum(E.values()); sup=[float(gr('Panjkot',r)) for r in RAIN]; cow=8.75*365/1000; av=float(gr('Panjkot',RAIN.mean()))
    print('Panjkot grass that can be eaten, t: average',round(av),'by year',[round(x) for x in sup],'wild herds eat',round(dem),{k:round(v) for k,v in E.items()}); left=av-dem; print('left in an average year t',round(left),'cows for four months',round(left/(8.75*120/1000)),'short in',sum(x<dem for x in sup),'of 10 years')
    v=25000; rent={z:float(gr(z,RAIN.mean()))*v/1e6 for z in('2015 fence','2022 fence','Panjkot')}; print('grass value Rs m a year at Rs 25/kg',rent,'cows a year on 2022 fence',round(float(gr('2022 fence',RAIN.mean()))/cow))
    ppl=6000; hd=1381239/276674; print('head a person',hd,'20 villages head',ppl*hd,'cows',460602/276674*ppl)
    cu=28.3168e-3*31.536e6; mg=3785.41; T=json.load(open('ls/data/des.json'))['Ladam Sar']; lake=T['water']*4046.86*1.8+T['reed']*4046.86*1.5; W=dict(lake=lake/cu,oldlake=4780*4046.86*1.8/cu,people20=2334*mg*ppl/276674/cu,deficit=876*mg/cu,all=2334*mg/cu); print('cusecs all year',W)
    json.dump(dict(sup=sup,rain=RAIN.tolist(),dem=dem,eat=E,avg=av,left=left,rent=rent,W=W,gr22=float(gr('2022 fence',RAIN.mean()))),open('ls/data/food.json','w'))
