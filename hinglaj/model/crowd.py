# hour by hour queue for the cave: 300,000 people, today's three days against the plan
import numpy as np,json
day=np.array([.3,.3,.3,.5,1,1.4,1.6,1.6,1.5,1.3,1.0,.8,.7,.7,.9,1.2,1.5,1.6,1.5,1.3,1.0,.8,.6,.4]); day/=day.sum()
def run(N,w,cap,hrs=24):
    w=np.array(w)/sum(w); a=np.concatenate([N*x*day for x in w]+[np.zeros(24*20)]); q=0; Q=[]; out=[]
    for h,x in enumerate(a): q+=x; s=min(q,cap if h%24<hrs else 0); q-=s; Q.append(q); out.append(s)
    Q=np.array(Q); return Q,int(Q.max()),float(Q.max()/cap),int(np.nonzero(Q>1)[0].max()+1 if (Q>1).any() else 0)
R={}
for c in(600,1200,2400): Q,m,w,e=run(3e5,[.3,.4,.3],c); R[f'now {c}']=(m,w,e/24); print('3 days cap',c,'longest queue',m,'wait h',round(w,1),'cleared day',round(e/24,1),'share served in 72 h',round(min(1,(3e5-Q[71])/3e5),2))
# plan: cave by lottery/booking one lane in, one out; forecourt darshan for everyone
for d,cap in((7,3600),(9,3600),(9,3000),(7,3000)): Q,m,w,e=run(3e5,[1]*d,cap,20); print('plan',d,cap,m,round(w,2),'per day',round(3e5/d))
json.dump({k:v for k,v in R.items()},open('hg/data/crowd.json','w'))
