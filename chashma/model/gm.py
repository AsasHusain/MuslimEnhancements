import sys; ARGS=list(sys.argv); sys.path.insert(0,'ch/src'); from lrend import *; sys.argv=ARGS; from shapely.geometry import Point,LineString; from scipy.interpolate import CubicSpline as CSp; from rasterio.features import rasterize
g3=open('cm/src/g3.py').read(); exec(g3[g3.index("IC={"):g3.index("rend.ic=icon")]); exec(g3[g3.index("def curve("):g3.index("def bridge(")])
IC.update({'River station':('boat','#1b2a5c'),'Flood mound':('mound','#8a5a2b'),'People’s flood mound':('mound','#7a4b8f'),'Animal hospital':('hs','#1c6f9c'),'Gharial house':('hs','#2f6b45'),'River house':('hs','#8a2f1a'),'Boat landing':('boat','#2373a5'),'Boat camp':('tent','#7a4b8f'),'Nesting islands':('drop','#c4681a')}); ic0=icon
def icon(d,X,Y,t,k=1.):
    s,c=IC[t]; r=24*k; q=int(max(3,5*k)); w='#ffffff'; P=lambda *p:[(X+a*r,Y+e*r) for a,e in p]
    if s=='tent': d.polygon(P((-1.15,.8),(0,-.9),(1.15,.8)),fill=c,outline=w,width=q); d.polygon(P((-.28,.8),(0,.05),(.28,.8)),fill=w)
    elif s=='drop': d.ellipse((X-.8*r,Y-.8*r,X+.8*r,Y+.8*r),fill=c,outline=w,width=q)
    elif s=='mound': d.polygon(P((-1.3,.6),(-.95,.1),(-.55,-.45),(.55,-.45),(.95,.1),(1.3,.6)),fill=c,outline=w,width=q)
    elif s=='boat': d.polygon(P((-1.3,-.15),(1.3,-.15),(.8,.75),(-.8,.75)),fill=c,outline=w,width=q); d.polygon(P((-.1,-.3),(-.1,-1.25),(.85,-.3)),fill=c,outline=w,width=max(2,q-2))
    else: ic0(d,X,Y,t,k)
ic=icon; import lrend; lrend.ic=icon; Z=gpd.read_file('ch/data/zones.gpkg').set_index('name').geometry; ST=json.load(open('ch/data/sites.json')); PL=json.load(open('ch/data/pools.json')); K=1000.; M=(ARGS+[''])[1]
big=lambda g:max(getattr(g,'geoms',[g]),key=lambda q:q.area); DR=json.load(open('ch/data/drowned.json'))
q=lambda p:shapely.Polygon([(x*K,y*K) for x,y in p])
WILD=Z['Bansumbal Bela'].union(Z['River'].intersection(shapely.box(729200,3594500,735900,3603400))).buffer(60).buffer(-60); WILD=shapely.Polygon(big(WILD.buffer(-40)).exterior).buffer(40); _e=LineString(WILD.buffer(200).buffer(-350).buffer(150).exterior.simplify(20).coords)
LND=q([(732.2,3594.6),(737,3594.6),(737,3608),(728.9,3608),(728.9,3602.3),(734.2,3602.2)]); LND=LND.difference(WILD.buffer(-700)); DROPZ=q([(726.35,3594.6),(725.5,3596.3),(725.5,3602.3),(728.9,3602.9),(729.4,3601.6),(729.3,3599.6),(728.0,3596.0)])
HV=_e.intersection(LND); DROP=_e.intersection(DROPZ).difference(LND); DROP=shapely.union_all([g for g in getattr(shapely.line_merge(DROP),'geoms',[shapely.line_merge(DROP)]) if g.length>300]); print('heavy km',round(HV.length/1000,1),'drop km',round(DROP.length/1000,1),'wild acres',round(WILD.area/4046.86))
json.dump(dict(drop=DROP.length/1000,dh=HV.length/1000,wild=WILD.area/4046.86),open('ch/data/fence.json','w'))
if M=='len': sys.exit()
def dress(m,cls,b,W):   # the real sand and water of December 2026 show through
    p,_=sheet('ch',b,W,photo=True); P=p.im; L=P.mean(-1).astype('f4'); lo=cv2.GaussianBlur(L,(0,0),500/m.r); d=np.clip(L-lo,-.35,.3); im=m.im; f=lambda k,s=1.1:cv2.GaussianBlur(np.isin(cls,k).astype('f4'),(0,0),s)[...,None]
    s=f([10]); q=np.clip((P-.5)*.62+np.array([.845,.805,.725]),0,1); im=im*(1-s*.72)+q*s*.72
    w=f([12],.9); im=im*(1+w*.55*d[...,None]); g=f([5,6,3,7,2,8,1]); im=im*(1+g*.42*d[...,None])
    hl=f([4,9,14],1.4); gr=P.mean(-1,keepdims=True); rel=gr-cv2.GaussianBlur(gr[...,0],(0,0),900/m.r)[...,None]; im=im*(1-hl)+np.clip((im*.62+(P*.55+gr*.45)*np.array([1.02,.97,.9])*.48)*(1+.75*np.clip(rel,-.4,.4)),0,1)*hl; a=f([13]); P2=P*.7+P.mean(-1,keepdims=True)*.3; im=im*(1-a*.8)+np.clip((P2-P2.mean()*0)*np.array([.86,.80,.66])*.95+np.array([.37,.335,.25]),0,1)*a*.8
    c=rasterize([(Z['Silwan Bela'].buffer(25),1)],(m.H,m.W),transform=from_origin(b[0],b[3],m.r,m.r)).astype('f4'); c=cv2.GaussianBlur(c,(0,0),90/m.r)[...,None]*.27*(cls!=12)[...,None]; pale=np.clip(P*.35+.62,0,1); im=im*(1-c)+pale*c; gy=im.mean(-1,keepdims=True); m.im=np.clip(gy+(im-gy)*.86,0,1).astype('f4')
