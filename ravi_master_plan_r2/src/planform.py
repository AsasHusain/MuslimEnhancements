"""River planform 1989-2026 from Landsat 5 and Sentinel-2: active channel masks, occupancy, centreline shift per 500 m."""
import numpy as np,geopandas as gpd,pandas as pd,rasterio,shapely
from scipy import ndimage as ni; from rasterio.features import rasterize,shapes; from rasterio.transform import from_origin; from rasterio.vrt import WarpedVRT; from rasterio.enums import Resampling
T=from_origin(405000,3516000,30,30); W,H=1834,1600; riv=gpd.read_file('data/river2026.gpkg').geometry[0]; AC=4046.8564224
near=rasterize([(riv.buffer(2600),1)],(H,W),transform=T).astype(bool); yr={}
def big(m,k): l,n=ni.label(m,np.ones((3,3))); z=np.bincount(l.ravel()); z[0]=0; return m&(z[l]>=k)
for e in('1990','2000','2010'):
    z=np.load(f'r2/data/raw/ls5_{e}.npz'); g,s,n,r=[z[k].astype('f4') for k in('b2','b5','b4','b3')]; yr[str(z['scene']).split('_')[3][:4]]=((g-s)/(g+s+1),(n-r)/(n+r+1),r)
for d in('20181025','20261117'):
    b=[]
    with rasterio.open(f'data/raster/s2_{d}.tif') as f,WarpedVRT(f,crs=32643,transform=T,width=W,height=H,resampling=Resampling.average) as v:
        b=[v.read(i).astype('f4') for i in range(1,6)]
    ds=rasterio.open(f'data/raster/s2_{d}.tif').descriptions; r,g,bl,n,s=b if True else None; yr[d[:4]]=((g-s)/(g+s+1),(n-r)/(n+r+1),r)
from skimage.filters import threshold_otsu
M={}; ln=rasterize([(riv.buffer(400),1)],(H,W),transform=T).astype(bool)
for y,(mw,nd,r) in yr.items():
    t=threshold_otsu(mw[near&np.isfinite(mw)]); wat=near&(mw>max(t,-.12)); wat=big(wat,60); br=near&(nd<np.percentile(nd[near],12))&~wat; act=wat|(br&ni.binary_dilation(wat,iterations=10)); act=big(ni.binary_opening(ni.binary_closing(act)),40); M[y]=(wat,act); print(y,'thr',round(float(t),2),'water ac',round(wat.sum()*900/AC),'active ac',round(act.sum()*900/AC))
occ=sum(a.astype('u1') for _,a in M.values()); print('active in >=1',round((occ>0).sum()*900/AC),'all five',round((occ==5).sum()*900/AC))
rows=[]
for k in np.arange(250,riv.length,500):
    p,q=np.array(riv.interpolate(k-150).coords[0]),np.array(riv.interpolate(k+150).coords[0]); c=(p+q)/2; u=np.array([-(q-p)[1],(q-p)[0]])/np.hypot(*(q-p)); o=np.arange(-2400,2401,30); X=c+o[:,None]*u; i=((3516000-X[:,1])//30).astype(int); j=((X[:,0]-405000)//30).astype(int); ok=(i>=0)&(i<H)&(j>=0)&(j<W); rec=dict(river_km=k/1000)
    for y,(w,a) in M.items():
        v=np.zeros(len(o)); v[ok]=w[i[ok],j[ok]]; l,n=ni.label(v); 
        if n: s=ni.sum(v,l,range(1,n+1)); z=int(np.argmax(s))+1; rec[y]=float(o[l==z].mean())
        va=np.zeros(len(o)); va[ok]=a[i[ok],j[ok]]; rec['w'+y]=float(va.sum()*30)
    rows.append(rec)
D=pd.DataFrame(rows); ys=list(M); D['range_m']=D[ys].max(axis=1)-D[ys].min(axis=1); D['net_m']=(D[ys[-1]]-D[ys[0]]).abs(); D['rate_m_yr']=D.net_m/(int(ys[-1])-int(ys[0])); D.to_csv('r2/data/processed/planform.csv',index=False)
D['reach']=pd.cut(D.river_km,[0,21,36,99],labels=['north','centre','south']); print(D.groupby('reach',observed=True)[['range_m','net_m','rate_m_yr']+['w'+y for y in ys]].median().round(1))
g=[]
for y,(w,a) in M.items():
    for nm,m in(('water',w),('active',a)): g.append(dict(year=y,kind=nm,geometry=shapely.union_all([shapely.geometry.shape(q) for q,v in shapes(m.astype('u1'),m,transform=T)]).simplify(12)))
gpd.GeoDataFrame(g,crs=32643).to_file('r2/data/processed/planform.gpkg'); np.savez_compressed('r2/data/processed/planform30.npz',occ=occ)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f,ax=plt.subplots(1,2,figsize=(24,11)); ax[0].imshow(occ,cmap='viridis')
for a,(y,c) in zip([ax[1]]*5,zip(ys,('#d73027','#fc8d59','#fee090','#91bfdb','#4575b4'))): a.contour(M[y][0],[.5],colors=c,linewidths=.7)
ax[1].invert_yaxis(); f.savefig('r2/qa/planform.jpg',dpi=60,bbox_inches='tight')
