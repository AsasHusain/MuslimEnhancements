import sys; sys.path.insert(0,'jl/src'); from ren import *; import json
m=M(445900,3480300,464300,3507700,5.5); m.ground(); m.towns(); m.roads(1.05); m.india(); m.links(); m.canals(1.15); m.habitats(1.0); m.outline(3); m.pk=1
T_=LY['trails']; main=T_[T_.res.isin(['loop','north','south','east'])].geometry; m.line(main,'#c8452c',4.6,('#fffaf0',2.4,1),dash=(15,8))
m.start()
ac=LY['plots'].groupby('res').acres.sum()
LB={'JF':(450150,3494050,'Jallo Forest'),'RT':(450350,3491950,'Rakh Tehra'),'RD':(453750,3488300,'Rakh Dhuri'),'LP':(457050,3493650,'Lila Pur'),'MN':(458420,3489950,'Manhala\nWetlands'),'PD':(459800,3490880,'Padday\nGrove'),'IC':(451800,3505130,'Ichogil Mouth'),'WS':(455470,3501550,'Wasoyan\nHay Meadows'),'HD':(460700,3482130,'Hudiara Cleaning Marsh')}
for k,(x,y,t) in LB.items():
    on=k in('RT','RD','LP','PD','WS'); m.text(x,y,t,54 if k in('RT','JF','RD') else 44,'Bold','#163c25','#fbf8ef',8); n=t.count('\n'); m.text(x,y-(270 if k in('RT','JF','RD') else 235+n*175),f'{ac[k]:,.0f} acres',32,'Medium','#163c25','#fbf8ef',6)
for r in LY['gates'].itertuples():
    X,Y=m.px((r.geometry.x,r.geometry.y)); R=17 if r.kind=='main' else 12; m.d.ellipse((X-R,Y-R,X+R,Y+R),fill='#c8452c',outline='#fff',width=4)
G_={'Jallo station gate':(280,240,'Jallo station: main gate','lm'),'Wagha gate':(-250,150,'Wagha gate','rm'),'Taqipur station gate':(-150,230,'Taqipur station','mm')}
for r in LY['gates'].itertuples():
    if r.name in G_ or True:
        if r.name in G_: dx,dy,t,a=G_[r.name]; m.text(r.geometry.x+dx,r.geometry.y+dy,t,30,'SemiBold','#8f2a17','#fbf8ef',6,anchor=a)
m.text(447600,3496050,'LAHORE',84,'Bold','#4c4238','#efe6d8',9); m.text(447900,3500900,'Ravi River',5,'Medium',halo=None) if 0 else None
for x,y,t in[(452050,3499350,'BRB Canal'),(447500,3493750,'Lahore Branch Canal')]: pass
import math
def rot(x,y,t,size,ang,c):
    f=F('Medium',size); w=int(f.getlength(t))+30; i=Image.new('RGBA',(w,size*2),(0,0,0,0)); ImageDraw.Draw(i).text((w/2,size),t,font=f,fill=c,anchor='mm',stroke_width=5,stroke_fill='#fbf8ef'); i=i.rotate(ang,expand=True,resample=Image.BICUBIC); X,Y=m.px((x,y)); m.p.paste(i,(int(X-i.width/2),int(Y-i.height/2)),i); m.taken.append((X-i.width/2,Y-i.height/2,X+i.width/2,Y+i.height/2))
