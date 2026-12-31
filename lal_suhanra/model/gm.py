import sys; ARGS=list(sys.argv); sys.path.insert(0,'ls/src'); from lrend import *; sys.argv=ARGS; from shapely.geometry import Point,LineString; from scipy.interpolate import CubicSpline as CSp
g3=open('cm/src/g3.py').read(); exec(g3[g3.index("IC={"):g3.index("rend.ic=icon")]); exec(g3[g3.index("def curve("):g3.index("def bridge(")]); br_=g3[g3.index("def bridge("):g3.index("def bridges(")]; br_=br_.replace("R=rdq('segment'); R=R[R['class'].isin(['tertiary','secondary','primary'])&(R.geometry.geom_type=='LineString')].geometry;","R=gpd.GeoSeries([CAN]);"); exec(br_)
IC.update({'Herder gate':('gate','#b0641b'),'Animal hospital':('hs','#1c6f9c'),'Vulture ground':('dn','#7d1f2b'),'Village camp':('tent','#7a4b8f'),'Rohi house':('hs','#8a2f1a'),'Big pond':('drop','#2373a5'),'Canal bridge':('sq','#6f6b64')}); ic0=icon
def icon(d,X,Y,t,k=1.):
    s,c=IC[t]; r=24*k; q=int(max(3,5*k)); w='#ffffff'; P=lambda *p:[(X+a*r,Y+e*r) for a,e in p]
    if s=='gate': d.rectangle((X-r,Y-.75*r,X+r,Y+.75*r),fill=c,outline=w,width=q); d.line((X-.3*r,Y-.7*r,X-.3*r,Y+.7*r),fill=w,width=q-1); d.line((X+.3*r,Y-.7*r,X+.3*r,Y+.7*r),fill=w,width=q-1)
    elif s=='tent': d.polygon(P((-1.15,.8),(0,-.9),(1.15,.8)),fill=c,outline=w,width=q); d.polygon(P((-.28,.8),(0,.05),(.28,.8)),fill=w)
    elif s=='drop': d.ellipse((X-.85*r,Y-.85*r,X+.85*r,Y+.85*r),fill=c,outline=w,width=q)
    else: ic0(d,X,Y,t,k)
ic=icon; import lrend; lrend.ic=icon; Z=gpd.read_file('ls/data/zones.gpkg').set_index('name').geometry; ST=json.load(open('ls/data/sites.json')); LN=json.load(open('ls/data/lanes.json')); GN=json.load(open('ls/data/gn.json')); K=1000.
wt=rdq('water'); wt=wt[(wt['class']=='canal')&(wt.geometry.geom_type=='LineString')]; _c=max(wt.geometry,key=lambda g:g.length if g.distance(Point(205220,3250550))<60 else 0).intersection(shapely.box(204700,3247400,205900,3253000)); CAN=max(getattr(_c,'geoms',[_c]),key=lambda g:g.length); PAN=Z['Panjkot']; M=(ARGS+[''])[1]
def cs(p): p=np.array(p)*K; t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,t[-1],300); return LineString(np.c_[CSp(t,p[:,0])(u),CSp(t,p[:,1])(u)])
LANE={k:cs(v) for k,v in LN.items()}
def dress(m,cls,b,W):   # real dune relief from the satellite picture, and a soft edge where the land is only invited
    p,_=sheet('ls',b,W,photo=True); P=p.im; L=P.mean(-1).astype('f4'); lo=cv2.GaussianBlur(L,(0,0),700/m.r); d=np.clip(L-lo,-.3,.3); des=np.isin(cls,[3,4,5,6,9]); des=cv2.GaussianBlur(des.astype('f4'),(0,0),1.2)[...,None]; tint=np.clip((P[...,0]-P[...,2])/(P.mean(-1)+.05)-.28,-.25,.3)[...,None]
    im=m.im; im=im*(1+des*(.85*d[...,None]))*(1+des*tint*np.array([.35,.05,-.5]))*(1+.07*des); im=im+des*(np.array([.94,.84,.66])-im)*.10; _g=im.mean(-1,keepdims=True); im=_g+(im-_g)*(1+.22*des)
    g=P.mean(-1,keepdims=True); gr=np.clip((P*.6+g*.4)*.52+.43,0,1); r=rasterize([(Z['Invited'],1)],(m.H,m.W),transform=from_origin(b[0],b[3],m.r,m.r)).astype('f4'); dist=cv2.distanceTransform((r>0).astype('u1'),cv2.DIST_L2,5)*m.r; e=np.clip(dist/900,0,1); near=cv2.distanceTransform((r>0).astype('u1'),cv2.DIST_L2,5); pk=rasterize([(Z['All'].buffer(60),1)],(m.H,m.W),transform=from_origin(b[0],b[3],m.r,m.r)); dp=cv2.distanceTransform((pk==0).astype('u1'),cv2.DIST_L2,5)*m.r; e=np.maximum(e,np.clip(1-dp/900,0,1)); a=(r*(.60*e*e*(3-2*e)))[...,None]; im=np.where(r[...,None]>0,gr*(1-a)+im*a,im); m.im=np.clip(im,0,1).astype('f4')
