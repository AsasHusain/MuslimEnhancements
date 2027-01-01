# catchment above the temple valley, flood depth at the buildings, flat high ground for the camp
import numpy as np,heapq,rasterio,os,json; from rasterio.warp import reproject,Resampling; from rasterio.transform import from_origin; from scipy import ndimage as N
import numba as nb
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
X0,Y1=735000,2840000; W,H=1700,1700; c=20; d=np.zeros((H,W),'f4')
with rasterio.open('https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N25_00_E065_00_DEM/Copernicus_DSM_COG_10_N25_00_E065_00_DEM.tif') as s: reproject(rasterio.band(s,1),d,dst_transform=from_origin(X0,Y1,c,c),dst_crs=32641,resampling=Resampling.bilinear)
z=d.astype('f8').copy(); seen=np.zeros(z.shape,bool); par=np.full(z.size,-1,'i8'); q=[]; order=[]
for i in range(H):
    for j in((0,W-1) if 0<i<H-1 else range(W)): heapq.heappush(q,(z[i,j],i,j)); seen[i,j]=1
while q:
    v,i,j=heapq.heappop(q); order.append(i*W+j)
    for a in(-1,0,1):
        for b in(-1,0,1):
            k,l=i+a,j+b
            if 0<=k<H and 0<=l<W and not seen[k,l]: seen[k,l]=1; z[k,l]=max(z[k,l],v); par[k*W+l]=i*W+j; heapq.heappush(q,(z[k,l],k,l))
acc=np.ones(z.size); 
for p in reversed(order):
    if par[p]>=0: acc[par[p]]+=acc[p]
A=acc.reshape(H,W)*c*c/1e6; np.savez_compressed('hg/data/hyd.npz',dem=d,acc=A.astype('f4'),par=par)
ix=lambda x,y:(int((Y1-y)/c),int((x-X0)/c))
def snap(x,y,r=100):
    i,j=ix(x,y); k=r//c; s=A[i-k:i+k+1,j-k:j+k+1]; a,b=np.unravel_index(s.argmax(),s.shape); return i-k+a,j-k+b
for n,x,y in(('gorge west of temple',752700,2824080),('temple buildings',753200,2824270),('below fork',753680,2824330),('lower valley',753950,2823620),('mouth',755400,2823050),('west canyon',752420,2824150),('north stream',753420,2824440)):
    i,j=snap(x,y); print(n,(X0+j*c+10,Y1-i*c-10),'km2',A[i,j].round(1),'elev',d[i,j].round(1))
i,j=snap(753200,2824270); m=np.zeros(z.size,bool); m[i*W+j]=1
for p in order:
    if par[p]>=0 and m[par[p]]: m[p]=1
M=m.reshape(H,W); np.save('hg/data/catch.npy',M); print('mean elev',d[M].mean(),'max',d[M].max(),'area',M.sum()*c*c/1e6)
# longest path
L=np.zeros(z.size)
for p in order:
    if par[p]>=0: dx=abs(p%W-par[p]%W)+abs(p//W-par[p]//W); L[p]=L[par[p]]+c*(1.414 if dx==2 else 1)
Lm=(L[m].max()-L[i*W+j])/1000; dh=d[M].max()-d[i,j]; tc=.0195*(Lm*1000)**.77*(dh/(Lm*1000))**-.385/60; print('longest path km',Lm,'drop',dh,'time h',tc)
# cross sections over buildings
for n,(x0,y0),(x1,y1) in(('A 753170',(753170,2824120),(753170,2824420)),('B 753270',(753270,2824120),(753270,2824420)),('C 753640',(753560,2824250),(753760,2824330))):
    t=np.linspace(0,1,31); print(n,[round(float(d[ix(x0+(x1-x0)*u,y0+(y1-y0)*u)]),1) for u in t])
gy,gx=np.gradient(N.gaussian_filter(d,1.5),c); sl=np.hypot(gx,gy)*100
for n,x,y in(('inner plain',755800,2819800),('inner plain e',757500,2820300),('west plain',753000,2818300),('south plain',759000,2815500),('terrace',755700,2824000),('west flat',749500,2821600),('bazaar',754000,2823750)):
    i,j=ix(x,y); s=(slice(i-25,i+25),slice(j-25,j+25)); print(n,'elev',d[s].mean().round(1),'slope%',np.median(sl[s]).round(1),'maxacc',A[s].max().round(1))
