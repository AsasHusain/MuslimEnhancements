import sys; sys.path.insert(0,'jl/src'); from base import *
from shapely.ops import polygonize,unary_union; from shapely.geometry import Polygon,box,LineString
from shapely import affinity
# reserve search areas (UTM 43N), drawn over the open land seen in Feb/May/Oct/Nov 2026 imagery
R={
'JF':('Jallo Forest',[(449000,3493205),(451060,3493535),(451250,3493530),(451300,3493330),(451420,3493310),(451640,3493120),(451800,3492990),(451990,3492800),(451700,3492790),(451400,3492810),(450960,3492835),(450810,3492775),(450305,3492780),(450295,3492895),(449480,3492765),(449485,3492670),(449260,3492640),(449240,3492520),(448790,3492540),(448830,3492600),(449000,3492620),(449065,3492760),(449060,3493000)]),
'RT':('Rakh Tirrah',[(448560,3492520),(448790,3492540),(449240,3492520),(449260,3492640),(449485,3492670),(449480,3492765),(450295,3492895),(450305,3492780),(450810,3492775),(450960,3492835),(451400,3492810),(451990,3492800),(452200,3492300),(452050,3491640),(451450,3491760),(451180,3491640),(450950,3491200),(450400,3491120),(449700,3490760),(449050,3490560),(448640,3490800),(448800,3491250),(448560,3491700)]),
'RD':('Rakh Dhuri',[(452860,3489560),(453300,3489520),(454150,3489120),(454560,3489040),(454540,3488760),(454330,3488720),(454250,3488200),(454560,3487800),(454520,3487380),(454000,3487520),(453450,3487480),(453000,3487300),(452930,3488300)]),
'LP':('Lila Pur',[(456020,3494330),(457650,3494640),(457800,3494560),(457900,3494050),(458060,3493760),(457990,3493500),(458060,3493000),(457300,3492760),(456750,3492900),(456350,3493250),(456100,3493750)]),
'MN':('Manhala Wetlands',[(456560,3489250),(456560,3489800),(456720,3490130),(456860,3490520),(457100,3490560),(457450,3490980),(457760,3490900),(457900,3490500),(457700,3490000),(457620,3489550),(457250,3489080),(456980,3489000)]),
'PD':('Padday Grove',[(459000,3491650),(459800,3491500),(460300,3491500),(460700,3491150),(460500,3490750),(460050,3490250),(459650,3490150),(459300,3490250),(458900,3490500),(458850,3491050)]),
'IC':('Ichogil Mouth',[(450950,3505900),(451250,3506850),(451680,3506580),(451950,3506700),(452200,3506450),(452600,3506330),(452700,3506060),(452850,3505650),(452690,3505500),(452300,3505500),(451800,3505300),(451400,3505350)]),
'WS':('Wasoyan Grassland',[(454860,3501750),(455050,3501960),(454980,3502200),(455200,3502270),(455700,3502350),(455820,3501900),(455900,3501300),(455950,3500950),(455400,3500900),(455050,3500950),(455250,3501180),(455080,3501300),(455040,3501560)]),
'HD':('Hudiara Cleaning Marsh',[(460050,3483480),(460700,3483650),(461230,3483800),(461480,3483250),(461580,3482740),(461400,3482300),(460700,3482380),(460180,3482420),(459900,3482850)]),
}
def snap(P,lines,ang):
    """edge follows the one-acre field grid (220 x 198 ft), except where it already follows a canal, stream or track"""
    o=P.centroid; Q=affinity.rotate(P,-ang,origin=o); x0,y0,x1,y1=Q.bounds; a,b_=67.06,60.35; I=np.arange(x0-a,x1+a,a); J=np.arange(y0-b_,y1+b_,b_); xx,yy=np.meshgrid(I,J); c=shapely.box(xx.ravel(),yy.ravel(),xx.ravel()+a,yy.ravel()+b_); c=c[shapely.contains(Q,shapely.centroid(c))]
    S=affinity.rotate(shapely.union_all(c),ang,origin=o); E=P.exterior.segmentize(20); pts=[Point(q) for q in E.coords]; L=shapely.union_all(lines) if len(lines) else None
    N=shapely.union_all([q.buffer(75) for q in pts if L is not None and L.distance(q)<28]); r=S.difference(N).union(P.intersection(N)).buffer(12).buffer(-24).buffer(12); r=max(shapely.get_parts(r),key=lambda g:g.area); return Polygon(r.exterior).simplify(2)
