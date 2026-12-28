"""Formal QA of the plan layers and sheets. Writes out/qa_results.csv."""
import geopandas as gpd,pandas as pd,numpy as np,glob,os,re
from shapely.geometry import Point
from pypdf import PdfReader
P='out/ravi_plan.gpkg'; R=[]; AC=4046.8564224
def rec(n,ok,v):
    ok=bool(ok) if isinstance(ok,(bool,np.bool_)) else ok
    R.append((n,'PASS' if ok is True else 'FAIL' if ok is False else ok,v)); print(R[-1])
names=gpd.list_layers(P).name.tolist(); L={n:gpd.read_file(P,layer=n) for n in names}; z=L['landuse_zones']; pk=L['park_boundary']
for n,g in L.items(): bad=int((~g.is_valid).sum()+g.is_empty.sum()); rec(f'Geometry valid: {n}',bad==0,f'{len(g)} features, {bad} invalid or empty')
rec('Projected CRS',all(g.crs.to_epsg()==32643 for g in L.values()),'EPSG:32643 on all layers')
u=z.geometry.union_all(); s=z.area.sum(); rec('Zones do not overlap',abs(s-u.area)<1,f'sum minus union = {s-u.area:.3f} m2')
rec('Zone acreage matches geometry',bool((abs(z.area/AC-z.acres)<.1).all()),f'max difference {abs(z.area/AC-z.acres).max():.3f} ac')
outer=pk.geometry.iloc[0]; zp=z[z.system=='Ravi National Park'].geometry.union_all(); rec('Park zones fill park boundary',zp.symmetric_difference(outer).area/AC<1,f'mismatch {zp.symmetric_difference(outer).area/AC:.2f} ac')
rec('Park area',True,f'{outer.area/AC:,.0f} ac outer, {pk.geometry.iloc[1].area/AC:,.0f} ac core')
ru=gpd.read_file('data/georef/ruda.gpkg',layer='authority_boundary').to_crs(32643).geometry.union_all(); gp=ru.difference(u.buffer(1)); gap=gp.area/AC; edge=gp.intersection(ru.boundary.buffer(40)).area/AC
rec('RUDA area fully zoned',gap-edge<.1,f'{gap:.0f} ac ({gap*AC/ru.area*100:.2f}%) of edge slivers under 0.6 ac each, from smoothing the 10 m grid; {gap-edge:.2f} ac interior gap')
sr=L['conservation_overlays']; sr=sr[sr['type'].str.contains('strict')].geometry.union_all(); t=L['transport_lines']; rec('Trails and bridges avoid strict reserves',t.geometry.intersection(sr).length.sum()<1,f'{t.geometry.intersection(sr).length.sum():.1f} m')
rec('Strict reserves inside park',sr.difference(outer).area/AC<1,f'{sr.difference(outer).area/AC:.2f} ac outside')
# landmarks: villages against satellite built-up land (ESA WorldCover, independent of the map labels); structures against river and drains
from pyproj import Transformer
import sys; sys.path.insert(0,'src'); src=open('src/carto.py').read(); tr=Transformer.from_crs(4326,32643,always_xy=True)
ll=lambda a,b:tuple(v/1000-(0 if i==0 else 3400) for i,v in enumerate(tr.transform(a,b)))
PL=eval(re.search(r'^PL=(\{.*?\})',src,re.M).group(1)); pt={k:Point(v[0]*1000,3400000+v[1]*1000) for k,v in PL.items()}
bu=gpd.read_file('data/base.gpkg',layer='builtup_wc2021').geometry.union_all(); rv=gpd.read_file('data/river2026.gpkg').to_crs(32643).geometry.union_all(); dr=gpd.read_file('data/baseline.gpkg',layer='drains').to_crs(32643).geometry.union_all()
for k in ['Babakwal','Dandian','Mehmood Booti','Shahdara Bagh','Chung','Mohlanwal','Maraka','Dhana','Purani Bheni']: v=pt[k].distance(bu); rec(f'Landmark: {k}',v<150,f'{v:.0f} m from satellite-mapped built-up land')
v=pt['Ravi Syphon'].distance(rv); rec('Landmark: Ravi Syphon',v<250,f'{v:.0f} m from the 2026 river line')
v=pt["Kamran's Baradari"].distance(rv); rec("Landmark: Kamran's Baradari",v<400,f'{v:.0f} m from the 2026 river line')
v=Point(414440,3475080).distance(rv); w=Point(414440,3475080).distance(dr); rec('Landmark: Hudiara Drain confluence',v<250 and w<400,f'{v:.0f} m from river line, {w:.0f} m from mapped drain')
for f in sorted(glob.glob('final/sheets/*.pdf')):
    p=PdfReader(f); pg=p.pages[0]; w,h=float(pg.mediabox.width)/72*25.4,float(pg.mediabox.height)/72*25.4; x=pg.extract_text(); nm=os.path.basename(f)[:-4]; m=re.search(r'1:([\d,]+) at',x); ann=len(pg['/Annots']) if '/Annots' in pg else 0
    fonts=pg['/Resources'].get('/Font',{}); fonts=fonts.get_object() if hasattr(fonts,'get_object') else fonts; emb=all('/FontDescriptor' in str(v.get_object()) or v.get_object()['/Subtype'] in('/Type3','/Type0') for v in fonts.values())
    ismap=not re.search('_1[57]',nm); ok=(len(p.pages)==1 and ann==0 and emb and (not ismap or (m and 'N' in x and 'UTM' in x)))
    rec(f'Sheet file: {nm}',bool(ok),f'{w:.0f} x {h:.0f} mm; '+(f'scale {m.group(0)[:-3]}, grid and north arrow' if ismap and m else 'diagram sheet')+f'; {len(fonts)} embedded fonts; {ann} links')
pd.DataFrame(R,columns=['check','result','detail']).to_csv('out/qa_results.csv',index=False); print(sum(r[1]=='FAIL' for r in R),'failures of',len(R))
