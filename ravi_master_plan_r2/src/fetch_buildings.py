"""Overture building footprints (OSM + Google + Microsoft) for the authority area, plus centroids for the Lahore region."""
import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,numpy as np,time
s=fs.S3FileSystem(anonymous=True,region='us-west-2'); R='overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building/'
d=ds.dataset(R,filesystem=s,format='parquet'); b=(74.03,31.33,74.55,31.80); B=ds.field('bbox')
import pyarrow.parquet as pq
f=(pc.field('bbox','xmin')<b[2])&(pc.field('bbox','xmax')>b[0])&(pc.field('bbox','ymin')<b[3])&(pc.field('bbox','ymax')>b[1])
t0=time.time(); t=d.to_table(columns=['geometry','height','num_floors','class','bbox','sources'],filter=f); print(t.num_rows,time.time()-t0)
pq.write_table(t.drop(['sources']),'r2/data/raw/buildings.parquet'); print(pc.value_counts(pc.list_element(t['sources'].combine_chunks(),0).field('dataset')))
