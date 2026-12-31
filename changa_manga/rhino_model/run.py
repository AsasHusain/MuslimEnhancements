import sys; sys.path.insert(0,'.'); from model import run; import numpy as np,json; from concurrent.futures import ProcessPoolExecutor as P
F19=[(0,4,2),(2,3,1),(4,2,1),(6,2,1),(8,2,1)]; F10=[(0,4,2),(2,3,1)]
S={'dud':([(0,5,2)],200,42,{}),'pair':([(0,1,1)],32,50,{}),'five':([(0,3,2)],20,50,{}),'ten':(F10,32,50,{}),'plan':(F19,32,50,dict(ex=8)),'poach':(F19,32,50,dict(ex=8,poach=1)),'plan1':(F19,20,50,dict(ex=8))}
def j(k): a,K,y,o=S[k]; return k,run(a,K,y,1000,ci=3.6,**o)
if __name__=='__main__':
    R={}
    with P(4) as p:
        for k,o in p.map(j,S): R[k]=dict(p10=np.percentile(o,10,0).tolist(),p50=np.percentile(o,50,0).tolist(),p90=np.percentile(o,90,0).tolist(),ext=float((o[:,-1]<2).mean()),mean=o.mean(0).round(1).tolist()); print(k,'end',[np.percentile(o[:,-1],q) for q in(10,50,90)],'lost',R[k]['ext'],'y10,y20',R[k]['p50'][10],R[k]['p50'][20])
    json.dump(R,open('results.json','w'))
