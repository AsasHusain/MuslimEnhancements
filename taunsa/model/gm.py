import sys; ARGS=list(sys.argv); sys.path.insert(0,'ts/src'); from lrend import *; sys.argv=ARGS; from shapely.geometry import Point,LineString; from scipy.interpolate import CubicSpline as CSp; from rasterio.features import rasterize
g3=open('cm/src/g3.py').read(); exec(g3[g3.index("IC={"):g3.index("rend.ic=icon")]); exec(g3[g3.index("def curve("):g3.index("def bridge(")])
IC.update({'River station':('boat','#1b2a5c'),'Flood mound':('mound','#8a5a2b'),'People’s flood mound':('mound','#7a4b8f'),'Animal hospital':('hs','#1c6f9c'),'Gharial house':('hs','#2f6b45'),'River house':('hs','#8a2f1a'),'Boat landing':('boat','#2373a5'),'Boat camp':('tent','#7a4b8f'),'Nesting islands':('drop','#c4681a')}); ic0=icon
def icon(d,X,Y,t,k=1.):
    s,c=IC[t]; r=24*k; q=int(max(3,5*k)); w='#ffffff'; P=lambda *p:[(X+a*r,Y+e*r) for a,e in p]
    if s=='tent': d.polygon(P((-1.15,.8),(0,-.9),(1.15,.8)),fill=c,outline=w,width=q); d.polygon(P((-.28,.8),(0,.05),(.28,.8)),fill=w)
    elif s=='drop': d.ellipse((X-.8*r,Y-.8*r,X+.8*r,Y+.8*r),fill=c,outline=w,width=q)
    elif s=='mound': d.polygon(P((-1.3,.6),(-.95,.1),(-.55,-.45),(.55,-.45),(.95,.1),(1.3,.6)),fill=c,outline=w,width=q)
    elif s=='boat': d.polygon(P((-1.3,-.15),(1.3,-.15),(.8,.75),(-.8,.75)),fill=c,outline=w,width=q); d.polygon(P((-.1,-.3),(-.1,-1.25),(.85,-.3)),fill=c,outline=w,width=max(2,q-2))
    else: ic0(d,X,Y,t,k)
ic=icon; import lrend; lrend.ic=icon; Z=gpd.read_file('ts/data/zones.gpkg').set_index('name').geometry; ST=json.load(open('ts/data/sites.json')); PL=json.load(open('ts/data/pools.json')); K=1000.; M=(ARGS+[''])[1]
big=lambda g:max(getattr(g,'geoms',[g]),key=lambda q:q.area); DH=big(Z['Dhands']); WILD=Z['Barrage Bela'].union(Z['Chajrewali Bela']).union(Z['Langah Bela']).union(Z['River'].intersection(shapely.box(660000,3370000,690000,3391200))).buffer(40).buffer(-40)
big=lambda g:max(getattr(g,'geoms',[g]),key=lambda q:q.area); WILD=shapely.Polygon(big(WILD).exterior).difference(DH); WILD=big(WILD); _w=WILD.buffer(260).buffer(-520).buffer(260); _w=LineString(big(_w).exterior.simplify(15).coords); far=shapely.union_all([DH.buffer(140),shapely.box(675900,3370000,679900,3378350)]); DROP=_w.difference(far)   # no fence across the open river at the barrage
RIVX=shapely.box(676250,3390600,678600,3391900); DROP=DROP.difference(RIVX); print('drop fence km',round(DROP.length/1000,1),'dhand fence km',round(DH.exterior.length/1000,1),'wild acres',round(WILD.area/4046.86),'dhands',round(DH.area/4046.86))
json.dump(dict(drop=DROP.length/1000,dh=DH.exterior.length/1000,wild=WILD.area/4046.86,dhands=DH.area/4046.86),open('ts/data/fence.json','w'))
if M=='len': sys.exit()
def dress(m,cls,b,W):   # the real sand and water of December 2026 show through
    p,_=sheet('ts',b,W,photo=True); P=p.im; L=P.mean(-1).astype('f4'); lo=cv2.GaussianBlur(L,(0,0),500/m.r); d=np.clip(L-lo,-.35,.3); im=m.im; f=lambda k,s=1.1:cv2.GaussianBlur(np.isin(cls,k).astype('f4'),(0,0),s)[...,None]
    s=f([10]); q=np.clip((P-.5)*.62+np.array([.845,.805,.725]),0,1); im=im*(1-s*.72)+q*s*.72
    w=f([12],.9); im=im*(1+w*.55*d[...,None]); g=f([5,6,3,7,2,8,1]); im=im*(1+g*.42*d[...,None])
    a=f([13]); P2=P*.7+P.mean(-1,keepdims=True)*.3; im=im*(1-a*.8)+np.clip((P2-P2.mean()*0)*np.array([.86,.80,.66])*.95+np.array([.37,.335,.25]),0,1)*a*.8
    c=rasterize([(Z['Chajrewali Bela'].buffer(25),1),(Z['Langah Bela'].buffer(25),1)],(m.H,m.W),transform=from_origin(b[0],b[3],m.r,m.r)).astype('f4'); c=cv2.GaussianBlur(c,(0,0),90/m.r)[...,None]*.27*(cls!=12)[...,None]; pale=np.clip(P*.35+.62,0,1); im=im*(1-c)+pale*c; gy=im.mean(-1,keepdims=True); m.im=np.clip(gy+(im-gy)*.86,0,1).astype('f4')
