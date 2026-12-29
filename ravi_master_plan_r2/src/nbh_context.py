"""Clip mapped buildings and residents-by-cell helper for the neighbourhood sheets."""
import pyarrow.parquet as pq,geopandas as gpd,numpy as np,shapely
n=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='neighbourhood_plans'); n=n[n.part=='site']; B=[shapely.box(*g.bounds).buffer(420) for g in n.to_crs(32643).geometry]; b4=gpd.GeoSeries(B,crs=32643).to_crs(4326).bounds.values; f=pq.ParquetFile('r2/data/raw/buildings.parquet'); out=[]
for i in range(f.metadata.num_row_groups):
    w=f.read_row_group(i,columns=['geometry'])['geometry'].to_numpy(zero_copy_only=False); g=shapely.from_wkb(w); q=shapely.bounds(g); m=np.zeros(len(g),bool)
    for a in b4: m|=(q[:,0]<a[2])&(q[:,2]>a[0])&(q[:,1]<a[3])&(q[:,3]>a[1])
    out+=list(g[m])
g=gpd.GeoSeries(out,crs=4326).to_crs(32643); print(len(g)); np.savez('r2/data/processed/nbh_context.npz',wkb=np.array(shapely.to_wkb(g.values),dtype=object))
