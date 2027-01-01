import sys; ARGS=list(sys.argv); sys.path.insert(0,'hg/src'); from lrend import *; sys.argv=ARGS; from shapely.geometry import Point,LineString; from scipy.interpolate import CubicSpline as CSp; from rasterio.features import rasterize
g3=open('cm/src/g3.py').read(); exec(g3[g3.index("IC={"):g3.index("rend.ic=icon")]); exec(g3[g3.index("def curve("):g3.index("def bridge(")]); t=open('ch/src/gm.py').read(); exec(t[t.index("def icons("):t.index("cv=lambda")].replace("'Watch post'","'Warden post'"))
IC={'Cave of the Mother':('om','#b3261e'),'Warden post':('tri','#1b2a5c'),'Visitor gate':('dia','#6a4a9c'),'Shuttle stop':('sq','#3d5f8f'),'Yatri Nagar':('tent','#c4681a'),'Bathing tank':('drop','#1c7f9c'),'River station':('hs','#1b2a5c'),'Crocodile reach':('dn','#7d1f2b'),'Native nursery':('dot','#3f7a3a'),'Rock pool':('dot','#2f79a8'),'Wildlife hide':('arc','#6a4a9c'),'Village centre':('hs','#8a2f1a')}; ic0=icon
def icon(d,X,Y,t,k=1.):
    s,c=IC[t]; r=24*k; q=int(max(3,5*k)); w='#ffffff'; P=lambda *p:[(X+a*r,Y+e*r) for a,e in p]
    if s=='tent': d.polygon(P((-1.15,.8),(0,-.9),(1.15,.8)),fill=c,outline=w,width=q); d.polygon(P((-.28,.8),(0,.05),(.28,.8)),fill=w)
    elif s=='om': d.polygon(P((-.62,1.1),(-.62,-.1),(-.35,-.75),(0,-1.5),(.35,-.75),(.62,-.1),(.62,1.1)),fill=c,outline=w,width=q); d.line(P((0,-1.5),(0,-2.1)),fill=c,width=q); d.polygon(P((0,-2.1),(.7,-1.88),(0,-1.66)),fill=c)
    elif s=='drop': d.polygon(P((-.95,-.6),(.95,-.6),(.6,.7),(-.6,.7)),fill=c,outline=w,width=q); d.line(P((-.5,.05),(.5,.05)),fill=w,width=q-1)
    else: ic0(d,X,Y,t,k)
import lrend; lrend.ic=icon; ic=icon; Z=gpd.read_file('hg/data/zones.gpkg').set_index('name'); ST=json.load(open('hg/data/sites.json')); K=1000.; M=(ARGS+[''])[1]; KY=lambda c:[('k',k,NM[k]) for k in c]
def dress(m,cls,b,W):
    p,_=sheet('hg',b,W,photo=True); P=p.im; L=P.mean(-1).astype('f4'); lo=cv2.GaussianBlur(L,(0,0),500/m.r); d=np.clip(L-lo,-.35,.3); im=m.im; f=lambda k,s=1.1:cv2.GaussianBlur(np.isin(cls,k).astype('f4'),(0,0),s)[...,None]
    g=P.mean(-1,keepdims=True); hl=f([9,4,14,10,13,5,6],1.6); ph=np.clip((P*.62+g*.38)*np.array([1.03,.985,.9])*.9+.1,0,1); a=hl*np.where(np.isin(cls,(9,10,13))[...,None],.93,.66); im=im*(1-a)+ph*a*(1+.25*d[...,None])
    o=f([0]); im=im*(1-o)+(g*.5+P*.15+.33)*o; g2=f([1,2,3,7,8]); im=im*(1+g2*.4*d[...,None]); m.im=np.clip(im,0,1).astype('f4')
def zl(m,k):
    for n,c in(('Mandir Ghati','#b3261e'),('Yatri Nagar','#c4681a')): m.line([Z.geometry[n].simplify(25).boundary],'#fffaf0',5.5*k,a=.8); m.line([Z.geometry[n].simplify(25).boundary],c,3*k)
    m.line([Z.geometry['All'].boundary],'#fffaf0',5*k,a=.6); m.line([Z.geometry['All'].boundary],'#2d3a2a',3.*k,dash=(24*k,15*k))
