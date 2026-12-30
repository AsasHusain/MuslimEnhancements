"""Reference maps for the web article: light base, full legend, place names. The river runs across the frame."""
import sys; sys.path.insert(0,'r2/src'); from post_maps import *; from PIL import Image,ImageDraw,ImageFont; import shapely.ops as so; from carto import PL
OUT='r2/post_final/'; MH=1810; INK='#25292c'; F=lambda s,w='Medium':ImageFont.truetype(FD+f'InterDisplay-{w}.otf',s)
import pyarrow.parquet as pq
def names():
    t=pq.read_table('data/overture/division.parquet',columns=['geometry','names']).to_pandas(); g=gpd.GeoSeries(shapely.from_wkb(t.geometry.tolist()),crs=4326).to_crs(32643); o={}
    for v,p in zip(t.names,g):
        c=dict((v or {}).get('common') or []); o.setdefault(c.get('en') or v.get('primary'),(p.x/1000,p.y/1000-3400))
    o['Sabzazar']=o['sabzazar']; o.update(PL); return o
NM=names(); RD=rd('roads_and_rail_existing'); RV=rd('river_works_lines')
class A(Map):
    def __init__(s,c,km,ang=-46): super().__init__(c,km,ang,bg='#f7f5ef',h=MH); del s.lab; s.box=[]; s.over=[]; s.tex(amt=0); s.im=s.im*(.955+.075*s.t[...,None])
    def fill(s,geo,c,al=1,sm=1.2): s.put(s.mask(geo,smooth=sm),c,al)
    def line(s,geo,c,w,al=1,dash=None,case=None):  # width in pixels
        g=list(gpd.GeoSeries(geo).explode()) if not isinstance(geo,list) else geo
        if dash:
            on,off=(v*s.res for v in dash); q=[]
            for l in [so.linemerge(l) if l.geom_type=='MultiLineString' else l for l in g]:
                for k in (l.geoms if hasattr(l,'geoms') else [l]): q+=[so.substring(k,a,min(a+on,k.length)) for a in np.arange(0,k.length,on+off)]
            g=q
        g=[k for k in g if k.length>0]
        if not g: return
        if case: s.put(s.mask(np.array(g),(w/2+case[1])*s.res),case[0])
        s.put(s.mask(np.array(g),w/2*s.res),c,al)
    def casing(s): return s
    def base(s,bl=.78):
        k=f'r2/tmp/cityb_{s.c[0]:.0f}_{s.res:.2f}.npy'
        if not os.path.exists(k): np.save(k,s.mask(blds()).astype('f2'))
        s.b=np.load(k).astype('f4'); e=s.samp(cv2.GaussianBlur(np.pad(np.ones((500,460),'f4'),20),(0,0),12),406200,3520000,100); s.b=np.clip(s.b**.85,0,1)*np.clip(e*1.5-.3,0,1)
    def city(s,c='#8e877d',al=.8): s.put(s.b,c,al)
    def roads(s):
        c=lambda *k:RD[RD['class'].isin(k)].geometry; s.line(c('secondary'),'#ffffff',2.2,.75); s.line(c('primary'),'#ffffff',5); s.line(c('primary'),'#b9a68e',2.6); s.line(c('trunk'),'#a2805e',4.5,case=('#ffffff',2)); s.line(c('motorway'),'#8a5f3c',6,case=('#ffffff',2)); s.line(c('standard_gauge'),'#4c4c4c',2.4); s.line(c('standard_gauge'),'#4c4c4c',7,dash=(2.5,16))
    def drains(s): d=rd('drains_existing'); s.line(d.geometry,'#7fa9c4',2.6,.85)
    def ruda(s): s.line(rd('ruda_jurisdiction').geometry.boundary,INK,4,.85,dash=(26,12))
    def pt(s,x,y,r=7,c='#fff',e=INK,shape='o'): s.over.append((*s.px(x*1000,3400000+y*1000),r,c,e,shape))
    def _try(s,x,y,t,f,an,pad=5,force=False,rot=0):
        b=f.getbbox(t,anchor=an); q=(x+b[0]-pad,y+b[1]-pad,x+b[2]+pad,y+b[3]+pad)
        if rot: w,h=(b[2]-b[0])/2,(b[3]-b[1])/2; r=np.radians(rot); W_,H_=abs(w*np.cos(r))+abs(h*np.sin(r)),abs(w*np.sin(r))+abs(h*np.cos(r)); q=(x-W_,y-H_,x+W_,y+H_)
        if not force and (q[0]<24 or q[1]<24 or q[2]>s.w-24 or q[3]>s.h-16 or any(q[0]<k[2] and q[2]>k[0] and q[1]<k[3] and q[3]>k[1] for k in s.box)): return False
        s.box.append(q); return True
    def lab(s,x,y,t,z=40,w='Medium',c=INK,an='mm',rot=0,dot=False,force=False,halo='#fbfaf6'):
        X,Y=s.px(x*1000,3400000+y*1000); f=F(z,w)
        for a,dx,dy in ([('lm',15,0),('rm',-15,0),('mb',0,-14),('mt',0,14)] if dot else [(an,0,0)]):
            if s._try(X+dx,Y+dy,t,f,a,force=force,rot=rot): s.lab_.append((X+dx,Y+dy,t,z,w,c,a,rot,halo)); dot and s.pt(x,y,6); return True
        return False
    lab_=None
    def pl(s,X,Y,*a,**k): u=(X*1.6-s.w/2)*s.res; v=-(Y*1.6-s.h/2)*s.res; return s.lab((s.R[0,0]*u+s.R[1,0]*v+s.c[0])/1000,(s.R[0,1]*u+s.R[1,1]*v+s.c[1])/1000-3400,*a,**k)
    def many(s,L,z=36,c='#3b3f42',w='Medium',dot=True): return [n for n in L if n not in NM or not s.lab(*NM[n],n,z,w,c,dot=dot)]
    def save(s,n,title,sub,legend,credit,bar):
        im=Image.fromarray((np.clip(s.im,0,1)*255).astype('u1')).convert('RGB'); d=ImageDraw.Draw(im)
        for x,y,r,c,e,sh in s.over:
            if sh=='o': d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill='#fbfaf6'); d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=e,width=3)
            else: d.regular_polygon((x,y,r+4),6 if sh=='h' else 4,fill='#fbfaf6'); d.regular_polygon((x,y,r),6 if sh=='h' else 4,fill=c,outline=e,width=3)
        for x,y,t,z,w,c,a,rot,h in s.lab_:
            f=F(z,w); k=dict(font=f,fill=c,anchor=a,stroke_width=max(3,z//9),stroke_fill=h)
            if rot: b=f.getbbox(t,anchor='mm'); q=Image.new('RGBA',(b[2]-b[0]+60,b[3]-b[1]+60),(*[int(v*255) for v in hx(h)],0)); k['anchor']='mm'; ImageDraw.Draw(q).text((q.width/2,q.height/2),t,**k); q=q.rotate(rot,expand=True,resample=Image.BICUBIC); im.paste(q,(int(x-q.width/2),int(y-q.height/2)),q)
            else: d.text((x,y),t,**k)
        P=Image.new('RGB',(W,H),'#ffffff'); P.paste(im,(0,0)); d=ImageDraw.Draw(P); d.line([(0,MH),(W,MH)],fill=INK,width=3); y=MH+34
        d.text((60,y),title,font=F(58,'SemiBold'),fill=INK); d.multiline_text((60,y+80),sub,font=F(34,'Regular'),fill='#4c5257',spacing=10)
        L=bar*1000/s.res; by=H-62; d.line([(60,by),(60+L,by)],fill=INK,width=5); [d.line([(60+L*q,by-12),(60+L*q,by)],fill=INK,width=4) for q in(0,.5,1)]; d.text((78+L,by-4),f'{bar} km',font=F(32),fill=INK,anchor='lm')
        t=np.radians(s.a); vx,vy=-np.sin(t),-np.cos(t); cx,cy=60+L+190,by-18; d.line([(cx-vx*30,cy-vy*30),(cx+vx*30,cy+vy*30)],fill=INK,width=4); nx,ny=-vy,vx; d.polygon([(cx+vx*42,cy+vy*42),(cx+vx*14+nx*12,cy+vy*14+ny*12),(cx+vx*14-nx*12,cy+vy*14-ny*12)],fill=INK); d.text((cx+vx*64,cy+vy*64),'N',font=F(30,'SemiBold'),fill=INK,anchor='mm')
        x=1180
        for col in legend:
            yy=y+4; wd=0
            for it in col:
                if isinstance(it,str): d.text((x,yy),it,font=F(32,'SemiBold'),fill=INK); yy+=50; wd=max(wd,d.textlength(it,font=F(32,'SemiBold'))); continue
                k,c,t=it[:3]; m=yy+19
                if k=='p': d.rectangle((x,m-15,x+48,m+15),fill=c,outline='#8a8f92')
                elif k=='l': d.line([(x,m),(x+48,m)],fill=c,width=it[3])
                elif k=='d': [d.line([(x+q,m),(x+q+12,m)],fill=c,width=it[3]) for q in(0,18,36)]
                elif k=='h': d.regular_polygon((x+24,m,19),6,fill=c,outline=INK)
                elif k=='s': d.regular_polygon((x+24,m,18),4,fill=c,outline=INK)
                else: d.ellipse((x+14,m-10,x+34,m+10),fill=c,outline=INK,width=3)
                d.text((x+64,m),t,font=F(32,'Regular'),fill=INK,anchor='lm'); wd=max(wd,64+d.textlength(t,font=F(32,'Regular'))); yy+=45
            assert yy<H-40,(n,yy); x+=int(wd)+56
        assert x<W+20,(n,x); d.text((W-60,H-22),credit,font=F(25,'Regular'),fill='#6a7075',anchor='rs')
        P.save(OUT+'maps/'+n+'.jpg',quality=93,subsampling=0); P.resize((2400,1350),Image.LANCZOS).save(OUT+'images/'+n+'.jpg',quality=91,subsampling=0); print(n,flush=True)
def new(c,km): m=A(c,km); m.lab_=[]; return m
FULL=((430300,3493900),57.5); CR='Data: OpenStreetMap contributors and building footprints via Overture Maps; Copernicus Sentinel-2'
C=dict(river='#5b9bc6',sand='#efdfb0',lake='#93c6de',wet='#79b7a6',forest='#4d8458',grass='#b3cb88',pfarm='#dcd592',rec='#93ba72',farm='#e4e8cd',home='#e0936f',work='#a986ae',inst='#e3b556',com='#c3a79a',wwtp='#5f6b76')
LAH=['Walled City of Lahore','Gulberg','Samanabad','Mughalpura','Johar Town','Model Town','Allama Iqbal Town','Shad Bagh','Baghbanpura','Harbanspura','Township','Wapda Town','Garden Town','Ichhra','Saddar','Islampura']
RL={57.5:[('M-2',1215,240),('M-3',560,325),('M-11',1690,490),('GT Road N-5',1560,330),('Ring Road',1600,845),('Multan Road',634,840)],'s':[('M-3',1810,150),('M-2',2300,330),('Multan Road',1240,1010)],'n':[('M-11',1050,300),('Ring Road',800,640)]}
def road_labels(m,k=57.5):
    for n,x,y in RL[k]: m.pl(x,y,n,30,'SemiBold','#7a4f2c')
def park(m,al=1,sm=1.2):
    for cs,c in(((8,),C['grass']),((10,),C['pfarm']),((2,),C['sand']),((7,),C['forest']),((5,6,16),C['wet']),((11,12,13,14,15),C['rec'])): m.fill(zone(*cs),c,al,sm)
    m.fill(zone(3,4),C['lake'],1,sm); m.fill(zone(1),C['river'],1,sm)
PLG=lambda:[['Ravi National Park',('p',C['river'],'River channel'),('p',C['sand'],'Sandbank'),('p',C['lake'],'Lake, side channel'),('p',C['wet'],'Reedbed, pool, wetland')],['',('p',C['forest'],'Native forest'),('p',C['grass'],'Seasonal grassland'),('p',C['pfarm'],'Farmland in the park'),('p',C['rec'],'Public park, restoration')]]
def plan():
    m=new(*FULL); m.base(); m.fill(zone(29,30,36,28),C['farm']); m.drains(); m.roads(); park(m); m.fill(zone(21,22,33),C['home']); m.fill(zone(23,24,25,34),C['work']); m.fill(zone(26),C['inst']); m.fill(zone(27),C['com']); m.fill(zone(31),C['wwtp']); m.city(); m.ruda()
    T=rd('transit_lines'); S=rd('transit_stations'); ex=T[T.decision=='existing']; ne=T[T.decision=='commit in stages']; m.line(ex.geometry,'#3f454a',7,case=('#ffffff',3)); m.line(ne.geometry,'#c2182b',8,case=('#ffffff',3)); [m.pt(p.x/1000,p.y/1000-3400,6,'#fff','#c2182b') for p in S[S.decision=='commit in stages'].geometry]
    m.lab(438.6,91.3,'LAHORE',74,'SemiBold','#1e2224'); 
    for n,x,y in(('Ferozewala',1130,170),('Kala Shah Kaku',1850,205),('Kala Khatai',2180,335),('Lakhodair',1985,1005),('Faizpur',860,350)): m.pl(x,y,n,46,'SemiBold','#8f3f20',force=True)
    m.pl(330,520,'Ravi National Park',48,'SemiBold','#2c5a38',force=True); m.pl(1375,440,'Shahdara',42,'SemiBold'); road_labels(m); m.pl(985,640,'River Ravi',36,'MediumItalic','#235d86'); m.pl(1905,690,'River Ravi',36,'MediumItalic','#235d86')
    print('skipped',m.many(LAH[:12]+['Sharaqpur','Chung','Mohlanwal','Jallo','Babakwal','Ravi Syphon'],33))
    m.save('1_master_plan','Ravi master plan','Land use, transit and national park\nThought experiment, December 2026',PLG()+[['Towns and farmland',('p',C['home'],'Housing, mixed use'),('p',C['work'],'Jobs, industry, research'),('p',C['inst'],'Schools, hospitals'),('p',C['farm'],'Farmland, no building')],['',('p',C['com'],'Already committed'),('p',C['wwtp'],'Sewage treatment'),('l','#4c4c4c','Railway',4)],['Transport and limits',('l','#c2182b','Proposed transit',8),('l','#3f454a','Orange Line, Metrobus',7),('l','#8a5f3c','Motorway, main road',7),('d',INK,'RUDA boundary',4)]],CR,5)
def parkm(n,c,km,ttl,pls,wat,gates):
    m=new(c,km); m.base(); m.fill(zone(29,30,36,28),C['farm']); m.drains(); m.roads(); park(m,1,2.2); m.fill(zone(21,22,33,23,24,25,34,26,27),'#ecc7b3'); m.fill(zone(31),C['wwtp']); m.city('#857e74',.85)
    o=rd('conservation_overlays'); r=o[o['type'].str.contains('strict')]; m.line(r.geometry.boundary,'#7a1f4b',5,dash=(18,10)); e=RV[RV['type']=='embankment']; m.line(e.geometry,'#5a3b22',7); q=RV[RV['type']=='setback embankment']; m.line(q.geometry,'#5a3b22',6,dash=(20,12)); t=rd('trails'); m.line(t[t['type'].str.contains('trail')].geometry,'#ffffff',9,.9); m.line(t[t['type'].str.contains('trail')].geometry,'#c4571b',4.5); g=rd('park_gateways'); g=g[g.name.isin(gates)]
    for x in wat: m.pl(*x[1:3],x[0],38,'MediumItalic','#1f567d',rot=x[3] if len(x)>3 else 0)
    for i in r.itertuples():
        p=i.geometry.representative_point(); m.lab(p.x/1000,p.y/1000-3400,i.note.replace(' West',''),38,'SemiBold','#6c1a42')
    for i in g.itertuples(): m.lab(i.geometry.x/1000,i.geometry.y/1000-3400,i.name if isinstance(i.name,str) else '',34,'SemiBold','#8a3a0f',dot=True) if 0 else None
    for nm_,p in zip(g.name,g.geometry): m.lab(p.x/1000,p.y/1000-3400,nm_,34,'SemiBold','#8a3a0f',dot=True)
    road_labels(m,'s' if 'south' in n else 'n'); print(n,'skipped',m.many(pls,34)); m.save(n,ttl,'Proposed habitats, reserves and access\nThought experiment, December 2026',PLG()+[['Protection and access',('d','#7a1f4b','Strict wildlife reserve',5),('l','#c4571b','Walking and cycling trail',6),('o','#fff','Park gate')],['Flood banks',('l','#5a3b22','Existing embankment',8),('d','#5a3b22','Proposed embankment',7)],['Other',('p',C['farm'],'Farmland outside the park'),('p','#ecc7b3','New town land'),('p',C['wwtp'],'Sewage treatment')]],CR,2)
def parks(): parkm('2_park_south',(421500,3482900),25.5,'Ravi National Park, south',['Dhana Khokharan','Chung','Mohlanwal','Shahpur Kanjra','Niaz Baig','Johar Town','Wapda Town','Bohewal','Sehjowal','Mahtam','Muridwal','Purani Bhaini','Maddar','Toria','Mandianwala','Mustafa Town','Bahria Town','Hanjarwal','Awan Town','Naseerabad','Township','Allama Iqbal Town','Sabzazar','Sharaqpur','Malakpur','Mirpur','Khanpur','Valencia','Maraka'],[('River Ravi',1450,590),('Shahpur Lakes',1575,752)],['Babu Sabu M-2 Gate','Shahpur Lakes Gate','Chung Gate','Rakh Jhok Gate','Hudiara Gate'])
def parkn(): parkm('3_park_north',(440300,3501800),25.5,'Ravi National Park, north',['Walled City of Lahore','Shad Bagh','Baghbanpura','Mehmood Booti','Babakwal','Dandian','Ravi Syphon','Lakhoder','Shahdara Bagh','Kot Begum','Rana Town','Misri Shah','Harbanspura','Mughalpura','China Scheme','Jallo','Jhuggian Jodha','Samanabad','Islampura','Tajpura','Begampura','Gulshan-e-Ravi','Bilal Ganj','Jia Musa',"Jahangir's Tomb","Kamran's Baradari",'Sharif Pura','Naulakha'],[('River Ravi',1700,700)],['Syphon Gate','Dandian Gate','Ainu Bhatti Gate','Shahdara Heritage Gate','Kamran Gate','Saggian Gate'])
def hist():
    m=new((421500,3482900),25.5); m.base(); m.roads(); m.city('#a29b91',.6); R=rd('river_history'); R=R[R.kind=='water']; ys=sorted(R.year.unique()); cs=dict(zip(ys,['#f0c04a','#ea8a3c','#cf4654','#7d3f91','#1d5a9b']))
    for y in ys: m.fill(R[R.year==y].geometry,cs[y],.9,1)
    e=RV[RV['type']=='embankment']; m.line(e.geometry,'#5a3b22',6); road_labels(m,'s'); m.many(['Dhana Khokharan','Chung','Mohlanwal','Shahpur Kanjra','Niaz Baig','Johar Town','Wapda Town','Mahtam','Purani Bhaini','Maddar','Toria','Mustafa Town','Hanjarwal','Naseerabad','Township','Allama Iqbal Town','Sharaqpur','Malakpur','Valencia','Bohewal'],34); L=[('p',cs[y],y) for y in map(str,ys)] if isinstance(ys[0],str) else [('p',cs[y],str(y)) for y in ys]
    m.save('5_river_channels','The Ravi’s channel, 1989 to 2026','Water surface in the dry season,\nfive satellite images',[['Channel in',*L[:3]],['',*L[3:]],['Reference',('l','#5a3b22','Existing embankment',7),('p','#a29b91','Buildings today'),('l','#8a5f3c','Motorway',7)]],CR.replace('Copernicus','Landsat 5 courtesy of USGS; Copernicus'),2)
def flood():
    NA,NF=masks(); fs=rd('flood_screening').set_index('id').geometry
    for n,B,ttl,sub in(('6a_ruda_and_river_water',NA,'RUDA zoning and recorded river water','New building zones, July 2024 zoning map\nOverlap with recorded water: 14,900 acres'),('6b_plan_and_river_water',NF,'Proposed towns and recorded river water','New town land in the thought experiment\nOverlap with recorded water: none')):
        m=new(*FULL); m.base(); m.fill([fs['screening']],'#bcd8e8'); m.fill([fs['confirmed']],'#8dbcd8'); m.roads(); k=lambda a:np.clip((m.samp(cv2.GaussianBlur(a.astype('f4'),(0,0),.8),405000,3516000,20 if a.shape[0]==2400 else 10)-.5)*3+.5,0,1); b=k(B); w=m.mask([fs['screening']],smooth=1.2); m.put(b*(1-w),'#e6c6a4',.92); m.put(b*w,'#c8372d',.88); m.fill(zone(1),C['river']); m.city(); m.ruda(); e=RV[RV['type']=='embankment']; m.line(e.geometry,'#5a3b22',7)
        m.lab(438.6,91.3,'LAHORE',74,'SemiBold','#1e2224'); m.pl(1375,440,'Shahdara',42,'SemiBold'); road_labels(m); m.many(LAH[:12]+['Sharaqpur','Chung','Mohlanwal','Jallo','Babakwal','Ravi Syphon','Dandian','Burj Attari'],33); X=[('p','#c8372d','Building zone on recorded water'),('p','#e6c6a4','Other new building zone')] if 'ruda' in n else [('p','#e6c6a4','New town land')]
        m.save(n,ttl,sub,[['New building',*X],['River water seen by satellite',('p','#8dbcd8','1984 to 2021, or twice in 2025'),('p','#bcd8e8','Once in August-September 2025'),('p',C['river'],'Channel in November 2026')],['Reference',('l','#5a3b22','Existing embankment',8),('p','#8e877d','Existing buildings'),('d',INK,'RUDA boundary',4)]],CR+' and Sentinel-1; EC JRC Global Surface Water; RUDA zoning plan',5)
def water():
    m=new(*FULL); m.base(); m.fill(zone(29,30,36,28),'#eef0df'); m.roads(); m.city('#a29b91',.65); m.fill([rd('park_boundary').geometry.iloc[0]],'#d3e0bf',.9); m.fill(zone(16),C['wet']); m.fill(zone(1,3,4),C['river']); d=rd('drains_existing'); m.line(d.geometry,'#8a5a9c',5,.95); m.fill(zone(31),C['wwtp']); m.ruda(); T=rd('treatment_works')
    for i in T.itertuples(): m.pt(i.x,i.y,10+np.sqrt(i.c2060/1e6)*24,C['wwtp'],'#fff','h')
    for i in T.sort_values('c2060',ascending=False).itertuples():
        x,y=m.px(i.x*1000,3400000+i.y*1000); r=24+np.sqrt(i.c2060/1e6)*24; m.box.append((x-r,y-r,x+r,y+r))
        for a,dx,dy in(('lm',r+12,0),('rm',-r-12,0),('mb',0,-r-12),('mt',0,r+12)):
            t=f'{i.name if isinstance(i.name,str) else T.name[i.Index]}, {i.c2060/1000:,.0f}'
            if m._try(x+dx,y+dy,t,F(38,'SemiBold'),a): m.lab_.append((x+dx,y+dy,t,38,'SemiBold',INK,a,0,'#fbfaf6')); break
        else: print('no room',t)
    m.lab(438.6,91.3,'LAHORE',74,'SemiBold','#1e2224'); m.pl(1375,440,'Shahdara',42,'SemiBold'); road_labels(m); m.save('4_sewage_treatment','Sewage treatment before the river park','Eight treatment works and the drains that\nreach the Ravi today',[['Treatment',('h',C['wwtp'],'Works, with 2060 capacity in thousand m³ a day'),('p',C['wwtp'],'Land for the works'),('p',C['wet'],'Wetland that polishes treated water')],['Water',('l','#8a5a9c','Existing drain or stream',6),('p',C['river'],'River and lakes'),('p','#d3e0bf','Ravi National Park')],['Reference',('p','#a29b91','Existing buildings'),('d',INK,'RUDA boundary',4)]],CR,5)
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
