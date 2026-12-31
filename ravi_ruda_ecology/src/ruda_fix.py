"""Correct the RUDA HS-03 digitising: channel through Rakh Jhok, and wooded islands drawn in the channel."""
import numpy as np,geopandas as gpd,shapely
from PIL import Image,ImageDraw; from scipy import ndimage as ni; from rasterio.features import shapes; from rasterio.transform import Affine
tx,EX=[89.30,519.74,1381.18,1811.62],[410e3,420e3,440e3,450e3]; ty,NY=[94.75,439.4,783.87,1128.5,1473.0],[3512e3,3504e3,3496e3,3488e3,3480e3]
kx,ox=np.polyfit(tx,EX,1); ky,oy=np.polyfit(ty,NY,1); A=Affine(kx,0,ox-kx/2,0,ky,oy-ky/2)
a=np.asarray(Image.open('docs/ruda2/rc_plan.jpg').convert('RGB')).astype(int)[:,:2045]; F=np.load('data/georef/hs03_F.npy'); d=lambda c:np.sqrt(((a-np.array(c))**2).sum(2)); yy,xx=np.indices(F.shape)
W=lambda p:[(x/2+180,y/2+1150) for x,y in p]   # traced on a crop at twice size: the two red lines
L=[(690,528),(640,580),(612,640),(560,685),(480,752),(420,825),(382,870),(370,900),(368,960),(350,1000),(320,1025),(285,1034),(175,1044)]; R=[(335,1108),(385,1088),(425,1048),(442,1000),(445,925),(475,885),(530,812),(600,752),(660,690),(690,660),(780,602)]
im=Image.new('L',(a.shape[1],a.shape[0])); ImageDraw.Draw(im).polygon(W(L+R),fill=1); low=(np.asarray(im)>0)&(yy>1450)
G=F.copy(); C=['','brown','infill','green','industrial','utility','landfill','wwtp','pond','river','forest','park','sports','graveyard','service','river through forest','wooded island']
tint=ni.binary_closing(np.pad(d((130,193,102))<30,9),np.ones((3,3)),iterations=5)[9:-9,9:-9]&low; G[low]=9; G[tint]=15
up=(d((130,193,102))<30)&(xx>1140)&(xx<1215)&(yy>640)&(yy<690); th=(d((130,193,102))<40)&(xx>588)&(xx<614)&(yy>1388)&(yy<1412)
for m in(up,th): m=ni.binary_closing(m,iterations=2); print('patch px',m.sum()); G[m&np.isin(F,[9,10])]=16
r=[(C[int(k)],shapely.geometry.shape(q)) for q,k in shapes(G.astype('uint8'),G>0,transform=A)]; g=shapely.coverage_simplify([x[1] for x in r],22)
Z=gpd.GeoDataFrame(dict(zone=[x[0] for x in r]),geometry=g,crs=32643).dissolve('zone').reset_index(); Z['acres']=Z.area/4046.8564
O=gpd.read_file('data/georef/hs03.gpkg',layer='zones').set_index('zone').acres; t=Z.set_index('zone').acres.to_frame('new'); t['old']=O; t['change']=t.new-t.old.fillna(0); print(t.round(0).to_string(),t.sum())
Z.to_file('r3/gis/ruda_ecology.gpkg',layer='ruda_zoning_2024_corrected'); t.reset_index().to_csv('r3/data/zoning_correction.csv',index=False); np.save('r3/data/hs03_G.npy',G)
bl=(a[...,2]>180)&(a[...,0]<80)&(a[...,1]>60)&(a[...,1]<150)&ni.binary_dilation(low,iterations=4)&(yy<1610); y,x=np.nonzero(bl); i=y.argmax(); print('blue inner line ends E,N',kx*x[i]+ox,ky*y[i]+oy)
