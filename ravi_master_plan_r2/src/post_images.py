"""Six 16:9 images for a web article and a thread. Same data and colours as the atlas."""
import types; from atlas_cmp import *
import matplotlib.pyplot as plt
O='r2/post/images/'; W,H=406.4,228.6; BG='#fbfaf6'; CR='Data: OpenStreetMap contributors via Overture Maps; Copernicus Sentinel; RUDA zoning plan, July 2024. Independent study.'
def page(title,sub='',cr=None):
    f=plt.figure(figsize=(16,9),facecolor=BG); p=types.SimpleNamespace(no='',W=W,H=H,k=.8,pf=1,f=f,m=10); t=lambda x,y,s,z,**k:f.text(x/W,y/H,s,fontsize=z,color=k.pop('c',INK),va=k.pop('va','top'),**k); p.t=t
    t(12,H-10,title,31,weight='semibold'); sub and t(12,H-26,sub,18.5,c='#444'); t(12,5.5,cr or CR,10.5,c='#666',va='bottom'); return p
def key(p,x,y,it,dy=11,z=18):
    for c,l in it: p.f.add_artist(plt.Rectangle((x/W,(y-5.5)/H),8/W,5.5/H,transform=p.f.transFigure,fc=c,ec='#666',lw=.6)); p.t(x+11,y-2.75,l,z,va='center'); y-=dy
def save(p,n): p.f.savefig(O+n+'.png',dpi=150,facecolor=BG); plt.close(p.f); im=__import__('PIL.Image',fromlist=['x']).open(O+n+'.png').convert('RGB'); im.save(O+n+'.jpg',quality=90); os.remove(O+n+'.png')
import os
def plan():
    p=page('What if Lahore planned around the river?','A thought experiment on 100,000 acres of the Ravi'); q=Sub(p,150,13,246,180,250000,(434000,3493500)); q.image(grey=True,tint=.78); q.zonefill([20,27,29,30,36],z=4,lw=0); q.draw(d.PK.iloc[[0]],color='#7fb069',lw=0,zorder=6); q.zonefill([1,3,4],z=8,lw=0)
    N=d.Q[d.Q.code.isin(NEWU)]; q.draw(N,color='#c4513f',lw=0,zorder=7); q.riverbase(z=9); q.ruda(lw=1.6); t=d.TR[d.TR.decision=='commit in stages']; q.draw(t,color='#222',lw=2.2,zorder=40)
    q.lab(439.5,91,'LAHORE',22,w='semibold'); q.bar(5)
    key(p,12,180,[('#c4513f','Five new towns'),('#7fb069','Ravi National Park'),('#f3efd9','Farmland that stays'),('#c9c2ba','Places already built')],13,20); p.t(12,112,f"{r100(SCN['F']['dwellings'])} homes",27,weight='semibold'); p.t(12,99,'on 18,400 acres',19,c='#444'); p.t(12,80,'33,000 acres',27,weight='semibold'); p.t(12,67,'of park, along 55 km of river',19,c='#444'); p.t(12,42,'Black lines: new rapid transit.\nDashed line: RUDA boundary.',15,c='#444',linespacing=1.4); save(p,'1_the_plan')
def flood():
    p=page('New building where river water has been recorded','Satellite record, 1980s to 2025. Red is zoned for building and has been wet.','Data: Copernicus Sentinel; EC JRC Global Surface Water; OpenStreetMap contributors via Overture Maps; RUDA zoning plan, July 2024. Independent study.'); f=FLD
    for i,(t,M,a_) in enumerate((('RUDA zoning, 2024',NA,SCN['A']),('Thought experiment',NF,SCN['F']))):
        q=Sub(p,12+i*196,13,186,160,300000,(432000,3493500)); q.image(grey=True,tint=.82); lo=M.reshape(2400,2,2750,2).mean((1,3))>.5; a=np.full((2400,2750),np.nan); a[f['screening']]=1; a[lo]=2; a[lo&f['screening']]=3; q.raster(a,ListedColormap(['#8dbbd6','#d6cabd','#b3200f']),.5,3.5,z=3); q.ruda(lw=1.3); q.bar(5); p.t(12+i*196,186,t,22,weight='semibold'); p.t(198+i*196,186,f"{r100(a_['in_screening_flood'])} acres in red",22,ha='right',weight='semibold',c='#b3200f' if i==0 else INK)
    save(p,'2_flood_land')
