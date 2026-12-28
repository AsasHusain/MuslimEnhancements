"""Atlas with bookmarks, clean GeoPackage and GeoJSON (WGS84) copies."""
import geopandas as gpd,glob,os,re,pikepdf
P='out/ravi_plan.gpkg'; G='final/gis/ravi_alternative_master_plan.gpkg'
if os.path.exists(G): os.remove(G)
for n in gpd.list_layers(P).name:
    g=gpd.read_file(P,layer=n); g.to_file(G,layer=n,driver='GPKG'); g.to_crs(4326).to_file(f'final/gis/{n}.geojson',driver='GeoJSON',COORDINATE_PRECISION=6)
for l in ['authority_boundary','official_channel_full','official_landuse_generalised']: g=gpd.read_file('data/georef/ruda.gpkg',layer=l).to_crs(32643); g.to_file(G,layer='ref_'+l,driver='GPKG')
gpd.read_file('data/river2026.gpkg').to_crs(32643).to_file(G,layer='ref_river_low_flow_nov2026',driver='GPKG'); gpd.read_file('data/base.gpkg',layer='flood_envelope_2025_jrc').to_crs(32643).to_file(G,layer='ref_observed_flood_envelope',driver='GPKG')
T=dict(re.findall(r"(?:Sheet|bare|reach)\('(\d\d)','([^']+)'",open('src/sheets.py').read())); T['05']='Revised comprehensive spatial master plan'
A=pikepdf.new(); 
with A.open_outline() as o:
    for f in sorted(glob.glob('final/sheets/RNP_Sheet_*.pdf')):
        n=f[-6:-4]; A.pages.extend(pikepdf.open(f).pages); o.root.append(pikepdf.OutlineItem(f'{n}  {T[n]}',len(A.pages)-1))
A.docinfo['/Title']='Ravi Alternative Master Plan: planning atlas'; A.save('final/Ravi_Planning_Atlas_A1.pdf',compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate); print(len(A.pages),T)