from rasterio.features import rasterize
def base(b,W,k,trees=.8,quiet=False):
    m,cls=sheet('ls',b,W,trees=trees); dress(m,cls,b,W)
    if quiet: g=m.im.mean(2,keepdims=True); m.im=np.clip((g+(m.im-g)*.75)*.66+.955*.34,0,1).astype('f4')
    m.raw=m.im.copy(); m.line(wt[wt.intersects(m.box)].geometry,'#4f8fae',3.6*k,('#dfeaf0',1.*k)); return m,cls
def fences(m,k,lane=True):
    m.line([Z['All'].boundary],'#2d3a2a',3.2*k,dash=(26*k,16*k)); gp=shapely.box(204850,3250475,205600,3250625); w1,w2=Z['Ladam Sar'].boundary,Z['Ladam Sar East'].boundary; L=[PAN.boundary,w1.difference(gp),w2.difference(gp)]; xw=w1.intersection(gp).bounds[2]; xe=w2.intersection(gp).bounds[0]; L+=[LineString([(xw,y),(205116,y)]) for y in(3250475,3250625)]+[LineString([(min(xe,205324),y),(max(xe,205324),y)]) for y in(3250475,3250625)]; print('gap',xw,xe); m.line(L,'#fffaf0',7.4*k,a=.9); m.line(L,'#9c2f1f',4.2*k)
    if lane: m.line(LANE.values(),'#fffaf0',7*k,a=.85); m.line(LANE.values(),'#b0641b',3.8*k,dash=(20*k,11*k))
def ponds(m,k):
    for n,t,x,y,_ in GN:
        if t in('PNDI','RSV','RSVI','PND') and m.box.contains(Point(x,y)) and (Z['All'].union(Z['Invited'])).contains(Point(x,y)): X,Y=m.px((x,y)); r=7*k; m.d.ellipse((X-r,Y-r*.8,X+r,Y+r*.8),fill='#2f6f95',outline='#f4efdc',width=int(max(2,2*k)))
