import sys; A_=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'jl/src'); import ren; from ren import *; import functools,json,math,pandas as pd; from pyproj import Transformer
FD='jl/fonts/'; WT={'Regular':400,'Medium':500,'SemiBold':600,'Bold':700}
@functools.lru_cache(None)
def F(w,s,fam='serif'):
    n={'serif':'STIXTwoText.ttf','it':'STIXTwoText-Italic.ttf','sans':'SourceSans3.ttf'}[fam]; f=ImageFont.truetype(FD+n,int(round(s))); f.set_variation_by_axes([WT[w]]); return f
C={1:'#6c936c',2:'#a9a873',3:'#e3d9ad',4:'#a9cabd',5:'#7ba6c2',6:'#d0a679',7:'#d3dda8',8:'#ece6c4',9:'#efe7cc',10:'#86b19f',11:'#9babb9'}; HC.update(C); INK='#1c1c1c'; WAT='#2f6485'
LL=Transformer.from_crs(32643,4326,always_xy=True); UT=Transformer.from_crs(4326,32643,always_xy=True)
class N(M):
    def __init__(s,x0,y0,x1,y1,W=2400): super().__init__(x0,y0,x1,y1,(x1-x0)/W); s.im[:]=hx('#f8f8f6'); s.pkm=np.clip(s.samp(cv2.GaussianBlur(pk.astype('f4'),(0,0),1.2)),0,1)
    def farms(s,a=.55): f=np.clip((s.samp(cv2.GaussianBlur(farm.astype('f4'),(0,0),1.6))-.5)*4+.5,0,1); s.put(f*s.pkm,'#e6ecd6',a)
    def towns(s,c='#b7b4ae'):
        b=lay('building'); b=b[b.intersects(s.box)]; d=cv2.GaussianBlur(np.minimum(LC['bf'].astype('f4'),1),(0,0),5); s.put(np.clip(s.samp(d)*2.2-.12,0,.8),'#ebeae7'); s.fill(b.geometry,c,.9)
    def roads(s,k=1.):
        r=lay('segment'); r=r[r.intersects(s.box)]; q=r[r.subtype=='road']; s.line(q[q['class'].isin(['unclassified','residential','track','living_street','service'])].geometry,'#d9d7d2',1.2*k,a=.8); s.line(q[q['class'].isin(['tertiary'])].geometry,'#ffffff',3*k,('#a9a6a0',1*k)); s.line(q[q['class'].isin(['primary','trunk','secondary','motorway'])].geometry,'#ffffff',5*k,('#8b8882',1.2*k)); l=r[r.subtype=='rail'].geometry; s.line(l,'#4d4d4d',1.5*k**.5); s.ticks(l,k**.5)
    def ticks(s,ls,k):
        T=[]; g=shapely.line_merge(shapely.union_all(list(ls))) if len(ls) else None
        if g is None: return
        for l in shapely.get_parts(g):
            d=0
            while d<l.length:
                a,b=l.interpolate(d),l.interpolate(d+1); n=math.hypot(b.x-a.x,b.y-a.y)
                if n>0: u,v=-(b.y-a.y)/n,(b.x-a.x)/n; h=5*k*s.r; T.append(LineString([(a.x-u*h,a.y-v*h),(a.x+u*h,a.y+v*h)]))
                d+=26*k*s.r
        s.line(T,'#4d4d4d',1.3*k)
    def canals(s,k=1.):
        w=lay('water'); w=w[w.intersects(s.box)]; w=w.assign(geometry=w.geometry.intersection(PKP)); l=w[w.geom_type.str.contains('Line')]; b=l.en.isin(['Banbawali Ravi Bedian Canal','Lahore Branch Canal','BRB Canal','Ravi River']); h=l.en.isin(['Hudiara Drain','Hudiara drain']); t=l.en.isin(['Ichogil Canal','ایچوگل نہر','Manhala Defence Canal'])
        s.line(l[~(b|h|t)].geometry,'#9dbdd0',1.6*k); s.line(l[h].geometry,'#857a92',3.4*k); s.line(l[t].geometry,'#6f9dbb',3.4*k); s.line(l[b].geometry,'#6f9dbb',5.5*k); s.fill(w[w.geom_type.str.contains('Poly')&~w['class'].isin(['canal'])].geometry,'#7ba6c2')
    def habitats(s,tree=1.):
        P=np.stack([np.clip(s.samp(cv2.GaussianBlur((O==k).astype('f4'),(0,0),.85)),0,1) for k in range(12)]); q=P[1:]**5; q/=q.sum(0)+1e-9; col=sum(q[k-1][...,None]*hx(HC[k]) for k in HC); rm=s.mask(LY['reserves'].geometry); s.hm=rm; s.im=s.im*(1-rm[...,None])+col*rm[...,None]; s.q=q*rm
        if tree:
            s.trees(s.q[0],20*tree,['#567d58'],(2.2,4.4),.55,False); s.trees(s.q[1],11*tree,['#84854f'],(1.6,3.2),.65,False); s.trees(s.q[2],1.5*tree,['#84854f'],(2.4,4.2),.75,False)
            t=np.zeros((s.H,s.W),'u1'); st=20/s.r
            for y in np.arange(0,s.H,st):
                for x in np.arange(0,s.W,st):
                    if s.q[5][int(y),int(x)]>.6: cv2.circle(t,(int(x*16),int(y*16)),int(3.6/s.r*16),255,-1,cv2.LINE_AA,4)
            s.put(t.astype('f4')/255,'#94703f',.75)
    def links(s): s.fill(LY['links'].geometry,'#b5ccaa',.95)
    def india(s): s.put(1-s.pkm,'#efefed',1); bd=rd('division_boundary').query("subtype=='country'").geometry.intersection(s.box.buffer(200)); s.line(bd,'#6b6b6b',2.4,dash=(22,7)); s.line(bd,'#6b6b6b',2.4,dash=(3,26))
    def text(s,x,y,t,size,w='Regular',c=INK,halo='#ffffff',hw=None,anchor='mm',px=False,force=True,fam='serif',ang=0):
        f=F(w,size,fam); X,Y=(x,y) if px else s.px((x,y)); h=hw if hw is not None else max(2,size*.1)
        if ang:
            W_=int(f.getlength(t))+30; i=Image.new('RGBA',(W_,int(size*2)),(0,0,0,0)); ImageDraw.Draw(i).text((W_/2,size),t,font=f,fill=c,anchor='mm',stroke_width=int(h),stroke_fill=halo); i=i.rotate(ang,expand=True,resample=Image.BICUBIC); s.p.paste(i,(int(X-i.width/2),int(Y-i.height/2)),i); s.taken.append((X-i.width/2,Y-i.height/2,X+i.width/2,Y+i.height/2)); return True
        bb=s.d.multiline_textbbox((X,Y),t,font=f,anchor=anchor,align='center',spacing=size*.15); bb=(bb[0]-5,bb[1]-4,bb[2]+5,bb[3]+4)
        if not force and (any(a[0]<bb[2] and a[2]>bb[0] and a[1]<bb[3] and a[3]>bb[1] for a in s.taken) or bb[0]<8 or bb[2]>s.W-8 or bb[1]<8 or bb[3]>s.H-8): return False
        s.taken.append(bb); s.d.multiline_text((X,Y),t,font=f,fill=c,anchor=anchor,align='center',spacing=size*.15,stroke_width=int(h) if halo else 0,stroke_fill=halo); return True
    def scalebar(s,km,x=None,y=None,sz=36):
        L=km*1000/s.r; x=x or 46; y=y or s.H-46; s.d.rectangle((x-22,y-70,x+L+92,y+22),fill='#ffffff'); s.d.line((x,y,x+L,y),fill=INK,width=4); [s.d.line((x+L*i/2,y-(16 if i!=1 else 10),x+L*i/2,y),fill=INK,width=3) for i in(0,1,2)]; s.d.text((x,y-22),'0',font=F('Regular',sz),fill=INK,anchor='ms'); s.d.text((x+L,y-22),f'{km:g} km',font=F('Regular',sz),fill=INK,anchor='ms')
        X,Y=s.W-58,s.H-40; s.d.rectangle((X-34,Y-122,X+34,Y+16),fill='#ffffff'); s.d.line((X,Y,X,Y-70),fill=INK,width=4); s.d.polygon([(X-13,Y-58),(X,Y-88),(X+13,Y-58)],fill=INK); s.d.text((X,Y-90),'N',font=F('Regular',34),fill=INK,anchor='ms')
        s.taken+= [(x-22,y-70,x+L+92,y+22),(X-34,Y-122,X+34,Y+16)]
    def gates(s,R=11,names=True,sz=36,only=None):
        for q in LY['gates'].itertuples():
            X,Y=s.px((q.geometry.x,q.geometry.y))
            if 30<X<s.W-30 and 30<Y<s.H-30: s.d.ellipse((X-R,Y-R,X+R,Y+R),fill='#ffffff',outline=INK,width=4); s.taken.append((X-R,Y-R,X+R,Y+R)); 
            else: continue
            if names:
                t=q.name; hw=F('Regular',sz).getlength(t)/2; Xc=min(max(X,hw+16),s.W-hw-16); any(s.text(Xc,Y+o,t,sz,px=True,force=False) for o in(40,-40,78,-78))
    def hides(s,R=11,names=True,sz=34):
        for q in LY['hides'].itertuples():
            X,Y=s.px((q.geometry.x,q.geometry.y))
            if 30<X<s.W-30 and 30<Y<s.H-30: s.d.polygon([(X-R,Y+R*.75),(X,Y-R),(X+R,Y+R*.75)],fill=INK); s.taken.append((X-R,Y-R,X+R,Y+R)); names and s.text(X,Y+36,'hide',sz,px=True,fam='it',force=False)
    def framed(s,step,panel=None,mL=74,mB=62):
        """neatline with latitude and longitude ticks"""
        mT=14; mR=14; P=Image.new('RGB',(s.W+mL+mR,s.H+mT+mB),'#ffffff'); P.paste(s.p,(mL,mT)); d=ImageDraw.Draw(P); d.rectangle((mL,mT,mL+s.W,mT+s.H),outline=INK,width=3); f=F('Regular',31); fm=lambda v:f"{int(v+1e-6)}°{round((v-int(v+1e-6))*60*100)/100:05.2f}′" if step<1/60 else f"{int(v+1e-6)}°{round((v-int(v+1e-6))*60):02d}′"
        lo0,la0=LL.transform(s.b[0],s.b[1]); lo1,la1=LL.transform(s.b[2],s.b[3])
        for k in range(math.ceil(lo0/step),int(lo1/step)+1):
            X=s.px(UT.transform(k*step,la0))[0]
            if 60<X<s.W-60: d.line((mL+X,mT+s.H,mL+X,mT+s.H+10),fill=INK,width=3); d.line((mL+X,mT,mL+X,mT+10),fill=INK,width=3); d.text((mL+X,mT+s.H+14),fm(k*step)+'E',font=f,fill=INK,anchor='ma')
        for k in range(math.ceil(la0/step),int(la1/step)+1):
            Y=s.px(UT.transform(lo0,k*step))[1]
            if 90<Y<s.H-90:
                d.line((mL-10,mT+Y,mL,mT+Y),fill=INK,width=3); d.line((mL+s.W-10,mT+Y,mL+s.W,mT+Y),fill=INK,width=3); t=fm(k*step)+'N'; i=Image.new('RGB',(int(f.getlength(t))+6,44),'#fff'); ImageDraw.Draw(i).text((i.width/2,22),t,font=f,fill=INK,anchor='mm'); i=i.rotate(90,expand=True); P.paste(i,(mL-14-i.width,int(mT+Y-i.height/2)))
        if panel: d.rectangle((mL+2,mT+2,mL+96,mT+82),fill='#ffffff'); d.text((mL+48,mT+42),panel,font=F('Bold',50),fill=INK,anchor='mm')
        return P
