# December 2017, December 2026, and how often the river ran over each place
import sys; sys.path.insert(0,'ts/src'); from lrend import *; import os,urllib.request; from rasterio.transform import from_origin; from concurrent.futures import ThreadPoolExecutor as TP; import rasterio
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4'); B=(669000,3377200,682600,3405400); w,h=1360,2820; T0=from_origin(B[0],B[3],10,10)
def items(day):
    F=[]
    for t in('42RXU','42RXV'):
        r={"collections":["sentinel-2-l2a"],"datetime":day+"T00:00:00Z/"+day+"T23:59:59Z","limit":10,"query":{"grid:code":{"eq":"MGRS-"+t}}}; F+=json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search',json.dumps(r).encode(),{'Content-Type':'application/json'}),timeout=60))['features'][:1]
    return F
def g(z):
    f,k=z; o=np.zeros((h,w),'f4')
    with rasterio.open(f['assets'][k]['href']) as s: reproject(rasterio.band(s,1),o,src_nodata=0,dst_nodata=0,dst_transform=T0,dst_crs=32642,resampling=Resampling.cubic)
    return o
out=[]; f=F('Medium',50)
for day,tt in(('2017-12-25','December 2017'),('2026-12-23','December 2026')):
    I=items(day); print(day,len(I),[i['id'] for i in I]); 
    with TP(8) as p: A=list(p.map(g,[(i,k) for i in I for k in('red','green','blue')]))
    a=np.stack(A[:3]); 
    for j in range(1,len(I)): b=np.stack(A[3*j:3*j+3]); m=a[0]==0; a[:,m]=b[:,m]
    im=np.moveaxis(a,0,-1); lo=np.percentile(im[::7,::7],1,(0,1)); hi=np.percentile(im[::7,::7],99,(0,1)); im=np.clip((im-lo)/(hi-lo),0,1)**.72; im=im*.9+im.mean(-1,keepdims=True)*.1; P=Image.fromarray((im*255).astype('u1')); out.append((P,tt))
z=np.load('ts/x/yr.npz'); n=(z['s'][z['y']!=2022]==1).sum(0); r0=int((3422000-B[3])/20); c0=int((B[0]-668000)/20); n=n[r0:r0+h//2,c0:c0+w//2]; n=cv2.resize(n.astype('f4'),(w,h),interpolation=cv2.INTER_LINEAR); oc=cv2.resize(np.load('ts/x/occ10.npy')[int((3424000-B[3])/10):,int((B[0]-662000)/10):][:h,:w].astype('f4'),(w,h))
C=np.zeros((h,w,3),'f4'); C[:]=np.array([236,234,226]); C[oc>=5]=[222,212,190]; ramp=np.array([[186,214,229],[140,186,214],[94,153,193],[52,116,164],[18,74,122]],'f4'); k=np.clip((n-1)/8*4,0,3.999); i=k.astype(int); fr=(k-i)[...,None]; q=ramp[i]*(1-fr)+ramp[i+1]*fr; m=n>=.5; C[m]=q[m]; out.append((Image.fromarray(C.astype('u1')),'Nine Decembers'))
W=Image.new('RGB',(w*3+80,h+190),'#fff'); d=ImageDraw.Draw(W)
for j,(P,tt) in enumerate(out): W.paste(P,(j*(w+40),80)); d.text((j*(w+40),62),tt,font=F('Medium',58),fill='#1c1c1c',anchor='ls')
x=2*(w+40); y=h+112; 
for j in range(60): d.rectangle((x+j*7,y,x+j*7+7,y+40),fill=tuple(int(v) for v in (ramp[min(4,int(j/60*4))]*(1-(j/60*4%1))+ramp[min(4,int(j/60*4)+1)]*(j/60*4%1))))
d.text((x+440,y+20),'River in one to nine',font=f,fill='#1c1c1c',anchor='lm'); d.rectangle((x+910,y,x+970,y+40),fill='#ded4be'); d.text((x+985,y+20),'Since 1984',font=f,fill='#1c1c1c',anchor='lm')
d.line((40,h+40,540,h+40),fill='#fff',width=9); d.text((40,h+26),'5 km',font=f,fill='#fff',stroke_width=3,stroke_fill='#222',anchor='ls')
W.save('ts/doc/fig/moves.jpg',quality=93); W.resize((1500,int(1500*W.height/W.width)),Image.LANCZOS).save('ts/tmp/f_moves.png')
