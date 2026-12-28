"""Cartographic engine: true-scale sheets, consistent zoning palette, collar, grid, legend, labels. Units: mm on paper, m on ground."""
import geopandas as gpd,numpy as np,shapely,json,rasterio,textwrap
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.patches import Rectangle,Polygon as MP,FancyArrowPatch
from matplotlib.lines import Line2D
from shapely.geometry import box,Point
plt.rcParams.update({'font.family':'Inter','pdf.fonttype':42,'svg.fonttype':'none','hatch.linewidth':.35,'axes.linewidth':.5})
INK='#22282b'; SER='Caladea'; MM=1/25.4; AC=4046.8564224
COL={1:'#8fbdd8',2:'#efe2bd',3:'#3d7ea6',4:'#5b9cc0',5:'#a9b86a',6:'#4fb3ad',7:'#4d7a4f',8:'#cbd6a0',10:'#e6dca6',11:'#c8a27a',12:'#a8694f',13:'#93c08a',14:'#b9cf6e',15:'#6d4a8c',16:'#7cc0b4',20:'#c9c2ba',21:'#d2785f',22:'#eab48f',23:'#b8475a',24:'#8b78ae',25:'#988a9f',26:'#6d8dba',27:'#b09a8c',28:'#a9cc9c',29:'#f3efd9',30:'#e3e8cb',31:'#3f4448',32:'#8a7f63'}
SH={1:'Main river channel (fish habitat)',2:'Sandbanks, protected nesting islands',3:'Oxbow lakes, abandoned channels',4:'Permanent freshwater wetland',5:'Reedbed',6:'Seasonal amphibian breeding pools',7:'Native riverine forest',8:'Seasonal floodplain grassland',10:'Conservation agriculture (agreement)',11:'Ecological restoration area',12:'Heritage landscape',13:'Floodable public park',14:'Low-impact recreation',15:'Scientific research station',16:'Treatment and polishing wetland',20:'Existing settlement, improve in place',21:'Compact mixed-use district',22:'Affordable housing',23:'Commercial and employment',24:'Technology and research',25:'Industrial, consolidated and serviced',26:'Health, education, institutions',27:'Committed / under construction',28:'Urban green corridor',29:'Protected agriculture',30:'Flood-fringe agriculture, no building',31:'Wastewater treatment works',32:'Landfill closure and remediation'}
o='out/ravi_plan.gpkg'; rd=lambda f,l=None:gpd.read_file(f,layer=l) if l else gpd.read_file(f)
class D: pass

