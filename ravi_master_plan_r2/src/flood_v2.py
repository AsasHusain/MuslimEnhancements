"""Flood screening v2. SAR change detection (peak 27/28 Aug 2025 vs June dry reference, same orbit) + optical + JRC, classed by evidence."""
import numpy as np,rasterio,geopandas as gpd
from scipy import ndimage as ni
R=lambda n:{k:v.astype('f4') for k,v in np.load(f'r2/data/raw/s1_{n}.npz').items()}
orb={'asc_100':(['20250604','20250616','20250628'],['20250827','20250908']),'des_107':(['20250605','20250617','20250629'],['20250828','20250909']),'des_34':(['20250612','20250624'],['20250823','20250904'])}
g=np.load('data/grids.npz'); wc=g['wc']; f3=lambda a:ni.uniform_filter(np.nan_to_num(a,nan=0),3)
wat={}
for o,(ref,fl) in orb.items():
    rv=np.nanmedian([R(f'{d}_{o}')['vv'] for d in ref],0); rh=np.nanmedian([R(f'{d}_{o}')['vh'] for d in ref],0)
    for d in fl:
        q=R(f'{d}_{o}'); ok=np.isfinite(q['vv'])&np.isfinite(rv); vv,vh=f3(q['vv']),f3(q['vh']); dv=vv-f3(rv)
        open_=(vv<-15)&(vh<-21.5); new=open_&(dv<-3.0); dry=f3(rv)<-15
        wat[d]=np.where(ok,np.where(new,2,np.where(open_&dry,1,0)),255).astype('u1'); print(o,d,'ok',ok.mean().round(2),'new water ac',round((wat[d]==2).sum()*400/4046.86),'persistent dark',round((wat[d]==1).sum()*400/4046.86),'vv p1/50',np.nanpercentile(q['vv'][ok],[1,50]).round(1))
np.savez_compressed('r2/data/processed/sar_water.npz',**{f'd{k}':v for k,v in wat.items()})
# ---------- evidence classes -------------------------------------------------------------------------------------------------
rz=lambda f,tr=rasterio.transform.from_origin(405000,3516000,20,20):None
from rasterio.vrt import WarpedVRT; from rasterio.enums import Resampling; from rasterio.features import rasterize,shapes; import shapely,json
T=rasterio.transform.from_origin(405000,3516000,20,20); H,W=2400,2750; AC=4046.8564224; A=400/AC
def warp(f,rs=Resampling.nearest):
    with rasterio.open(f) as r, WarpedVRT(r,crs=32643,transform=T,width=W,height=H,resampling=rs) as v: return v.read(1)
seas,rec=warp('r2/data/raw/jrc_seasonality.tif'),warp('r2/data/raw/jrc_recurrence.tif'); occ=g['occ']; ext=g['ext']>0
opt=np.zeros((H,W),bool); optn=np.zeros((H,W),'u1')
for d in('20250829','20250901','20250908','20250910','20250913'):
    z=np.load(f'data/raster/flood_{d}.npz'); w=z['wet'].reshape(H,2,W,2).mean((1,3))>=.5; optn+=w; opt|=w
S=[v for v in wat.values()]; sarn=sum((v==2).astype('u1') for v in S); dark=sum((v==1).astype('u1') for v in S)
def big(m,ha): l,n=ni.label(m,np.ones((3,3))); z=np.bincount(l.ravel()); z[0]=0; return m&(z[l]>=ha*25)
sar=big(ni.binary_opening(sarn>=1),2); riv=gpd.read_file('data/river2026.gpkg').geometry[0]; rr=rasterize([(riv.buffer(60),1)],(H,W),transform=T).astype(bool)
perm=((occ>=75)&(occ<=100))|((dark>=4)&(ext)); seasn=ext&~perm
obs=opt|sar|perm|seasn; j=ni.binary_closing(obs,iterations=4)|rr; l,n=ni.label(j,np.ones((3,3))); ids=np.unique(l[rr]); conn=np.isin(l,ids[ids>0])
r1=g['env']; ev=(sar.astype('u1')+(optn>=1)+ext)
C=np.zeros((H,W),'u1')              # 0 none 1 permanent 2 seasonal/historic 3 flood 2025 corroborated 4 flood 2025 single source 5 unconnected / uncertain
C[obs&~conn]=5; C[obs&conn&(ev==1)]=4; C[obs&conn&(((sarn>=2)&sar)|(optn>=2)|(ev>=2))]=3; C[seasn&conn&~sar&(optn==0)]=2; C[perm]=1
con=big(ni.binary_closing(np.isin(C,[1,2,3]),iterations=2),5); mid=big(ni.binary_closing(np.isin(C,[1,2,3,4]),iterations=2),5)|r1
rel=g['rel']; dist=g['dist']; q=np.percentile(rel[con&(dist<6000)],[50,75,90]); print('rel height of confirmed flood p50/75/90',q)
low=(rel<q[2])&(dist<7000); lab,n=ni.label(ni.binary_opening(low|mid,iterations=2)); ids=np.unique(lab[rr]); hi=np.isin(lab,ids[ids>0])|mid; hi=ni.binary_fill_holes(big(hi,20))
ru=gpd.read_file('data/georef/ruda.gpkg',layer='authority_boundary').union_all(); RU=rasterize([(ru,1)],(H,W),transform=T).astype(bool)
for nm,m in(('confirmed',con),('screening',mid),('precautionary',hi),('R1',r1),('SAR any',sar),('screening not in R1',mid&~r1),('unconnected',C==5)): print(f'{nm:22s} all {m.sum()*A:9.0f}  in RUDA {(m&RU).sum()*A:9.0f}')
np.savez_compressed('r2/data/processed/flood_v2.npz',cls=C,confirmed=con,screening=mid,precautionary=hi,ruda=RU,sarn=sarn,optn=optn)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.colors import ListedColormap
f,ax=plt.subplots(1,2,figsize=(24,12)); e=(405,460,3468,3516)
ax[0].imshow(C[::2,::2],cmap=ListedColormap(['#f4f4f0','#08306b','#6baed6','#cb181d','#fc9272','#fdd835']),vmin=0,vmax=5,extent=e); ax[1].imshow((con*1+mid*1+hi*1)[::2,::2]+0,cmap='Blues',extent=e)
for a in ax: a.contour(np.linspace(405,460,W//2),np.linspace(3516,3468,H//2),RU[::2,::2],[.5],colors='k',linewidths=.8)
f.savefig('r2/qa/flood.jpg',dpi=70,bbox_inches='tight')
