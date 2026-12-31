import sys; sys.path.insert(0,'jl/src'); from ren import *
CR='Proposal. Base data: OpenStreetMap contributors and building footprints via Overture Maps; Copernicus Sentinel-2, February 2026.'
T_=LY['trails']; PLT=LY['plots']; TC={'Already public':'#7fae86','Buy, or swap for equal land':'#d9775b','Owner\'s choice: sell or lease':'#e8bd62','Owner keeps, planting agreement':'#a990c4','Stays private, yearly payment':'#8fb6d3'}
def core():
    m=M(448150,3489950,453000,3493980,1.35); m.ground(); m.towns('#ab9b88',.95); m.roads(1.9); m.links(); m.canals(2.2); m.habitats(1.15); 
    b=lay('building'); b=b[b.intersects(m.box)&b.intersects(LY['reserves'].union_all().buffer(40))]; m.fill(b.geometry,'#8a7663',.95)
    m.line(T_[T_.kind=='path in reserve'].geometry,'#fffaf0',5,a=.9); m.line(T_[T_.kind=='path in reserve'].geometry,'#a5744a',2.4); m.outline(5); m.line(T_[T_.res=='loop'].geometry,'#c8452c',8,('#fffaf0',3,1),dash=(24,13)); m.start(); d=m.d
    q=LY['quiet'].geometry.iloc[0]; 
    for g in LY['hides'].itertuples():
        X,Y=m.px((g.geometry.x,g.geometry.y))
        if 0<X<m.W and 0<Y<m.H: d.polygon([(X-22,Y+16),(X,Y-22),(X+22,Y+16)],fill='#163c25',outline='#fff',width=4); m.text(X,Y+42,g.name,33,'SemiBold','#163c25','#f7f4e6',7,px=True)
    for g in LY['gates'].itertuples():
        X,Y=m.px((g.geometry.x,g.geometry.y))
        if 40<X<m.W-40 and 40<Y<m.H-40: d.ellipse((X-24,Y-24,X+24,Y+24),fill='#c8452c',outline='#fff',width=6)
    L=[(451080,3493655,'Jallo station: main gate',46,'#8f2a17'),(448730,3492170,'Tirrah gate',42,'#8f2a17'),(449700,3490660,'Mandian Wala gate',42,'#8f2a17'),(451700,3493470,'Botanical Garden gate',36,'#8f2a17'),
     (450250,3493080,'Jallo Forest',78,'#f7fbf0'),(449400,3493250,'Boating lake',34,'#123f5c'),(450900,3491990,'Quiet core',46,'#163c25'),(450900,3491895,'no paths, ponds and thorn wood',33,'#163c25'),(449420,3492435,'Bhagwanpura village',38,'#3b2d1d'),(449320,3492180,'Village orchards',38,'#5a3208'),(451900,3492240,'Nursery and\norchards',38,'#5a3208'),(450150,3492770,'Picnic and play meadow',38,'#25470f'),(449600,3490930,'Picnic meadow',34,'#25470f'),(449600,3491620,'Rakh Tirrah',78,'#163c25'),(450330,3490870,'',1,''),(448800,3492420,'Ball games, weekly market',34,'#25470f'),(451560,3491300,'Khaira Distributary',30,'#2a6f97'),(452760,3490900,'BRB\nCanal',34,'#2a6f97'),(450900,3490500,'Mandian Wala',40,'#3b2d1d'),(448500,3493650,'Railway',30,'#444444'),(452150,3492900,'Jallo village',40,'#3b2d1d')]
    for x,y,t,s,c in L:
        if t: m.text(x,y,t,s,'Bold' if s>60 else 'SemiBold',c,'#2f6238' if c=='#f7fbf0' else '#f8f5e8',8)
    m.scale(60,m.H-120,1,40); m.north(m.W-90,m.H-110,90); fin(m,'2_jallo_and_rakh_tirrah','Jallo Forest and Rakh Tirrah','The first reserve to build: old forest in the north, restored rakh in the south, joined at every path',[1,2,3,4,5,6,7])