def key(P,L,x0=74,sz=36,gap=46):
    """compact key under the map"""
    f=F('Regular',sz); rows=[[]]; x=x0
    for it in L:
        w=52+14+f.getlength(it[2])+gap
        if x+w>P.width: rows.append([]); x=x0
        rows[-1].append((x,it)); x+=w
    Q=Image.new('RGB',(P.width,P.height+12+len(rows)*54),'#ffffff'); Q.paste(P,(0,0)); d=ImageDraw.Draw(Q)
    for i,r in enumerate(rows):
        y=P.height+16+i*54
        for x,(k,c,t) in r:
            if k=='b': d.rectangle((x,y+5,x+50,y+35),fill=c,outline='#4a4a4a',width=2)
            if k=='l': d.line((x,y+20,x+50,y+20),fill=c,width=6)
            if k=='B': d.line((x,y+20,x+50,y+20),fill=c,width=9)
            if k=='d': [d.line((x+a,y+20,x+a+13,y+20),fill=c,width=6) for a in(0,19,38)]
            if k=='g': d.ellipse((x+14,y+9,x+36,y+31),fill='#fff',outline=INK,width=4)
            if k=='h': d.polygon([(x+13,y+29),(x+25,y+9),(x+37,y+29)],fill=INK)
            d.text((x+64,y+20),t,font=f,fill=INK,anchor='lm')
    return Q
