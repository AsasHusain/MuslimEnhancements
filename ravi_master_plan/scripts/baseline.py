"""Baseline layers (EPSG:32643): river, forests, drains, water masks for 3 dates, water-extent union."""
import geopandas as gpd,pandas as pd,pyarrow.parquet as pq,shapely,rasterio,numpy as np
from rasterio.features import shapes
from scipy import ndimage as ni
def L(n):
    d=pq.read_table(f'data/overture/{n}.parquet').to_pandas(); d['geometry']=shapely.from_wkb(d.geometry.values)
    d['name']=d.names.map(lambda x:x.get('primary') if isinstance(x,dict) else None); d['alt']=d.names.map(lambda x:str(x) if x is not None else '')
    return gpd.GeoDataFrame(d[['subtype','class','name','alt','geometry']],crs=4326).to_crs(32643)
w=L('water'); r=w[w['class']=='river'].copy(); r['km']=r.length/1000; r['ha']=r.area/1e4; r['gt']=r.geom_type
print(r[['name','gt','km','ha']].to_string())
d=w[(w['class'].isin(['drain','stream']))&w.geom_type.isin(['LineString','MultiLineString'])].copy(); d['km']=d.length/1000
print(d.sort_values('km',ascending=False)[['class','name','km']].head(25).to_string())
f=L('land'); f=f[f['class'].isin(['forest','wood','wetland'])].copy(); f['acres']=f.area/4046.8564
print(f.sort_values('acres',ascending=False)[['class','name','acres']].head(25).to_string())
for t in('20181025','20250910','20261117'):
    with rasterio.open(f'data/raster/s2_{t}.tif') as s:
        g=s.read(2).astype('f4');m=s.read(5).astype('f4');n=s.read(4).astype('f4');tr=s.transform
    # baseline>=04.00 products in this bucket may keep +1000 offset; report percentiles to decide
    print(t,'p1 green,nir,swir',[float(np.percentile(x[::20,::20],1)) for x in(g,n,m)])
    k=((g-m)/(g+m+1)>0.0)&((g-n)/(g+n+1)>0.0); k=ni.binary_opening(k,iterations=1)
    lab,c=ni.label(k); sz=np.bincount(lab.ravel()); k&=sz[lab]>=40
    print(t,'water km2',round(k.sum()/1e4,1)); np.save(f'data/raster/water_{t}.npy',k)
    G=gpd.GeoDataFrame(geometry=[shapely.geometry.shape(q) for q,v in shapes(k.astype('uint8'),k,transform=tr)],crs=32643); G.to_file('data/baseline.gpkg',layer=f'water_{t}')
r.drop(columns='alt').to_file('data/baseline.gpkg',layer='river_osm'); d.to_file('data/baseline.gpkg',layer='drains'); f.to_file('data/baseline.gpkg',layer='forest_wetland')
