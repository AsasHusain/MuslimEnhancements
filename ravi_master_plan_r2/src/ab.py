"""Shared parts of the atlas: data, sub-maps, base layers, labels, number formats."""
import sys; sys.path.insert(0,'r2/src'); from carto import *; import pandas as pd,yaml; from matplotlib.colors import ListedColormap,BoundaryNorm,LinearSegmentedColormap as LSC
P='r2/data/processed/'; J=json.load(open(P+'finance.json')); AX=json.load(open(P+'access.json')); SCN=json.load(open(P+'scenarios.json')); V=json.load(open(P+'models.json')); HY=json.load(open(P+'hydraulics.json')); EXP=json.load(open(P+'exposed.json')); TK=pd.read_csv(P+'transit_rank.csv'); HB=pd.read_csv(P+'habitat.csv'); NBH=pd.read_csv(P+'neighbourhoods.csv'); LA=dict(zip(d.Q.code,d.Q.acres)); A=lambda *c:sum(LA.get(q,0) for q in c); n0=lambda v:f'{v:,.0f}'; r100=lambda v:f'{round(v,-2):,.0f}'
FL=rd(G2,'flood_screening').set_index('id'); HS=rd(G2,'ruda_zoning_2024'); HR=rd(G2,'ruda_roads_2024'); HFc=rd(G2,'ruda_facilities_2024'); RH=rd(G2,'river_history'); NB=rd(G2,'neighbourhood_plans'); BR=rd(G2,'bridge_crossings'); GR=rd(G2,'growth_reserve'); CELL=rd(G2,'suitability_cells'); NM=dict(A='A  RUDA zoning, July 2024',B='B  Revision 1',C='C  17,500 acres',D='D  20,000 acres',E='E  25,000 acres',F='F  Optimised plan')
OSM='Overture Maps 2026-12-16 (OpenStreetMap contributors, ODbL). '; S2='Copernicus Sentinel-2. '; S1='Copernicus Sentinel-1. '; RDs='RUDA authority map (26 m RMS). '; H3='RUDA zoning plan HS-03, July 2024 (2.6 m grid residual). '; EI='RUDA EIA Phase I, 2021. '; JR='JRC Global Surface Water 1984-2021. '; DM='Copernicus GLO-30. '; WC='ESA WorldCover 2021. '; HRS='Meta HRSL population. '; MD='Revision 2 models, December 2026. '
FULL=(431600,3493700); NEWU=[21,22,33,23,24,25,34,26]; PARKZ=[1,2,3,4,5,6,7,8,11,12,13,14,15,10,16]; REST=[20,27,28,29,36,30,31,32]
class Sub(Sheet):
    def __init__(s,p,x,y,w,h,scale,centre,title=None):
        s.no,s.W,s.H,s.scale,s.k,s.pf,s.f,s.m=p.no,p.W,p.H,scale,p.k,p.pf,p.f,p.m; s.ax=p.f.add_axes([x/p.W,y/p.H,w/p.W,h/p.H]); a,b=w/1000*scale,h/1000*scale; s.ext=(centre[0]-a/2,centre[0]+a/2,centre[1]-b/2,centre[1]+b/2); s.ax.set_xlim(s.ext[:2]); s.ax.set_ylim(s.ext[2:]); s.ax.set_xticks([]); s.ax.set_yticks([]); s.ax.set_facecolor('#f7f5ee'); [q.set_linewidth(.7) or q.set_edgecolor(INK) or q.set_zorder(60) for q in s.ax.spines.values()]; s.box=box(s.ext[0],s.ext[2],s.ext[1],s.ext[3]); s.x,s.yy,s.w,s.h_=x,y,w,h
        if title: p.f.text(x/p.W,(y+h+2.2)/p.H,title,fontsize=10.5,weight='semibold',color=INK,va='bottom')
    def bar(s,km):
        u=km*1e6/s.scale/s.w; s.ax.add_patch(Rectangle((.03,.025),u,.009,transform=s.ax.transAxes,fc=INK,zorder=70)); s.ax.text(.03+u+.012,.029,f'{km*1000:g} m' if km<1 else f'{km:g} km',transform=s.ax.transAxes,fontsize=8,va='center',zorder=70,path_effects=halo(2))