def farm():
    p=page('Crop land each plan would build on','Read from satellite vegetation in three seasons'); v=[SCN['A']['crop_ac'],SCN['F']['crop_ac']]
    for i,(n,x,c) in enumerate(zip(('RUDA zoning, 2024','Thought experiment'),v,('#a83a58','#3d7ea6'))):
        y=140-i*62; p.t(12,y+16,n,23); p.f.add_artist(plt.Rectangle((12/W,(y-22)/H),300*x/v[0]/W,24/H,transform=p.f.transFigure,fc=c,lw=0)); p.t(12+300*x/v[0]+5,y-10,r100(x)+' acres',28,va='center',weight='semibold')
    save(p,'4_farmland')
def score():
    p=page('Two plans for the same land','Both measured with one method. RUDA figures are my estimates from its zoning map.'); a,b=SCN['A'],SCN['F']; z=J['base']; k=lambda v:f'PKR {v/1e3:,.0f} bn'
    R=[('Homes',r100(a['dwellings']),r100(b['dwellings']),0),('New building on recorded river water',r100(a['in_screening_flood'])+' ac','0 ac',1),('Crop land built on',r100(a['crop_ac'])+' ac',r100(b['crop_ac'])+' ac',1),('People living on the building land today',r100(a['residents_now']),r100(b['residents_now']),1),('Public money needed, present value',k(-z['A'][0]['npv']),k(-z['F'][0]['npv']),1),('Social benefit for each rupee of cost',f"{z['A'][1]['bcr']:.2f}",f"{z['F'][1]['bcr']:.2f}",None)]
    p.t(285,184,'RUDA zoning',21,ha='right',weight='semibold'); p.t(394,184,'Thought experiment',21,ha='right',weight='semibold'); y=164
    for l,x,w,g in R:
        p.f.add_artist(plt.Line2D([12/W,394/W],[(y+6)/H]*2,color='#ccc',lw=1)); p.t(12,y-6,l,21,va='center'); p.t(285,y-6,x,24,ha='right',va='center',weight='bold' if g==0 else 'normal'); p.t(394,y-6,w,24,ha='right',va='center',weight='bold' if g==1 else 'normal'); y-=23.5
    p.t(12,20,'Bold marks the stronger result. The last row is a tie within the margin of error.',14,c='#444'); save(p,'5_scorecard')
def river():
    p=page('This stretch of the Ravi has moved over a kilometre','Low-water channel below Babu Sabu, 1989 to 2026','Data: Landsat, courtesy of USGS; Copernicus Sentinel-2; OpenStreetMap contributors via Overture Maps. Independent study.'); q=Sub(p,12,13,270,162,75000,(420500,3484000)); q.image(grey=True,tint=.8); y=sorted(RH.year.unique()); cs=dict(zip(y,['#e0a33a','#c9703a','#a8456a','#5a5fae','#123f73']))
    ks=RH.kind.unique(); wk=[x for x in ks if 'chan' in x or 'water' in x][:1] or ks[:1]
    for i in y: q.draw(RH[(RH.year==i)&RH.kind.isin(wk)],color=cs[i],lw=0,zorder=5+y.index(i),alpha=.8)
    q.bar(2); key(p,292,165,[(cs[i],str(i)) for i in y],14,22); p.t(292,86,'Buildings and fixed lakes\nplaced here would need\npermanent defence.',19,linespacing=1.45,c='#444'); save(p,'3_moving_river')
def nbh():
    im=__import__('PIL.Image',fromlist=['x']); im.MAX_IMAGE_PIXELS=None; a=im.open('r2/final/maps_jpg/sheet_25B.jpg').convert('RGB'); w,h=a.size; a=a.crop((int(w*.06),int(h*.065),int(w*.765),int(h*.925))); p=page('A neighbourhood of 4,960 homes on 95 acres','Kala Khatai, drawn on a real parcel. Six floors at most.','Context: OpenStreetMap contributors and building footprints via Overture Maps. Layout is an illustration.'); hh=178; ww=hh*a.width/a.height; ax=p.f.add_axes([12/W,13/H,ww/W,hh/H]); ax.imshow(np.asarray(a)); ax.axis('off'); key(p,ww+20,178,[('#d98c69','Courtyard flats'),('#ecc3a0','Row houses'),('#a8412f','Flats over shops'),('#c9a227','Schools'),('#a9cc9c','Parks')],13,20); p.t(ww+20,100,'1.8 m² of local park a\nperson. That is low, and\nit needs fixing.',19,linespacing=1.45,c='#444'); save(p,'6_neighbourhood')
print(RH.kind.unique()); [f() for f in (plan,flood,river,farm,score,nbh)]
