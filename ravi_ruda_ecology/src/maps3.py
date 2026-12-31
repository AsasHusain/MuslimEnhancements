import sys; sys.path.insert(0,'r2/src'); import post_atlas as pa; from post_atlas import *; pa.OUT='r3/out/'
G3='r3/gis/ruda_ecology.gpkg'; Z=gpd.read_file(G3,layer='ruda_zoning_2024_corrected').set_index('zone').geometry; Q=gpd.read_file(G3,layer='ecology_measures'); LN=gpd.read_file(G3,layer='ecology_lines'); RF=gpd.read_file('data/georef/hs03.gpkg',layer='roads'); 
def smr(g):
    o=[]
    for l in shapely.get_parts(g):
        c=np.array(shapely.segmentize(l,25).coords); from scipy.ndimage import gaussian_filter1d as gf; q=gf(c,6,axis=0,mode='nearest'); q[0],q[-1]=c[0],c[-1]; o.append(shapely.LineString(q))
    return shapely.MultiLineString(o)
RF['geometry']=[smr(g) for g in RF.geometry]; BR=rd('ruda_facilities_2024'); BR=BR[BR.kind=='Barrage'].geometry
q=lambda *c:Q[Q.cls.isin(c)].geometry; ln=lambda k:LN[LN.kind==k].geometry; CRD='Data: RUDA zoning plan HS-03 (July 2024), corrected; OpenStreetMap contributors and building footprints via Overture Maps; Copernicus Sentinel-2'
K=dict(pond='#6fa9cf',river='#3f86b8',sand='#efd28a',wet='#6fb39f',berm='#b9cc86',forest='#3f7d4c',basin='#cfe0b4',polish='#8c79b0',buf='#a5c48d',brown='#eec9a6',infill='#dfd9d2',ind='#d6c6da',green='#e6ecca',ww='#5f6b76',drop='#c8372d')
LN['geometry']=[so.linemerge(g) if g.geom_type=='MultiLineString' else g for g in LN.geometry]
_g=smr(ln('road dropped').union_all()); gone=lambda:_g
def zones(m,al=1):
    m.fill([Z['brown']],K['brown'],al); m.fill([Z['infill']],K['infill'],al); m.fill([Z['industrial']],K['ind'],al); m.fill([Z['green']],K['green'],al); m.fill([Z['park']],'#cddba6',al); m.fill([Z['utility'],Z['landfill']],'#d9cbb8',al); m.fill([Z['wwtp']],K['ww'],al)
def rroads(m,w=5):
    g=RF[RF.cls=='primary'].geometry.difference(gone().buffer(60)); m.line(g,'#a0522d',w,case=('#ffffff',2)); m.line(RF[RF.cls=='secondary'].geometry,'#b08d6a',w*.6,case=('#ffffff',1.5))
def bars(m,w=10):
    for g in LN[LN.kind=='barrage'].geometry: m.line([g],'#3b1c5a',w,case=('#ffffff',3))
PC={1:'#3f86b8',2:'#ecd195',3:'#5aa7a8',4:'#c3d18d',5:'#9db56b',6:'#4d8656',7:'#e2e8c9',8:'#5f9cc4',9:'#9cc9de',10:'#57a07c',11:'#efc36a'}
_R=np.load('r3/data/river10.npz')['O'] if os.path.exists('r3/data/river10.npz') else None
import rasterio
def eco(m,sm=1.2):
    ch=shapely.union_all([Z['river'],Z['wooded island']]).buffer(90).buffer(-10); m.fill([ch],'#d8cdbd',1,sm); m.fill(q('buffer'),K['buf'],1,sm); m.fill(q('link'),'#6aa35a',1,sm)
    # satellite brightness, detail only, so land keeps its real grain
    s=rasterio.open('data/raster/s2_20261117.tif'); from rasterio.warp import reproject; t=rasterio.transform.from_origin(405000,3516000,10,10); g=np.zeros((4800,5500),'f4'); reproject(rasterio.band(s,2),g,dst_transform=t,dst_crs='EPSG:32643'); g=g/np.median(g[g>0]); dt=m.samp(np.clip(g/np.maximum(cv2.GaussianBlur(g,(0,0),9),.2),.6,1.5),405000,3516000,10); dt=1+(np.clip(dt,.7,1.35)-1)*.38
    W=[m.samp(cv2.GaussianBlur((_R==k).astype('f4'),(0,0),.75),405000,3516000,10) for k in range(12)]; W=np.array(W); on=W[1:].sum(0); p=np.clip(W,0,1)**3; tot=p[1:].sum(0)+1e-6; col=sum(p[k][...,None]*np.array(hx(PC[k])) for k in range(1,12))/tot[...,None]; wat=(p[1]+p[3]+p[8]+p[9]+p[10])/tot; col=col*np.where(wat>.5,1,dt)[...,None]
    w10=np.isin(_R,[1,8]); dd=cv2.distanceTransform(w10.astype('u1'),cv2.DIST_L2,5)*10; dep=m.samp(np.clip(dd/90,0,1).astype('f4'),405000,3516000,10); iw=np.clip((p[1]+p[8])/tot,0,1); col=col*(1-(iw*(1-dep))[...,None]*.42)+(iw*(1-dep))[...,None]*.42*np.array(hx('#b4d6e4'))
    al=np.clip((on-.5)*3+.5,0,1)[...,None]; m.im=m.im*(1-al)+np.clip(col,0,1)*al
    f=m.mask(list(q('forest')),smooth=sm)[...,None]; m.im=m.im*(1-f)+f*np.clip(np.array(hx('#4d8656'))*dt[...,None],0,1); m.fill(q('polish'),K['polish'],1,.6)
