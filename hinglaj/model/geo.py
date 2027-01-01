import pandas as pd,geopandas as gpd,warnings; from shapely import wkb; warnings.filterwarnings('ignore')
def rd(t): q=pd.read_parquet(f'hg/data/ov_{t}.parquet'); return gpd.GeoDataFrame(q,geometry=q.geometry.map(lambda b:wkb.loads(bytes(b))),crs=4326).to_crs(32641)