def fin(m,n,t,s,hab,extra=()):
    k=m.W/3592; h=int(300*k); f=int(190*k); P=Image.new('RGB',(m.W,m.H+h+f),'#fbf8ef'); P.paste(m.p,(0,h)); d=ImageDraw.Draw(P); d.text((60*k,40*k),t,font=F('Bold',118*k),fill='#163c25'); d.text((64*k,190*k),s,font=F('Regular',56*k),fill='#33443a')
    x=60*k; y=h+m.H+34*k; L=[(HC[i],HN[i]) for i in hab]+list(extra)
    for c,l in L:
        w=F('Medium',36*k).getlength(l)+95*k
        if x+w>m.W-40*k: x=60*k; y+=56*k
        d.rounded_rectangle((x,y,x+50*k,y+34*k),5,fill=c,outline='#6d6a5d',width=2); d.text((x+64*k,y+17*k),l,font=F('Medium',36*k),fill='#22302a',anchor='lm'); x+=w+22*k
    d.text((60*k,h+m.H+f-24*k),CR,font=F('Regular',27*k),fill='#66695f',anchor='lm'); P.save(f'jl/out/{n}.jpg',quality=90); P.resize((1500,int(1500*P.height/P.width)),Image.LANCZOS).save(f'jl/tmp/{n[:2]}.png'); print(n,P.size)
