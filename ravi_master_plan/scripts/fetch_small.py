"""Fetch Overture Maps (OSM-derived) features for the study bbox, reading only overlapping parquet row groups."""
import sys,io,re,requests,concurrent.futures as cf
import pyarrow as pa, pyarrow.parquet as pq, geopandas as gpd, shapely
BB=(74.285,31.60,74.315,31.635); REL="2026-12-16.0"
H="https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/"
theme,typ,out=sys.argv[1:4]
class R(io.RawIOBase):
    def __init__(s,u,n): s.u,s.n,s.p,s.S=u,n,0,requests.Session()
    def readable(s):return True
    def seekable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0): s.p=o if w==0 else (s.p+o if w==1 else s.n+o); return s.p
    def read(s,k=-1):
        if k is None or k<0:k=s.n-s.p
        if k==0 or s.p>=s.n:return b''
        for a in range(4):
            r=s.S.get(s.u,headers={'Range':f'bytes={s.p}-{min(s.n,s.p+k)-1}'},timeout=60)
            if r.status_code==206: break
        r.raise_for_status(); s.p+=len(r.content); return r.content
    def readinto(s,b): d=s.read(len(b)); b[:len(d)]=d; return len(d)
keys=[];tok=None
while True:
    p={'list-type':2,'prefix':f'release/{REL}/theme={theme}/type={typ}/'}
    if tok:p['continuation-token']=tok
    t=requests.get(H,params=p,timeout=60).text
    keys+=[(k,int(n)) for k,n in re.findall(r'<Key>([^<]+\.parquet)</Key>.*?<Size>(\d+)</Size>',t,re.S)]
    m=re.search(r'<NextContinuationToken>([^<]+)',t)
    if not m:break
    tok=m[1]
def one(kn):
    f=pq.ParquetFile(R(H+kn[0],kn[1])); md=f.metadata; hit=[]
    idx={md.schema.column(i).path:i for i in range(md.num_columns)}
    for g in range(md.num_row_groups):
        st={c:md.row_group(g).column(idx['bbox.'+c]).statistics for c in('xmin','xmax','ymin','ymax')}
        if st['xmin'].min<=BB[2] and st['xmax'].max>=BB[0] and st['ymin'].min<=BB[3] and st['ymax'].max>=BB[1]: hit.append(g)
    if not hit:return None
    t=f.read_row_groups(hit); b=t['bbox'].combine_chunks()
    import pyarrow.compute as pc
    m=pc.and_(pc.and_(pc.less_equal(b.field('xmin'),BB[2]),pc.greater_equal(b.field('xmax'),BB[0])),pc.and_(pc.less_equal(b.field('ymin'),BB[3]),pc.greater_equal(b.field('ymax'),BB[1])))
    return t.filter(m)
with cf.ThreadPoolExecutor(12) as ex: ts=[t for t in ex.map(one,keys) if t is not None and t.num_rows]
t=pa.concat_tables(ts,promote_options='default'); pq.write_table(t,out+'.parquet')
print(theme,typ,len(keys),'files',t.num_rows,'rows',t.column_names)
