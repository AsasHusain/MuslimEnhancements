import numpy as np,json,sys; from pva import run
# females and males by year of age, 1,000 herds at once
def herd(add,K,yrs,ad,j1,j2,b,a1,mx,n=1000,bad=.06,badq=.75,seed=3,pred=0.):
    r=np.random.default_rng(seed); F=np.zeros((n,mx+1),int); M=F.copy(); out=np.zeros((n,yrs+1),int); rem=np.zeros((n,yrs+1),int); s=np.full(mx+1,ad); s[0]=j1; s[1]=j2; s[-1]=0
    for y in range(yrs+1):
        for yy,f,m in add:
            if yy==y: 
                for _ in range(f): F[np.arange(n),r.integers(2,5,n)]+=1
                for _ in range(m): M[np.arange(n),r.integers(2,5,n)]+=1
        N=F.sum(1)+M.sum(1); ov=N>K
        for i in np.flatnonzero(ov):   # surplus taken out of adult males first, then young of both sexes
            d=N[i]-K; rem[i,y]=d; keep=max(3,F[i,a1:].sum()//4)
            while d>0:
                if M[i,2:].sum()>keep: a=2+np.flatnonzero(M[i,2:])[-1]; M[i,a]-=1
                elif r.random()<.5 and M[i].sum()>keep: a=np.flatnonzero(M[i])[0]; M[i,a]-=1
                else: a=np.flatnonzero(F[i])[0]; F[i,a]-=1
                d-=1
        out[:,y]=F.sum(1)+M.sum(1); q=np.where(r.random(n)<bad,badq,1.)[:,None]; F2=r.binomial(F,s*q*(1-pred)); M2=r.binomial(M,s*q*.97*(1-pred)); d=out[:,y]/K; b_=b*np.clip(1.25-.5*d,.4,1)*(M2[:,a1:].sum(1)>0); ba=r.poisson(F2[:,a1:].sum(1)*b_); bf=r.binomial(ba,.5); F=np.roll(F2,1,1); M=np.roll(M2,1,1); F[:,0]=bf; M[:,0]=ba-bf
    return out,rem
P=dict(bara=dict(ad=.94,j1=.76,j2=.89,b=.82,a1=3,mx=18),hog=dict(ad=.88,j1=.68,j2=.84,b=1.1,a1=1,mx=13),nil=dict(ad=.90,j1=.68,j2=.85,b=1.25,a1=3,mx=16),bb=dict(ad=.88,j1=.68,j2=.84,b=1.35,a1=2,mx=14),chi=dict(ad=.88,j1=.66,j2=.83,b=1.35,a1=2,mx=13),buf=dict(ad=.95,j1=.80,j2=.91,b=.42,a1=4,mx=25))
q=lambda o:[int(v) for v in np.percentile(o,[10,50,90])]
if __name__=='__main__':
    t,_=herd([(y,8,4) for y in range(8)],900,11,**P['bara']); print('Satpura test: 98 moved in 2015 to 2023, model 2023 and 2026',q(t[:,8]),q(t[:,11]),'counted 172 and 303')
    t,_=herd([(0,38,25)],900,42,**P['buf']); print('Koshi test 1976 to 2009, 2018',q(t[:,33]),q(t[:,42]),'counted 219 and 441')
    PL=dict(bara=([(8,13,7),(9,13,7),(10,13,7)],500),hog=([(3,17,8),(8,26,14),(9,26,14)],1000),nil=([(3,5,3),(7,13,7),(9,13,7)],300),bb=([(4,20,10),(5,20,10)],800),chi=([(9,14,6),(10,14,6)],100),buf=([(12,8,4),(14,8,4),(17,4,2)],150))
    R={}
    for k,(a,K) in PL.items():
        o,m=herd(a,K,40,**P[k],pred=.03 if k!='buf' else 0); y0=a[0][0]; R[k]=dict(p10=np.percentile(o,10,0).tolist(),p50=np.percentile(o,50,0).tolist(),p90=np.percentile(o,90,0).tolist(),lost=float((o[:,-1]<2).mean()),sur=float(m[:,31:].mean()),K=K,start=y0); print(k,'y10,15,20,30,40',[int(R[k]['p50'][y]) for y in(10,15,20,30,40)],'lost',R[k]['lost'],'surplus a year',round(R[k]['sur'],1))
    F25=[(4,4,2),(6,3,1),(8,2,1),(10,2,1),(12,2,1),(14,2,1),(16,2,1)]; o=run([(y-4,f,m) for y,f,m in F25],80,36,600,ci=3.6,ex=8); z=np.zeros((len(o),4),int); o=np.hstack([z,o]); R['rhino']=dict(p10=np.percentile(o,10,0).tolist(),p50=np.percentile(o,50,0).tolist(),p90=np.percentile(o,90,0).tolist(),lost=float((o[:,-1]<2).mean()),K=80,start=4); print('rhino',[R['rhino']['p50'][y] for y in(10,15,20,30,40)],R['rhino']['lost'])
    json.dump(R,open('herd.json','w'))
    # food
    T=json.load(open('ground_cover.json'))['table']; ha=.404686; Y={'Tall grass':10,'Short grass':5,'Reed marsh':9,'Salt grass':2.5,'Bar savanna':2.5,'Thorn scrub':1.5,'Dhaak woodland':1.5,'Old shisham and simal forest':1.,'Shisham and mulberry woodland':1.5,'Waterside forest':1.5}
    zs=['Rhino Ground','North Rhino Ground']+[k for k in T if k in('Narain Sar Passage','Narain Sar Kallar','Mundeke Bar','Shah Inayat Jheel','Saharan Bela','Old Beas Channels','Desuwala Kallar')]; tot={}
    for z_ in zs:
        for c,a in T[z_].items():
            if c!='total': tot[c]=tot.get(c,0)+a
    g={c:a*ha*Y.get(c,0) for c,a in tot.items()}; sup=sum(g.values()); eat=dict(rhino=(80,8.),buf=(150,4.7),bara=(500,1.2),hog=(1000,.38),nil=(300,1.5),bb=(800,.37),chi=(100,.25),boar=(300,.4)); e={k:n*t for k,(n,t) in eat.items()}; print('acres',tot,'\nforage t',round(sup),{k:round(v) for k,v in g.items()},'eat',e,sum(e.values()),sum(e.values())/sup)
    w=dict(bara=130,hog=35,nil=140,bb=30,chi=20,boar=45); bm=sum(eat[k][0]*w[k] for k in w)/1000; print('prey biomass t',bm,'ten percent',bm*.1,'lions fed at 3.4 t',bm*.1/3.4)
    json.dump(dict(supply=g,eat=e,prey=bm,acres=tot),open('food.json','w'))
