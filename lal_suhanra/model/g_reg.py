import sys; A=list(sys.argv); sys.path.insert(0,'ls/src'); from lrend import *; from rasterio.features import rasterize; from shapely.geometry import Point,LineString; from pyproj import Transformer
from scipy.interpolate import CubicSpline as CSp
g3=open('cm/src/g3.py').read(); exec(g3[g3.index("def curve("):g3.index("def bridge(")]); U=Transformer.from_crs(4326,32643,always_xy=True); K=1000.
Z=gpd.read_file('ls/data/zones.gpkg').set_index('name').geometry; b=(134500,3162000,271000,3282000); m=E(*b,3850); T0=from_origin(112000,3286000,60,60); a=np.load('ls/hr/reg.npy').astype('f4')
P=np.stack([m.warp(a[i],T0,32643,Resampling.cubic) for i in range(3)],-1); lo=np.array([np.percentile(P[...,i][::9,::9],.5) for i in range(3)]); hi=np.array([np.percentile(P[...,i][::9,::9],99.7) for i in range(3)]); P=np.clip((P-lo)/(hi-lo),0,1)**.8; g=P.mean(-1,keepdims=True); m.im=np.clip((P*.75+g*.25)*.62+np.array([.36,.352,.335]),0,1).astype('f4')
def feat(gs,col,a_,soft):
    r=rasterize([(q,1) for q in gs],(m.H,m.W),transform=from_origin(b[0],b[3],m.r,m.r)).astype('f4'); r=cv2.GaussianBlur(r,(0,0),soft)[...,None]*a_; m.im=(m.im*(1-r)+m.im*np.array(col)*1.12*r).astype('f4')
hexc=lambda h:[int(h[i:i+2],16)/255 for i in(1,3,5)]
feat([Z['Shared Rohi']],hexc('#d9b45a'),.9,1.5); feat([Z['Panjkot']],hexc('#b5522b'),.75,1.2); feat([Z['North Forest'],Z['South Forest'],Z['Ladam Sar'],Z['Ladam Sar East']],hexc('#2f6b45'),.8,1.2); feat([Z['Invited']],hexc('#ead7a0'),.5,12)
F={'Derawar':(71.3354,28.76837),'Dingarh':(71.84134,28.94244),'Mojgarh':(72.14117,29.01338),'Marot':(72.43402,29.17677),'Khangarh':(71.71716,28.3679),'Phulra':(72.86083,29.17972)}; X={k:U.transform(*v) for k,v in F.items()}
def way(ps,sd):
    p=np.array(ps); t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; from scipy.interpolate import PchipInterpolator as Q; u=np.linspace(0,t[-1],240); r=np.random.default_rng(sd); w=np.interp(u,np.linspace(0,t[-1],9),r.normal(0,1400,9))*np.sin(np.pi*u/t[-1]); return LineString(np.c_[Q(t,p[:,0])(u)+w*.5,Q(t,p[:,1])(u)+w])
for q,sd in(([(222000,3234000),X['Mojgarh'],X['Dingarh'],X['Derawar']],1),([(235000,3243000),X['Marot'],X['Phulra']],2),([X['Dingarh'],X['Khangarh']],3)): l=way(q,sd); feat([l.buffer(3300)],hexc('#7fa05a'),.62,16)
bd=[]; 
try:
    D=gpd.read_parquet('ls/data/ov_division_area.parquet')
except Exception as e: D=None
sg=rdq('segment'); mr=sg[sg['class'].isin(['trunk','primary','motorway'])]; m.line(mr.geometry,'#ffffff',4.5,a=.7); m.line([Z['All'].boundary],'#26331f',4,dash=(22,13)); m.start()
for k,(x,y) in X.items():
    p=m.px((x,y)); r=15; m.d.rectangle((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill='#7d2a1c',outline='#fff8ea',width=3); [m.d.rectangle((p[0]+q-4,p[1]-r-7,p[0]+q+4,p[1]-r),fill='#7d2a1c') for q in(-11,0,11)]; lab(m,x,y-2600,k,42,True)
for t,lo_,la,z,it in(('Bahawalpur',71.6752,29.41779,48,0),('Yazman',71.74459,29.14,38,0),('Hasilpur',72.54566,29.706,38,0),('Fort Abbas',72.83,29.225,38,0)): x,y=U.transform(lo_,la); lab(m,x,y,t,z,False)
curve(m,[(201500,3258500),(209500,3254000),(217000,3247000),(222000,3239500)],'Lal Suhanra',56)
for t,sz,p in(('C h o l i s t a n',92,[(166000,3187000),(192000,3198000),(222000,3213000)]),('Randuwala Rohi',38,[(226500,3245500),(232500,3246500),(239500,3246000)]),('River Sutlej',40,[(172000,3262500),(184000,3268500),(197000,3275500)])): curve(m,p,t,sz)
m.scalebar(20,sz=42); Pp=m.framed(1/2,mL=90); Q=legend(Pp,[('b','#4c7a52','Forest, lake and Ladam Sar'),('b','#c0714c','Panjkot herds'),('b','#dcbd72','Sanjhi Rohi, shared range'),('b','#d9d0b4','Randuwala Rohi, by consent'),('b','#9fb37a','Wildlife way to work toward'),('rd',0,'Main road')],3,46,(110,60),2.4,95,20); save(Q,'network',1500,(2800,3300))
