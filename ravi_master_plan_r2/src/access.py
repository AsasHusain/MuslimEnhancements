"""Multimodal travel time (walk + rail/metro/BRT) now and with the plan. Paratransit (today) and feeder buses (plan) run on trunk to tertiary roads at the speeds in network.yaml."""
import numpy as np,geopandas as gpd,pandas as pd,yaml,json,shapely
from scipy.sparse import csr_matrix,coo_matrix,bmat; from scipy.sparse.csgraph import dijkstra; from scipy.spatial import cKDTree
C=yaml.safe_load(open('r2/config/network.yaml')); Tm=C['transit']; g=np.load('r2/data/processed/graph.npz'); XY=g['xy']; n=len(XY); car=csr_matrix((g['dt'],g['ix'],g['ip']),shape=(n,n))
i,j=car.nonzero(); d=np.hypot(*(XY[i]-XY[j]).T)*1.08; d=np.maximum(d,1); w=csr_matrix((d/1000/Tm['walk_kmh']*60,(i,j)),shape=(n,n)); K=cKDTree(XY)
L=gpd.read_file('r2/data/processed/transit.gpkg',layer='lines'); S=gpd.read_file('r2/data/processed/transit.gpkg',layer='stations')
kmh=d/1000/np.maximum(np.asarray(car[i,j]).ravel(),1e-6)*60; rb=(kmh>18.5)&(kmh<45)     # trunk to tertiary roads carry paratransit today and feeder buses in the plan
def net(status_ok,v,pen):
    a=list(range(n))+[]; b=list(range(n,2*n)); t=[pen/2]*n; u=i[rb]<j[rb]; a+=list(i[rb][u]+n); b+=list(j[rb][u]+n); t+=list(d[rb][u]/1000/v*60); m=2*n
    for l,s in S.groupby('line',sort=False):
        q=L[L.id==l].iloc[0]
        if not status_ok(q.status): continue
        P=np.c_[s.geometry.x,s.geometry.y]; v=Tm[q['mode']]
        for k,p in enumerate(P):
            r=int(K.query(p)[1]); acc=np.hypot(*(XY[r]-p))/1000/Tm['walk_kmh']*60; a.append(r);b.append(m+k);t.append(acc+v['wait']/2)   # half on entry and half on exit keeps the graph symmetric
            if k: a.append(m+k-1);b.append(m+k);t.append(np.hypot(*(P[k]-P[k-1]))*1.12/1000/v['speed']*60)
        m+=len(P)
    A=coo_matrix((t+t,(a+b,b+a)),shape=(m,m)).tocsr(); W=coo_matrix(w); return (coo_matrix((W.data,(W.row,W.col)),shape=(m,m)).tocsr()+A)
for q in(L,S): q['status']=np.where(q.status=='existing','existing',q.decision)
N={'existing':net(lambda s:s=='existing',C['road_bus']['existing_kmh'],C['road_bus']['existing_penalty_min']),'plan':net(lambda s:'safe' not in s,C['road_bus']['plan_kmh'],C['road_bus']['plan_penalty_min']),'full':net(lambda s:True,C['road_bus']['plan_kmh'],C['road_bus']['plan_penalty_min'])}; near=lambda x,y:int(K.query([x*1000,3400000+y*1000])[1])
Z=np.load('r2/data/processed/scen20.npz'); pop=Z['pop']; k=10; ag=pop.reshape(240,k,275,k).sum((1,3)); iy,ix=np.nonzero(ag>1); P=np.c_[405000+(ix+.5)*200,3516000-(iy+.5)*200]; pw=ag[iy,ix]; dd,pn=K.query(P); acc=dd/1000/Tm['walk_kmh']*60
cells=gpd.read_file('r2/data/processed/cells_f.gpkg'); H=yaml.safe_load(open('r2/config/housing.yaml'))['density']; c=cells[cells.use_F>0].copy(); c['jobs']=[H[u]['jobs_ac']*a for u,a in zip(c.use_F,c.dev_acres)]; c['homes']=[H[u]['du_ac']*a for u,a in zip(c.use_F,c.dev_acres)]; c['node']=K.query(np.c_[c.centroid.x,c.centroid.y])[1]
gt=gpd.read_file('out/ravi_plan.gpkg',layer='park_gateways'); gn=K.query(np.c_[gt.geometry.x,gt.geometry.y])[1]; gpo=near(434.9,92.5); out={}; T={}
emp=c[c.use_F.isin([21,23,24,25,26,34])]
for nm,M in N.items():
    a=dijkstra(M,indices=gpo); pk=dijkstra(M,indices=gn,min_only=True); T[nm]=(a[pn]+acc); e={}
    e['pop_within_45min_core']=float(pw[a[pn]+acc<=45].sum()/pw.sum()); e['pop_within_60min_core']=float(pw[a[pn]+acc<=60].sum()/pw.sum()); e['pop_within_45min_park_gate']=float(pw[pk[pn]+acc<=45].sum()/pw.sum())
    J=emp.groupby(['town','use_F']).agg(node=('node','first'),jobs=('jobs','sum')).reset_index(); dj=dijkstra(M,indices=J.node.values)[:,pn]+acc; e['pop_mean_jobs_60min']=float(((dj<=60)*J.jobs.values[:,None]*pw).sum()/pw.sum()); e['jobs_total']=float(J.jobs.sum())
    e['town_minutes_to_core']={t:round(float(np.average(a[q.node.values],weights=q.homes+1))) for t,q in c.groupby('town')}; e['town_jobs_60min']={}
    for t,q in c.groupby('town'): s=q.sort_values('homes').node.values[-1]; z=dijkstra(M,indices=int(s)); e['town_jobs_60min'][t]=round(float(c.jobs[z[c.node.values]<=60].sum()))
    out[nm]=e
ca=dijkstra(car,indices=gpo); out['car_town_minutes_to_core']={t:round(float(np.average(ca[q.node.values],weights=q.homes+1))) for t,q in c.groupby('town')}
sx=np.c_[S.geometry.x,S.geometry.y]; 
for nm,m in (('existing',S.status=='existing'),('plan',~S.status.str.contains('safe')),('full',S.status!='')): u=cKDTree(sx[m.values]).query(P)[0]; out[nm]['pop_within_800m_station']=float(pw[u<=800].sum()); out[nm]['pop_within_1500m_station']=float(pw[u<=1500].sum())
q=c.assign(d=cKDTree(sx[(~S.status.str.contains('safe')).values]).query(np.c_[c.centroid.x,c.centroid.y])[0]); out['plan']['new_homes_within_1000m']=float(q.homes[q.d<=1000].sum()/q.homes.sum()); out['plan']['new_homes_within_1500m']=float(q.homes[q.d<=1500].sum()/q.homes.sum()); out['plan']['new_jobs_within_1500m']=float(q.jobs[q.d<=1500].sum()/q.jobs.sum()); out['frame_pop']=float(pw.sum())
json.dump(out,open('r2/data/processed/access.json','w'),indent=1); pd.DataFrame(dict(x=P[:,0],y=P[:,1],pop=pw,existing=T['existing'],plan=T['plan'])).to_csv('r2/data/processed/access_grid.csv',index=False); print(json.dumps(out,indent=0))