b=(745300,2815700,762500,2830500); W=5200; m,cls=sheet('hg',b,W); dress(m,cls,b,W)
if M=='plan': g=m.im.mean(2,keepdims=True); m.im=np.clip((g+(m.im-g)*.7)*.64+.36*.955,0,1).astype('f4')
roads(m,1.1,False); zl(m,1.05)
ft=LineString([(x,y) for x,y in [(755160,2823120),(755229,2823254),(755107,2823439),(754662,2823326),(754368,2823445),(754308,2823568),(753758,2823921),(753703,2824351),(753474,2824439),(753303,2824352),(753085,2824300),(752900,2824215)]]); m.line([ft],'#fffaf0',7,a=.9); m.line([ft],'#b3261e',4,dash=(16,9))
m.start(); m.occ=np.zeros((m.H//8+1,m.W//8+1),'u1')
if M=='main':
    for t,sz,p in(('Mandir Ghati',88,[(749.8,2824.95),(751.1,2825.6),(752.35,2825.75)]),('Hinglaj Koh',118,[(747.2,2827.55),(749.0,2827.95),(751.2,2827.75)]),('Hingol River',60,[(755.75,2822.75),(756.4,2823.7),(756.75,2825.0)]),('Haro Koh',110,[(757.6,2823.1),(758.7,2824.35),(760.0,2825.3)]),('Yatri Nagar',60,[(755.15,2819.8),(755.85,2819.95),(756.5,2820.05)]),('Village plains',64,[(747.9,2821.75),(749.6,2822.15),(751.4,2822.25)])): curve(m,[(x*K,y*K) for x,y in p],t,sz,pale=t in('Mandir Ghati','Hinglaj Koh','Haro Koh') or None)
    icon(m.d,*m.px((752900,2824215)),'Cave of the Mother',1.9); lab(m,752900,2824215+235,'Hinglaj Mata',58,False)
    for t,x,y,z in(('Makran Coastal Highway',759.4,2818.28,44),('Aghor',754.15,2820.1,46),('Hingol bridge',755.1,2816.25,42),('Bahan village',755.1,2824.45,40)): lab(m,x*K,y*K,t,z,True) if 0 else lab(m,x*K,y*K,t,z,False)
else: icons(m,1.05,37)
m.scalebar(2,x=150,y=m.H-90,sz=46); P=m.framed(1/20,mL=105)
ln=[('f','#b3261e','Temple valley, strictest rules'),('f','#c4681a','Camp ground'),('dl','#b3261e','Walking path to the cave'),('f','#2d3a2a','Edge of the reserve'),('rd',0,'Road')]
it=KY((1,8,2,3,14,4,5,9,10,12,6))+ln+[('i','Cave of the Mother','Cave of the Mother')] if M=='main' else ln+[('i',t,t) for t in IC]
Q=legend(Image.new('RGB',(1500,1),'#fff'),it,1,58,(146,82),2.9,70); R=Image.new('RGB',(P.width+1480,P.height),'#fff'); R.paste(P,(0,0)); d=ImageDraw.Draw(R); d.text((P.width+72,170),'Hinglaj Tirth',font=F('Medium',142),fill='#1c1c1c',anchor='ls'); d.text((P.width+76,268),'about 30 years from now' if M=='main' else 'plan of the reserve',font=ImageFont.truetype('jl/fonts/STIXTwoText-Italic.ttf',74),fill='#1c1c1c',anchor='ls'); R.paste(Q,(P.width,320))
if M=='main':
    y=320+Q.height+150; x=P.width+76; f1,f2=F('Medium',58),F('Regular',52); d.text((x,y),'The parts',font=F('Medium',72),fill='#1c1c1c',anchor='ls'); y+=100
    for n,l,t_ in(('Mandir Ghati','Mandir Ghati','temple valley and all that drains to it'),('Koh core','The Koh','closed hills for ibex and leopard'),('Hingol Riverwood','Hingol Riverwood','river, woods and crocodile pools'),('Village plains','Village plains','grazing land, by agreement'),('Yatri Nagar','Yatri Nagar','camp on bare clay')): d.text((x,y),l,font=f1,fill='#1c1c1c',anchor='ls'); d.text((R.width-90,y),f"{round(Z.ac[n],-1):,.0f} acres",font=f2,fill='#1c1c1c',anchor='rs'); d.text((x,y+62),t_,font=f2,fill='#55554e',anchor='ls'); y+=150
    print(y,R.height)
save(R,'great' if M=='main' else 'plan',1700,(4600,3600))
