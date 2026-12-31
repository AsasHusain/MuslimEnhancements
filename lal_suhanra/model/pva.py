import numpy as np,json
# individual-based model, females and males by age; calving interval tuned so 7 founders of 1984-85 give about 53 in 2026
def run(add,K,yrs,n=1500,ci=3.4,fl=.04,poach=0,seed=1,ex=0):
    r=np.random.default_rng(seed); out=np.zeros((n,yrs+1),'i4')
    for s in range(n):
        A=np.zeros((0,3)) # sex(1=F),age,years since calf
        for y in range(yrs+1):
            for (yy,f,m) in add:
                if yy==y: A=np.vstack([A]+[[[1,r.integers(5,12),r.integers(0,3)]] for _ in range(f)]+[[[0,r.integers(6,13),0]] for _ in range(m)])
            if ex and y>0 and y%ex==0 and len(A)<K and len(A)>0: A=np.vstack([A,[[1,6,0]]])
            out[s,y]=len(A)
            if len(A)==0: continue
            a=A[:,1]; q=np.where(a<1,.13,np.where(a<5,.035,np.where(a<30,np.where(A[:,0]==1,.018,.028),.13)))
            if r.random()<fl: q=q+.05
            A=A[r.random(len(A))>q]; a=A[:,1]
            for _ in range(poach):
                if len(A) : A=np.delete(A,r.integers(len(A)),0)
            a=A[:,1]
            mal=((A[:,0]==0)&(a>=8)).any(); slow=1 if len(A)<.7*K else max(.15,1-(len(A)/K-.7)/.45); f=(A[:,0]==1)&(a>=6)&(a<33)&(A[:,2]>=2); k=int((r.random(f.sum())<slow/(ci-1.5)).sum()) if mal else 0
            idx=np.flatnonzero(f); 
            if k: A[idx[:k],2]=-1
            A[:,1]+=1; A[:,2]+=1
            if k: A=np.vstack([A,np.c_[(r.random(k)<.5).astype(float),np.zeros(k),np.zeros(k)]])
            if len(A)>K: A=np.delete(A,r.permutation(len(A))[:len(A)-K],0)   # surplus moved to other sites
    return out
if __name__=='__main__':
    for ci in(3.0,3.5,4.0): o=run([(0,5,2)],200,42,600,ci=ci); print('Dudhwa test, interval',ci,np.percentile(o[:,-1],[10,50,90]))