def save(P,n): P.save(f'jl/fig2/{n}.png',optimize=False,dpi=(360,360)); P.resize((1240,int(1240*P.height/P.width)),Image.LANCZOS).save(f'jl/tmp/f_{n}.png'); print(n,P.size,flush=True)
PLT=LY['plots']; T_=LY['trails']; BK=json.load(open('jl/data/block.json')); RED='#9c2f1f'; PATH='#8a5a34'
SP={'Tirrah':'Tehra','Wagah':'Wagha'}; HAB=lambda c:[('b',HC[k],HN[k]) for k in c]; HN.update({8:'Hay meadow',10:'Reed bed',11:'Settling pond',6:'Orchard and nursery',3:'Grassland, scattered trees',4:'Wet meadow and reeds'})
def places(m,sz=36,pad=60,drop=()):
    for q in lay('division').itertuples():
        t=SP.get(q.en,q.en)
        if q.en and q.en.isascii() and t not in drop and q.geometry.within(m.box.buffer(-pad)): any(m.text(q.geometry.x,q.geometry.y+o*m.r,t,sz,force=False) for o in(0,44,-44,88,-88))
MAIN=T_[T_.res.isin(['loop','north','south','east'])].geometry
def fig1():
    m=N(446600,3488500,460400,3496900); m.towns(); m.roads(1.15); m.india(); m.canals(1.5); g=PLT[PLT.res=='JF']; b=PLT[PLT.id.isin(BK)]; u=lambda x:x.union_all().buffer(12).buffer(-12)
    r=PLT[PLT.res=='RT']; m.fill([u(r)],'#d9cf9f',.45); m.fill([u(g)],'#6c936c',.95); m.fill([u(b)],'#c98f6d',.95); m.line([u(r).boundary],INK,2.4,dash=(12,8)); m.line([u(g).boundary,u(b).boundary],INK,3.4); m.start()
    m.text(450250,3493230,'Jallo Park',46,'SemiBold',c='#ffffff',halo='#4d7350',hw=5); m.text(450700,3492420,'first block',36,'Medium'); m.text(449900,3491300,'Rakh Tehra',46,'SemiBold')
    m.text(447900,3493980,'Lahore Branch Canal',34,fam='it',c=WAT,ang=13); m.text(453080,3489700,'BRB Canal',34,fam='it',c=WAT,ang=-88); m.text(456020,3494470,'Lahore to Wagha railway',32,ang=9); m.text(457260,3491900,'Manhala Defence Canal',32,fam='it',c=WAT,ang=65); m.text(460060,3496560,'INDIA',38,c='#6b6b6b',halo=None); m.text(447650,3496150,'LAHORE',58)
    m.taken.append((0,0,1,1)); m.scalebar(2); X,Y=m.px((451075,3493595)); m.d.ellipse((X-10,Y-10,X+10,Y+10),fill='#fff',outline=INK,width=4); m.text(X,Y-34,'Jallo station',34,px=True); places(m,36,300,('Jallo','Ali Garden Society','Royal Villas Scheme','Wara Moula Wasian','Wara Awana','Rizwan Gardens','Attoke Awan','Jallo Manhala More','Phullar Wan','Jhuggian Muhammad Bakhsh','Shahzad Mill Mohalla')); save(key(m.framed(1/30),[('b','#6c936c','Jallo Park, public land'),('b','#c98f6d','First block, 296 acres, to lease'),('d',INK,'Rakh Tehra, later stage'),('b','#b7b4ae','Buildings')]),'fig1')