KY=lambda c:[('k',k,NM[k]) for k in c]; print('mode',M)
if M in('main','plan'):
    b=(196300,3230300,239900,3266400); m,cls=base(b,6400,1.1,quiet=M=='plan'); roads(m,1.05); fences(m,1.15); m.start(); m.occ=np.zeros((m.H//8+1,m.W//8+1),'u1'); ponds(m,1.5); bridge(m,205220,3250550,'land',5.,60,150,105)
    if M=='main':
        for t,sz,p in (('Patisar Jheel',62,[(201.05,3249.2),(201.75,3250.5),(202.75,3252.5)]),('Ladam Sar',54,[(203.55,3248.6),(204.1,3250.5),(204.25,3252.6)]),('Lal Suhanra Forest',74,[(207.6,3257.2),(209.2,3260.3),(212.6,3263.2)]),('Shoranwali Wood',66,[(199.6,3241.9),(203.2,3242.6),(207.0,3242.2)]),('Panjkot',112,[(213.9,3240.9),(217.2,3241.6),(220.6,3242.9)]),('Sanjhi Rohi',108,[(209.2,3247.4),(213.6,3248.9),(218.2,3252.2)]),('Samel Dahar',62,[(204.6,3233.7),(206.6,3235.4),(209.0,3238.6)]),('Randuwala Rohi',92,[(225.6,3245.4),(230.6,3246.1),(236.6,3246.9)]),('Massuwala Dahar',46,[(210.6,3244.75),(212.2,3245.3),(214.4,3245.6)]),('Kali Dahar',50,[(236.3,3249.7),(237.2,3250.0),(238.2,3250.1)])): curve(m,[(x*K,y*K) for x,y in p],t,sz)
        for t,x,y in (('Lal Suhanra',207.2,3264.2),('Dhaulu',217.9,3255.5),('Saranwala',220.3,3253.35),('Nursar',214.7,3254.75),('Miansar',217.5,3239.1),('Qaimsar',222.9,3258.9),('Chandranwala',219.8,3260.4),('Thandi Khul',222.6,3231.5),('Kaley Par',214.4,3230.65),('Goth Shah Muhammad',214.6,3265.75)): lab(m,x*K,y*K,t,44,False)
        for t,x,y in (('Lanjuwala',222.8,3239.35),('Panjkotwala',221.0,3240.4),('Dittawala',214.6,3243.6),('Chakliyarwala',213.2,3240.7),('Khotewala',211.7,3236.0),('Gahnewala',212.4,3234.95),('Qadirpur',215.8,3237.35),('Karimdadwala',217.6,3245.5),('Khetranwala',218.9,3250.8),('Parkhuwala',216.9,3250.25),('Rathwala',230.2,3246.6-1.0*0),('Naubaharwala',234.9,3242.6),('Chorwala',229.5,3238.3),('Malikwala',225.7,3250.3),('Kasmaniwala',230.9,3252.0),('Sikandarwala',222.4,3248.6),('Bahuwala',226.9,3243.0),('Sillanwala',207.7,3236.4),('Jalalwala',228.9,3240.4)): lab(m,x*K,y*K,t,34,True)
        lab(m,199300,3265300,'River Sutlej',50); lab(m,221200,3261600,'Corporate farm circles',36)
    else:
        for t,n,x,y,*_ in ST:
            if t!='Canal bridge': icon(m.d,*m.px((x,y)),t,1.15)
        f_=F('Medium',37)
        def oc(x0,y0,x1,y1,v=None):
            a=m.occ[max(0,int(y0//8)):int(y1//8)+1,max(0,int(x0//8)):int(x1//8)+1]
            if v: a[:]=1
            return int(a.sum())
        for q in ST: X,Y=m.px((q[2],q[3])); r=38 if q[0]!='Canal bridge' else 70; oc(X-r,Y-r,X+r,Y+r,1)
        bad=[]
        for t,n,x,y,*_ in sorted(ST,key=lambda q:q[0]=='Watch post'):
            X,Y=m.px((x,y)); w=f_.getlength(n)+6; best=None
            for r in(42,66,96,135):
                for k,(ux,uy) in enumerate(((1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7))):
                    cx=X+ux*r+(w/2 if ux>.1 else -w/2 if ux<-.1 else 0); cy=Y+uy*(r+8); s_=oc(cx-w/2,cy-20,cx+w/2,cy+20)*20+k+r/8+(500 if cx-w/2<10 or cx+w/2>m.W-10 else 0)
                    if best is None or s_<best[0]: best=(s_,cx,cy,r)
            s_,cx,cy,r=best; oc(cx-w/2,cy-20,cx+w/2,cy+20,1); bad+=[n] if s_>40 else []
            if r>66: m.d.line((X,Y,cx-(w/2 if cx>X else -w/2)*(abs(cx-X)>w/2),cy),fill='#3a3a36',width=2)
            m.d.text((cx,cy),n,font=f_,fill='#111611',anchor='mm',stroke_width=5,stroke_fill='#f6f3e6')
        print('crowded',bad)
    m.scalebar(5,x=m.W-1500,y=m.H-105,sz=56); P=m.framed(1/10,mL=115); ln=[('f','#9c2f1f','Wildlife fence, with gates'),('da','#b0641b','Herders’ lane'),('da','#2d3a2a','Park outline'),('rd',0,'Road'),('b','#2f6f95','Toba, village pond')]
    leg0=legend
    def leg(P,items,cols,fs,sw,x0,r):
        I=[it if it[0]!='da' else ('f','#ffffff',it[2]) for it in items]; Q=leg0(P,I,cols,fs,sw,r,x0); d=ImageDraw.Draw(Q); rows=-(-len(items)//cols); rh=sw[1]+26; cw=(P.width-x0-10)/cols
        for n,(t,v,s) in enumerate(items):
            if t=='da':
                x=int(x0+(n//rows)*cw); cy=P.height+44+(n%rows)*rh+sw[1]/2; [d.line((x+a,cy,x+a+26,cy),fill=v,width=12) for a in range(0,sw[0]-10,41)]
        return Q
    save(leg(P,KY((1,2,3,4,5,6,9,10,11,7,12))+ln if M=='main' else ln[:4]+[('i',t,t) for t in('Watch post','Herder gate','Release pen','Visitor hide','Visitor gate','Village camp','Rohi house','Big pond','Animal hospital','Vulture ground')],5,54,(150,84),115,4.2),'great' if M=='main' else 'plan',1900,(3700,3400) if M=='main' else (5000,4600))
if M in('jheel','panjkot'):
    b={'jheel':(199400,3246200,208600,3255800),'panjkot':(209600,3232300,226600,3246800)}[M]; m,cls=base(b,5000,1.6,trees=.9); roads(m,1.4); fences(m,1.7 if M=='jheel' else 1.4); m.start(); ponds(m,2.6 if M=='panjkot' else 2)
    if M=='jheel':
        bridge(m,205220,3250550,'land',2.,60,150,105)
        for t,sz,p in (('Patisar Jheel',120,[(200.95,3249.4),(201.7,3250.6),(202.7,3252.6)]),('Ladam Sar',92,[(203.75,3248.4),(204.25,3250.3),(204.25,3252.5)]),('Ladam Sar East',62,[(205.72,3247.7),(205.80,3249.4),(205.72,3251.6)])): curve(m,[(x*K,y*K) for x,y in p],t,sz)
    else:
        for t,sz,p in (('Panjkot',130,[(215.1,3240.9),(216.8,3241.2),(218.5,3242.0)]),('Dahar Karar Saria',50,[(212.9,3236.6),(214.0,3237.1),(215.1,3238.0)])): curve(m,[(x*K,y*K) for x,y in p],t,sz)
        for n,t,x,y,_ in GN:
            if t in('PNDI','RSV','PND') and PAN.contains(Point(x,y)) and n not in('Chak Liarwala Toba',) and not (n.startswith('Lanju') and x>222600): lab(m,x,y+(300 if 'Diggi' in n else -330),n,46)
    for t,n,x,y,*_ in ST:
        if m.box.buffer(-200).contains(Point(x,y)) and t in('Herder gate','Release pen','Visitor hide','Vulture ground','Animal hospital','Rohi house'): icon(m.d,*m.px((x,y)),t,1.35); lab(m,x,y+(b[2]-b[0])*.0145,n,42,False)
    m.scalebar(1 if M=='jheel' else 2,x=m.W-1300,y=m.H-95,sz=46); P=m.framed(1/60 if M=='jheel' else 1/30,mL=100); used=[k for k in(1,2,3,4,5,6,9,10,11,7,12) if (cls==k).mean()>.004]
    save(legend(P,KY(used)+[('f','#9c2f1f','Wildlife fence'),('f','#b0641b','Herders’ lane')][:1 if M=='jheel' else 2]+[('i',t,t) for t in(('Release pen','Visitor hide') if M=='jheel' else ('Herder gate','Release pen','Visitor hide','Rohi house','Vulture ground'))],5,46,(120,70),(b[2]-b[0])/5000),M)
