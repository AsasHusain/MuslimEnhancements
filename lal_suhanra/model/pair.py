# the ground before and after the 2022 fence, same two weeks of October
import sys,json,os,urllib.request; sys.path.insert(0,'ls/src'); from lrend import *; import rasterio; from rasterio.windows import from_bounds
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4'); from concurrent.futures import ThreadPoolExecutor as TP
B=(209300,3231700,227300,3246400); w,h=1800,1470; ids={r['y']:r['id'] for r in json.load(open('ls/data/ftest.json'))}; Z=gpd.read_file('ls/data/zones.gpkg').set_index('name').geometry
def get(z):
    y,k=z; i=ids[y]; t=json.load(urllib.request.urlopen(f'https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/{i}',timeout=60))
    with rasterio.open(t['assets'][k]['href']) as s: return s.read(1,window=from_bounds(*B,s.transform),out_shape=(h,w),resampling=Resampling.cubic,boundless=True).astype('f4')
J=[(y,k) for y in(2021,2024) for k in('red','green','blue')]
with TP(6) as p: A=np.stack(list(p.map(get,J))).reshape(2,3,h,w)

from rasterio.features import rasterize
m=rasterize([(Z['2015 fence'].union(Z['2022 fence']).buffer(150),1)],(h,w),transform=from_origin(B[0],B[3],10,10))==0; m[1150:]=False   # match the two years on open desert outside both fences
ref=A[0]; lo=np.percentile(ref[:,::7,::7],.5,axis=(1,2)); hi=np.percentile(ref[:,::7,::7],99.5,axis=(1,2)); q1=[np.percentile(A[i][:,m],[20,80],axis=1) for i in(0,1)]; g=(q1[0][1]-q1[0][0])/(q1[1][1]-q1[1][0]); A[1]=(A[1]-q1[1][0][:,None,None])*g[:,None,None]+q1[0][0][:,None,None]; print('gain',g); out=[]
for i,y in enumerate((2021,2024)):
    im=np.clip((np.moveaxis(A[i],0,-1)-lo)/(hi-lo),0,1)**.75; im=cv2.resize((im*255).astype('u1'),None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC); P=Image.fromarray(im); d=ImageDraw.Draw(P); s=1.6/10; q=lambda g:[((x-B[0])*s,(B[3]-yy)*s) for x,yy in max(getattr(g,'geoms',[g]),key=lambda u:u.area).exterior.coords]
    for g,c in((Z['2015 fence'],'#ffffff'),(Z['2022 fence'],'#ffd23f')):
        L=q(g); n=0
        for a,b in zip(L,L[1:]):
            D=max(1,np.hypot(b[0]-a[0],b[1]-a[1])); t=np.arange(0,D,26)
            for u in t: e=min(D,u+(26 if (y==2024 or c=='#ffffff') else 12)); d.line((a[0]+(b[0]-a[0])*u/D,a[1]+(b[1]-a[1])*u/D,a[0]+(b[0]-a[0])*e/D,a[1]+(b[1]-a[1])*e/D),fill=c,width=5)
    f=F('Medium',58); d.text((40,30),f'October {y}',font=f,fill='white',stroke_width=5,stroke_fill='#222'); out.append(P); print(P.size)
W=out[0].width; O=Image.new('RGB',(W*2+40,out[0].height),'white'); O.paste(out[0],(0,0)); O.paste(out[1],(W+40,0)); O.save('ls/doc/fig/pair.jpg',quality=93); O.resize((1800,int(1800*O.height/O.width))).save('ls/tmp/f_pair.png')