def fig2():
    g=PLT[PLT.res=='JF']; b=PLT[PLT.id.isin(BK)]; a=pd.concat([g,b]); x0,y0,x1,y1=a.total_bounds; bx=(x0-120,y0-110,x1+120,y1+120); u=lambda x:x.union_all().buffer(9).buffer(-9); al=u(a); lc=LC['lc'] if 'lc' in LC.files else LC[[k for k in LC.files if k!='bf'][0]]; pc={1:('#6c936c','Trees'),2:('#bccb8c','Crops in both seasons'),3:('#e6d9b2','One crop a year, or fallow'),4:('#cdb7a0','Bare ground'),6:('#7ba6c2','Water')}; hm=LY['homes_kept']
    Q=[]
    for p in 'ab':
        m=N(*bx); m.farms(.3); m.towns(); m.roads(1.7); 
        if p=='a':
            mk=m.mask([al]); L=np.stack([np.clip(m.samp(cv2.GaussianBlur((lc==k).astype('f4'),(0,0),.6)),0,1) if k in pc else np.zeros((m.H,m.W),'f4') for k in range(1,7)]); L=L**3; L/=L.sum(0)+1e-9; col=sum(L[k-1][...,None]*hx(pc[k][0]) for k in pc); m.im=m.im*(1-mk[...,None])+col*mk[...,None]
        else:
            m.habitats(1.); m.put(m.hm*(1-m.mask([al])),'#f4f4f0',.9)
        bl=lay('building'); m.fill(bl[bl.intersects(m.box)&bl.intersects(al.buffer(150))].geometry,'#8f8b85',.95)
        if p=='b': m.line(T_[(T_.kind=='path in reserve')&T_.intersects(al)].geometry,PATH,2.6,a=.8)
        m.line(b.geometry.boundary,'#3a3a3a',1.8,a=.8); m.line([u(g).boundary],INK,4); m.line([shapely.LineString(e.exterior.coords) for e in shapely.get_parts(u(b))],RED,6.5); m.line([shapely.LineString(i.coords) for e in shapely.get_parts(u(b)) for i in e.interiors],RED,3); m.start()
        for s_ in b.itertuples(): c=shapely.maximum_inscribed_circle(s_.geometry).coords[0]; m.text(*c,s_.id[3:],38 if s_.acres>9 else 32,'SemiBold',fam='sans',force=False)
        if p=='b': m.gates(names=True); m.hides()
        m.text(450000,3493180,'Jallo Park',52,'SemiBold'); m.text(449190,3492400,'Bhagwanpura',36); m.scalebar(.5)
        k=[('b',c,t) for c,t in pc.values()] if p=='a' else HAB([1,2,3,4,5,7])+[('l',PATH,'Path'),('g','','Gate'),('h','','Bird hide')]
        Q.append(key(m.framed(1/120,p),k+([('B',RED,'First block')] if p=='a' else [])))
    P=Image.new('RGB',(Q[0].width,Q[0].height+Q[1].height+26),'#fff'); P.paste(Q[0],(0,0)); P.paste(Q[1],(0,Q[0].height+26)); save(P,'fig2')
    A=a.copy(); return