from shapely.geometry import Point
if __name__=='__main__':
    z=np.load('jl/data/s2.npz'); f=lambda d,k:z[f'{d}_{k}'].astype('f4')
    nd={d:(f(d,'B08')-f(d,'B04'))/(f(d,'B08')+f(d,'B04')+1) for d in('20260215','20260501','20261003','20261117')}
    mn=np.minimum.reduce(list(nd.values())); mx=np.maximum.reduce(list(nd.values())); mw=(f('20261003','B03')-f('20261003','B08'))/(f('20261003','B03')+f('20261003','B08')+1); mw2=(f('20260215','B03')-f('20260215','B08'))/(f('20260215','B03')+f('20260215','B08')+1)
    H,W=mn.shape; b=rd('building'); b=b[b.intersects(box(*B))]; b['a']=b.area; c=b.centroid; b['px'],b['py']=c.x,c.y
    from rasterio import features; from rasterio.transform import from_bounds as fb; T=fb(*B,W,H)
    bf=features.rasterize(((g,1) for g in b.geometry),(H,W),transform=T,dtype='u1')
    lc=np.full((H,W),2,'u1')                    # 2 crops both seasons
    dbl=(nd['20260215']>.5)&(nd['20261003']>.45); lc[~dbl]=3   # single season / fallow
    lc[mx<.33]=4                                 # bare
    lc[(mn>.36)&(nd['20260501']>.36)]=1          # trees / permanent green
    lc[(bf==1)]=5; lc[(mw>0)|(mw2>0)]=6
    np.savez_compressed('jl/data/lc.npz',lc=lc,mn=mn.astype('f2'),mx=mx.astype('f2'),may=nd['20260501'].astype('f2'),bf=bf)
    seg=rd('segment'); w=rd('water'); L=[g for g in list(seg.geometry)+list(w[w.geom_type.str.contains('Line')].geometry) if not g.is_empty]
    lt=shapely.STRtree(L); bt=shapely.STRtree(shapely.points(b.px,b.py)); rows=[]; OUTL=[]
    acre=4046.86
    for k,(nm,co) in R.items():
        P=Polygon(co).buffer(0); P=P if k=='JF' else snap(P,[L[i] for i in lt.query(P.buffer(60),'intersects')]+([OUTL[0]['geometry'].exterior] if k=='RT' else []),{'RT':-12,'RD':-2,'LP':0,'MN':0,'PD':-1,'IC':-2,'WS':-1,'HD':-6}[k]); OUTL.append(dict(res=k,geometry=P)); P=P.difference(OUTL[0]['geometry']) if k=='RT' else P; OUTL[-1]['geometry']=P; near=[L[i].intersection(P.buffer(5)) for i in lt.query(P,'intersects')]
        polys=[p for p in polygonize(unary_union([P.exterior]+near)) if p.representative_point().within(P)]
        # field-grid angle from the longest tracks
        an=[]
        for l in near:
            for g in getattr(l,'geoms',[l]):
                if g.geom_type=='LineString':
                    q=np.array(g.coords)[:,:2]; d=np.diff(q,axis=0); an+=[(np.degrees(np.arctan2(y,x))%90,np.hypot(x,y)) for x,y in d]
        an=np.array(an) if an else np.array([[0,1.]]); h,_=np.histogram(an[:,0],bins=18,range=(0,90),weights=an[:,1]); th=0 if k=='WS' else (h.argmax()+.5)*5
        out=[]
        for p in polys:
            if p.area/acre>38:   # split big blocks on the 25-acre square used in Punjab (1100 x 990 ft)
                o=P.centroid; q=affinity.rotate(p,-th,origin=o); x0,y0,x1,y1=q.bounds; nx=max(1,round((x1-x0)/335)); ny=max(1,round((y1-y0)/302)); dx,dy=(x1-x0)/nx,(y1-y0)/ny
                for i in range(nx):
                    for j in range(ny):
                        g=q.intersection(box(x0+i*dx,y0+j*dy,x0+(i+1)*dx,y0+(j+1)*dy))
                        out+=[affinity.rotate(s,th,origin=o) for s in getattr(g,'geoms',[g]) if s.area>0]
            else: out.append(p)
        # merge slivers under 5 acres into the neighbour with the longest shared edge
        ch=True
        while ch:
            ch=False; out.sort(key=lambda s:s.area)
            for i,s in enumerate(out):
                if s.area/acre<5 and len(out)>1:
                    e=[(s.boundary.intersection(o.boundary).length if o is not s else 0) for o in out]; j=int(np.argmax(e))
                    if e[j]>5: out[j]=out[j].union(s.buffer(.05)).buffer(0); out.pop(i); ch=True; break
        out=[s for s in out if s.area/acre>1]; out.sort(key=lambda s:(-round(s.centroid.y/300),s.centroid.x))
        for n,s in enumerate(out,1):
            m=features.geometry_mask([s],(H,W),T,invert=True); v=lc[m]; bi=[i for i in bt.query(s,'contains')]; ab=b.a.values[bi]
            r=dict(id=f'{k}-{n:02d}',res=k,name=nm,acres=s.area/acre,bld=len(bi),homes=int((ab>=40).sum()),built_ac=ab.sum()/acre)
            for c_,t in((1,'trees'),(2,'crop2'),(3,'crop1'),(4,'bare'),(5,'built'),(6,'water')): r[t]=round(100*(v==c_).mean(),1) if len(v) else 0
            r['geometry']=s; rows.append(r)
        print(k,nm,round(P.area/acre),'ac',len(out),'plots angle',th,'bld',sum(r['bld'] for r in rows if r['res']==k))
    g=gpd.GeoDataFrame(rows,crs=C); g.to_file('jl/gis/plots0.gpkg'); gpd.GeoDataFrame(OUTL,crs=C).to_file('jl/gis/outl.gpkg'); print(g.acres.describe().round(1).to_string()); print(g.groupby('res')[['trees','crop2','crop1','bare','built','water']].mean().round(1))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    im=np.dstack([np.clip(z[f'20260215_{k}']/m,0,1)**.75 for k,m in(('B04',2400),('B03',2200),('B02',2000))]); F,A=plt.subplots(3,3,figsize=(21,20))
    for a,k in zip(A.flat,R):
        q=g[g.res==k]; x0,y0,x1,y1=q.total_bounds; s=max(x1-x0,y1-y0)/2+250; cx,cy=(x0+x1)/2,(y0+y1)/2
        a.imshow(im,extent=(B[0],B[2],B[1],B[3])); q.boundary.plot(ax=a,color='yellow',lw=.9); bb=b[b.px.between(cx-s,cx+s)&b.py.between(cy-s,cy+s)]; a.plot(bb.px,bb.py,'r.',ms=.7)
        for r in q.itertuples(): p=r.geometry.representative_point(); a.text(p.x,p.y,r.id[3:],color='w',fontsize=7,ha='center')
        a.set_xlim(cx-s,cx+s); a.set_ylim(cy-s,cy+s); a.set_title(k); a.tick_params(labelsize=6)
    plt.tight_layout(); plt.savefig('jl/tmp/plots0.png',dpi=88)
