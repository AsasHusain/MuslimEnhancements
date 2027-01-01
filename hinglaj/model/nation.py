# pilgrim places of Pakistan, one national scheme
import numpy as np,pandas as pd,geopandas as gpd,glob,io,math,urllib.request as u,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt,shapely; from PIL import Image; from concurrent.futures import ThreadPoolExecutor as T; from matplotlib import font_manager as fm; from shapely import wkb; import matplotlib.patheffects as pe; from matplotlib.colors import LightSource,LinearSegmentedColormap as LC; import rasterio; from rasterio.warp import reproject,Resampling; from rasterio.transform import from_bounds,from_origin
[fm.fontManager.addfont(x) for x in glob.glob('jl/fonts/*.ttf')]; plt.rcParams['font.family']='STIX Two Text'
CRS='+proj=lcc +lat_1=26 +lat_2=35 +lat_0=30.5 +lon_0=69.5 +datum=WGS84'; V=(-905000,-760000,860000,735000); Z=7; X=range(82,93); Y=range(48,57)
def g(k): return k,np.array(Image.open(io.BytesIO(u.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{k[0]}/{k[1]}.png',timeout=30).read())).convert('RGB')).astype('f4')
M=np.zeros((len(Y)*256,len(X)*256),'f4')
with T(12) as p:
    for (x,y),t in p.map(g,[(x,y) for x in X for y in Y]): M[(y-Y[0])*256:(y-Y[0]+1)*256,(x-X[0])*256:(x-X[0]+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
R=20037508.34; s=2*R/2**Z; c=900; W=int((V[2]-V[0])/c); H=int((V[3]-V[1])/c); z=np.zeros((H,W),'f4'); reproject(M,z,src_transform=from_origin(-R+X[0]*s,R-Y[0]*s,s/256,s/256),src_crs=3857,dst_transform=from_bounds(*V,W,H),dst_crs=CRS,resampling=Resampling.bilinear)
sea=z<=-.5; cm=LC.from_list('x',[(0,'#efe7d2'),(.04,'#ebe0c6'),(.16,'#dccdaa'),(.4,'#c6af8a'),(.75,'#b6a38c'),(1,'#f2efe9')]); im=LightSource(315,45).shade(np.clip(z,0,6000),cm,blend_mode='soft',vert_exag=6,dx=c,dy=c,vmin=0,vmax=6000)[...,:3]
rd=lambda n:(lambda q:gpd.GeoDataFrame(q,geometry=q.geometry.map(lambda b:wkb.loads(bytes(b))),crs=4326))(pd.read_parquet(f'hg/data/{n}.parquet'))
d=rd('n_div'); pk=d[(d.country=='PK')&(d['class']=='land')].to_crs(CRS); ct=pk[pk.subtype=='country'].geometry.iloc[0].simplify(600)
f=plt.figure(figsize=(11.2,9.5)); a=f.add_axes([.012,.012,.976,.976]); a.imshow(im,extent=(V[0],V[2],V[1],V[3]),interpolation='bicubic'); a.set_xlim(V[0],V[2]); a.set_ylim(V[1],V[3]); a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([])
full=shapely.box(*V).difference(ct); gpd.GeoSeries([full]).plot(ax=a,color='#f6f3ea',alpha=.66,zorder=1); sm=np.where(sea,1.,np.nan); a.imshow(np.dstack([np.full_like(z,.725),np.full_like(z,.827),np.full_like(z,.839),sea.astype('f4')]),extent=(V[0],V[2],V[1],V[3]),zorder=1.5)
pk[pk.subtype=='region'].simplify(600).boundary.plot(ax=a,color='#9a8a6c',lw=.6,zorder=2,ls=(0,(5,3))); gpd.GeoSeries([ct]).boundary.plot(ax=a,color='#6b5d45',lw=1,zorder=2.1)
C={'h':('#b3261e','Hindu'),'s':('#c98a17','Sikh'),'b':('#4b3f8f','Buddhist'),'m':('#2c6b3c','Muslim'),'j':('#1f7a8c','Jain'),'z':('#7a4a2b','Zikri')}
P=[('Hinglaj','h',65.515,25.514,0,26,'c'),('Umerkot Shiv Mandir','h',69.74,25.40,0,26,'c'),('Sadh Belo','h',68.864,27.694,-16,16,'r'),('Shadani Darbar','h',69.55,28.02,18,6,'l'),('Katas Raj','h',72.952,32.724,-18,-4,'r'),('Kartarpur','s',75.017,32.086,16,8,'l'),('Nankana Sahib','s',73.697,31.447,-10,-27,'c'),('Dera Sahib, Lahore','s',74.311,31.590,18,-4,'l'),('Panja Sahib','s',72.689,33.821,-18,-12,'r'),('Taxila','b',72.85,33.755,18,-2,'l'),('Takht i Bahi','b',71.947,34.286,-18,0,'r'),('Butkara, Swat','b',72.366,34.755,18,6,'l'),('Nagarparkar','j',70.755,24.357,-6,26,'c'),('Koh e Murad','z',63.05,26.0,0,26,'c'),('Sehwan','m',67.859,26.420,-18,2,'r'),('Bhit Shah','m',68.491,25.806,-16,-10,'r'),('Uch','m',71.058,29.24,18,-6,'l'),('Multan','m',71.471,30.199,-18,4,'r'),('Pakpattan','m',73.386,30.341,18,-4,'l')]
q=gpd.GeoSeries(gpd.points_from_xy([p[2] for p in P],[p[3] for p in P]),crs=4326).to_crs(CRS); wt=[pe.withStroke(linewidth=2.6,foreground='#f6efdd')]
r=rd('n_road'); r=r[r['class']=='motorway'].to_crs(CRS); r=r[r.intersects(ct)]; r.plot(ax=a,color='#a99d86',lw=.8,zorder=2.5)
for (n,k,lo,la,dx,dy,al),g_ in zip(P,q): big=n=='Hinglaj'; a.plot(g_.x,g_.y,'o',ms=13 if big else 8.5,mfc=C[k][0],mec='white',mew=1.3,zorder=5); a.text(g_.x+dx*1000,g_.y+dy*1000,n,ha={'l':'left','r':'right','c':'center'}[al],va='center',fontsize=13 if big else 10.6,path_effects=wt,zorder=6)
for n,lo,la in(('Karachi',67.01,24.86),('Islamabad',73.05,33.69),('Lahore',74.35,31.52)):
    g_=gpd.GeoSeries(gpd.points_from_xy([lo],[la]),crs=4326).to_crs(CRS)[0]
    if n=='Karachi': a.plot(g_.x,g_.y,'s',ms=5,color='#444',zorder=4); a.text(g_.x+12000,g_.y-16000,n,fontsize=10,color='#444',style='italic',path_effects=wt,zorder=6)
def arc(t,x0,y0,x1,y1,h,fs,c):
    n=len(t); u_=np.linspace(0,1,n)
    for i,ch in enumerate(t): a.text(x0+(x1-x0)*u_[i],y0+(y1-y0)*u_[i]+4*h*u_[i]*(1-u_[i]),ch,rotation=np.degrees(np.arctan2(y1-y0+4*h*(1-2*u_[i]),x1-x0)),ha='center',va='center',fontsize=fs,color=c,style='italic',zorder=3)
arc('Arabian Sea',-560000,-665000,-310000,-690000,-14000,17,'#4c7c86')
for i,(k,(c_,n)) in enumerate(C.items()): a.plot(560000,-330000-i*38000,'o',ms=8.5,mfc=c_,mec='white',mew=1.2,zorder=7); a.text(582000,-330000-i*38000,n,va='center',fontsize=11,zorder=7)
a.add_patch(plt.Rectangle((525000,-550000),200000,255000,fc='#fbf8ef',ec='#8a7a5c',lw=.7,zorder=6.5)); a.plot([-60000+560000,160000+540000],[-715000]*2,color='#1c1c1c',lw=2,zorder=9); a.text(600000,-706000,'200 km',ha='center',va='bottom',fontsize=10.5,zorder=9)
a.set_xlabel(''); a.set_ylabel(''); f.savefig('hg/doc/fig/nation.png',dpi=250); q=Image.open('hg/doc/fig/nation.png').convert('RGB'); q.save('hg/doc/fig/nation.jpg',quality=90); q.resize((1500,int(1500*q.height/q.width))).save('hg/tmp/nation.jpg'); print('ok')
