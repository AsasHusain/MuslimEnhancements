"""Rank proposed lines: residents newly reached plus new homes served per PKR bn, added greedily so overlaps are not counted twice."""
import numpy as np,geopandas as gpd,pandas as pd,yaml; from scipy.spatial import cKDTree
S=gpd.read_file('r2/data/processed/transit.gpkg',layer='stations'); L=gpd.read_file('r2/data/processed/transit.gpkg',layer='lines').set_index('id'); g=pd.read_csv('r2/data/processed/access_grid.csv'); I=yaml.safe_load(open('r2/config/finance.yaml'))['inputs']; H=yaml.safe_load(open('r2/config/housing.yaml'))
c=gpd.read_file('r2/data/processed/cells_f.gpkg'); c=c[c.use_F>0]; hm=np.array([H['density'][u]['du_ac']*a for u,a in zip(c.use_F,c.dev_acres)]); CX=np.c_[c.centroid.x,c.centroid.y]; X=g[['x','y']].to_numpy(); P=g['pop'].to_numpy()
xy=lambda l:np.c_[S[S.line==l].geometry.x,S[S.line==l].geometry.y]; have=np.vstack([xy('OL'),xy('MB')]); left=[l for l in L.index if L.status[l]!='existing']; R=[]; it=1500
while left:
    best=None
    for l in left:
        s=np.vstack([have,xy(l)]); p=P[(cKDTree(s).query(X)[0]<=it)&(cKDTree(have).query(X)[0]>it)].sum(); h=hm[(cKDTree(s).query(CX)[0]<=it)&(cKDTree(have).query(CX)[0]>it)].sum(); k=L.length_km[l]*I['brt_km' if L['mode'][l]=='brt' else 'rail_km']['v']/1000; u=(p/5.69+h)*I['cap']['v']*0+(p/5.69+h); r=u/k
        if best is None or r>best[1]: best=(l,r,p,h,k,u)
    l,r,p,h,k,u=best; ann=u*.018/1000; R.append(dict(id=l,name=L.name[l] if False else L.loc[l,'name'],mode=L['mode'][l],km=L.length_km[l],cost_bn=round(k,1),new_residents=round(p),new_homes=round(h),households_per_bn=round(r),benefit_bn_yr=round(ann,2),yield_pct=round(100*ann/k,1))); have=np.vstack([have,xy(l)]); left.remove(l)
T=pd.DataFrame(R); T['decision']=np.where(T.yield_pct>=yaml.safe_load(open('r2/config/network.yaml'))['commit_yield_pct'],'commit in stages','safeguard, gate 2'); dm=dict(zip(T.id,T.decision)); L=L.reset_index(); L['decision']=L.id.map(dm).fillna('existing'); S['decision']=S.line.map(dm).fillna('existing'); L.to_file('r2/data/processed/transit.gpkg',layer='lines'); S.to_file('r2/data/processed/transit.gpkg',layer='stations'); T.to_csv('r2/data/processed/transit_rank.csv',index=False); print(T.to_string()); print(T.groupby('decision')[['km','cost_bn']].sum())
