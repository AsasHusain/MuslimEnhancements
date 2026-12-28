"""Analysis base on a common 20 m grid: chainage, height-above-river, flood envelope, built-up; writes base.gpkg + grids.npz"""
import geopandas as gpd,numpy as np,shapely,rasterio
from shapely.ops import linemerge,substring
from scipy import ndimage as ni
from scipy.spatial import cKDTree
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from rasterio.features import shapes,rasterize
X0,Y0,X1,Y1=405000,3468000,460000,3516000; W,H=(X1-X0)//20,(Y1-Y0)//20; tr=from_origin(X0,Y1,20,20)
def warp(p,rs,dt='float32'):
    o=np.zeros((H,W),dt)
    with rasterio.open(p) as s: reproject(rasterio.band(s,1),o,dst_transform=tr,dst_crs=32643,resampling=rs)
    return o
dem=warp('data/raster/dem.tif',Resampling.bilinear); wc=warp('data/raster/worldcover.tif',Resampling.mode,'uint8'); occ=warp('data/raster/jrc_occurrence.tif',Resampling.bilinear); ext=warp('data/raster/jrc_extent.tif',Resampling.nearest,'uint8')
r=gpd.read_file('data/baseline.gpkg',layer='river_osm'); L=linemerge(list(r[(r.geom_type=='LineString')&r.name.isin(['دریائے راوی'])].geometry)); L=max(getattr(L,'geoms',[L]),key=lambda q:q.length)
sy=gpd.GeoSeries([shapely.Point(74.4685,31.7217)],crs=4326).to_crs(32643).iloc[0]; hu=shapely.Point(414443,3475082)
a,b=L.project(sy),L.project(hu); cl=substring(L,min(a,b),max(a,b)); cl=cl if a<b else cl.reverse()
print('corridor km',round(cl.length/1000,2),'syphon offset m',round(L.distance(sy)))
km=np.arange(0,cl.length,50); P=np.array([cl.interpolate(k).coords[0] for k in km])
ix=lambda P:(((Y1-P[:,1])//20).astype(int),((P[:,0]-X0)//20).astype(int))
mn=ni.percentile_filter(dem,10,size=15); z=mn[ix(P)]; cf=np.polyfit(km,z,2); zf=np.polyval(cf,km); print('river level siphon/end',zf[0].round(1),zf[-1].round(1),'slope m/km',round((zf[0]-zf[-1])/cl.length*1000,3))
yy,xx=np.mgrid[0:H,0:W]; C=np.c_[X0+20*xx.ravel()+10,Y1-20*yy.ravel()-10]; dd,i=cKDTree(P).query(C); chn=km[i].reshape(H,W); dist=dd.reshape(H,W); rel=dem-zf[i].reshape(H,W)
wet=np.zeros((4800,5500),bool)
for d in('20250829','20250901','20250908','20250910','20250913'): wet|=np.load(f'data/raster/flood_{d}.npz')['wet']
wet=wet.reshape(2400,2,2750,2).mean((1,3))>=.5
wet=ni.binary_opening(wet); 
# envelope: wet or historic water, hydraulically connected to river: close gaps to 120 m, keep components touching the corridor line
env=ni.binary_closing(wet|(ext>0),iterations=6); near=rasterize([(cl.buffer(250),1)],(H,W),transform=tr)==1; lab,n=ni.label(env|near); env=(lab==lab[ix(P[200:201])][0]); inc=(chn>50)&(chn<cl.length-50)&(dist<7000); env&=inc
env=ni.binary_fill_holes(env); print('flood envelope acres',round(env.sum()*400/4046.86)); 
bu=(wc==50); 
np.savez_compressed('data/grids.npz',dem=dem,wc=wc,occ=occ,ext=ext,rel=rel,chn=chn,dist=dist,wet=wet,env=env)
def vec(m,s=20):
    g=gpd.GeoDataFrame(geometry=[shapely.geometry.shape(q) for q,v in shapes(m.astype('uint8'),m,transform=tr)],crs=32643); return g[g.area>8000]
e=vec(env); e.geometry=e.simplify(25).buffer(0); e.to_file('data/base.gpkg',layer='flood_envelope_2025_jrc')
gpd.GeoDataFrame(geometry=[cl],crs=32643).to_file('data/base.gpkg',layer='centreline')
bm=ni.binary_opening(ni.binary_closing(bu,iterations=2),iterations=1); vec(bm).to_file('data/base.gpkg',layer='builtup_wc2021')
for k in range(0,int(cl.length),4000):
    m=(chn>=k)&(chn<k+4000); w=[round((env&m&(chn<k+4000)).sum()*400/4e6,2)]; print(f'km {k//1000:>2}-{k//1000+4}: envelope mean width km {w[0]}, builtup in envelope acres {(env&m&bu).sum()*400/4046.86:.0f}, median rel height @<2km {np.median(rel[m&(dist<2000)]):.1f}, 2-4km {np.median(rel[m&(dist>2000)&(dist<4000)]):.1f}, land rel<3m & <3km acres {(m&(rel<3)&(dist<3000)).sum()*400/4046.86:.0f}')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
B=gpd.read_file('data/georef/ruda.gpkg',layer='authority_boundary'); O=gpd.read_file('data/georef/ruda.gpkg',layer='official_channel_full'); F=gpd.read_file('data/baseline.gpkg',layer='forest_wetland'); DV=gpd.read_file('data/baseline.gpkg',layer='drains')
import pyarrow.parquet as pq
d=pq.read_table('data/overture/segment.parquet',columns=['class','subtype','geometry']).to_pandas(); d=d[d['class'].isin(['motorway','trunk','primary','secondary'])|(d.subtype=='rail')]; R=gpd.GeoDataFrame(d[['class','subtype']],geometry=shapely.from_wkb(d.geometry.values),crs=4326).to_crs(32643); R.to_file('data/base.gpkg',layer='roads_main')
with rasterio.open('data/raster/s2_20261117.tif') as s: im=s.read([1,2,3],window=rasterio.windows.from_bounds(X0,Y0,X1,Y1,s.transform)).astype(float)
im=np.dstack([np.clip((q-np.percentile(q,1))/(np.percentile(q,98)-np.percentile(q,1)),0,1) for q in im])
for nm,x in dict(north=(431000,452500,3496000,3515000),central=(421000,440000,3484000,3501000),south=(409500,429000,3472500,3489500)).items():
    f,ax=plt.subplots(figsize=(19,19*(x[3]-x[2])/(x[1]-x[0]))); ax.imshow(im,extent=[X0,X1,Y0,Y1]); R.plot(ax=ax,color='yellow',lw=.6); e.boundary.plot(ax=ax,color='cyan',lw=1); O.boundary.plot(ax=ax,color='magenta',lw=1); B.boundary.plot(ax=ax,color='red',lw=1.4); F.boundary.plot(ax=ax,color='lime',lw=1); DV.plot(ax=ax,color='deepskyblue',lw=.7)
    for k in range(0,int(cl.length)+1,2000): p=cl.interpolate(k); ax.plot(p.x,p.y,'wo',ms=4); ax.text(p.x,p.y,f'{k//1000}',color='w',fontsize=10,weight='bold')
    ax.set_xlim(x[0],x[1]); ax.set_ylim(x[2],x[3]); ax.set_xticks(range(x[0]//1000*1000,x[1],1000)); ax.set_yticks(range(x[2]//1000*1000,x[3],1000)); ax.set_xticklabels([str(t//1000) for t in ax.get_xticks().astype(int)],fontsize=7); ax.set_yticklabels([str(t//1000) for t in ax.get_yticks().astype(int)],fontsize=7); ax.grid(color='w',alpha=.25,lw=.4); f.savefig(f'prev/d_{nm}.png',dpi=95,bbox_inches='tight'); plt.close(f)