LG=[['River and water',('p',PC[1],'River, low-flow channel'),('p',PC[3],'Side channel, backwater'),('p',PC[8],'City pond, deep'),('p',PC[9],'City pond, shallow')],['',('p',PC[10],'Reedbed'),('p',PC[2],'Bare sandbank'),('p',PC[11],'Nesting island'),('p',K['polish'],'Treatment wetland')],['Land habitats',('p',PC[4],'Short grass'),('p',PC[5],'Tall grass, tamarisk'),('p',PC[6],'Forest'),('p','#6aa35a','Green link, buffer')],['RUDA works and city',('l','#3b1c5a','Barrage',9),('l','#a0522d','RUDA main road',7),('d',K['drop'],'Road to drop',7),('p',K['ww'],'Sewage treatment')],['',('l','#1b6aa5','Fish bypass',5),('p',K['brown'],'New development'),('p',K['infill'],'Infill development'),('p','#e2e8c9','Farmland')]]
def main(n,c,km,ttl,sub,bar,pls,extra):
    m=new(c,km); m.base(); zones(m,.95); m.drains(); m.roads() if km>40 else m.roads(); eco(m,1.2 if km>40 else 2); m.city('#857e74',.6 if km>40 else .7); rroads(m,5 if km>40 else 7); m.line([gone()],K['drop'],6 if km>40 else 8,dash=(20,14)); m.line(ln('fish bypass'),'#fbfaf6',5 if km>40 else 7,.8); m.line(ln('fish bypass'),'#1b6aa5',2.6 if km>40 else 4); bars(m,9 if km>40 else 13); m.ruda()
    for a in extra: m.pl(*a[1:3],a[0],a[3],a[4],a[5],force=True,halo='#2f5f3b' if a[5]=='#ffffff' and 'works' not in a[0] and 'pond' not in a[0] else '#5f6b76' if 'works' in a[0] else '#4f8fbb' if a[5]=='#ffffff' else '#fbfaf6')
    print(n,'skipped',m.many(pls,32)); L=[list(x) for x in LG]; m.save(n,ttl,sub,L,CRD,bar)
