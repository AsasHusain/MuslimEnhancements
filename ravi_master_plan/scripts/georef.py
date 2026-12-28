"""Georeference official RUDA maps. Authority map is plate carree (EPSG:4326): similarity ICP is done in degrees x111 km (isotropic), then
vectors are reprojected to EPSG:32643. EIA fig 4.2 is printed in UTM 43N: similarity ICP in metres. Digitises boundary + channel."""
import numpy as np, geopandas as gpd, shapely, pyarrow.parquet as pq, json
from PIL import Image,ImageDraw; Image.MAX_IMAGE_PIXELS=None
from scipy.spatial import cKDTree
from scipy import ndimage as ni
from rasterio.features import shapes
from shapely.affinity import affine_transform
d=pq.read_table('data/overture/segment.parquet',columns=['class','geometry']).to_pandas(); d=d[d['class']=='motorway']
g=gpd.GeoSeries(shapely.from_wkb(d.geometry.values),crs=4326).to_crs(32643)
pts=lambda gs,step=30:np.vstack([shapely.get_coordinates(shapely.segmentize(x,step)) for x in gs]); g4=g.to_crs(4326).scale(111000,111000,origin=(0,0)); RD=pts(g4)
def fit(P,W):  # X=a x + b y + c ; Y= b x - a y + d  (rotation+scale with y flip)
    x,y=P.T; n=len(P); M=np.zeros((2*n,4)); M[:n]=np.c_[x,y,np.ones(n),np.zeros(n)]; M[n:]=np.c_[-y,x,np.zeros(n),np.ones(n)]
    a,b,c,e=np.linalg.lstsq(M,np.r_[W[:,0],W[:,1]],rcond=None)[0]; return np.array([[a,b,c],[b,-a,e]])
ap=lambda A,P:P@A[:,:2].T+A[:,2]
def icp(A,P,T,radii):
    k=cKDTree(T)
    for r in radii:
        for _ in range(20):
            dd,i=k.query(ap(A,P)); m=dd<r; A=fit(P[m],T[i[m]])
    dd,_=k.query(ap(A,P)); m=dd<radii[-1]
    return A,dict(affine=A.tolist(),scale_m_per_px=float(np.hypot(*A[0,:2])),rot_deg=float(np.degrees(np.arctan2(A[1,0],A[0,0]))),rms_m=float(np.sqrt((dd[m]**2).mean())),median_m=float(np.median(dd)),inlier=float(m.mean()))
def sub(m,n=7000):
    y,x=np.nonzero(m); i=np.random.default_rng(1).choice(len(x),min(n,len(x)),False); return np.c_[x[i],y[i]].astype(float)
aff=lambda A,q:affine_transform(q,[A[0,0],A[0,1],A[1,0],A[1,1],A[0,2],A[1,2]])
rep={}; ll=lambda lon,lat:np.array(gpd.GeoSeries([shapely.Point(lon,lat)],crs=4326).to_crs(32643).iloc[0].coords[0])
im=np.asarray(Image.open('docs/ruda/authority_area.jpg').convert('RGB')).astype(int); s=5849/1900; R,G,B=im[...,0],im[...,1],im[...,2]
b=np.array([74.3009,31.6124])*111000; k=33.4/s; A0=np.array([[k,0,b[0]-1010*s*k],[0,-k,b[1]+563*s*k]])
pink=(R>205)&(G>75)&(G<135)&(B>110)&(B<170)&(R-G>90); pink[int(1230*s):]=0; pink=ni.binary_opening(pink,iterations=2)
A,rep['authority_map']=icp(A0,sub(pink),RD,[1500,800,400,200,120])
blk=im.max(2)<70; blk[int(1125*s):,int(890*s):]=0
L,n=ni.label(ni.binary_dilation(blk,iterations=1)); z=np.bincount(L.ravel()); z[0]=0
fr=L[:,3000][int(8*s):int(16*s)].max(); z[fr]=0; keep=np.isin(L,np.argsort(z)[::-1][:3])&blk
hw=float(np.percentile(ni.distance_transform_edt(keep)[keep],95)); wall=ni.binary_dilation(keep,iterations=1)
L,n=ni.label(~wall); z=np.bincount(L.ravel()); bg=L[int(1250*s),int(100*s)]; out=np.isin(L,[0,bg])
ins=~(L==bg)&~(L==fr); 
big=[int(i) for i in np.argsort(z)[::-1][:8] if i not in(0,bg)]; print('regions km2',[(i,round(z[i]*rep['authority_map']['scale_m_per_px']**2/1e6,1)) for i in big])
seed=np.isin(L,[i for i in big if L[int(300*s),int(1250*s)]==i or L[int(900*s),int(700*s)]==i or L[int(400*s),int(800*s)]==i]); ins=ni.binary_dilation(seed,iterations=int(round(hw))+1)
toU=lambda gs:gpd.GeoSeries(gs).scale(1/111000,1/111000,origin=(0,0)).set_crs(4326).to_crs(32643)
bd=gpd.GeoDataFrame(geometry=toU([aff(A,shapely.geometry.shape(q)) for q,v in shapes(ins.astype('uint8'),ins)]).simplify(10).buffer(0).values,crs=32643); bd=bd[bd.area>1e5]; bd['acres']=bd.area/4046.8564; print('boundary parts acres',bd.acres.round(0).tolist(),'TOTAL',round(bd.acres.sum()))
bd.to_file('data/georef/ruda.gpkg',layer='authority_boundary'); BD=pts(bd.boundary.explode(),30)
def apU(P): return shapely.get_coordinates(np.array(toU([shapely.Point(*q) for q in ap(A,P)])))

