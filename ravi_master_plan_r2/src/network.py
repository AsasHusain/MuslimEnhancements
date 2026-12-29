"""Road and rail graphs from Overture segments; routed transit lines; station catchments; travel-time surfaces."""
import numpy as np,geopandas as gpd,pandas as pd,shapely,yaml,json,pyarrow.parquet as pq,rasterio
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra; from scipy.spatial import cKDTree; from shapely.ops import substring,nearest_points
C=yaml.safe_load(open('r2/config/network.yaml')); V=C['speeds_kmh']
s=pq.read_table('data/overture/segment.parquet',columns=['subtype','class','connectors','geometry']).to_pandas(); g=gpd.GeoSeries(shapely.from_wkb(s.geometry.values),crs=4326).to_crs(32643).values
ok=shapely.intersects(g,shapely.box(404000,3466000,461000,3520000)); s=s[ok].reset_index(drop=True); g=np.asarray(g)[ok]
def build(m,w):
    A=[];B=[];L=[];Wt=[];G=[];ids={}
    for c,k,q in zip(s.connectors[m],s['class'][m],g[m]):
        c=sorted(((x['at'],x['connector_id']) for x in c)); ln=q.length
        for (a,i),(b,j) in zip(c[:-1],c[1:]):
            if b<=a: continue
            p=substring(q,a,b,normalized=True) if len(c)>2 else q
            A.append(ids.setdefault(i,len(ids))); B.append(ids.setdefault(j,len(ids))); L.append(ln*(b-a)); Wt.append(w(k)); G.append(p)
    n=len(ids); XY=np.zeros((n,2)); A,B=np.array(A),np.array(B); G=np.array(G,object); XY[A]=shapely.get_coordinates(shapely.get_point(G,0)); XY[B]=shapely.get_coordinates(shapely.get_point(G,-1)); return A,B,np.array(L),np.array(Wt),G,XY
