import pyarrow.parquet as pq,geopandas as gpd,shapely,pandas as pd
B=gpd.read_file('data/georef/ruda.gpkg',layer='authority_boundary').union_all()
def L(n):
    d=pq.read_table(f'data/overture/{n}.parquet').to_pandas(); d['geometry']=shapely.from_wkb(d.geometry.values)
    d['name']=d.names.map(lambda x:(dict(x.get('common') or []).get('en') or x.get('primary')) if isinstance(x,dict) else None); return gpd.GeoDataFrame(d,crs=4326).to_crs(32643)
l=L('land_use'); l=l[l.intersects(B)&(l.geom_type!='Point')]; l['ac']=(l.area/4046.86).round(); print(l[(l['class'].isin(['greenfield','construction','industrial','university','hospital','college','military','base','park','landfill','commercial']))&(l.ac>25)].sort_values('ac',ascending=False)[['class','name','ac']].head(45).to_string())
r=l[(l['class']=='residential')&(l.ac>60)]; print(r.sort_values('ac',ascending=False)[['name','ac']].head(25).to_string())
s=pq.read_table('data/overture/segment.parquet',columns=['class','subtype','geometry','names']).to_pandas(); s=gpd.GeoDataFrame(s[['class','subtype']],geometry=shapely.from_wkb(s.geometry.values),crs=4326).to_crs(32643); s=s[s.intersects(B.buffer(300))]; print(s['class'].value_counts().head(12))
s.to_file('data/base.gpkg',layer='seg_ruda')
p=L('division'); p=p[p.intersects(B.buffer(2500))&p['class'].isin(['village','town','city','hamlet'])|p.intersects(B)&p.subtype.isin(['macrohood'])]; print(len(p),[ (n,round(g.x/1000,1),round(g.y/1000,1)-3400) for n,g in zip(p.name,p.geometry)][:140])
