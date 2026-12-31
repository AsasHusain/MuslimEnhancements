import geopandas as gpd,numpy as np,shapely,rasterio,glob,json
from rasterio.features import rasterize
print([f for f in glob.glob('data/raster/*')+glob.glob('data/dem*')][:30])
Z=gpd.read_file('r3/gis/ruda_ecology.gpkg',layer='ruda_zoning_2024_corrected').set_index('zone').geometry; P='r2/gis/ravi_plan_r2.gpkg'; r=lambda l:gpd.read_file(P,layer=l); ac=lambda g:round(g.area/4046.8564)
z=np.load('data/grids.npz'); print({k:z[k].shape for k in z.files}); h=np.load('r2/data/processed/habitat20.npz')['now']; T=rasterio.transform.from_origin(405000,3516000,20,20); N=['none','water','sand','wetland','forest','grass','crop','built']
for k in Z.index:
    m=rasterize([(Z[k],1)],h.shape,transform=T).astype(bool); c=np.bincount(h[m],minlength=8)*400/4046.86; print(k,round(c.sum()),{n:round(v) for n,v in zip(N,c) if v>20})
rf=gpd.read_file('data/georef/hs03.gpkg',layer='roads'); print(rf.cls.value_counts()); F=shapely.union_all([Z['forest'],Z['river through forest']]); 
for i in rf.itertuples():
    L=i.geometry.intersection(F.buffer(50)).length
    if L>200: print(i.cls,round(L),[round(v) for v in i.geometry.intersection(F.buffer(50)).bounds])
c=r('river_centreline_2026'); print(len(c),c.length.sum()/1000)
for i in shapely.get_parts(shapely.union_all([Z['forest'],Z['wooded island']])):
    if i.area>60000: print('forest part',ac(i),[round(v) for v in i.centroid.coords[0]])
for i in shapely.get_parts(Z['wwtp']): print('wwtp',ac(i),[round(v) for v in i.centroid.coords[0]])
for i in shapely.get_parts(Z['park']): print('park',ac(i),[round(v) for v in i.centroid.coords[0]])