def six():
    N=[('RD','Rakh Dhuri','Open grassland, grazed in rotation'),('LP','Lila Pur','Kikar, sukhchain and dhak around old clay pits'),('MN','Manhala Wetlands','Ponds beside the old stream'),('PD','Padday Grove','Broadleaf grove and orchards'),('IC','Ichogil Mouth','Pools and wet meadow near the Ravi'),('HD','Hudiara Cleaning Marsh','Settling ponds, reed beds, woodland')]
    S=1180; g=50; hh=170; W=3*S+4*g; P=Image.new('RGB',(W,330+2*(S+hh)+g+230),'#fbf8ef'); d=ImageDraw.Draw(P); d.text((g,40),'Six more reserves',font=F('Bold',118),fill='#163c25'); d.text((g+4,190),'All drawn at the same scale. Homes inside the edges stay where they are.',font=F('Regular',56),fill='#33443a')
    rg=LY['reserves'].set_index('res').geometry
    for i,(k,t,s) in enumerate(N):
        c=rg[k].envelope.centroid; e=1290; m=M(c.x-e,c.y-e,c.x+e,c.y+e,2*e/S); m.ground(); m.towns('#ab9b88',.95); m.roads(1.3); 
        if k in('IC','HD'): m.india()
        m.links(1.); m.canals(1.5); m.habitats(1.1); b=lay('building'); b=b[b.intersects(m.box)&b.intersects(rg[k].buffer(40))]; m.fill(b.geometry,'#8a7663',.95)
        m.line(T_[T_.kind=='path in reserve'].geometry,'#fffaf0',3.4,a=.9); m.line(T_[T_.kind=='path in reserve'].geometry,'#a5744a',1.7); m.outline(3.4); m.line(T_[T_.res.isin(['loop','north','south','east'])].geometry,'#c8452c',5,('#fffaf0',2,1),dash=(15,8)); m.start()
        for q in LY['gates'].itertuples():
            X,Y=m.px((q.geometry.x,q.geometry.y))
            if 10<X<S-10 and 10<Y<S-10: m.d.ellipse((X-15,Y-15,X+15,Y+15),fill='#c8452c',outline='#fff',width=4); m.taken.append((X-15,Y-15,X+15,Y+15))
        for q in LY['hides'].itertuples():
            X,Y=m.px((q.geometry.x,q.geometry.y))
            if 10<X<S-10 and 10<Y<S-10: m.d.polygon([(X-14,Y+10),(X,Y-15),(X+14,Y+10)],fill='#163c25',outline='#fff',width=3)
        for q in lay('division').itertuples():
            if q.en and q.geometry.within(box(m.b[0]+150,m.b[1]+80,m.b[2]-150,m.b[3]-80)) and q.en.isascii(): m.text(q.geometry.x,q.geometry.y,q.en,27,'Medium','#3b352d','#fbf8ef',5,force=False)
        x=g+(i%3)*(S+g); y=330+(i//3)*(S+hh+g//2); P.paste(m.p,(x,y+hh-20)); d.text((x,y),t,font=F('Bold',62),fill='#163c25'); d.text((x+S,y+16),f"{PLT[PLT.res==k].acres.sum():,.0f} acres",font=F('Medium',44),fill='#163c25',anchor='ra'); d.text((x+2,y+80),s,font=F('Regular',40),fill='#33443a')
    x=g; y=P.height-165
    for i in[1,2,3,4,5,6,7,10,11]:
        w=F('Medium',36).getlength(HN[i])+95
        if x+w>W-g: x=g; y+=56
        d.rounded_rectangle((x,y,x+50,y+34),5,fill=HC[i],outline='#6d6a5d',width=2); d.text((x+64,y+17),HN[i],font=F('Medium',36),fill='#22302a',anchor='lm'); x+=w+22
    L=1000/(2580/S); d.line((W-g-L,P.height-60,W-g,P.height-60),fill='#22302a',width=8); d.text((W-g-L-16,P.height-60),'1 km',font=F('Medium',36),fill='#22302a',anchor='rm'); d.text((g,P.height-28),CR,font=F('Regular',27),fill='#66695f',anchor='lm'); P.save('jl/out/3_six_more_reserves.jpg',quality=90); P.resize((1500,int(1500*P.height/W)),Image.LANCZOS).save('jl/tmp/3_.png'); print(P.size)
def plotmap(n,ks,ttl,res,pad=170,sz=30,b=None):
    g=PLT[PLT.res.isin(ks)]; x0,y0,x1,y1=b or g.total_bounds; m=M(x0-pad,y0-pad,x1+pad,y1+pad,res); m.ground(False); m.towns('#c3b7a8',.95); m.roads(1.2,False); m.canals(1.6); 
    for t,c in TC.items(): m.fill(g[g.tenure==t].geometry,c,.82)
    bl=lay('building'); bl=bl[bl.intersects(m.box)&bl.intersects(g.union_all().buffer(60))]; m.fill(bl.geometry,'#5d4f42',.9); m.line(g.geometry.boundary,'#ffffff',4); m.line(g.geometry.boundary,'#4b4237',1.6); m.outline(4.5); m.start()
    for r in g.itertuples():
        p=shapely.maximum_inscribed_circle(r.geometry); c=shapely.Point(p.coords[0]); m.text(c.x,c.y+sz*.42*res,r.id,sz if p.length/res>sz*1.6 else sz*.74,'Bold','#1d1a16',None); m.text(c.x,c.y-sz*.52*res,f'{r.acres:.0f} ac',sz*.74 if p.length/res>sz*1.6 else sz*.58,'Medium','#1d1a16',None)
    return m
def plots1():
    m=plotmap('p',['JF','RT'],'',1.35,sz=36); m.scale(50,m.H-120,1,38); m.north(m.W-80,m.H-100,80); fin(m,'4_plots_jallo_and_rakh_tirrah','What happens to each plot: Jallo and Rakh Tirrah','Every plot number matches the plot register. Dark shapes are buildings; homes are cut out of the plots',[],[(c,t) for t,c in TC.items() if t!='Stays private, yearly payment'])
def plots2():
    N=[('RD','Rakh Dhuri'),('LP','Lila Pur'),('MN','Manhala Wetlands'),('PD','Padday Grove'),('IC','Ichogil Mouth'),('WS','Wasoyan Hay Meadows'),('HD','Hudiara Cleaning Marsh')]; S=1180; g=50; hh=100; W=3*S+4*g; P=Image.new('RGB',(W,330+3*(S+hh)+60),'#fbf8ef'); d=ImageDraw.Draw(P); d.text((g,40),'What happens to each plot: the other seven',font=F('Bold',110),fill='#163c25'); d.text((g+4,190),'Every plot number matches the plot register. Homes are cut out of the plots',font=F('Regular',56),fill='#33443a')
    for i,(k,t) in enumerate(N):
        a=PLT[PLT.res==k].total_bounds; e=max(a[2]-a[0],a[3]-a[1])/2+90; cx,cy=(a[0]+a[2])/2,(a[1]+a[3])/2; m=plotmap('x',[k],'',2*e/S,0,25,(cx-e,cy-e,cx+e,cy+e)); m.scale(24,S-70,.5,26); x=g+(i%3)*(S+g); y=330+(i//3)*(S+hh); P.paste(m.p.crop((0,0,S,S)),(x,y+hh-20)); d.text((x,y),t,font=F('Bold',56),fill='#163c25')
    x=2*g+S+20; y=330+2*(S+hh)+160
    for t,c in TC.items(): d.rounded_rectangle((x,y,x+80,y+54),6,fill=c,outline='#6d6a5d',width=2); d.text((x+104,y+27),t,font=F('Medium',50),fill='#22302a',anchor='lm'); y+=96
    d.multiline_text((x,y+30),'This is a proposal, not a land record. Ownership\nhas to be checked against the revenue record for\neach plot before anyone is approached.',font=F('Regular',46),fill='#33443a',spacing=14); d.text((g,P.height-28),CR,font=F('Regular',27),fill='#66695f',anchor='lm'); P.save('jl/out/5_plots_other_reserves.jpg',quality=90); P.resize((1500,int(1500*P.height/W)),Image.LANCZOS).save('jl/tmp/5_.png'); print(P.size)
if __name__=='__main__': [globals()[a]() for a in sys.argv[1:]]