F_='#1f4d2c'; B_='#174f7c'
def overview(): main('1_ruda_with_ecology',*FULL,'RUDA with a living Ravi','RUDA’s channel, barrages and city kept,\nwith the ecology measures added',5,LAH[:12]+['Sharaqpur','Chung','Mohlanwal','Jallo','Kala Shah Kaku'],EX1)
def south(): main('2_south_free_river',(421500,3482900),25.5,'South: free river and Rakh Jhok','Barrages 2 and 3 held open; no road or\nembankment through the river forest',2,['Chung','Mohlanwal','Shahpur Kanjra','Niaz Baig','Johar Town','Wapda Town','Township','Allama Iqbal Town','Sabzazar','Mustafa Town','Bahria Town','Hanjarwal','Awan Town','Valencia','Maraka','Sharaqpur','Dhana Khokharan'],EX2)
def north(): main('3_north_syphon_and_pond',(440300,3501800),25.5,'North: Syphon reserve and city pond','One pond, with reed shelves and islands;\nthe Syphon basin left as floodplain',2,['Walled City of Lahore','Shad Bagh','Baghbanpura','Mehmood Booti','Shahdara Bagh','Harbanspura','Mughalpura','Misri Shah','China Scheme','Jallo','Samanabad','Islampura','Tajpura','Begampura','Rana Town','Lakhoder'],EX3)
def close(): main('6_free_river_close_up',(423500,3487000),11,'Free river at barrage 2','Old courses reopened as side channels;\nsandbanks and grass inside RUDA’s banks',1,['Dhana Khokharan'],EX6)
EX1,EX2,EX3,EX6=[],[],[],[]
def fix():
    m=new((420300,3481500),21); m.base(); zones(m); m.fill([Z['forest']],K['forest']); m.fill([Z['river'],Z['wooded island']],'#9fd0ea'); m.fill([Z['river through forest']],'#6fae9a'); h=rd('river_history'); w=h[(h.year.astype(str)=='2026')&(h.kind=='water')].geometry; m.city('#857e74',.6); m.line([smr(g.boundary) for g in shapely.get_parts(w.union_all()) if g.area>4e4],'#0d3d66',4); m.line(RF[RF.cls=='primary'].geometry,'#c8372d',9,case=('#ffffff',2)); m.line(RF[RF.cls=='secondary'].geometry,'#7d9a5a',5,case=('#ffffff',2)); c=ln('centreline').iloc[0]
    import json as js; e=js.load(open('r3/data/design.json'))['works_end_km']*1000
    for o in(455,-455): m.line([shapely.ops.substring(c,20000,e).offset_curve(o)],'#2d4fd0',7)
    bars(m,14); m.ruda(); [m.pl(*a[1:3],a[0],a[3],a[4],a[5],force=True,halo='#2f5f3b' if a[5]=='#ffffff' else '#fbfaf6') for a in EX4]; m.many(['Chung','Mohlanwal','Shahpur Kanjra','Niaz Baig','Johar Town','Wapda Town','Mustafa Town','Hanjarwal','Awan Town','Dhana Khokharan','Sharaqpur'],32)
    m.save('4_corrected_ruda_south','What RUDA drew at Rakh Jhok','Corrected reading of zoning plan HS-03,\nJuly 2024',[['River',('p','#9fd0ea','RUDA river channel'),('p','#6fae9a','Channel through forest'),('l','#0d3d66','Edge of the river today',5)],['RUDA works',('l','#2d4fd0','Flood bank and promenade',8),('l','#c8372d','Main road, 300 ft',9),('l','#3b1c5a','Barrage',10)],['RUDA zones',('p',K['forest'],'Reserved forest'),('p',K['green'],'Green zone, farming'),('p',K['brown'],'New development'),('p',K['infill'],'Infill development')]],CRD,2)
EX4=[]
def loss():
    m=new(*FULL); m.base(); zones(m,.55); m.fill([Z['pond']],'#dfe9ee'); m.city('#a29b91',.6); H=np.load('r3/data/hab3.npz'); ch=shapely.union_all([Z['river'],Z['wooded island'],Z['river through forest']]); cm=m.mask([ch]); m.put(cm,'#cfe2ee',1); now=H['now']
    for k,c in((5,'#bfd48f'),(4,'#3f7d4c'),(3,'#35a08c'),(1,'#2f6fa8'),(2,'#e0a526')): s=m.samp(cv2.GaussianBlur((now==k).astype('f4'),(0,0),.7),405000,3516000,20); m.put(np.clip((s-.5)*3+.5,0,1)*cm,c,1)
    m.line([ch.boundary],'#0d3d66',4); bars(m,9); m.ruda(); m.lab(438.6,91.3,'LAHORE',74,'SemiBold','#1e2224'); m.many(LAH[:12]+['Sharaqpur','Chung','Mohlanwal','Jallo','Kala Shah Kaku'],33); [m.pl(*a[1:3],a[0],a[3],a[4],a[5],force=True) for a in EX5]
    m.save('5_what_the_channel_covers','What the channel is built over','River habitat that exists today inside\nRUDA’s 1,000 m channel',[['Habitat today, inside the channel',('p','#e0a526','Bare sandbank'),('p','#2f6fa8','River water, November 2026'),('p','#35a08c','Wetland')],['',('p','#3f7d4c','Trees'),('p','#bfd48f','Grass and scrub'),('p','#cfe2ee','Farmland, buildings, other')],['Reference',('l','#0d3d66','RUDA channel edge',5),('l','#3b1c5a','Barrage',9),('d',INK,'RUDA boundary',4)]],CRD,5)
EX5=[]
exec(open('r3/src/labels.py').read()) if os.path.exists('r3/src/labels.py') else None
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
