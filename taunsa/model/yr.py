# low water river each December, 2016 to 2026, 20 m
import sys; sys.path.insert(0,'ts/src'); from geo import *; import os,json,urllib.request; from concurrent.futures import ThreadPoolExecutor as TP
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4'); B=(668000,3372000,684000,3422000); w,h=800,2500; T2=from_origin(B[0],B[3],20,20)
def item(z):
    y,t=z
    for cc in(5,25):
        r={"collections":["sentinel-2-l2a"],"datetime":f"{y}-11-25T00:00:00Z/{y+1}-01-15T00:00:00Z","limit":40,"query":{"eo:cloud_cover":{"lt":cc},"grid:code":{"eq":"MGRS-"+t}}}
        F=json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search',json.dumps(r).encode(),{'Content-Type':'application/json'}),timeout=60))['features']; F=[f for f in F if f['properties'].get('s2:nodata_pixel_percentage',0)<5]
        if F: return y,t,min(F,key=lambda f:abs((int(f['properties']['datetime'][5:7])%12*30+int(f['properties']['datetime'][8:10]))-20))
    return y,t,None
def g(z):
    y,t,f,k=z; o=np.zeros((h,w),'f4')
    with rasterio.open(f['assets'][k]['href']) as s: reproject(rasterio.band(s,1),o,src_nodata=0,dst_nodata=0,dst_transform=T2,dst_crs=32642,resampling=Resampling.average)
    p=f['properties']; q=p['datetime']>='2022-01-25' and not p.get('earthsearch:boa_offset_applied',False); print(y,k,p['datetime'][:10],p.get('s2:processing_baseline'),p.get('earthsearch:boa_offset_applied'),float(np.percentile(o[o>0],2)))
    return y,k,np.where(o>0,np.clip(o-1000*(float(p.get('s2:processing_baseline') or 0)>=4 and not p.get('earthsearch:boa_offset_applied',False)),1,None),0).astype('f4')
with TP(12) as p:
    I=[i for i in p.map(item,[(y,t) for y in range(2016,2027) for t in('42RXU','42RXV')]) if i[2]]; R=list(p.map(g,[(*i,k) for i in I for k in('green','swir16')]))
D={}
for y,k,o in R: a=D.setdefault((y,k),np.zeros((h,w),'f4')); m=(a==0)&(o>0); a[m]=o[m]
ys=sorted({y for y,_ in D}); S=[]
for y in ys: g_,s_=D[y,'green'],D[y,'swir16']; S.append(np.where(g_>0,((g_-s_)/(g_+s_+1)>.05).astype('u1'),255)); print(y,(S[-1]==1).mean().round(3),(S[-1]==255).mean().round(3))
np.savez_compressed('ts/x/yr.npz',y=ys,s=np.stack(S))