def mat(A,B,W,n): 
    o=np.argsort(-W); A,B,W=A[o],B[o],W[o]; d={}; k=np.minimum(A,B).astype('i8')*n+np.maximum(A,B); u=pd.Series(W,index=k).groupby(level=0).min(); i,j=(u.index.values//n),(u.index.values%n); return coo_matrix((np.r_[u.values,u.values],(np.r_[i,j],np.r_[j,i])),shape=(n,n)).tocsr()
rd=(s.subtype=='road')&s['class'].isin(V); R=build(rd.values,lambda k:V[k]); nR=len(R[5]); tmin=R[2]/1000/R[3]*60; MT=mat(R[0],R[1],tmin,nR)
pref=dict(motorway=4,trunk=1,primary=1,secondary=1.15,tertiary=1.5,unclassified=2.5,residential=5,living_street=7); iv={v:k for k,v in V.items()}; MP=mat(R[0],R[1],R[2]*np.array([pref[iv[v]] for v in R[3]]),nR)
def rail():
    A=[];B=[];L=[];G=[];ids={}
    for q in g[(s.subtype=='rail').values]:
        k=max(int(np.ceil(q.length/150)),1)
        for i in range(k):
            p=substring(q,i/k,(i+1)/k,normalized=True); c=shapely.get_coordinates(p); a,b=[ids.setdefault(tuple(np.round(v,1)),len(ids)) for v in(c[0],c[-1])]
            if a!=b: A.append(a);B.append(b);L.append(p.length);G.append(p)
    XY=np.array(list(ids)); return np.array(A),np.array(B),np.array(L),np.ones(len(A)),np.array(G,object),XY
Rl=rail(); nL=len(Rl[5]); rl_sub=(s.subtype=='rail')
E={}
for nm,(A,B,L,W,G,XY) in (('road',R),('rail',Rl)): 
    d={}
    for a,b,l,q in zip(A,B,L,G): 
        k=(min(a,b),max(a,b)); 
        if k not in d or l<d[k].length: d[k]=q
    E[nm]=d
MR=mat(Rl[0],Rl[1],Rl[2],nL)
# join tiny breaks in mapped track (<40 m), recorded
t=cKDTree(Rl[5]); pr=t.query_pairs(40,output_type='ndarray'); add=mat(np.r_[Rl[0],pr[:,0]],np.r_[Rl[1],pr[:,1]],np.r_[Rl[2],np.maximum(np.hypot(*(Rl[5][pr[:,0]]-Rl[5][pr[:,1]]).T),.1)+5],nL); MR=add
def route(pts,M,XY,D,ok=None):
    ok=np.arange(len(XY)) if ok is None else ok; T=cKDTree(XY[ok]); P=[np.array([p[0]*1000,3400000+p[1]*1000]) for p in pts]; out=[]; tot=0; n=[int(ok[T.query(p)[1]]) for p in P]
    for a,b in zip(n[:-1],n[1:]):
        if a==b: continue
        d,pre=dijkstra(M,indices=a,return_predecessors=True); assert np.isfinite(d[b]),'unreachable'; c=b
        while c!=a: k=pre[c]; e=D.get((min(k,c),max(k,c))); out.append(e if e is not None else shapely.LineString([XY[k],XY[c]])); c=k
    return shapely.line_merge(shapely.union_all(out)),[float(np.hypot(*(XY[i]-p))) for i,p in zip(n,P)]
cl=np.isin(R[3],[V[k] for k in('trunk','primary','secondary','tertiary')]); okr=np.unique(np.r_[R[0][cl],R[1][cl]])
rows=[]; st=[]
for l in C['lines']:
    rail=l['mode'] in('rail','metro')
    try: q,off=route(l['pts'],MR if rail else MP,Rl[5] if rail else R[5],E['rail' if rail else 'road'],None if rail else okr)
    except AssertionError as e: print(l['id'],e); continue
    rows.append(dict(id=l['id'],name=l['name'],mode=l['mode'],status=l['status'],length_km=round(q.length/1000,2),geometry=q)); print(l['id'],l['mode'],round(q.length/1000,1),'km parts',shapely.get_num_geometries(q),'max snap',round(max(off)),'straight',round(sum(np.hypot(*(np.array(a)-b)) for a,b in zip(l['pts'][:-1],np.array(l['pts'][1:]))),1))
    if l['id']=='OL': P=[(p[0],p[1]) for p in l['pts']]
    elif rail: P=[(c.x/1000,c.y/1000-3400) for c in (nearest_points(q,shapely.Point(a*1000,3400000+b_*1000))[0] for a,b_ in l['pts'])]
    else:
        m=q if q.geom_type=='LineString' else max(q.geoms,key=lambda z:z.length); k=max(int(round(m.length/1100)),1); P=[(c.x/1000,c.y/1000-3400) for c in (m.interpolate(i/k,normalized=True) for i in range(k+1))]
    st+=[dict(line=l['id'],mode=l['mode'],status=l['status'],geometry=shapely.Point(x*1000,3400000+y*1000)) for x,y in P]
TL=gpd.GeoDataFrame(rows,crs=32643); ST=gpd.GeoDataFrame(st,crs=32643); TL.to_file('r2/data/processed/transit.gpkg',layer='lines'); ST.to_file('r2/data/processed/transit.gpkg',layer='stations')
np.savez_compressed('r2/data/processed/graph.npz',xy=R[5],ip=MT.indptr,ix=MT.indices,dt=MT.data); 

import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(17,16)); r=gpd.GeoSeries(g[(s['class'].isin(['motorway','trunk','primary'])).values]); r.plot(ax=ax,color='#bbb',lw=.7); gpd.GeoSeries(g[(s.subtype=='rail').values]).plot(ax=ax,color='k',lw=.6)
TL.plot(ax=ax,column='id',legend=True,cmap='tab20',lw=2.4); ST.plot(ax=ax,color='red',markersize=9); ax.set_xlim(412000,455000); ax.set_ylim(3472000,3516000); f.savefig('r2/qa/net.jpg',dpi=65,bbox_inches='tight')