def multi(no,title,sub='',scale='Scale bars on each map'): s=Sheet(no,title,75000,FULL,sub=sub); s.ax.set_visible(False); s.scaletext=scale; return s
def places(s,sz=7.5,only=None):
    for n,x,y,to,ha in [('Ravi Syphon',451.6,110.9,PL['Ravi Syphon'],'left'),('Babakwal',439.0,107.5,PL['Babakwal'],'left'),('Dandian',434.6,106.35,PL['Dandian'],'right'),("Tombs of Jahangir and Asif Khan",430.9,98.45,(433.65,98.81),'right'),("Kamran's Baradari",437.0,95.2,PL["Kamran's Baradari"],'left'),('Mehmood Booti',443.3,95.6,PL['Mehmood Booti'],'left'),('Babu Sabu',432.0,89.0,(429.95,89.6),'left'),('Chung',423.8,77.5,PL['Chung'],'left'),('Mohlanwal',421.2,74.6,PL['Mohlanwal'],'left'),('Dhana',414.6,82.6,PL['Dhana'],'right'),('Rakh Jhok forest',411.9,77.7,(417.2,79.4),'right'),('Hudiara Drain mouth',410.2,73.6,(414.44,75.08),'left')]: s.lab(x,y,n,sz,to=to,ha=ha)
    s.lab(439.5,91.2,'LAHORE',14,w='semibold',c='#3a3a3a'); s.lab(414.0,83.8,'Sharaqpur',sz); s.lab(432.0,103.9,'Ferozewala',sz)
    for n,x,y in [('M-2',424.35,103.0),('M-3',419.6,87.3),('M-11',436.6,103.0),('GT Road N-5',430.6,107.6),('Ring Road',440.4,96.8)]: s.lab(x,y,n,sz*.85,c='#7a3d1d',w='semibold')
    s.water(448.6,106.3,'River Ravi',10); s.water(424.3,86.7,'River Ravi',10,rot=48)
TNL={'T1':(424.6,107.6),'T2':(434.2,111.0),'T3':(442.6,114.6),'T4':(449.6,102.2),'T5':(418.2,93.4)}
def towns(s,sz=8.5,out=True):
    if out: s.draw(d.TN.assign(geometry=d.TN.boundary),color='white',lw=2.6*s.k,zorder=33); s.draw(d.TN.assign(geometry=d.TN.boundary),color='#8c2f23',lw=1.1*s.k,zorder=34)
    for i,n in zip(d.TN.id,d.TN.name): s.lab(*TNL[i],n,sz,w='semibold',c='#8c2f23')
def base(s,z=.7,tint=.72,img=True,tert=False): img and s.image(grey=True,tint=tint); s.roads(mut=True,w=z,tert=tert); s.drains(); s.riverbase()
def transit(s,z=36,full=True,lab=True):
    c=lambda q:d.TR[d.TR.decision==q]; q=c('existing'); s.draw(q,color='white',lw=3.6*s.k,zorder=z); s.draw(q,color='#2b2b2b',lw=2.2*s.k,zorder=z+1); 
    if full: q=c('safeguard, gate 2'); s.draw(q,color='#c98a3a',lw=1.5*s.k,ls=(0,(4,2.2)),zorder=z)
    q=c('commit in stages'); s.draw(q,color='white',lw=3.8*s.k,zorder=z+2); s.draw(q,color='#b3261e',lw=2.4*s.k,zorder=z+3)
    t=d.TS if full else d.TS[~d.TS.decision.str.contains('safe')]; t=t[t.within(s.box)]
    for dc,co in(('existing','#2b2b2b'),('commit in stages','#b3261e'),('safeguard, gate 2','#c98a3a')): u=t[t.decision==dc]; s.ax.plot(u.geometry.x,u.geometry.y,'o',ls='',ms=3.4*s.k,mfc='white',mec=co,mew=1.1,zorder=z+5)
