import sys; sys.path.insert(0,'jl/src'); from close import *; import json
B=json.load(open('jl/data/block.json')); g=PLT[PLT.res=='JF']; k='id'; b=PLT[PLT[k].isin(B)]; ac=b.acres.sum(); al=pd.concat([g,b]) if 'pd' in globals() else g; bx=shapely.box(*g.total_bounds).union(shapely.box(*b.total_bounds)).bounds
m=M(bx[0]-260,bx[1]-330,bx[2]+260,bx[3]+260,(bx[2]-bx[0]+520)/3300); m.ground(); m.towns('#ab9b88',.95); m.roads(2.6); m.links(); m.canals(3); m.habitats(1.15); r=m.r if hasattr(m,'r') else (bx[2]-bx[0]+520)/3300
rest=PLT[(PLT.res!='JF')&~PLT[k].isin(B)]; m.put(m.mask(rest.geometry),'#f1f0e2',.86); q=lay('building'); q=q[q.intersects(m.box)&q.intersects(PLT.union_all().buffer(120))]; m.fill(q.geometry,'#8a7663',.95)
p=T_[(T_.kind=='path in reserve')&T_.intersects(pd.concat([g,b]).union_all().buffer(20))].geometry; m.line(p,'#fffaf0',7,a=.9); m.line(p,'#a5744a',3.4)
m.line(b.geometry.boundary,'#fffdf4',5,a=.55); m.line(b.geometry.boundary,'#1f2a22',2.4,a=.85)
c=lambda x:[x.union_all().buffer(9).buffer(-9).boundary]
m.line(c(g),'#fffdf4',16,a=.8); m.line(c(g),'#163c25',8); m.line(c(b),'#fffdf4',20,a=.9); m.line(c(b),'#c8452c',11); m.start(); d=m.d
for s in LY['gates'].itertuples():
    X,Y=m.px((s.geometry.x,s.geometry.y))
    if 60<X<m.W-60 and 60<Y<m.H-60 and s.name.startswith(('Jallo','Botan')): d.ellipse((X-26,Y-26,X+26,Y+26),fill='#c8452c',outline='#fff',width=6); m.text(min(X,m.W-330),Y-66,s.name.replace(' gate',' gate'),46,'SemiBold','#8f2a17','#fbf8ef',8,px=True,force=False)
j=g.union_all().centroid; m.text(j.x-250,j.y+60,'Jallo Forest',84,'Bold','#143a22','#f4f1e1',12); m.text(j.x-250,j.y-60,'already public: plant native trees in the gaps',48,'Medium','#143a22','#f4f1e1',8)
for s in b.itertuples():
    a=shapely.maximum_inscribed_circle(s.geometry).coords[0]; m.text(*a,getattr(s,k),42 if s.acres>12 else 34,'Bold','#1a211c','#fdfbf0',6,force=False)
z0=rest[rest.res=='RT'].union_all().intersection(m.box); m.text(448950,492300+3000000,'Rest of Rakh Tehra: later',46,'Medium','#5b5a4c','#f6f4ea',7,force=False)
m.scale(50,m.H-110,.5,42); m.north(m.W-80,m.H-100,86); top=340; P=Image.new('RGB',(m.W,m.H+top+170),'#fbf8ef'); P.paste(m.p,(0,top)); d=ImageDraw.Draw(P)
d.text((60,40),'The first 300 acres',font=F('Bold',136),fill='#163c25'); d.text((64,212),f'Start with the park, then lease 18 plots ({ac:,.0f} acres) beside it from owners who want to join',font=F('Regular',60),fill='#33443a')
x=60; y=top+m.H+36
for c_ in(1,2,3,4,5,7):
    d.rounded_rectangle((x,y,x+60,y+40),6,fill=HC[c_],outline='#6d6a5d',width=2); d.text((x+76,y+20),HN[c_],font=F('Medium',42),fill='#22302a',anchor='lm'); x+=F('Medium',42).getlength(HN[c_])+118
d.line((x,y+20,x+64,y+20),fill='#c8452c',width=11); d.text((x+80,y+20),'First block',font=F('Medium',42),fill='#22302a',anchor='lm'); d.text((60,P.height-36),CR,font=F('Regular',30),fill='#66695f',anchor='lm')
P.save('jl/out/6_first_300_acres.jpg',quality=88); P.resize((1500,int(1500*P.height/P.width)),Image.LANCZOS).save('jl/tmp/first.png'); print(P.size)