rot(451080,3502300,'BRB Canal',32,-82,'#2a6f97'); rot(455250,3499000,'Old stream (Ichogil Canal)',30,-57,'#2a6f97'); rot(456480,3487300,'Old stream (Manhala Defence Canal)',30,84,'#2a6f97'); rot(462000,3483450,'Hudiara Drain',30,-68,'#5d5072'); rot(448650,3494120,'Lahore Branch Canal',28,13,'#2a6f97'); rot(458500,3495180,'Railway',28,9,'#444444')
V=[('Tirrah',0,0),('Wagah',0,0),('Manhala',0,0),('Bhasin',0,0),('Wahgrian',0,0),('Narwar',0,0),('Nathoke',0,0),('Chhapa',0,0),('Barki',0,0),('Padri',0,0),('Dhirke',0,0),('Jhallian Dhilwan',0,0),('Laloh',0,0),('Ichogil Kalan',0,0),('Ichogil Hitar',0,0),('Thatha Dhilwan',0,0),('Wasoyan',0,0),('Taqipur',0,0),('Bhaman',0,0),('Padday',0,0),('Karanke',0,0),('Chhankovindi',0,0),('Dayal',0,0),('Lila Pur',0,0),('Kohrian',0,0),('Barka Kalan',0,0),('Barka Khurd',0,0),('Khurmalian',0,0),('Deo Sani',0,0),('Dhanova',0,0),('Dograi Kalan',0,0),('Mandian Wala',0,0),('Dhoori',0,0),('Chughalpura',0,0),('Rakh Bhangali',0,0),('Bhain Sandhwan',0,0),('Sahanke',0,0),('Chandher',0,0),('Awan Dhaiwala',0,0),('Manawan',0,0),('Lakhan',0,0),('Dera Mangli',0,0),('Paragon city',0,0),('Batapur',0,0),('Qila Jiwan Singh',0,0),('Maujoke',0,0),('Bhanu Chak',0,0),('Jandiala',0,0),('Bhaini Dhilwan',0,0)]
dv=lay('division'); hp=LY['reserves'].union_all() if hasattr(LY['reserves'],'union_all') else None; sk=[]
for n,dx,dy in V:
    q=dv[dv.en==n]
    if len(q)==0: sk.append(n+'?'); continue
    g=q.geometry.iloc[0]; nm={'Manhala':'Manhala','Tirrah':'Tehra','Wagah':'Wagha','Paragon city':'Paragon City','Lila Pur':'Lila Pur village','Padday':'Padday village'}.get(n,n)
    if not any(m.text(g.x+a,g.y+b_,nm,28,'Medium','#3b352d','#fbf8ef',5,force=False) for a,b_ in((0,0),(0,-200),(0,200),(350,0),(-350,0))): sk.append(n)
print('skipped',sk)
m.text(461300,3494500,'INDIA',52,'SemiBold','#8d8579',None)
# title and legend sit over the Indian side, which the plan does not touch
x=m.W-1760; y=110; d=m.d
d.text((x,y),'The Rakhs of Jallo',font=F('Bold',148),fill='#163c25'); d.multiline_text((x+4,y+190),'Nine public reserves for eastern Lahore, joined by\nan old stream, a canal and the railway line',font=F('Regular',58),fill='#33443a',spacing=16)
yy=y+400; LG=[('p',HC[1],'Broadleaf woodland'),('p',HC[2],'Rakh thorn woodland'),('p',HC[3],'Grassland with scattered trees'),('p',HC[4],'Wet meadow and reeds'),('p',HC[5],'Pond'),('p',HC[6],'Village orchard and nursery'),('p',HC[7],'Visitor meadow'),('p',HC[8],'Hay meadow, still farmed'),('p',HC[10],'Reed beds and settling ponds'),('p','#8fb878','Green link'),('p','#dbe5bd','Farms offered yearly payments'),('t','','Main walking and cycling path'),('g','','Gate'),('h','#a89886','Homes and buildings, all kept')]
for i,(k,c,t) in enumerate(LG):
    X=x+780+(0 if i%2==0 else 0); X=x+620 if False else x+(0 if i<0 else 0); col=0; X=m.W-1010; Y=yy+i*66
    if k in'ph': d.rounded_rectangle((X,Y,X+62,Y+42),6,fill=c,outline='#6d6a5d' if k=='p' else None,width=2)
    if k=='t': [d.line((X+j*24,Y+21,X+j*24+15,Y+21),fill='#c8452c',width=7) for j in range(3)]
    if k=='g': d.ellipse((X+19,Y+9,X+43,Y+33),fill='#c8452c',outline='#fff',width=3)
    d.text((X+84,Y+21),t,font=F('Regular',40),fill='#22302a',anchor='lm')
m.scale(m.W-1010,yy+len(LG)*66+34,4,34); m.north(m.W-110,yy+len(LG)*66+80,80)
C_='Reserve edges, plots and habitats are a proposal. Base data: OpenStreetMap contributors and building footprints via Overture Maps; Copernicus Sentinel-2, February 2026. Boundaries are not a statement on legal borders.'
P=Image.new('RGB',(m.W,m.H+80),'#fbf8ef'); P.paste(m.p,(0,0)); ImageDraw.Draw(P).text((30,m.H+40),C_,font=F('Regular',29),fill='#55594f',anchor='lm'); P.save('jl/out/1_rakhs_of_jallo.png'); P.convert('RGB').save('jl/out/1_rakhs_of_jallo.jpg',quality=91); P.resize((P.width//3,P.height//3),Image.LANCZOS).save('jl/tmp/m1.png'); print(P.size)
