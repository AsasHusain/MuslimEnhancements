import sys; sys.path.insert(0,'ch/src'); from lrend import *; from rasterio.features import rasterize; from shapely.geometry import Point,LineString; from scipy.interpolate import CubicSpline as CSp; from scipy import ndimage as N
g3=open('cm/src/g3.py').read(); exec(g3[g3.index("def curve("):g3.index("def bridge(")]); U=Transformer.from_crs(4326,32642,always_xy=True); Z=gpd.read_file('ch/data/zones.gpkg').set_index('name').geometry
b=(650000,3365000,758000,3650000); m=E(*b,2100); T0=from_origin(640000,3650000,80,80); a=np.load('ch/hr/reg.npy').astype('f4')
P=np.stack([m.warp(a[i],T0,32642,Resampling.cubic) for i in range(3)],-1); ok=P[...,0]>0; lo=np.array([np.percentile(P[...,i][ok][::9],.5) for i in range(3)]); hi=np.array([np.percentile(P[...,i][ok][::9],99.5) for i in range(3)]); P=np.clip((P-lo)/(hi-lo),0,1)**.8; g=P.mean(-1,keepdims=True); m.im=np.clip((P*.75+g*.25)*.62+np.array([.36,.352,.335]),0,1).astype('f4'); m.im[~ok]=.93
w=(a[1]-a[3])/(a[1]+a[3]+1)>-.02; w&=a[0]>0; w=N.binary_closing(np.pad(w,8),iterations=3)[8:-8,8:-8]; L,k_=N.label(w); sz=np.bincount(L.ravel())
def walk(x,y,yend,s):
    cx=int((x-640000)/80); C=[]
    for r in range(int((3650000-y)/80),int((3650000-yend)/80),s):
        lo_=max(0,cx-40); q=L[r,lo_:cx+40]; xs=np.flatnonzero((q>0)&(sz[q]>300))
        if xs.size: cx=int(.75*cx+.25*(lo_+np.median(xs)))
        C.append((640000+cx*80,3650000-r*80))
    C=np.array(C[::12],float); return LineString(np.c_[np.convolve(np.pad(C[:,0],3,mode='edge'),np.ones(7)/7,'valid'),C[:,1]])
down=walk(723500,3590500,3415500,1); TS=gpd.read_file('ts/data/zones.gpkg').set_index('name').geometry['All']; print('km to Sanjha Bela',down.length/1000); json.dump(dict(link=down.length/1000),open('ch/data/link.json','w'))
def feat(gs,col,a_,soft):
    r=rasterize([(q,1) for q in gs],(m.H,m.W),transform=from_origin(b[0],b[3],m.r,m.r)).astype('f4'); r=cv2.GaussianBlur(r,(0,0),soft)[...,None]*a_; m.im=(m.im*(1-r)+np.array(col)*(.55+.45*m.im/.75)*r).astype('f4')
hexc=lambda h:[int(h[i:i+2],16)/255 for i in(1,3,5)]
hexc=lambda h:[int(h[i:i+2],16)/255 for i in(1,3,5)]
KR=shapely.Polygon([(735200,3593600),(736500,3596500),(741500,3598500),(746500,3594500),(744500,3584500),(740000,3585500)])
feat([down.buffer(1700)],hexc('#3f8fb5'),.8,4); feat([KR],hexc('#4d7a3a'),.8,2); feat([TS],hexc('#c98b3a'),.85,1.5); feat([Z['All']],hexc('#b5522b'),.85,1.5); m.line([Z['All'].boundary,TS.boundary],'#3b1a10',3); m.start()
for t,lo_,la,z,it in(('Mianwali',71.62,32.585,38,0),('Chashma Barrage',71.20,32.405,34,0),('Kundian Rakh',71.66,32.40,36,1),('Jinnah Barrage',71.45,32.925,34,0),('Dera Ismail Khan',70.72,31.83,38,0),('Bhakkar',71.13,31.625,36,0),('Kalurkot',71.33,32.155,34,0),('Layyah',71.01,30.96,38,0),('Taunsa Barrage',70.98,30.51,34,0)): x,y=U.transform(lo_,la); lab(m,x,y,t,z,bool(it))
curve(m,[(689000,3611500),(698500,3613500),(708500,3612500)],'Nawan Bela',50); curve(m,[(664500,3411000),(663500,3398000),(664500,3385000)],'Sanjha Bela',46)
m.scalebar(20,sz=38); Pp=m.framed(1,mL=90); Q=legend(Pp,[('b','#b5522b','Nawan Bela'),('b','#c98b3a','Sanjha Bela'),('b','#5f9fbd','Dolphin river, fishing by licence'),('b','#4d7a3a','Kundian Rakh, second stage')],1,46,(110,60),2.4,95,20); save(Q,'network',1000,(2200,5200))
