import re,sys,pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,pyarrow.parquet as pq
rel=re.search(r'release/([\w.\-]+)',open('jl/src/fetch.py').read())[1]; s=fs.S3FileSystem(anonymous=True,region='us-west-2')
k=sys.argv[1]; B={'r':(65.0,24.4,68.6,25.95),'n':(60.5,23.4,77.5,37.3)}
def go(out,th,ty,b,cols,x=None):
    f=(pc.field('bbox','xmin')<b[2])&(pc.field('bbox','xmax')>b[0])&(pc.field('bbox','ymin')<b[3])&(pc.field('bbox','ymax')>b[1])
    if x is not None: f=f&x
    t=ds.dataset(f'overturemaps-us-west-2/release/{rel}/theme={th}/type={ty}',filesystem=s).to_table(columns=cols,filter=f); pq.write_table(t,f'hg/data/{out}.parquet'); print(out,t.num_rows,flush=True)
if k=='road': go('w_road','transportation','segment',B['r'],['names','class','geometry'],pc.field('class').isin(['motorway','trunk','primary','secondary']))
if k=='nroad': go('n_road','transportation','segment',B['n'],['class','geometry'],pc.field('class').isin(['motorway','trunk']))
if k=='div': go('n_div','divisions','division_area',B['n'],['names','subtype','country','region','class','geometry'],pc.field('subtype').isin(['country','region'])&pc.field('country').isin(['PK','IN','AF','IR','CN','TJ']))
if k=='place': go('w_place','divisions','division',B['n'],['names','subtype','country','geometry'],(pc.field('country')=='PK')&pc.field('subtype').isin(['locality']))
if k=='water': go('w_water','base','water',B['r'],['subtype','class','names','geometry'],pc.field('subtype').isin(['ocean','river','lake','reservoir']))
