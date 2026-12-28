"""Generalised digitising of RUDA master plan figure (EIA Fig 4.5, warped to UTM 43N, about +/-400 m). Vertices are pixel picks on a 1673x1400 view of the warp."""
import geopandas as gpd,shapely
from shapely.geometry import Polygon as P
k=55000/1673; U=lambda pts:P([(405000+x*k,3516000-y*k) for x,y in pts])
R=gpd.read_file('data/georef/ruda.gpkg',layer='authority_boundary').union_all(); ch=gpd.read_file('data/georef/ruda.gpkg',layer='official_channel_full').union_all().buffer(0)
F=[U([(398,1078),(445,1085),(525,1068),(537,1125),(480,1160),(432,1200),(425,1235),(398,1252),(345,1252),(338,1185),(372,1130)]),U([(985,502),(1095,500),(1098,532),(972,532)])]
G=[U([(230,1050),(335,1030),(395,1075),(372,1130),(340,1180),(335,1255),(230,1225)])]
forest=shapely.union_all(F)&R; park=(shapely.union_all(G)&R)-forest; Q=gpd.read_file('out/ravi_plan.gpkg',layer='landuse_zones'); ex=Q[Q.code==20].union_all(); city=(R-ch.buffer(60)-forest-park-ex.buffer(0)).buffer(-60).buffer(60)
g=gpd.GeoDataFrame({'use':['Forest shown in official plan','Parkland and golf landscape','City sectors and institutional land'],'accuracy':'+/-400 m, generalised'},geometry=[forest-ch,park-ch,city],crs=32643); g['acres']=g.area/4046.8564224
env=gpd.read_file('data/base.gpkg',layer='flood_envelope_2025_jrc').union_all(); g['acres_in_envelope']=[x.intersection(env).area/4046.8564224 for x in g.geometry]
g.to_file('data/georef/ruda.gpkg',layer='official_landuse_generalised'); print(g.drop(columns='geometry').round())
