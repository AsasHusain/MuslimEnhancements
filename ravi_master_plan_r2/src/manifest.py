"""Write docs/data_manifest.csv: every input file, size, checksum, origin."""
import hashlib,csv,glob,os
O={'r2/data/raw/buildings':('S05','fetch_buildings.py'),'r2/data/raw/hrsl':('S06','fetch_misc.py'),'r2/data/raw/jrc':('S08','fetch_misc.py'),'r2/data/raw/ls5':('S09','fetch_landsat.py'),'r2/data/raw/s1':('S07','fetch_s1.py'),'r2/data/raw/soil':('S13','fetch_misc.py'),'data/overture':('S04','Revision 1: fetch_overture.py'),'data/raster/dem':('S11','Revision 1: fetch_rasters.py'),'data/raster/s2':('S10','Revision 1: s2_fetch.py'),'r2/data/raw/N31':('open elevation tiles','not used in Revision 2'),'data/raster/jrc':('S08','Revision 1: fetch_rasters.py'),'data/raster/water':('S10','Revision 1: river2026.py'),'data/raster/worldcover':('S12','Revision 1: fetch_rasters.py'),'data/raster/flood':('S07, S10','Revision 1: flood_date.py'),'data/georef':('S01, S02','Revision 1: georef.py'),'data/base':('S04','Revision 1: baseline.py, base2.py'),'data/river2026':('S10','Revision 1: river2026.py'),'data/g':('derived','Revision 1'),'data/plan10':('derived','Revision 1: plan.py'),'out/ravi_plan.gpkg':('derived','Revision 1 plan')}
F=[f for p in('r2/data/raw/*','data/overture/*','data/raster/*','data/georef/*.gpkg','data/*.gpkg','data/*.npz','out/ravi_plan.gpkg') for f in sorted(glob.glob(p)) if os.path.isfile(f)]
def sha(f):
    h=hashlib.sha256()
    with open(f,'rb') as x:
        for b in iter(lambda:x.read(1<<22),b''): h.update(b)
    return h.hexdigest()
R=[(f,os.path.getsize(f),sha(f),*o) for f in F for o in [next((v for k,v in O.items() if f.startswith(k)),None)] if o]
os.makedirs('r2/docs',exist_ok=True); w=csv.writer(open('r2/docs/data_manifest.csv','w',newline='')); w.writerow(['file','bytes','sha256','source','fetched_by']); w.writerows(R); print(len(R),sum(r[1] for r in R)/1e9,[f for f in F if not any(f.startswith(k) for k in O)])
