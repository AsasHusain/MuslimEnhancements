import geopandas as gpd,pyarrow.parquet as pq,numpy as np,shapely,pandas as pd
C='EPSG:32643'; D='jl/data/'
def rd(n,cols=None):
    t=pq.read_table(D+n+'.parquet').to_pandas(); g=gpd.GeoDataFrame(t.drop(columns='geometry'),geometry=shapely.from_wkb(t.geometry.values),crs=4326).to_crs(C)
    g['nm']=[ (x or {}).get('primary') if isinstance(x,dict) else None for x in g.names] if 'names' in g else None
    def en(x):
        if not isinstance(x,dict): return None
        c=x.get('common'); c=dict(c) if c is not None and len(c) else {}
        return c.get('en') or x.get('primary')
    if 'names' in g: g['en']=[en(x) for x in g.names]
    return g
B=(444000,3478000,470000,3508000)
