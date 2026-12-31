import sys; sys.path.insert(0,'jl/src'); from base import *; import json,rasterio,pandas as pd
from rasterio import features; from rasterio.transform import from_bounds as fb
G='jl/gis/jallo.gpkg'; P=gpd.read_file(G,layer='plots'); R=gpd.read_file(G,layer='reserves'); acre=4046.86; F={}
r=rasterio.open('r2/data/raw/hrsl.tif'); a=r.read(1); a=np.where(np.isfinite(a)&(a>0),a,0); i=np.argwhere(a>0); x,y=r.transform*(i[:,1]+.5,i[:,0]+.5); v=a[i[:,0],i[:,1]]; pts=gpd.GeoSeries(gpd.points_from_xy(x,y),crs=4326).to_crs(C); bl=rd('division_boundary').query("subtype=='country'").geometry.union_all()
_k=((pts.x>440000)&(pts.x<468000)&(pts.y>3474000)&(pts.y<3512000)).values; pts=pts[_k]; v=v[_k]
D=np.load('jl/data/design.npz'); px=((pts.x.values-B[0])/10).astype(int); py=((B[3]-pts.y.values)/10).astype(int); ins=(px>=0)&(px<2600)&(py>=0)&(py<3000); pk=np.zeros(len(pts),bool); pk[ins]=D['pk'][py[ins],px[ins]]; pk|=(pts.x.values<B[0])
U=R.union_all().buffer(20).simplify(25); J=R[R.res.isin(['JF','RT'])].union_all().buffer(20).simplify(25); d=shapely.distance(shapely.points(pts.x.values,pts.y.values),U); dj=shapely.distance(shapely.points(pts.x.values,pts.y.values),J)
for k in(1,2,5): F[f'pop_{k}km']=float(v[(d<k*1000)&pk].sum()); F[f'pop_jallo_{k}km']=float(v[(dj<k*1000)&pk].sum())
F['pop_link']=float(v[(shapely.distance(shapely.points(pts.x.values,pts.y.values),gpd.read_file(G,layer='links').union_all().buffer(20).simplify(25))<1000)&pk].sum())
c=pd.read_csv('r2/data/processed/climate_monthly.csv',index_col=0,parse_dates=True); c=c[c.index.year>=1996]; dm=c.index.days_in_month; lat=np.radians(31.57); doy=c.index.dayofyear-15; dr=1+.033*np.cos(2*np.pi*doy/365); de=.409*np.sin(2*np.pi*doy/365-1.39); ws=np.arccos(-np.tan(lat)*np.tan(de)); Ra=37.586*dr*(ws*np.sin(lat)*np.sin(de)+np.cos(lat)*np.cos(de)*np.sin(ws)); 
# monthly extremes overstate the daily range; use mean +/- a typical 13 C day range
et=.0023*.408*Ra*(c.T2M+17.8)*np.sqrt(13)*dm; F['eto_mm']=float(et.groupby(et.index.year).sum().mean()); F['rain_mm']=float((c.PRECTOTCORR*dm).groupby(c.index.year).sum().mean())
F['acres']=float(P.acres.sum()); n=P[P.res!='JF']; F['new_acres']=float(n.acres.sum())
for t in('trees','crop2','crop1','bare','built','water'): F['now_'+t]=float((n[t]*n.acres/100).sum()); 
b=P[P.tenure.str.startswith('Buy')]; F['buy_crop_acres']=float(((b.crop1+b.crop2)*b.acres/100).sum()); F['buy_farmed_trees']=float((b.trees*b.acres/100).sum())
F['tenure']=P.groupby('tenure').acres.sum().round(0).to_dict(); F['hab']={k:float((P[k]*P.acres/100).sum()) for k in P if k.startswith('h') and k[1:].isdigit()}
F['by_res']={k:{'plots':len(g),'acres':g.acres.sum(),'homes_kept_acres':g.stay.sum(),**g.groupby('tenure').acres.sum().to_dict()} for k,g in P.groupby('res')}
F['under1km']=[k for k in P.res.unique() if P[P.res==k].border_km.min()<1]; F['small_sheds']=int(n.bld.sum())
hb=rd('building'); hb=hb[(hb.area>=40)]; k=gpd.read_file(G,layer='homes_kept').union_all(); q=hb[hb.within(k.buffer(8))]; R2=gpd.read_file('jl/gis/outl.gpkg').query("res!='JF'").union_all(); F['bld_kept_inside']=int(q.within(R2.buffer(1)).sum())
json.dump(F,open('jl/data/facts.json','w'),indent=1); print(json.dumps(F,indent=0))
lc=rasterio.open('data/raster/s2_20181025.tif'); print(lc.bounds)
