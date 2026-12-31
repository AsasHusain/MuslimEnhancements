import sys; sys.path.insert(0,'jl/src'); from close import *
SP={'Tirrah':'Tehra','Wagah':'Wagha'}
I={'JF':('Jallo Forest','The forest that is left. Healthy trees stay, and native ones fill the gaps.'),
'RT':('Rakh Tehra','Rakh thorn forest, grassland and five ponds on the open land south of the park.'),
'RD':('Rakh Dhuri','The largest open grassland, grazed in turns by village herds.'),
'LP':('Lila Pur','Broadleaf woodland and ponds between the railway and the old stream.'),
'MN':('Manhala Wetlands','A chain of ponds and reed edges beside the old stream.'),
'PD':('Padday Grove','A broadleaf grove with village orchards at its edges.'),
'IC':('Ichogil Mouth','Pools, wet meadow and grassland on low ground near the Ravi.'),
'WS':('Wasoyan Hay Meadows','Private farmland that stays farmed, with late hay and less spraying.'),
'HD':('Hudiara Cleaning Marsh','Settling ponds and reed beds beside the drain, screened by woodland.')}
XL={'JF':[(449420,3493215,'Boating lake','#123f5c'),(449470,3492960,'Picnic lawns','#25470f')],
'RT':[(449330,3492250,'Village orchards','#5a3208'),(451950,3492400,'Nursery and orchards','#5a3208'),(450150,3492800,'Picnic and play meadow','#25470f'),(450760,3491720,'Quiet core: no paths','#163c25')],
'RD':[(453170,3489225,'Campsite and rides','#25470f'),(453700,3488600,'Quiet core: no paths','#163c25'),(453550,3487690,'Village orchards','#5a3208')],
'LP':[(457250,3493880,'Orchard','#5a3208'),(457280,3493330,'Quiet core: no paths','#163c25')],
'MN':[(457400,3490080,'Quiet core: no paths','#163c25'),(457080,3489260,'Boardwalk','#25470f')],
'PD':[(459950,3490440,'Village orchards','#5a3208')],
'IC':[(451330,3505980,'Quiet core: no paths','#163c25'),(452560,3505650,'Village orchards','#5a3208')],
'WS':[],'HD':[(461330,3483480,'Settling ponds','#22333f'),(461030,3482860,'Reed beds','#0f3f33'),(460250,3483310,'Orchard','#5a3208')]}
def one(k,n):
    ttl,sub=I[k]; g=PLT[PLT.res==k]; x0,y0,x1,y1=g.total_bounds; mg=230; w=max(x1-x0,(y1-y0)*.95)+2*mg; h=(y1-y0)+2*mg; h=max(h,w*.62); cx,cy=(x0+x1)/2,(y0+y1)/2; r=w/3200; m=M(cx-w/2,cy-h/2,cx+w/2,cy+h/2,r); m.ground(); m.towns('#ab9b88',.95); m.roads(2.6)
    if k in('IC','HD','WS','PD','LP'): m.india()
    m.links(); m.canals(3); m.habitats(1.15)
    if k=='WS':
        v=(z['20260215_B08'].astype('f4')-z['20260215_B04'])/(z['20260215_B08'].astype('f4')+z['20260215_B04']+1); _m=float(np.median(v[O==8])); s=m.samp(np.clip((v-_m)*.45,-.07,.07),cv2.INTER_LINEAR)*m.hm; m.im-=s[...,None]*np.array([1.,.35,1.],'f4')
    ot=m.mask(LY['reserves'][LY['reserves'].res!=k].geometry); m.put(ot,'#eef0df',.62)
    b=lay('building'); b=b[b.intersects(m.box)&b.intersects(g.union_all().buffer(60))]; m.fill(b.geometry,'#8a7663',.95)
    p=T_[T_.kind=='path in reserve'].geometry; m.line(p,'#fffaf0',7,a=.9); m.line(p,'#a5744a',3.4)
    m.line(g.geometry.boundary,'#fffdf4',5,a=.55); m.line(g.geometry.boundary,'#1f2a22',2.2,a=.85); m.outline(6)
    m.line(T_[T_.res.isin(['loop','north','south','east'])].geometry,'#c8452c',9,('#fffaf0',3.5,1),dash=(26,14)); m.start(); d=m.d
    for q in LY['gates'].itertuples():
        X,Y=m.px((q.geometry.x,q.geometry.y))
        if 40<X<m.W-40 and 40<Y<m.H-40:
            d.ellipse((X-26,Y-26,X+26,Y+26),fill='#c8452c',outline='#fff',width=6); m.taken.append((X-30,Y-30,X+30,Y+30)); t=q.name+(': main gate' if q.kind=='main' else ''); t=t.replace('Jallo station gate: main gate','Jallo station: main gate')
            fw=F('SemiBold',44).getlength(t)/2; Xc=min(max(X,fw+30),m.W-fw-30); any(m.text(Xc,Y+o,t,44,'SemiBold','#8f2a17','#fbf8ef',8,px=True,force=False) for o in(66,-66,110,-110))
    for q in LY['hides'].itertuples():
        X,Y=m.px((q.geometry.x,q.geometry.y))
        if 40<X<m.W-40 and 40<Y<m.H-40: d.polygon([(X-24,Y+17),(X,Y-24),(X+24,Y+17)],fill='#163c25',outline='#fff',width=5); m.taken.append((X-28,Y-28,X+28,Y+22)); m.text(X,Y+48,'Bird hide',38,'SemiBold','#163c25','#f8f5e8',7,px=True,force=False)
    for x,y,t,c in XL[k]: m.text(x,y,t,46,'SemiBold',c,'#f8f5e8',8)
    for q in lay('division').itertuples():
        if q.en and q.en.isascii() and q.geometry.within(m.box.buffer(-60)): t=SP.get(q.en,q.en); any(m.text(q.geometry.x,q.geometry.y+o*r,t,44,'Medium','#3b352d','#fbf8ef',7,force=False) for o in(0,60,-60,120,-120))
    miss=[]
    for q in g.itertuples():
        c=shapely.maximum_inscribed_circle(q.geometry); a=c.coords[0]; big=c.length/r>62; s=36 if big else 29; ok=False
        cand=[(a[0]+i*r,a[1]+j*r) for j in(0,55,-55,105,-105,160,-160) for i in(0,85,-85,170,-170)]
        for e in cand:
            if q.geometry.buffer(-14*r).contains(shapely.Point(e)) and m.text(*e,q.id,s,'Bold','#1a211c','#fdfbf0',5,force=False): ok=True; break
        if not ok: ok=m.text(*a,q.id,25,'Bold','#1a211c','#fdfbf0',4)
        if not ok: miss.append(q.id)
    m.d.rounded_rectangle((26,m.H-146,50+500/r+110,m.H-22),14,fill='#fbf8ef'); m.d.rounded_rectangle((m.W-140,m.H-206,m.W-20,m.H-22),14,fill='#fbf8ef'); m.scale(50,m.H-120,.5,42); m.north(m.W-80,m.H-100,86)
    top=430; codes=[c for c in HN if g[f'h{c}'].mul(g.acres).sum()/100>1]; P=Image.new('RGB',(m.W,m.H+top+260),'#fbf8ef'); P.paste(m.p,(0,top)); d=ImageDraw.Draw(P)
    d.text((60,44),ttl,font=F('Bold',136),fill='#163c25'); d.text((64,216),sub,font=F('Regular',60),fill='#33443a'); d.text((64,304),f'{g.acres.sum():,.0f} acres in {len(g)} plots. Numbers match the plot register.',font=F('Medium',50),fill='#55624f')
    # locator
    al=LY['reserves']; bx=al.total_bounds; sc=370/(bx[3]-bx[1]); ox=m.W-60-(bx[2]-bx[0])*sc; f=lambda c:[(ox+(u-bx[0])*sc,30+(bx[3]-v)*sc) for u,v in np.asarray(c)[:,:2]]
    for l in LY['links'].geometry.simplify(20):
        for q in shapely.get_parts(l): d.polygon(f(q.exterior.coords),fill='#b9cfa8')
    for q in al.itertuples():
        for s in shapely.get_parts(q.geometry): d.polygon(f(s.exterior.coords),fill='#c8452c' if q.res==k else '#9bb890')
    x=60; y=top+m.H+38
    for c in codes:
        w_=F('Medium',42).getlength(HN[c])+112
        if x+w_>m.W-40: x=60; y+=66
        d.rounded_rectangle((x,y,x+60,y+40),6,fill=HC[c],outline='#6d6a5d',width=2); d.text((x+76,y+20),HN[c],font=F('Medium',42),fill='#22302a',anchor='lm'); x+=w_+24
    if k in('RT','JF','RD','LP','MN','PD','IC','HD','WS'):
        for a_,t in(('#c8452c','Main path'),('#a5744a','Path in reserve')):
            if t=='Path in reserve' and k=='WS': continue
            w_=F('Medium',42).getlength(t)+120
            if x+w_>m.W-40: x=60; y+=66
            d.line((x,y+20,x+64,y+20),fill=a_,width=9 if t=='Main path' else 5); d.text((x+80,y+20),t,font=F('Medium',42),fill='#22302a',anchor='lm'); x+=w_+24
    d.text((60,P.height-34),CR,font=F('Regular',30),fill='#66695f',anchor='lm'); P.save(f'jl/out/closeups/{n}_{ttl.lower().replace(" ","_")}.jpg',quality=88); P.resize((900,int(900*P.height/P.width)),Image.LANCZOS).save(f'jl/tmp/n{n}.png'); print(k,P.size,'unlabelled',miss,flush=True)
import os; os.makedirs('jl/out/closeups',exist_ok=True)
for a in sys.argv[1:]: one(a,list(I).index(a)+1)