def base(b,W,trees=1.,quiet=False):
    m,cls=sheet('ts',b,W,trees=trees); dress(m,cls,b,W)
    if quiet: g=m.im.mean(2,keepdims=True); m.im=np.clip((g+(m.im-g)*.75)*.66+.955*.34,0,1).astype('f4')
    m.raw=m.im.copy(); return m,cls
def fences(m,k,pools=True):
    m.line([Z['All'].boundary],'#2d3a2a',2.6*k,dash=(22*k,15*k)); m.line([DROP],'#fffaf0',6*k,a=.85); m.line([DROP],'#b0641b',3.3*k,dash=(17*k,9*k)); m.line([LineString(DH.exterior.coords)],'#fffaf0',7*k,a=.9); m.line([LineString(DH.exterior.coords)],'#9c2f1f',3.9*k)
def pools(m,k,lb=0):
    for n,x,y in PL:
        if m.box.contains(Point(x,y)):
            X,Y=m.px((x,y)); r=330/m.r; [m.d.arc((X-r,Y-r,X+r,Y+r),a,a+11,fill='#0f3f66',width=int(4*k)) for a in range(0,360,20)]
            if lb: lab(m,x,y-330-lb*.75*m.r,n,lb,True)
KY=lambda c:[('k',k,NM[k]) for k in c]
def leg(P,items,cols,fs,sw,x0,r):
    I=[it if it[0] not in('da','po') else ('f','#ffffff',it[2]) for it in items]; Q=legend(P,I,cols,fs,sw,r,x0); d=ImageDraw.Draw(Q); rows=-(-len(items)//cols); rh=sw[1]+26; cw=(P.width-x0-10)/cols
    for n,(t,v,s) in enumerate(items):
        x=int(x0+(n//rows)*cw); cy=P.height+44+(n%rows)*rh+sw[1]/2
        if t=='da': [d.line((x+a,cy,x+a+26,cy),fill=v,width=12) for a in range(0,sw[0]-10,41)]
        if t=='po': [d.arc((x+sw[0]/2-36,cy-36,x+sw[0]/2+36,cy+36),a,a+18,fill=v,width=7) for a in range(0,360,30)]
    return Q
def icons(m,k,fs,skip=()):
    f_=F('Medium',fs); m.occ=np.zeros((m.H//8+1,m.W//8+1),'u1') if not hasattr(m,'occ') or m.occ is None else m.occ; Q=[q for q in ST if q[0] not in skip and m.box.buffer(-60).contains(Point(q[2],q[3]))]
    def oc(x0,y0,x1,y1,v=None):
        a=m.occ[max(0,int(y0//8)):int(y1//8)+1,max(0,int(x0//8)):int(x1//8)+1]
        if v: a[:]=1
        return int(a.sum())
    for q in Q: X,Y=m.px((q[2],q[3])); icon(m.d,X,Y,q[0],k); r=33*k; oc(X-r,Y-r,X+r,Y+r,1)
    bad=[]
    for t,n,x,y,*_ in sorted(Q,key=lambda q:q[0]=='Watch post'):
        X,Y=m.px((x,y)); w=f_.getlength(n)+6; best=None
        for r in(37*k,58*k,84*k,118*k,160*k):
            for j,(ux,uy) in enumerate(((1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7))):
                cx=X+ux*r+(w/2 if ux>.1 else -w/2 if ux<-.1 else 0); cy=Y+uy*(r+fs*.2); s_=oc(cx-w/2,cy-fs*.54,cx+w/2,cy+fs*.54)*20+j+r/8+(500 if cx-w/2<10 or cx+w/2>m.W-10 else 0)
                if best is None or s_<best[0]: best=(s_,cx,cy,r)
        s_,cx,cy,r=best; oc(cx-w/2,cy-fs*.54,cx+w/2,cy+fs*.54,1); bad+=[n] if s_>45 else []
        if r>58*k: m.d.line((X,Y,cx-(w/2 if cx>X else -w/2)*(abs(cx-X)>w/2),cy),fill='#3a3a36',width=2)
        m.d.text((cx,cy),n,font=f_,fill='#111611',anchor='mm',stroke_width=5,stroke_fill='#f6f3e6')
    print('crowded',bad)
cv=lambda m,t,sz,p:curve(m,[(x*K,y*K) for x,y in p],t,sz)
if M in('main','plan'):
    b=(665400,3375300,684600,3415600); m,cls=base(b,3900,quiet=M=='plan'); roads(m,.8); fences(m,1.); m.start(); m.occ=np.zeros((m.H//8+1,m.W//8+1),'u1'); pools(m,1.)
    if M=='main':
        for t,sz,p in(('Bhairwala Bela',60,[(675.55,3381.4),(676.15,3380.3),(676.95,3378.6)]),('Matilwala Dhands',50,[(679.55,3382.35),(679.3,3380.6),(679.2,3378.3)]),('Chajrewali Bela',84,[(675.0,3390.3),(675.35,3388.0),(675.55,3385.3)]),('Langah Bela',62,[(672.75,3389.9),(672.85,3387.6),(673.1,3385.2)]),('Murliwala Bela',92,[(673.3,3400.2),(673.35,3398.0),(674.1,3395.6)]),('River Sindhu',66,[(675.35,3413.1),(675.05,3411.3),(674.85,3408.9)]),('Kharanwali Sands',42,[(675.75,3398.1),(676.3,3397.5),(677.0,3397.2)]),('Gurmani Bend',42,[(678.5,3396.2),(679.2,3395.4),(679.7,3395.0)]),('Lumbarwala',36,[(678.1,3385.75),(678.15,3384.9),(678.1,3384.0)])): cv(m,t,sz,p)
        for t,x,y,z in(('Makwal Kalan',668.9,3378.75,40),('Taunsa Barrage',679.9,3376.35,42),('Basti Shaikhan',679.1,3375.75,38),('Bait Gujji',679.3,3407.25,38),('Kot Sultan',683.6,3405.9,42),('Ehsanpur',683.1,3391.0,38),('Gurmani',681.9,3397.2,36),('Bet Alohan',669.2,3390.0,36),('Bet Langah',670.0,3388.2,36),('Bet Gaddewala',669.3,3383.7,36),('Bakhri Ahmad Khan',679.0,3401.9,38),('Sangarh Nala',667.3,3399.2,36),('Khadamwala',680.6,3389.6,36),('Yaranwala',671.0,3404.2,36),('Khuni Wah',673.1,3411.2,34)): lab(m,x*K,y*K,t,z,t in('Sangarh Nala','Khuni Wah'))
    else: icons(m,.92,31)
    m.scalebar(2,x=150,y=m.H-90,sz=46); P=m.framed(1/20,mL=105); ln=[('f','#9c2f1f','Wildlife fence, all year'),('da','#b0641b','Drop fence, October to June'),('po','#0f3f66','Deep pool kept free of nets'),('da','#2d3a2a','Edge of the reserve'),('rd',0,'Road')]
    it=KY((8,1,2,3,5,6,7,10,12,13))+ln if M=='main' else ln+[('i',t,t) for t in('Watch post','River station','Flood mound','People’s flood mound','Release pen','Gharial house','Animal hospital','River house','Boat landing','Boat camp','Visitor hide','Visitor gate','Nesting islands')]
    L=leg(Image.new('RGB',(1500,1),'#fff'),it,1,60,(150,84),70,4.); Q=Image.new('RGB',(P.width+1480,P.height),'#fff'); Q.paste(P,(0,0)); d=ImageDraw.Draw(Q); d.text((P.width+72,170),'Sanjha Bela',font=F('Medium',150),fill='#1c1c1c',anchor='ls'); d.text((P.width+76,270),'about 40 years from now' if M=='main' else 'conservation plan',font=ImageFont.truetype('jl/fonts/STIXTwoText-Italic.ttf',74),fill='#1c1c1c',anchor='ls'); Q.paste(L,(P.width,340))
    if M=='main':
        y=340+L.height+190; x=P.width+76; f1,f2=F('Medium',60),F('Regular',54); d.text((x,y),'The parts',font=F('Medium',74),fill='#1c1c1c',anchor='ls'); y+=100
        for a,c,t in(('Bhairwala Bela',5189,'old sanctuary, rhino'),('Matilwala Dhands',2389,'old sanctuary, wild buffalo'),('Chajrewali Bela',5962,'wild only where farmers agree'),('Langah Bela',2862,'wild only where farmers agree'),('Murliwala Bela',4407,'farms stay'),('Bank farms',5131,'farms stay'),('River and sands',31544,'fishing by licence, nesting sands')): d.text((x,y),a,font=f1,fill='#1c1c1c',anchor='ls'); d.text((x+1290,y),f'{c:,} acres',font=f1,fill='#1c1c1c',anchor='rs'); d.text((x,y+66),t,font=f2,fill='#55554e',anchor='ls'); y+=178
    save(Q,'great' if M=='main' else 'plan',1700,(3700,5600))
if M in('lower','upper'):
    b={'lower':(671200,3375700,682800,3386900),'upper':(669000,3390200,682600,3403800)}[M]; m,cls=base(b,4700,trees=1.); roads(m,1.3); fences(m,1.5); m.start(); pools(m,1.6,40)
    if M=='lower':
        for t,sz,p in(('Bhairwala Bela',104,[(675.5,3381.3),(676.0,3380.2),(676.85,3378.6)]),('Matilwala Dhands',76,[(679.75,3382.3),(679.35,3380.5),(679.2,3378.3)]),('Chajrewali Bela',92,[(674.75,3386.2),(675.5,3384.6),(676.0,3382.9)]),('Langah Bela',70,[(672.6,3385.9),(672.9,3384.3),(673.5,3382.3)])): cv(m,t,sz,p)
    else:
        for t,sz,p in(('Murliwala Bela',124,[(673.1,3400.0),(673.2,3397.9),(673.9,3395.6)]),('Kharanwali Sands',62,[(675.7,3398.2),(676.3,3397.5),(677.0,3397.2)]),('Gurmani Bend',62,[(678.4,3396.3),(679.2,3395.4),(679.8,3395.0)]),('Chajrewali Bela',64,[(675.3,3392.9),(676.1,3392.6),(676.9,3392.9)])): cv(m,t,sz,p)
        for t,x,y in(('Murliwala',672.95,3394.75),('Dairewala Pattan',669.95,3396.9),('Bakhri Ahmad Khan',678.0,3402.3),('Gurmani',681.6,3397.3)): lab(m,x*K,y*K,t,46,False)
    for t,n,x,y,*_ in ST:
        if m.box.buffer(-200).contains(Point(x,y)) and t in('Flood mound','People’s flood mound','Release pen','Visitor hide','River house','Gharial house','Boat camp','Nesting islands','Boat landing'): icon(m.d,*m.px((x,y)),t,1.25)
    m.scalebar(1 if M=='lower' else 2,x=m.W-1300,y=m.H-95,sz=46); P=m.framed(1/60 if M=='lower' else 1/30,mL=100); used=[k for k in(8,1,2,3,5,6,7,10,12,13) if (cls==k).mean()>.002]
    save(leg(P,KY(used)+[('f','#9c2f1f','Wildlife fence, all year'),('da','#b0641b','Drop fence, October to June'),('po','#0f3f66','Pool kept free of nets')]+[('i',t,t) for t in('Flood mound','People’s flood mound','Release pen','Nesting islands','River house','Boat camp','Visitor hide','Boat landing')],4,44,(116,68),100,2.5),M)