def net():
    m=N(445900,3480300,464300,3507700,2200); m.farms(); m.towns('#bdbab4'); m.roads(.8); m.india(); m.links(); m.canals(1.); m.habitats(0); m.line(MAIN,RED,3.2,dash=(12,7)); m.outline(2.2,INK); m.start(); ac=PLT.groupby('res').acres.sum()
    for k,(x,y,t) in {'JF':(447650,3493050,'Jallo Forest'),'RT':(450250,3490180,'Rakh Tehra'),'RD':(453750,3486750,'Rakh Dhuri'),'LP':(459250,3493450,'Lila Pur'),'MN':(458950,3489200,'Manhala Wetlands'),'PD':(460000,3492150,'Padday Grove'),'IC':(451500,3504450,'Ichogil Mouth'),'WS':(453330,3501500,'Wasoyan\nHay Meadows'),'HD':(460700,3481600,'Hudiara Cleaning Marsh')}.items(): m.text(x,y,t,40,'SemiBold'); m.text(x,y-(330 if k!='WS' else 520),f'{ac[k]:,.0f} acres',32)
    for a in[(451080,3502300,'BRB Canal',-82),(455250,3499000,'Ichogil Canal',-57),(456480,3487300,'Manhala Defence Canal',84),(462000,3483450,'Hudiara Drain',-68),(448650,3494120,'Lahore Branch Canal',13)]: m.text(*a[:3],30,fam='it',c=WAT,ang=a[3])
    m.text(447700,3496200,'LAHORE',52); m.text(461500,3498500,'INDIA',46,c='#6b6b6b',halo=None); m.gates(7,False); m.scalebar(4)
    for q in lay('division').itertuples():
        if q.en in('Tirrah','Wagah','Manhala','Barki','Padri','Laloh','Narwar','Bhasin','Nathoke','Ichogil Kalan','Dhirke','Taqipur','Batapur','Dograi Kalan','Rakh Bhangali','Bhaman'): any(m.text(q.geometry.x,q.geometry.y+o,SP.get(q.en,q.en),29,force=False) for o in(0,240,-240))
    save(key(m.framed(1/15),HAB([1,2,3,4,5,6,7,8,10,11])+[('b','#b5ccaa','Green link'),('b','#e6ecd6','Farms offered payments'),('d',RED,'Main path'),('g','','Gate')],sz=33,gap=34),'network')
