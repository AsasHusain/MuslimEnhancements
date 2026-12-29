"""Scenarios A to F on one grid, one rule set. Metrics are like for like: new building land = proposed for building, not already built, not committed."""
import numpy as np,geopandas as gpd,pandas as pd,yaml,json,shapely
from rasterio.features import rasterize; from rasterio.transform import from_origin; from scipy import ndimage as ni; import rasterio; from rasterio.vrt import WarpedVRT; from rasterio.enums import Resampling
T=from_origin(405000,3516000,20,20); H,W=2400,2750; A=400/4046.8564224; S=np.load('r2/data/processed/suit20.npz'); F=np.load('r2/data/processed/flood_v2.npz'); C=gpd.read_file('r2/data/processed/cells_f.gpkg'); P=np.load('r2/data/processed/plan_r2.npz'); b=np.load('r2/data/processed/buildings10.npz'); Hs=yaml.safe_load(open('r2/config/housing.yaml'))
ru=gpd.read_file('data/georef/ruda.gpkg',layer='authority_boundary').union_all(); RU=F['ruda']; z=P['z'][::2,::2]; z1=P['z1'][::2,::2]; bn=b['n'].reshape(H,2,W,2).sum((1,3)); lab=S['lab']; built=S['built']; com=z1==27
rz=gpd.read_file('data/georef/hs03.gpkg',layer='zones'); r=lambda n:rasterize([(q,1) for q in rz[rz.zone.isin(n)].geometry],(H,W),transform=T).astype(bool)
urb=(21,22,23,24,25,26,33,34); M={}; M['A']=r(['brown','infill','industrial'])&RU&~built&~com&~np.isin(z1,[1]); M['B']=np.isin(z1,(21,22,23,24,25,26))&RU&~built
for k in 'CDE': M[k]=np.r_[False,C['sel_'+k].to_numpy(bool)][lab]&S['dev']&~built
M['F']=np.isin(z,urb)&RU
with rasterio.open('r2/data/raw/hrsl.tif') as q,WarpedVRT(q,crs=32643,transform=from_origin(405000,3516000,20,20),width=W,height=H,resampling=Resampling.bilinear) as v: pop=np.where(np.isfinite(v.read(1))&(v.read(1)>0),v.read(1),0)*(400/(27.6*30.9*.98))
lines=gpd.read_file('r2/data/processed/transit.gpkg',layer='stations'); ex=lines[lines.status=='existing']; D=lambda g:ni.distance_transform_edt(~rasterize([(q.buffer(15),1) for q in g],(H,W),transform=T).astype(bool))*.02
ds_all=D(lines[lines.decision!='safeguard, gate 2'].geometry); ds_ex=D(ex.geometry); dset=ni.distance_transform_edt(~built)*.02; fo=gpd.read_file('data/baseline.gpkg',layer='forest_wetland'); FO=rasterize([(q,1) for q in fo[fo['class'].isin(['forest','wood'])].geometry],(H,W),transform=T).astype(bool); rm=gpd.read_file('data/base.gpkg',layer='roads_main'); dr=D(rm[rm['class'].isin(['motorway','trunk','primary'])].geometry)
crop=S['ndvi']>.3; parkR2=(z>0)&(z<20); out={}
mix=lambda m:{int(c):float((m&(z==c)).sum()*A) for c in urb}
for k,m in M.items():
    a=m.sum()*A; l,n=ni.label(ni.binary_closing(m,iterations=3)); s=np.bincount(l.ravel())[1:]*A; per=(m&~ni.binary_erosion(m)).sum()*20/1000; mean=lambda q:float(q[m].mean())
    d=dict(new_urban_ac=a,in_confirmed_flood=(m&F['confirmed']).sum()*A,in_screening_flood=(m&F['screening']).sum()*A,in_precautionary=(m&F['precautionary']).sum()*A,crop_ac=(m&crop).sum()*A,agri_index=mean(S['agri']),prime_farm_ac=(m&(S['agri']>np.percentile(S['agri'][RU&crop],70))).sum()*A,forest_ac=(m&FO).sum()*A,in_R2_park=(m&parkR2).sum()*A,buildings=int(bn[m].sum()),residents_now=float(pop[m].sum()),within_1p5km_existing_station=float((ds_ex[m]<1.5).mean()),within_1p5km_all_stations=float((ds_all[m]<1.5).mean()),mean_km_to_main_road=mean(dr),mean_km_to_settlement=mean(dset),clusters=int((s>50).sum()),edge_km_per_1000ac=per/a*1000,mean_score=mean(S['score']))
    if k=='F': q=gpd.read_file('r2/data/processed/plan_r2.gpkg',layer='landuse_primary').set_index('code').acres; x={c:float(q[c]) for c in urb}; d['new_urban_ac']=sum(x.values())   # the vector map is the authority
    else: t=mix(M['F']); f=sum(t.values()); x={c:v/f*a for c,v in t.items()}
    H_=Hs['density']; d['dwellings']=sum(v*H_[c]['du_ac'] for c,v in x.items()); d['population']=d['dwellings']*Hs['household_size_new']*(1-Hs['vacancy']); d['jobs']=sum(v*H_[c]['jobs_ac'] for c,v in x.items()); out[k]={i:round(float(j),3) for i,j in d.items()}
    ns=np.where(m,1,0)
out['_frame']=dict(settlement_residents_in_RUDA=float(pop[RU].sum()),RUDA_ac=float(RU.sum()*A),crop_in_RUDA=float((RU&crop).sum()*A)); json.dump(out,open('r2/data/processed/scenarios.json','w'),indent=1); np.savez_compressed('r2/data/processed/scen20.npz',**M,pop=pop.astype('f4')); print(pd.DataFrame({k:v for k,v in out.items() if k!='_frame'}).round(2).to_string()); print(out['_frame'])