TL_=[('l',dict(color='#2b2b2b',lw=2.2),'Orange Line and Metrobus, open'),('l',dict(color='#b3261e',lw=2.4),'Rapid transit, commit in stages'),('l',dict(color='#c98a3a',lw=1.5,ls=(0,(4,2.2))),'Safeguarded, decide at gate 2')]
LR=[('l',[dict(color='#6e6761',lw=1.7),dict(color='#d98c5f',lw=1.15)],'Motorway'),('l',[dict(color='#6e6761',lw=1.5),dict(color='#f3d9a4',lw=1)],'Trunk road'),('l',[dict(color='#6e6761',lw=1.1),dict(color='#fdf6e3',lw=.7)],'Primary, secondary road'),('l',[dict(color=INK,lw=.8),dict(color='white',lw=.45,ls=(0,(6,6)))],'Railway'),('l',dict(color='#5f7f95',lw=.8),'Drain or nullah')]
LRm=[('l',[dict(color='#6e6761',lw=1.7),dict(color='#efeae4',lw=1.15)],'Main road'),LR[3],LR[4]]
LB=[('l',dict(color='#7a1f2b',lw=1.5,ls=(0,(9,2.2,1.5,2.2))),'RUDA area of authority')]; LP=[('l',dict(color='#1f5a36',lw=1.8),'Ravi National Park, proposed')]; LT=[('l',dict(color='#8c2f23',lw=1.1),'Town in this plan')]
def works(s,z=36,lab=True,ring=True):
    e=d.EL; ex=e[e.status=='verified existing']; sb=e[e['type'].str.contains('setback')]; rb=e[e['type'].str.contains('ring')]; sc=e[e['type'].str.contains('channel')]; s.draw(ex,color='white',lw=3.4*s.k,zorder=z); s.draw(ex,color='#5b3a1a',lw=2.3*s.k,zorder=z+1); a=sb[sb.stage.str.contains('prio')]; b=sb[~sb.stage.str.contains('prio')]; s.draw(sb,color='white',lw=3*s.k,zorder=z); s.draw(a,color='#b3261e',lw=2*s.k,zorder=z+1); s.draw(b,color='#b3261e',lw=1.6*s.k,ls=(0,(4,2)),zorder=z+1); ring and s.draw(rb,color='#7d3c98',lw=1.3*s.k,zorder=z+1); a=sc[sc.stage.str.contains('prio')]; s.draw(sc,color='white',lw=2.8*s.k,zorder=z); s.draw(sc,color='#0f6fa8',lw=1.7*s.k,ls=(0,(3,1.4)),zorder=z+1)
    if lab:
        for r in e[~e['type'].str.contains('ring')].itertuples():
            p=r.geometry.interpolate({'EX-R1':.7,'SB-1':.55,'SC-1':.3,'EX-L3':.75,'SC-3':.6,'SB-3':.35}.get(r.id,.5),normalized=True); c={'e':'#5b3a1a','s':'#b3261e'}.get(r.type[0],'#0f6fa8') if 'channel' not in r.type else '#0f6fa8'; s.lab(p.x/1000+s.g(5)/1000,p.y/1000-3400+s.g(2)/1000,r.id,8,c=c,w='semibold',ha='left')
LW=[('l',dict(color='#5b3a1a',lw=2.3),'Embankment, built: keep'),('l',dict(color='#b3261e',lw=2),'Setback embankment, priority 1 and 2'),('l',dict(color='#b3261e',lw=1.6,ls=(0,(4,2))),'Setback embankment, conditional'),('l',dict(color='#7d3c98',lw=1.3),'Village ring bund'),('l',dict(color='#0f6fa8',lw=1.7,ls=(0,(3,1.4))),'Side channel')]
g20=lambda f:np.load(P+f); 
def flood(s,z=6,al=.55):
    for k,c in(('precautionary','#d6e6ef'),('screening','#8dbad3'),('confirmed','#2f76a6')): s.draw(FL.loc[[k]],color=c,lw=0,zorder=z,alpha=al)
LF=[('p',dict(fc='#2f76a6'),'Confirmed river water',n0(EXP['confirmed']['residents'])),('p',dict(fc='#8dbad3'),'Screening extent',''),('p',dict(fc='#d6e6ef'),'Precautionary extent','')]
def tab(s,rows,cols,size=7.2,bold0=True):
    k=s.k; f=s.fs(size*s.pf); st=4.6*k*s.pf
    for i,r in enumerate(rows):
        for x,t in zip(cols,r): s.L.text(7*k+x*k,s.y,t,fontsize=f,ha='left' if x==0 else 'right',va='top',weight='semibold' if i==0 and bold0 else None,color=INK)
        s.y-=st
        if i==0 and bold0: s.L.plot([7*k,s.p-7*k],[s.y+.9*k]*2,color='#888',lw=.5)
    s.y-=2*k