def close(k):
    import nine; ttl,sub=nine.I[k]; g=PLT[PLT.res==k]; x0,y0,x1,y1=g.total_bounds; mg=170; w=max(x1-x0,(y1-y0)*.82)+2*mg; h=max((y1-y0)+2*mg,w*.6); cx,cy=(x0+x1)/2,(y0+y1)/2; m=N(cx-w/2,cy-h/2,cx+w/2,cy+h/2); m.farms(); m.towns(); m.roads(1.6)
    if k in('IC','HD','WS','PD','LP'): m.india()
    m.links(); m.canals(2.2); m.habitats(1.); o=LY['reserves'][LY['reserves'].res!=k].geometry; m.put(m.mask(o),'#f4f4f0',.82); b=lay('building'); b=b[b.intersects(m.box)&b.intersects(g.union_all().buffer(80))]; m.fill(b.geometry,'#8f8b85',.95); m.line(T_[T_.kind=='path in reserve'].geometry,PATH,2.6,a=.8); m.line(g.geometry.boundary,'#3a3a3a',1.7,a=.8); U=g.union_all().buffer(3); m.line([shapely.LineString(e.exterior.coords) for e in shapely.get_parts(U)],INK,4); m.line([shapely.LineString(i.coords) for e in shapely.get_parts(U) for i in e.interiors],'#4a4a4a',1.8); m.line(MAIN,RED,5,dash=(18,10)); m.start(); m.scalebar(.5); m.gates(); m.hides()
    for x,y,t,c in nine.XL[k]: m.text(x,y,t.replace(': no paths',''),37,fam='it')
    places(m,38,60)
    for q in g.itertuples():
        a=shapely.maximum_inscribed_circle(q.geometry).coords[0]; ok=False
        for e in [(a[0]+i*m.r,a[1]+j*m.r) for j in(0,45,-45,90,-90) for i in(0,70,-70,140,-140)]:
            if q.geometry.buffer(-8*m.r).contains(Point(e)) and m.text(*e,q.id[3:],33,'SemiBold',fam='sans',force=False): ok=True; break
        if not ok: m.text(*a,q.id[3:],25,'SemiBold',fam='sans')
    c=[i for i in range(1,12) if i!=9 and g[f'h{i}'].mul(g.acres).sum()/100>1]; save(key(m.framed(1/120),HAB(c)+[('d',RED,'Main path')]+([('l',PATH,'Path')] if k!='WS' else [])+([('g','','Gate')] if any(m.box.contains(q) for q in LY['gates'].geometry) else [])+([('h','','Bird hide')] if any(m.box.contains(q) for q in LY['hides'].geometry) else [])),'reserve_'+k)
