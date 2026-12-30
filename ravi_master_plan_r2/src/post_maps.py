"""Full-bleed poster maps for the web article and thread. The map is turned so the river runs across the frame."""
import sys,os; sys.path.insert(0,'r2/src'); import numpy as np,geopandas as gpd,shapely,rasterio,cv2; from shapely import affinity; from rasterio.features import rasterize; from rasterio.transform import from_origin; from PIL import Image,ImageDraw,ImageFont
G='r2/gis/ravi_plan_r2.gpkg'; P='r2/data/processed/'; O='r2/post_eco/maps/'; os.makedirs(O,exist_ok=True); W,H,SS=3840,2160,2; rd=lambda l:gpd.read_file(G,layer=l); hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],'f4')/255
FD='/usr/share/fonts/opentype/inter/'; font=lambda s,w='SemiBold':ImageFont.truetype(FD+f'InterDisplay-{w}.otf',s)
class Map:
    def __init__(s,centre,km,ang=-46,bg='#0c171c',w=W,h=H):
        s.c,s.a,s.w,s.h=centre,ang,w,h; s.res=km*1000/w; t=np.radians(ang); s.R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); s.im=np.ones((h,w,3),'f4')*hx(bg); s.lab=[]
    def M(s,ss):  # affine for shapely: map metres to supersampled pixels, y down
        k=ss/s.res; R=s.R*k; c=s.c; return [R[0,0],R[0,1],-R[1,0],-R[1,1],s.w*ss/2-R[0,0]*c[0]-R[0,1]*c[1],s.h*ss/2+R[1,0]*c[0]+R[1,1]*c[1]]
    def px(s,x,y): m=s.M(1); return m[0]*x+m[1]*y+m[4],m[2]*x+m[3]*y+m[5]
    def mask(s,geo,buf=0,smooth=0):
        g=np.asarray(getattr(geo,'values',geo)); g=shapely.buffer(g,buf) if buf else g; m=s.M(SS); g=shapely.transform(g,lambda p:np.c_[p[:,0]*m[0]+p[:,1]*m[1]+m[4],p[:,0]*m[2]+p[:,1]*m[3]+m[5]]); b=shapely.bounds(g); g=g[(b[:,2]>0)&(b[:,3]>0)&(b[:,0]<s.w*SS)&(b[:,1]<s.h*SS)]
        a=rasterize(((q,1) for q in g),(s.h*SS,s.w*SS),transform=rasterio.Affine(1,0,0,0,1,0),dtype='u1') if len(g) else np.zeros((s.h*SS,s.w*SS),'u1'); a=cv2.resize(a.astype('f4'),(s.w,s.h),interpolation=cv2.INTER_AREA)
        if smooth: a=np.clip((cv2.GaussianBlur(a,(0,0),smooth)-.5)*smooth*1.6+.5,0,1)
        return a
    def samp(s,arr,x0,y1,r):  # sample a north-up array
        yy,xx=np.mgrid[0:s.h,0:s.w].astype('f4'); u=(xx+.5-s.w/2)*s.res; v=-(yy+.5-s.h/2)*s.res; X=s.R[0,0]*u+s.R[1,0]*v+s.c[0]; Y=s.R[0,1]*u+s.R[1,1]*v+s.c[1]; return cv2.remap(arr,((X-x0)/r-.5).astype('f4'),((y1-Y)/r-.5).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    def put(s,a,c,al=1): c=hx(c) if isinstance(c,str) else c; a=(a*al)[...,None]; s.im=s.im*(1-a)+c*a
    def glow(s,a,c,r=14,al=.6): b=cv2.GaussianBlur(a,(0,0),r)[...,None]*al; s.im=1-(1-s.im)*(1-hx(c)*np.clip(b,0,1))
    def tex(s,tag='20261117',amt=.5,lift=.0):
        with rasterio.open(f'data/raster/s2_{tag}.tif') as f: a=f.read([1,2,3]).astype('f4').mean(0); b=f.bounds
        t=s.samp(a,b.left,b.top,10); lo,hi=np.percentile(t,[2,98]); t=np.clip((t-lo)/(hi-lo),0,1); s.t=t; s.im=np.clip(s.im*(1+amt*(t[...,None]-.35)*2)+lift*t[...,None],0,1)
    def shade(s,base,amt): s.im=np.clip(base+(base*(1+amt*(s.t[...,None]-.4)*2)-base),0,1)
    def text(s,x,y,t,size=54,c='#ffffff',w='SemiBold',anchor='mm',geo=True,halo='#0c171c',sp=0): s.lab.append((*(s.px(x*1000,3400000+y*1000) if geo else (x,y)),t,size,c,w,anchor,halo,sp))
    def save(s,n,title,sub=None,credit='',ink='#ffffff',halo='#0c171c',north=True,bar=5,q=92,side='tl'):
        im=Image.fromarray((np.clip(s.im,0,1)*255).astype('u1')); d=ImageDraw.Draw(im)
        for x,y,t,z,c,w,a,h,sp in s.lab: t=(' '*0).join(t) if not sp else '\u2009'.join(t) if sp==1 else '\u2005'.join(t); d.text((x,y),t,font=font(z,w),fill=c,anchor=a,stroke_width=max(2,z//14) if h else 0,stroke_fill=h,align='center')
        x=120; y=110; d.multiline_text((x,y),title,font=font(122,'Bold'),fill=ink,spacing=14,stroke_width=8 if halo else 0,stroke_fill=halo)
        if sub: yb=y+146*(title.count('\n')+1); d.multiline_text((x+4,yb+32),sub,font=font(58,'Medium'),fill=ink,spacing=16,stroke_width=5 if halo else 0,stroke_fill=halo)
        d.text((s.w-60,s.h-44),credit,font=font(30,'Regular'),fill=ink,anchor='rs',stroke_width=3 if halo else 0,stroke_fill=halo); L=bar*1000/s.res; bx,by=120,s.h-120; d.line([(bx,by),(bx+L,by)],fill=ink,width=8); d.text((bx+L+26,by),f'{bar} km' if bar>=1 else f'{bar*1000:.0f} m',font=font(42,'Medium'),fill=ink,anchor='lm',stroke_width=4 if halo else 0,stroke_fill=halo)
        if north:
            t=np.radians(s.a); vx,vy=-np.sin(t),-np.cos(t); cx,cy=s.w-190,230; d.line([(cx-vx*60,cy-vy*60),(cx+vx*60,cy+vy*60)],fill=ink,width=8); tip=(cx+vx*78,cy+vy*78); px_,py_=-vy,vx; d.polygon([tip,(cx+vx*30+px_*24,cy+vy*30+py_*24),(cx+vx*30-px_*24,cy+vy*30-py_*24)],fill=ink); d.text((cx+vx*112,cy+vy*112),'N',font=font(44,'Bold'),fill=ink,anchor='mm')
        im.save(O+n+'.jpg',quality=q,subsampling=0); os.makedirs('r2/post_eco/images',exist_ok=True); im.resize((2400,1350),Image.LANCZOS).save('r2/post_eco/images/'+n+'.jpg',quality=88); print(n,flush=True)
C0=(431400,3494700); KM=56.5
def blds():
    import pyarrow.parquet as pq; f='r2/tmp/bld_utm.npy'
    if not os.path.exists(f): os.makedirs('r2/tmp',exist_ok=True); g=gpd.GeoSeries(shapely.from_wkb(pq.read_table('r2/data/raw/buildings.parquet',columns=['geometry'])['geometry'].to_pylist()),crs=4326).to_crs(32643).values; np.save(f,shapely.to_wkb(np.asarray(g)),allow_pickle=True)
    return shapely.from_wkb(np.load(f,allow_pickle=True))
def city(m,c='#efe3c6',al=.95):
    k=f'r2/tmp/city_{m.c[0]}_{m.res:.2f}_{m.w}.npy'
    if not os.path.exists(k): np.save(k,m.mask(blds()).astype('f2'))
    a=np.load(k).astype('f4'); e=m.samp((lambda z:cv2.GaussianBlur(z,(0,0),16))(np.pad(np.ones((500,460),'f4'),20)),408200-2000,3518000+2000,100); m.b=np.clip(a**.8,0,1)*np.clip(e*1.5-.3,0,1); m.put(m.b,c,al)
def roads(m,c='#ffffff',al=.22):
    r=rd('roads_and_rail_existing'); m.put(m.mask(r[r['class'].isin(['motorway','trunk'])].geometry,28),c,al)
CR='Independent study. Data: OpenStreetMap contributors and building footprints via Overture Maps; Copernicus Sentinel'
def lahore(m,c='#ffffff'): m.text(437.6,90.6,'LAHORE',120,c,'Bold',sp=2)
def base(amt=.55): m=Map(C0,KM); m.tex(amt=amt,lift=.045); return m
Q=rd('landuse_primary').set_index('code').geometry; zone=lambda *c:[Q[i] for i in c if i in Q.index]
def plan():
    m=base(); m.put(m.mask(zone(29,30,36,28),smooth=2),'#3b4a35',.6); pk=m.mask(rd('park_boundary').geometry.iloc[:1],smooth=2); m.glow(pk,'#1f8a4c',60,.35)
    for cs,c in(((8,10),'#4f9f56'),((2,),'#c9b679'),((7,),'#1f7a43'),((5,6,16),'#38a58a'),((11,12,13,14,15),'#79bd5a')): m.put(m.mask(zone(*cs),smooth=2),c,.96)
    city(m); t=m.mask(zone(21,22,23,24,25,26,33,34),smooth=1.6); m.glow(t,'#ff5a2b',40,.35); m.put(t,'#ff6b3d'); w=m.mask(zone(1,3,4),smooth=1.4); m.glow(w,'#2aa7ff',26,.7); m.put(w,'#59c8ff')
    tr=rd('transit_lines'); m.put(m.mask(tr[tr.decision=='commit in stages'].geometry,75),'#0c171c'); m.put(m.mask(tr[tr.decision=='commit in stages'].geometry,42),'#ffe27a')
    lahore(m)
    for n,x,y in(('Ferozewala',427.0,103.9),('Kala Shah Kaku',432.2,110.6),('Kala Khatai',441.9,110.6),('Lakhodair',447.3,98.2),('Faizpur',423.3,92.6)): m.text(x,y,n,62,'#ffffff' if 'Kaku' not in n else '#ffd9cb','Bold',halo='#7a2a12' if 'Kaku' not in n else '#0c171c')
    m.text(417.2,80.6,'Ravi National Park',70,'#ffffff','Bold',halo='#12472a'); m.save('1_plan','An ecological vision\nfor Lahore','Green: a 33,000-acre national park.\nOrange: five new towns. Yellow: new transit.',CR)
def hist():
    m=Map((422600,3484200),26); m.tex(amt=.45,lift=.045); city(m,'#8c9aa0',.6); R=rd('river_history'); R=R[R.kind=='water']; ys=sorted(R.year.unique()); cs=dict(zip(ys,['#ffd166','#ff8c42','#f0386b','#a05cff','#4cd6ff']))
    for y in ys: a=m.mask(R[R.year==y].geometry,smooth=1); m.glow(a,cs[y],10,.45); m.put(a,cs[y],.92)
    [m.text(2750+i*215,1880,str(y),84,cs[y],'Bold',geo=False) for i,y in enumerate(ys)]; m.save('3_wandering_river','The Ravi has shifted more\nthan 1 km since 1989','The river channel south-west of Lahore\nin five different years',CR.replace('Copernicus','Landsat courtesy of USGS; Copernicus'),bar=2)
def fl(n,A,title,sub,c='#ff3b30'):
    m=base(); f=np.load(P+'flood_v2.npz'); s=np.load(P+'scen20.npz'); k=lambda a:m.samp(cv2.GaussianBlur(a.astype('f4'),(0,0),.8),405000,3516000,20 if a.shape[0]==2400 else 10); sm=lambda a:np.clip((k(a)-.5)*3+.5,0,1); w=sm(f['screening']); m.put(w,'#1c5f92',.95); m.glow(w,'#1a78c2',30,.25); city(m); b=sm(A); m.put(b*(1-w),'#c9a27e',.8); r=b*w; m.glow(r,c,34,.5); m.put(r,c,.97); river=m.mask(zone(1),smooth=1.4); m.put(river,'#7fd4ff',.95 if n.startswith('4b') else .55); lahore(m); m.save(n,title,sub,CR+'; EC JRC; RUDA zoning, 2024')
def masks(): from atlas_cmp import NA,NF; return NA,NF
def flood(): NA,NF=masks(); fl('4a_flood_ruda',NA,'RUDA would build on 14,900\nacres the river has covered','Red: those building zones. Tan: its other building zones.\nBlue: river water seen by satellite since the 1980s.'); fl('4b_flood_alternative',NF,'My plan keeps new homes\noff land the river has covered','Tan: the five new towns.\nBlue: river water seen by satellite since the 1980s.')
def park():
    m=Map((421300,3482300),23.5,bg='#0c171c'); m.tex(amt=.6,lift=.05); m.put(m.mask(zone(29,30,36,28),smooth=5),'#33412f',.6)
    m.put(m.mask(rd('park_boundary').geometry.iloc[:1],smooth=6),'#7fae58',.97)
    for cs,c in(((8,),'#7fae58'),((10,),'#b9a758'),((2,),'#ecd9a0'),((7,),'#176b3a'),((5,),'#a8b545'),((6,),'#2fc0a4'),((16,),'#46b7a0'),((11,12,13,14,15),'#8fce62')): m.put(m.mask(zone(*cs),smooth=6),c,.97)
    tr=m.samp(m.t*0,0,0,1) if 0 else None; city(m,'#efe3c6',.9); w=m.mask(zone(1,3,4),smooth=4); m.glow(w,'#2aa7ff',30,.45); m.put(w,'#4fc0fb'); T=rd('trails'); T=T[T['type'].str.contains('trail')]; m.put(m.mask(T.geometry,16),'#ffffff',.85); m.im*=(.86+.28*np.clip(m.t,0,1))[...,None]
    for n,x,y,c in(('Shahpur Lakes',425.75,84.65,'#ffffff'),('Rakh Jhok Forest',415.9,78.2,'#d9ffdf'),('Korotana Forest',418.6,83.6,'#d9ffdf'),('River Ravi',423.2,86.0,'#eafaff')): m.text(x,y,n,60,c,'SemiBold')
    m.save('2_park','Forest, wetland and\nsandbanks along the Ravi','Southern half of the park. Dark green: forest.\nGold: farmland. Cream: sandbanks. Teal: wetland.',CR,bar=2)
def nbh():
    N=rd('neighbourhood_plans'); N=N[N.site==N.site.unique()[1]]; b=N.total_bounds; import math; g=N[N.part=='site'].geometry.iloc[0]; c=g.centroid; m=Map((c.x-150,c.y-60),1.4,ang=24,bg='#e9e2d2'); m.t=np.zeros((H,W),'f4'); s=lambda q:m.mask(q.geometry if hasattr(q,'geometry') else q)
    ctx=shapely.from_wkb(np.load(P+'nbh_context.npz',allow_pickle=True)['wkb'].tolist()); cb=np.asarray(ctx); cb=cb[~shapely.intersects(cb,g)]; sh=lambda a,dx,dy,al=.33:m.put(cv2.GaussianBlur(cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),(0,0),5)*(1-a),'#3a2c26',al)
    a=m.mask(cb); sh(a,14,14); m.put(a,'#cfc4b1'); r=rd('roads_and_rail_existing'); m.put(m.mask(g if 0 else [g]),'#f7f1e4'); B=N[N.part=='block']; key={'park':'#6fb35f','pocket garden':'#94c97d','square and market':'#ead2a0','school':'#f4dc8f','mosque, clinic and library':'#d6e4ee','utility yard and depot':'#b9b2a8'}
    for k in B.kind.unique(): m.put(s(B[B.kind==k]),key.get(k,'#efe2cb'))
    D=N[N.part=='building']; bc={'courtyard flats':'#dd7a50','courtyard flats, shops below':'#a93425','row houses':'#efb07f','school':'#d9a514','mosque':'#14806c','clinic and library':'#3d6fb0','market hall':'#8a4b1f','utilities':'#555'+'555'}; hgt={'row houses':13,'school':16}
    for k in D.kind.unique():
        a=s(D[D.kind==k]); q=hgt.get(k,26)
        for j in range(4,q+1,4): sh(a,j,j,.12)
    for k in D.kind.unique(): m.put(s(D[D.kind==k]),bc.get(k,'#dd7a50'))
    rng=np.random.default_rng(3); pts=[]
    for q in B[B.kind.isin(['park','pocket garden','square and market'])].itertuples():
        x0,y0,x1,y1=q.geometry.bounds; n=int(q.geometry.area/(70 if 'square' not in q.kind else 160)); p=shapely.points(rng.uniform(x0,x1,n*2),rng.uniform(y0,y1,n*2)); pts+=list(p[shapely.contains(q.geometry.buffer(-3),p)])
    sp=N[N.part=='spine'].geometry.iloc[0]; L=sp if sp.geom_type=='LineString' else None
    rr=rng.uniform(2.2,4.2,len(pts)); t=m.mask(shapely.buffer(np.array(pts),rr)); [sh(t,j,j,.16) for j in(4,8,12)]; m.put(t,'#2f7d43'); m.put(m.mask(shapely.buffer(np.array(pts),rr*.55)),'#4c9a55')
    m.save('5_neighbourhood','4,960 homes on 95 acres,\nnone above six floors','Sample neighbourhood at Kala Khatai.\nYellow: schools. Dark red: flats over shops.',CR.split(';')[0]+'. Layout is an illustration',ink='#2a211c',halo='#e9e2d2',bar=.1)
if __name__=='__main__':
    for n in sys.argv[1:] or ['plan','hist','flood','park','nbh']: globals()[n]()