def base(b,W,trees=1.,quiet=False):
    m,cls=sheet('ch',b,W,trees=trees); dress(m,cls,b,W)
    if quiet: g=m.im.mean(2,keepdims=True); m.im=np.clip((g+(m.im-g)*.75)*.66+.955*.34,0,1).astype('f4')
    m.raw=m.im.copy(); return m,cls
def fences(m,k,pools=True):
    m.line([Z['All'].boundary],'#2d3a2a',2.6*k,dash=(22*k,15*k)); m.line([DROP],'#fffaf0',6*k,a=.85); m.line([DROP],'#b0641b',3.3*k,dash=(17*k,9*k)); m.line([HV],'#fffaf0',7*k,a=.9); m.line([HV],'#9c2f1f',3.9*k)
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
cv=lambda m,t,sz,p:curve(m,[(x*K,y*K) for x,y in p],t,sz,**(dict(pale=False) if t=='Kafirkot Hills' else dict(pale=True) if t=='River Sindhu' else {}))
def calm(m,b,pts,w):   # quiet the ridges under the name of the hills
    l=LineString([(x*K,y*K) for x,y in pts]).buffer(w); a=rasterize([(l,1)],(m.H,m.W),transform=from_origin(b[0],b[3],m.r,m.r)).astype('f4'); a=cv2.GaussianBlur(a,(0,0),w*.45/m.r)[...,None]; s_=cv2.GaussianBlur(m.im,(0,0),60/m.r); m.im=(m.im*(1-a*.8)+(s_*1.06+.03)*a*.8).clip(0,1).astype('f4')
HP=[(715.1,3603.3),(715.35,3599.5),(714.9,3595.8)]
def drowned(m,k,fs):
    for n,x,y in DR:
        if not m.box.buffer(-700 if M=='lower' else -100).contains(Point(x,y)): continue
        X,Y=m.px((x,y)); r=17*k; m.d.line((X-r,Y-r,X+r,Y+r),fill='#ffffff',width=int(9*k)); m.d.line((X-r,Y+r,X+r,Y-r),fill='#ffffff',width=int(9*k)); m.d.line((X-r,Y-r,X+r,Y+r),fill='#7a1f2b',width=int(5*k)); m.d.line((X-r,Y+r,X+r,Y-r),fill='#7a1f2b',width=int(5*k))
        o={'Banda Mohana':(0,-1),'Husain Khelanwala':(0,1),'Misriwala':(0,1),'Dholanwala':(0,1)}[n]; lab(m,x+o[0]*300,y-o[1]*(r+fs*.8)*m.r,n,fs,True)