def fitA(P,W): return np.linalg.lstsq(np.c_[P,np.ones(len(P))],W,rcond=None)[0].T
def icpA(A,P,T,radii):
    k=cKDTree(T)
    for r in radii:
        for _ in range(20):
            dd,i=k.query(ap(A,P)); m=dd<r; A=fitA(P[m],T[i[m]])
    dd,_=k.query(ap(A,P)); m=dd<radii[-1]
    return A,dict(affine=A.tolist(),sx=float(np.hypot(*A[:,0])),sy=float(np.hypot(*A[:,1])),rms_m=float(np.sqrt((dd[m]**2).mean())),median_m=float(np.median(dd)),inlier=float(m.mean()))
f=4961/2300
e=np.asarray(Image.open('prev/hi62-062.png').convert('RGB')).astype(int); R,G,B=e[...,0],e[...,1],e[...,2]
red=(R>170)&(G<60)&(B<70); red[:,:int(485*f)]=0; red[:,int(1850*f):]=0; red[int(1380*f):]=0; l,_=ni.label(red); z=np.bincount(l.ravel()); red&=(z[l]>150); print("red px",red.sum())
va=np.array([[1429,72],[931,262],[1606,597]])*s; vb=np.array([[1480,232],[492,626],[1823,1325]])*f
A1,rep['eia_fig4.2_p62']=icpA(fitA(vb,apU(va)),sub(red),BD,[500,250,150,90])
rep['eia_fig4.2_p62']['printed_grid_check']='grid ticks give sx=%.2f sy=%.2f m/px'%(5000/552/f,5000/498/f)
blue=(R<110)&(G>120)&(G<215)&(B>190); blue=ni.binary_opening(ni.binary_closing(blue,iterations=9),iterations=14); blue[:,int(1905*f):]=0
C=gpd.GeoDataFrame(geometry=[aff(A1,shapely.geometry.shape(q)).simplify(12).buffer(0) for q,v in shapes(blue.astype('uint8'),blue)],crs=32643); C=C[C.area>2e5]
u=C.buffer(40).union_all().buffer(-40); C=gpd.GeoDataFrame(geometry=[max(getattr(u,'geoms',[u]),key=lambda q:q.area)],crs=32643); C['acres']=C.area/4046.8564; print('EIA channel acres incl. reach to Syphon',C.acres.round(0).tolist())
C.to_file('data/georef/ruda.gpkg',layer='official_channel_phase1')
bar=ll(74+18/60+25.28/3600,31+36/60+56.35/3600); print('barrage->digitised channel m',round(C.distance(shapely.Point(bar)).min()))
e=np.asarray(Image.open('prev/hi65-065.png').convert('RGB')).astype(int); R,G,B=e[...,0],e[...,1],e[...,2]
vc=np.array([[1553,285],[965,478],[1690,690],[650,1035],[1168,428]])*f; vd=np.array([[1429,72],[683,328],[1606,597],[300,1055],[931,262]])*s
T=np.vstack([apU(vd),ll(74.4685,31.7217),bar]); Pp=np.vstack([vc,np.array([[1690,375],[1222,647]])*f]); A2=fitA(Pp,T); r=ap(A2,Pp)-T
rep['eia_fig4.5_p65']=dict(affine=A2.tolist(),sx=float(np.hypot(*A2[:,0])),sy=float(np.hypot(*A2[:,1])),rms_m=float(np.sqrt((r**2).sum(1).mean())),gcps=len(T)); print('p65 resid',r.round(0).tolist())
for k,v in rep.items(): print(k,{a:(round(b,2) if isinstance(b,float) else b) for a,b in v.items() if a!='affine'})
json.dump(rep,open('data/georef/report.json','w'),indent=1)
# warp p65 to UTM 20 m for viewing/digitising
W=[405000,460000,3470000,3516000]; X,Y=np.meshgrid(np.arange(W[0],W[1],20),np.arange(W[3],W[2],-20)); inv=np.linalg.inv(np.vstack([A2,[0,0,1]])); q=inv@np.vstack([X.ravel(),Y.ravel(),np.ones(X.size)]); 
w=np.dstack([ni.map_coordinates(e[...,c].astype(float),[q[1],q[0]],order=1,cval=255).reshape(X.shape) for c in range(3)]).astype('uint8'); np.save('data/georef/p65_utm20.npy',w)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fg,ax=plt.subplots(figsize=(17,14)); ax.imshow(w,extent=[W[0],W[1],W[2],W[3]]); g.plot(ax=ax,color='crimson',lw=.6); C.boundary.plot(ax=ax,color='navy',lw=1.2); bd.boundary.plot(ax=ax,color='k',lw=1); ax.plot(*bar,'r*',ms=14); ax.set_xlim(*W[:2]); ax.set_ylim(*W[2:]); ax.set_xticks(range(405000,460001,2500)); ax.set_yticks(range(3470000,3516001,2500)); ax.tick_params(labelsize=6); ax.grid(alpha=.35); fg.savefig('prev/georef2.png',dpi=105,bbox_inches='tight')