def tenure():
    TC={'Already public':'#9dbb9c','Buy, or swap for equal land':'#d39a80','Owner\'s choice: sell or lease':'#e6cf97','Owner keeps, planting agreement':'#b9a9c9','Stays private, yearly payment':'#a9c3d6'}; ks=[('JF','RT'),('RD',),('LP',),('MN',),('PD',),('IC',),('WS',),('HD',)]; nm=['Jallo Forest and Rakh Tehra','Rakh Dhuri','Lila Pur','Manhala Wetlands','Padday Grove','Ichogil Mouth','Wasoyan Hay Meadows','Hudiara Cleaning Marsh']
    def one(k,W,H,z):
        g=PLT[PLT.res.isin(k)]; a=g.total_bounds; e=max((a[2]-a[0]+140)/W,(a[3]-a[1]+140)/H); cx,cy=(a[0]+a[2])/2,(a[1]+a[3])/2; m=N(cx-e*W/2,cy-e*H/2,cx+e*W/2,cy+e*H/2,W); m.towns('#cfcdc9'); m.canals(1.5); m.roads(1.)
        for t,c in TC.items(): m.fill(g[g.tenure==t].geometry,c,.95)
        m.line(g.geometry.boundary,'#ffffff',2.4); m.line([g.union_all().buffer(3).boundary],INK,3); m.start()
        for q in g.itertuples(): c=shapely.maximum_inscribed_circle(q.geometry); m.text(*c.coords[0],q.id if len(k)>1 and 0 else q.id[3:],z if c.length/m.r>z*1.15 else z*.78,'Medium',fam='sans',halo=None)
        return m
    W=2474; P=Image.new('RGB',(W,1560+3*860),'#fff'); d=ImageDraw.Draw(P); y=0
    for i,k in enumerate(ks):
        if i==0: w,h,x,y,z=W-4,1440,2,80,34
        else: w=h=790; h=740; j=i-1; x=2+(j%3)*(w+50); y=1590+(j//3)*840; z=27
        m=one(k,w,h,z); P.paste(m.p.crop((0,0,w,h)),(x,y)); d.rectangle((x,y,x+w,y+h),outline=INK,width=2); d.text((x,y-12),f"{'abcdefgh'[i]}",font=F('Bold',44),fill=INK,anchor='ls'); d.text((x+40,y-12),nm[i],font=F('Regular',40),fill=INK,anchor='ls'); L=500/m.r; d.line((x+24,y+h-22,x+24+L,y+h-22),fill=INK,width=4); d.text((x+24+L/2,y+h-28),'500 m',font=F('Regular',28),fill=INK,anchor='ms',stroke_width=4,stroke_fill='#fff')
    x,y=2+840+20,1590+2*840+120
    for t,c in TC.items(): d.rectangle((x,y,x+64,y+42),fill=c,outline='#4a4a4a',width=2); d.text((x+86,y+21),t,font=F('Regular',40),fill=INK,anchor='lm'); y+=78
    save(P,'tenure')
for a in A_: (close(a[2:]) if a.startswith('r_') else globals()[a]())