d=D(); d.Q=rd(o,'landuse_zones'); d.PK=rd(o,'park_boundary'); d.EL=rd(o,'engineering_lines'); d.EP=rd(o,'engineering_points'); d.EA=rd(o,'engineering_areas'); d.OV=rd(o,'conservation_overlays'); d.TL=rd(o,'transport_lines'); d.GT=rd(o,'park_gateways'); d.UD=rd(o,'urban_district_frames'); d.XS=rd(o,'cross_section_lines')
d.RU=rd('data/georef/ruda.gpkg','authority_boundary'); d.O1=rd('data/georef/ruda.gpkg','official_channel_phase1'); d.OF=rd('data/georef/ruda.gpkg','official_channel_full'); d.RD=rd('data/base.gpkg','roads_main'); d.SG=rd('data/base.gpkg','seg_ruda'); d.EN=rd('data/base.gpkg','flood_envelope_2025_jrc'); d.DR=rd('data/baseline.gpkg','drains'); d.RO=rd('data/baseline.gpkg','river_osm'); d.FO=rd('data/baseline.gpkg','forest_wetland'); d.RV=rd('data/river2026.gpkg'); d.FO=d.FO[d.FO['class'].isin(['forest','wood'])&d.FO.geom_type.str.contains('Poly')]; d.OG=rd('data/georef/ruda.gpkg','official_landuse_generalised')
d.AN=json.load(open('out/analysis.json')); acres={int(c):a for c,a in zip(d.Q.code,d.Q.acres)}
HOLL=shapely.union_all([shapely.Polygon(g.exterior) for g in getattr(d.PK.geometry[0],'geoms',[d.PK.geometry[0]])])
halo=lambda w=1.6,c='white':[pe.withStroke(linewidth=w,foreground=c)]
PF={'16':1.2,'08':1.28,'14':1.3,'MP':1.15}
class Sheet:
    def __init__(s,no,title,scale,centre,W=841,H=594,panel=172,sub=''):
        s.no,s.W,s.H,s.p,s.scale=no,W,H,panel,scale; s.k=W/841; s.pf=PF.get(no,1.35)
        s.f=plt.figure(figsize=(W*MM,H*MM),facecolor='white'); m=12*s.k; s.m=m; s.mw=W-2*m-panel-5*s.k; s.mh=H-2*m
        s.ax=s.f.add_axes([m/W,m/H,s.mw/W,s.mh/H]); w,h=s.mw/1000*scale,s.mh/1000*scale; s.ext=(centre[0]-w/2,centre[0]+w/2,centre[1]-h/2,centre[1]+h/2)
        s.ax.set_xlim(s.ext[:2]); s.ax.set_ylim(s.ext[2:]); s.ax.set_xticks([]); s.ax.set_yticks([]); s.ax.set_facecolor('#f7f5ee'); s.ax.set_xlabel(''); [q.set_edgecolor(INK) or q.set_linewidth(.9) or q.set_zorder(60) for q in s.ax.spines.values()]
        s.box=box(s.ext[0],s.ext[2],s.ext[1],s.ext[3]); s.L=s.f.add_axes([(W-m-panel)/W,m/H,panel/W,s.mh/H]); s.L.set_xlim(0,panel); s.L.set_ylim(0,s.mh); s.L.axis('off'); s.L.add_patch(Rectangle((0,0),panel,s.mh,fill=False,ec=INK,lw=.9)); s.y=s.mh
        s.head(title,sub)
    def fs(s,p): return p*s.k**.75
    def head(s,title,sub):
        L=s.L; k=s.k; x=7*k; L.text(x,s.y-7*k,'RAVI ALTERNATIVE MASTER PLAN',fontsize=s.fs(9),weight='semibold',color=INK,va='top'); L.text(x,s.y-12.5*k,'Lahore and Sheikhupura Districts, Punjab, Pakistan',fontsize=s.fs(7.5),color='#555',va='top')
        L.plot([x,s.p-x],[s.y-18*k]*2,color=INK,lw=.5); t='\n'.join(textwrap.wrap(title,34)); L.text(x,s.y-22*k,t,fontsize=s.fs(15),weight='semibold',color=INK,va='top',linespacing=1.12); n=t.count('\n')+1; s.y-=(24+6.6*n)*k
        if sub: s.para(sub,8)
        s.foot0=46*k
    def para(s,t,size=7.6,w=None,color='#333',gap=3,weight=None):
        size=size*s.pf; w=w or int((s.p-14*s.k)/(size*s.k**.75*.353*.525)); u='\n'.join(sum([textwrap.wrap(q,w) or [''] for q in t.split('\n')],[])); n=u.count('\n')+1; s.L.text(7*s.k,s.y,u,fontsize=s.fs(size),color=color,va='top',linespacing=1.32,weight=weight); s.y-=n*size*.353*1.6*s.k**.75+gap*s.k
    def h(s,t): s.y-=1.5*s.k; s.L.text(7*s.k,s.y,t,fontsize=s.fs(8.8*s.pf),weight='semibold',color=INK,va='top'); s.y-=5.6*s.k*s.pf
    def leg(s,items,right=None):
        k=s.k; stp=5.0*k*s.pf; f=7.5*s.pf
        for it in items:
            kind,st,lab=it[:3]; y=s.y-1.6*k; x0=7*k; x1=18*k
            if kind=='p': s.L.add_patch(Rectangle((x0,y-1.7*k),x1-x0,3.5*k,**{**dict(ec='#666',lw=.3),**st}))
            elif kind=='l': 
                for q in (st if isinstance(st,list) else [st]): s.L.plot([x0,x1],[y,y],**{**dict(solid_capstyle='butt',dash_capstyle='butt'),**q})
            else: s.L.plot([(x0+x1)/2],[y],ls='',**st)
            s.L.text(21*k,y,lab,fontsize=s.fs(f),va='center',color=INK)
            if len(it)>3: s.L.text(s.p-7*k,y,it[3],fontsize=s.fs(f),va='center',ha='right',color=INK)
            s.y-=stp
        s.y-=1.6*k
    def zones(s,codes,ac=True): s.leg([('p',dict(fc=COL[c],**(dict(hatch='////',ec='#6b5a50') if c==27 else {})),SH[c])+((f'{acres[c]:,.0f}',) if ac else ()) for c in codes])
    def collar(s,sources,crs=True):
        k=s.k; L=s.L; p=s.p; y=s.foot0; mm=lambda km:km*1e6/s.scale; unit=next(u for u in(10,5,4,2,1) if mm(u)<=62*k); x=7*k; b=mm(unit)/4
        for i in range(4): L.add_patch(Rectangle((x+i*b,y-6*k),b,1.7*k,fc=INK if i%2==0 else 'white',ec=INK,lw=.5))
        for i in(0,2,4): L.text(x+i*b,y-3.3*k,f'{unit*i/4:g}'+(' km' if i==4 else ''),fontsize=s.fs(7),ha='center',va='bottom',color=INK)
        L.text(x,y-8.6*k,f'1:{s.scale:,} at '+{841:'A1',1189:'A0'}[s.W]+'.  Grid: UTM Zone 43N, WGS 84 (EPSG:32643), km',fontsize=s.fs(6.8),va='top',color=INK)
        nx=p-13*k; L.add_patch(MP([(nx,y+2*k),(nx-2.7*k,y-8*k),(nx,y-5.8*k)],fc=INK,ec=INK,lw=.4)); L.add_patch(MP([(nx,y+2*k),(nx+2.7*k,y-8*k),(nx,y-5.8*k)],fc='white',ec=INK,lw=.5)); L.text(nx,y+2.6*k,'N',fontsize=s.fs(9),weight='semibold',ha='center',va='bottom')
        w=int((p-14*k)/(6*s.k**.75*.353*.5)); L.text(x,y-14*k,'\n'.join(textwrap.wrap('Sources: '+sources+' Conceptual planning study, not an official document. No hydraulic safety or flood capacity is claimed; modelling is required before design.',w)),fontsize=s.fs(6),va='top',color='#444',linespacing=1.3)
        L.plot([0,p],[9.5*k]*2,color=INK,lw=.6); L.text(x,4.7*k,'December 2026',fontsize=s.fs(7.5),va='center'); L.text(p-7*k,4.7*k,f'SHEET {s.no}'.replace('SHEET MP','A0 MASTER PLAN'),fontsize=s.fs(11),weight='semibold',ha='right',va='center')
    def grid(s,step=5000):
        x0,x1,y0,y1=s.ext; k=s.k
        for x in [q for q in np.arange(np.ceil(x0/step)*step,x1,step) if s.g(14)<q-x0 and s.g(14)<x1-q]: s.ax.plot([x,x],[y0,y1],color='#4a5a60',lw=.25,alpha=.45,zorder=40); [s.ax.text(x+s.g(1),y,f'{x/1000:.0f}E',fontsize=s.fs(6),color='#33424a',va=v,zorder=61,path_effects=halo(1.3)) for y,v in((y0+s.g(1.2),'bottom'),(y1-s.g(1.2),'top'))]
        for y in [q for q in np.arange(np.ceil(y0/step)*step,y1,step) if s.g(9)<q-y0 and s.g(9)<y1-q]: s.ax.plot([x0,x1],[y,y],color='#4a5a60',lw=.25,alpha=.45,zorder=40); [s.ax.text(x,y+s.g(.8),f'{y/1000:.0f}N',fontsize=s.fs(6),color='#33424a',ha=a,va='bottom',zorder=61,path_effects=halo(1.3)) for x,a in((x0+s.g(1.2),'left'),(x1-s.g(1.2),'right'))]
    def g(s,mm): return mm*s.k/1000*s.scale
    def clip(s,g): return shapely.clip_by_rect(g,s.ext[0]-50,s.ext[2]-50,s.ext[1]+50,s.ext[3]+50)
    def draw(s,df,**k):
        from matplotlib.collections import PathCollection,LineCollection
        from matplotlib.path import Path
        g=np.asarray(df.geometry.values); g=g[shapely.intersects(g,s.box)]
        if not len(g): return
        g=shapely.get_parts(g); g=np.r_[shapely.get_parts(g)]; dim=shapely.get_dimensions(g); col=k.pop('color',None); z=k.pop('zorder',1); al=k.pop('alpha',None); lw=k.pop('lw',.8); ls=k.pop('ls','-'); ra=k.pop('rasterized',False); fc=k.pop('fc',col); ec=k.pop('ec',col); ha=k.pop('hatch',None); assert not k,k
        P=shapely.get_parts(s.clip(g[dim==2])); P=P[(shapely.get_dimensions(P)==2)]
        if len(P):
            P=shapely.orient_polygons(P); V=[];K=[]
            for p in P:
                for r in shapely.get_rings(p): q=shapely.get_coordinates(r); V.append(q); m=np.full(len(q),Path.LINETO); m[0]=Path.MOVETO; m[-1]=Path.CLOSEPOLY; K.append(m)
            C=PathCollection([Path(np.vstack(V),np.concatenate(K))],facecolors=fc if fc is not None else 'none',edgecolors=ec if ec is not None else 'none',linewidths=lw,linestyles=[ls],alpha=al,hatch=ha,zorder=z,transform=s.ax.transData); s.ax.add_collection(C,autolim=False)
        Ls=shapely.get_parts(shapely.line_merge(shapely.multilinestrings(g[dim==1]))) if (dim==1).any() else []
        if len(Ls): C=LineCollection([shapely.get_coordinates(q) for q in Ls],colors=col if col is not None else ec,linewidths=lw,linestyles=[ls],alpha=al,zorder=z,rasterized=ra); s.ax.add_collection(C,autolim=False)
    def image(s,tag='20261117',tint=.62,grey=True,alpha=1):
        with rasterio.open(f'data/raster/s2_{tag}.tif') as r:
            w=rasterio.windows.from_bounds(s.ext[0],s.ext[2],s.ext[1],s.ext[3],r.transform); n=min(1,3800/w.width); a=r.read([1,2,3],window=w,out_shape=(3,int(w.height*n),int(w.width*n)),boundless=True,fill_value=0,resampling=rasterio.enums.Resampling.average).astype(float)
        a=np.dstack([np.clip((q-np.percentile(q[q>0],1))/(np.percentile(q[q>0],99)-np.percentile(q[q>0],1)),0,1)**.75 for q in a])
        if grey: v=a.mean(2)[...,None]; a=v*.8+a*.2
        a=1-(1-a)*(1-tint); s.ax.imshow(np.clip(a,0,1),extent=[s.ext[0],s.ext[1],s.ext[2],s.ext[3]],zorder=0,interpolation='none',alpha=alpha,aspect='auto')
    def raster(s,arr,cmap,vmin,vmax,z=1,alpha=1,mask=None):
        a=np.ma.masked_where(mask,arr) if mask is not None else arr; s.ax.imshow(a,extent=[405000,460000,3468000,3516000],cmap=cmap,vmin=vmin,vmax=vmax,zorder=z,alpha=alpha,interpolation='none',aspect='auto')
        s.ax.set_xlim(s.ext[:2]); s.ax.set_ylim(s.ext[2:])
    def zonefill(s,codes,z=5,alpha=1,lw=.18):
        q=d.Q[d.Q.code.isin(codes)]
        for c,g in zip(q.code,q.geometry):
            s.draw(gpd.GeoDataFrame(geometry=[g],crs=32643),fc=COL[c],ec='#5d6a5a' if c<20 else '#8b8078',lw=lw*s.k,zorder=z,alpha=alpha,**(dict(hatch='////') if c==27 else {}))
    def roads(s,z=20,w=1,tert=False,mut=False,street=False):
        k=s.k*w; r=d.RD[d.RD.intersects(s.box)]; c=lambda n:r[r['class']==n]
        if street: q=d.SG[d.SG['class'].isin(['residential','living_street','unclassified','tertiary'])]; s.draw(q,color='#8c8580',lw=.16*k,zorder=z-2,rasterized=True)
        elif tert: s.draw(d.SG[d.SG['class']=='tertiary'],color='#9c958f',lw=.3*k,zorder=z-2)
        for n,a,b,col in [('secondary',.75,.45,'#fff'),('primary',1.05,.68,'#fdf6e3'),('trunk',1.5,1.02,'#f3d9a4'),('motorway',1.7,1.15,'#d98c5f')]:
            q=c(n)
            if len(q): s.draw(q,color='#6e6761',lw=a*k,zorder=z); s.draw(q,color='#efeae4' if mut else col,lw=b*k,zorder=z+1)
        q=r[r.subtype=='rail']
        if len(q): s.draw(q,color=INK,lw=.75*k,zorder=z+2); s.draw(q,color='white',lw=.42*k,ls=(0,(6,6)),zorder=z+3)
    def drains(s,z=12,c='#5f7f95',w=.55): s.draw(d.DR,color=c,lw=w*s.k,zorder=z)
    def riverbase(s,z=8,c='#8fbdd8'): s.zonefill([1],z=z); q=d.RO[d.RO.geom_type!='LineString']; q=gpd.GeoDataFrame(geometry=[q.union_all().difference(HOLL)],crs=32643); s.draw(q,color=c,lw=0,zorder=z-1)
    def ruda(s,z=30,lw=1.5): s.draw(d.RU.assign(geometry=d.RU.boundary),color='white',lw=(lw+1.1)*s.k,zorder=z,alpha=.8); s.draw(d.RU.assign(geometry=d.RU.boundary),color='#7a1f2b',lw=lw*s.k,ls=(0,(9,2.2,1.5,2.2)),zorder=z+1)
    def park(s,z=32,lw=1.7,core=False):
        b=d.PK.iloc[[0]].copy(); b['geometry']=[shapely.union_all([shapely.Polygon(g.exterior) for g in getattr(b.geometry.iloc[0],'geoms',[b.geometry.iloc[0]])]).boundary]; s.draw(b,color='white',lw=(lw+1.2)*s.k,zorder=z,alpha=.85); s.draw(b,color='#1f5a36',lw=lw*s.k,zorder=z+1)
    def lab(s,x,y,t,size=7.5,to=None,ha='center',va='center',c=INK,w='medium',st='normal',fam=None,rot=0,hw=1.7,z=55):
        size*=1.18; x,y=x*1000,3400000+y*1000
        if not(s.ext[0]<x<s.ext[1] and s.ext[2]<y<s.ext[3]): return
        if to: tx,ty=to[0]*1000,3400000+to[1]*1000; s.ax.plot([tx,x],[ty,y],color=INK,lw=.75*s.k,zorder=z-1,path_effects=halo(1.7)); s.ax.plot([tx],[ty],'o',ms=2.8*s.k,color=INK,mec='white',mew=.4,zorder=z)
        s.ax.text(x,y,t,fontsize=s.fs(size),ha=ha,va=va,color=c,weight=w,style=st,family=fam or 'Inter',rotation=rot,zorder=z,path_effects=halo(hw),linespacing=1.1,clip_on=True,rotation_mode='anchor')
    def water(s,x,y,t,size=9,rot=0): s.lab(x,y,t,size,c='#1f567d',st='italic',fam=SER,w='normal',rot=rot)
    def index(s):
        top=s.y-2*s.k; h=min(top-s.foot0-14*s.k,150*s.k); 
        if h<52*s.k: return
        y0=s.foot0+8*s.k; wmm=(s.p-14*s.k); a=s.f.add_axes([(s.W-s.m-s.p+7*s.k)/s.W,(s.m+y0)/s.H,wmm/s.W,h/s.H]); a.set_facecolor('#f7f5ee'); H=62000; W=H*wmm/h
        if W<52000: W=52000; H=W*h/wmm
        a.set_xlim(431500-W/2,431500+W/2); a.set_ylim(3493200-H/2,3493200+H/2); a.set_xticks([]); a.set_yticks([]); v=box(431500-W/2,3493200-H/2,431500+W/2,3493200+H/2)
        gpd.GeoSeries([HOLL]).plot(ax=a,aspect=None,color='#b9cdb0'); gpd.GeoSeries([d.RU.union_all().boundary]).plot(ax=a,aspect=None,color='#7a1f2b',lw=.8*s.k); q=d.RD[(d.RD['class']=='motorway')&d.RD.intersects(v)]; q.plot(ax=a,aspect=None,color='#b9a99a',lw=.6*s.k); d.RV.plot(ax=a,aspect=None,color='#2f7fb5',lw=1.1*s.k)
        for n,cx,cy in [('11',441900,3504800),('12',431300,3494700),('13',420100,3481400)]:
            on=n==s.no; a.add_patch(Rectangle((cx-9600,cy-8550),19200,17100,fill=on,fc=(.85,.35,.2,.18),ec='#b3261e' if on else INK,lw=1.4 if on else .7)); a.text(cx-9200,cy+8150,n,fontsize=s.fs(9),weight='semibold',va='top',color='#b3261e' if on else INK)
        a.text(441500,3488500,'Lahore',fontsize=s.fs(9),weight='semibold',color='#444'); [q.set_linewidth(.5) for q in a.spines.values()]
        s.L.text(7*s.k,y0+h+1.5*s.k,'Index to the 1:30,000 reach sheets',fontsize=s.fs(8.8*s.pf),weight='semibold',color=INK,va='bottom'); a.set_xlabel(''); a.set_ylabel('')
    def save(s,name):
        s.ax.set_xlabel(''); s.ax.set_ylabel(''); s.index()
        s.f.savefig(f'out/{name}.pdf',dpi=300); s.f.savefig(f'out/{name}.png',dpi=150); plt.close(s.f)
# gazetteer: independently verified coordinates (Overture/OSM features), km E, N-3400
def ll(lon,lat): p=gpd.GeoSeries([Point(lon,lat)],crs=4326).to_crs(32643).iloc[0]; return p.x/1000,p.y/1000-3400
PL={'Ravi Syphon':ll(74.4685,31.7217),'Babakwal':ll(74.3592,31.6977),'Dandian':ll(74.3440,31.6833),"Jahangir's Tomb":(433.909,98.813),"Asif Khan's Tomb":(433.372,98.811),'Akbari Sarai':(433.583,98.807),"Kamran's Baradari":(432.999,97.063),'Mehmood Booti':ll(74.3950,31.6049),'Shahdara Bagh':ll(74.3050,31.6285),'Chung':ll(74.1743,31.4326),'Mohlanwal':ll(74.1406,31.4082),'Maraka':ll(74.1554,31.3836),'Dhana':ll(74.1421,31.4562),'Purani Bheni':ll(74.1169,31.4502)}
