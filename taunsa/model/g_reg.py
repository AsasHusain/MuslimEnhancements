import sys; sys.path.insert(0,'ts/src'); from lrend import *; from rasterio.features import rasterize; from shapely.geometry import Point,LineString; from scipy.interpolate import CubicSpline as CSp; from scipy import ndimage as N
g3=open('cm/src/g3.py').read(); exec(g3[g3.index("def curve("):g3.index("def bridge(")]); U=Transformer.from_crs(4326,32642,always_xy=True); Z=gpd.read_file('ts/data/zones.gpkg').set_index('name').geometry
b=(626000,3224000,706000,3428000); m=E(*b,2100); T0=from_origin(600000,3430000,80,80); a=np.load('ts/hr/reg.npy').astype('f4')
P=np.stack([m.warp(a[i],T0,32642,Resampling.cubic) for i in range(3)],-1); ok=P[...,0]>0; lo=np.array([np.percentile(P[...,i][ok][::9],.5) for i in range(3)]); hi=np.array([np.percentile(P[...,i][ok][::9],99.5) for i in range(3)]); P=np.clip((P-lo)/(hi-lo),0,1)**.8; g=P.mean(-1,keepdims=True); m.im=np.clip((P*.75+g*.25)*.62+np.array([.36,.352,.335]),0,1).astype('f4'); m.im[~ok]=.93
# the river itself, from the picture: water joined from Taunsa to Guddu
w=(a[1]-a[3])/(a[1]+a[3]+1)>-.02; w&=a[0]>0; w=N.binary_closing(np.pad(w,8),iterations=3)[8:-8,8:-8]; L,k=N.label(w); i=int((3430000-3377900)/80); j=int((677500-600000)/80); q=L[i-6:i+6,j-6:j+6]; q=q[q>0]; print('comp',np.bincount(q).argmax() if q.size else None)
sz=np.bincount(L.ravel()); 
# walk down the river row by row from the barrage
cx=j; C=[]
for r in range(i+6,w.shape[0]):
    lo_=max(0,cx-45); xs=np.flatnonzero((L[r,lo_:cx+45]>0)&(sz[L[r,lo_:cx+45]]>400))
    if xs.size: cx=int(.75*cx+.25*(lo_+np.median(xs)))
    C.append((600000+cx*80,3430000-r*80))
C=np.array(C[::12],float); l=LineString(C); jx,jy=U.transform(70.5,29.64); l=LineString(np.c_[np.convolve(np.pad(C[:,0],3,mode='edge'),np.ones(7)/7,'valid'),C[:,1]]); gx,gy=U.transform(69.713,28.4197); print('jampur y',jy,'guddu',gx,gy,'river x at guddu row',C[np.abs(C[:,1]-gy).argmin()])
link=LineString([p for p in l.coords if p[1]>jy]); sanc=LineString([p for p in l.coords if 3222000<p[1]<=jy+900]); print('link km',link.length/1000,'sanct km',sanc.length/1000); json.dump(dict(link=link.length/1000),open('ts/data/link.json','w'))
def feat(gs,col,a_,soft):
    r=rasterize([(q,1) for q in gs],(m.H,m.W),transform=from_origin(b[0],b[3],m.r,m.r)).astype('f4'); r=cv2.GaussianBlur(r,(0,0),soft)[...,None]*a_; m.im=(m.im*(1-r)+np.array(col)*(.55+.45*m.im/.75)*r).astype('f4')
hexc=lambda h:[int(h[i:i+2],16)/255 for i in(1,3,5)]
feat([link.buffer(1700)],hexc('#3f8fb5'),.8,4); feat([sanc.buffer(2200)],hexc('#2f5f8f'),.75,4); feat([Z['All']],hexc('#b5522b'),.85,1.5)
m.line([Z['All'].boundary],'#3b1a10',3); m.start()
for t,lo_,la,z,it in(('Dera Ghazi Khan',70.64,30.056,36,0),('Layyah',70.99,30.945,36,0),('Kot Addu',71.00,30.44,34,0),('Jampur',70.56,29.645,32,0),('Ghazi Ghat',70.93,30.06,34,1),('Taunsa Barrage',70.97,30.515,34,0),('to Guddu Barrage',70.41,29.165,36,1)): x,y=U.transform(lo_,la); lab(m,x,y,t,z,bool(it))
xs=np.array(link.coords); curve(m,[(664500,3411000),(663500,3398000),(664500,3385000)],'Sanjha Bela',46)
m.scalebar(20,sz=38); Pp=m.framed(1/2 if m.H<1 else 1,mL=90); Q=legend(Pp,[('b','#b5522b','Sanjha Bela'),('b','#5f9fbd','Fishers’ water, by licence'),('b','#4f749a','Punjnad dolphin sanctuary, 2026')],1,46,(110,60),2.4,95,20); save(Q,'network',1000,(2200,5200))