def leg2(P,items,*a):
    Q=leg(P,[('f','#ffffff',t[2]) if t[0]=='dv' else t for t in items],*a); cols,fs,sw,x0,r=a; d=ImageDraw.Draw(Q); rows=-(-len(items)//cols); rh=sw[1]+26; cw=(P.width-x0-10)/cols
    for n,t in enumerate(items):
        if t[0]=='dv': x=int(x0+(n//rows)*cw)+sw[0]/2; cy=P.height+44+(n%rows)*rh+sw[1]/2; d.line((x-20,cy-20,x+20,cy+20),fill='#7a1f2b',width=8); d.line((x-20,cy+20,x+20,cy-20),fill='#7a1f2b',width=8)
    return Q
AC_={r['name']:int(round(r.geometry.area/4046.86,-1)) for _,r in gpd.read_file('ch/data/zones.gpkg').iterrows()}; AC_.update({r['name']:int(round(r['ac'],-1)) for _,r in gpd.read_file('ch/data/zones.gpkg').iterrows()})
LN=[('f','#9c2f1f','Wildlife fence, all year'),('da','#b0641b','Drop fence, October to June'),('po','#0f3f66','Deep pool kept free of nets'),('dv',0,'Village drowned in 1971'),('da','#2d3a2a','Edge of the reserve')]
if M in('main','plan'):
    b=(711400,3589300,736400,3613900); m,cls=base(b,5200,quiet=M=='plan'); calm(m,b,HP,330) if M=='main' else 0; roads(m,.9); fences(m,1.05); m.start(); m.occ=np.zeros((m.H//8+1,m.W//8+1),'u1'); pools(m,1.05)
    if M=='main':
        drowned(m,1.1,38)
        for t,sz,p in(('Bansumbal Bela',118,[(728.9,3597.9),(730.3,3599.5),(732.2,3602.0)]),('Salwan Bela',96,[(721.9,3597.3),(723.1,3599.1),(723.6,3601.9)]),('Chak Lawa',92,[(727.6,3604.3),(730.1,3604.9),(733.0,3605.0)]),('Chashma Jheel',84,[(727.6,3593.55),(729.3,3594.25),(731.2,3594.1)]),('Kafirkot Jheel',56,[(719.0,3594.5),(719.9,3594.0),(720.9,3593.2)]),('Kafirkot Hills',100,HP),('River Sindhu',56,[(723.45,3594.2),(724.35,3595.75),(726.1,3596.65)]),('Bend Sands',40,[(727.3,3600.5),(727.9,3601.0),(728.15,3601.7)])): cv(m,t,sz,p)
        for t,x,y,z in(('Kundian',733.9,3593.5,50),('Chashma Barrage',723.6,3590.55,44),('Kundal',716.5,3607.2,44),('Kurram River',715.8,3612.1,44),('Bizowal',718.3,3599.55,36),('Banda Shaikha',719.25,3597.25,36),('Gandi',734.9,3597.9,38),('Aliwali',735.6,3600.0,38),('Kafir Kot fort',718.05,3598.5,38),('Chashma Jhelum Link',728.9,3589.55,36),('Khushrana',726.5,3603.75,34),('Gurangiwala',729.3,3605.75,34),('Jhalar',731.9,3602.5,34),('Singwalanwala',723.0,3597.6,34),('Silwan',724.9,3600.6,34)): lab(m,x*K,y*K,t,z,t in('Kurram River','Chashma Jhelum Link'))
        [m.d.ellipse((a_-9,b_-9,a_+9,b_+9),fill='#1c1c1c',outline='#fff',width=3) for a_,b_ in(m.px((719100,3599300)),m.px((718200,3597200)))]; X,Y=m.px((719230,3598540)); m.d.rectangle((X-13,Y-13,X+13,Y+13),fill='#7a3b1e',outline='#fff',width=4)
    else: icons(m,.95,33)
    m.scalebar(2,x=150,y=m.H-90,sz=46); P=m.framed(1/20,mL=105); ln=LN+[('rd',0,'Road')]
    it=KY((8,1,2,3,5,6,7,10,12,13,14,4,9))+ln if M=='main' else [t for t in ln if t[0]!='dv']+[('i',t,t) for t in('Watch post','River station','Flood mound','People’s flood mound','Release pen','Gharial house','Animal hospital','River house','Boat landing','Boat camp','Visitor hide','Visitor gate','Nesting islands')]
    L=leg2(Image.new('RGB',(1560,1),'#fff'),it,1,60,(150,84),70,4.); Q=Image.new('RGB',(P.width+1540,P.height),'#fff'); Q.paste(P,(0,0)); d=ImageDraw.Draw(Q); d.text((P.width+72,170),'Nawan Bela',font=F('Medium',150),fill='#1c1c1c',anchor='ls'); d.text((P.width+76,270),'about 40 years from now' if M=='main' else 'conservation plan',font=ImageFont.truetype('jl/fonts/STIXTwoText-Italic.ttf',74),fill='#1c1c1c',anchor='ls'); Q.paste(L,(P.width,340))
    if M=='main':
        y=340+L.height+150; x=P.width+76; f1,f2=F('Medium',60),F('Regular',54); d.text((x,y),'The parts',font=F('Medium',74),fill='#1c1c1c',anchor='ls'); y+=100
        for a,c,t in(('Bansumbal Bela',AC_['Bansumbal Bela'],'wild: rhino, buffalo, barasingha'),('Salwan Bela',AC_['Silwan Bela'],'wild only where farmers agree'),('Chak Lawa',AC_['Chak Lawa'],'new-land farms, held by lease'),('Chashma Jheel',AC_['Chashma Jheel'],'lake of birds and fishers'),('Kafirkot Jheel',AC_['Kafirkot Jheel'],'small lake under the hills'),('Kafirkot Hills',AC_['Kafirkot Hills'],'urial, by agreement with owners'),('River and sands',AC_['River'],'fishing by licence, nesting sands')): d.text((x,y),a,font=f1,fill='#1c1c1c',anchor='ls'); d.text((x+1330,y),f'{c:,} acres',font=f1,fill='#1c1c1c',anchor='rs'); d.text((x,y+66),t,font=f2,fill='#55554e',anchor='ls'); y+=168
        print('y',y,Q.height)
    save(Q,'great' if M=='main' else 'plan',1700,(4600,3600))
if M in('lower','upper'):
    b={'lower':(725300,3592600,735500,3603200),'upper':(713600,3592000,724600,3603400)}[M]; m,cls=base(b,4700,trees=1.); calm(m,b,HP,330) if M=='upper' else 0; roads(m,1.3); fences(m,1.5); m.start(); pools(m,1.6,40); drowned(m,1.6,46)
    if M=='lower':
        for t,sz,p in(('Bansumbal Bela',124,[(729.3,3598.2),(730.6,3599.6),(732.4,3601.6)]),('Chashma Jheel',92,[(727.5,3593.6),(729.2,3594.35),(731.0,3594.2)]),('Bend Sands',60,[(727.2,3600.4),(727.85,3601.0),(728.1,3601.9)])): cv(m,t,sz,p)
        for t,x,y in(('Kundian',733.9,3593.7),('Gandi',734.7,3597.8),('Jhalar',731.9,3602.45)): lab(m,x*K,y*K,t,50,False)
    else:
        for t,sz,p in(('Kafirkot Hills',124,HP),('Salwan Bela',96,[(721.9,3597.0),(723.0,3598.8),(723.4,3601.6)]),('Kafirkot Jheel',74,[(719.0,3594.6),(719.9,3594.0),(720.9,3593.1)])): cv(m,t,sz,p)
        for t,x,y in(('Bizowal',718.5,3599.45),('Banda Shaikha',718.85,3597.0),('Kafir Kot fort',718.4,3598.5)): lab(m,x*K,y*K,t,46,False)
        [m.d.ellipse((a_-9,b_-9,a_+9,b_+9),fill='#1c1c1c',outline='#fff',width=3) for a_,b_ in(m.px((719100,3599300)),m.px((718200,3597200)))]; X,Y=m.px((719230,3598540)); m.d.rectangle((X-17,Y-17,X+17,Y+17),fill='#7a3b1e',outline='#fff',width=5)
    for t,n,x,y,*_ in ST:
        if m.box.buffer(-200).contains(Point(x,y)) and t in('Flood mound','People’s flood mound','Release pen','Visitor hide','River house','Gharial house','Boat camp','Nesting islands','Boat landing'): icon(m.d,*m.px((x,y)),t,1.25)
    m.scalebar(1 if M=='lower' else 2,x=m.W-1300,y=m.H-95,sz=46); P=m.framed(1/30,mL=100); used=[k for k in(8,1,2,3,5,6,7,10,12,13,14,4,9) if (cls==k).mean()>.002]
    save(leg2(P,KY(used)+(LN[:4] if M=='lower' else LN[2:3])+[('i',t,t) for t in('Flood mound','People’s flood mound','Release pen','Nesting islands','River house','Gharial house','Boat camp','Visitor hide','Boat landing') if any(q[0]==t and m.box.buffer(-200).contains(Point(q[2],q[3])) for q in ST)],4,44,(116,68),100,2.5),M)
