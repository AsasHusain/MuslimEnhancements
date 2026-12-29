"""Neighbourhood plans on real parcels: streets, blocks, courtyard buildings, row houses, squares, schools. Densities measured from the drawing."""
import numpy as np,geopandas as gpd,pandas as pd,shapely,yaml,json; from shapely import affinity as af; from shapely.geometry import box,LineString,Point
Y=yaml.safe_load(open('r2/config/neighbourhoods.yaml')); U=Y['units']; C=gpd.read_file('r2/data/processed/cells_f.gpkg'); Q=gpd.read_file('r2/data/processed/plan_r2.gpkg',layer='landuse_primary').set_index('code'); H=yaml.safe_load(open('r2/config/housing.yaml'))['density']; SG=gpd.read_file('data/base.gpkg',layer='seg_ruda'); AC=4046.8564224; F=[];M=[]
parts=lambda g:[q for q in shapely.get_parts(g) if q.geom_type=='Polygon']
for k,s in Y['sites'].items():
    c=C[(C.use_F==s['use'])&(C.town==s['town'])].copy(); c['d']=np.hypot(c.centroid.x/1000-s['near'][0],c.centroid.y/1000-3400-s['near'][1]); first=c.sort_values('d').iloc[0]; P=first.geometry; used={first.name}
    while P.area/AC<s['acres']:
        n=c[~c.index.isin(used)&(c.intersection(P.buffer(12)).area>200)]
        if not len(n): break
        i=n.assign(t=n.centroid.distance(P.centroid)).t.idxmin(); used.add(i); P=shapely.union_all([P.buffer(8),c.geometry[i].buffer(8)]).buffer(-8)
    P=max(parts(P.intersection(Q.geometry[s['use']].buffer(3))),key=lambda q:q.area); ex=SG[SG.intersects(P)&SG['class'].isin(['motorway','trunk','primary','secondary','tertiary','unclassified','residential'])]; P0=P; rs=SG[SG.intersects(P.buffer(60))]; res=[g.buffer(16) for g in rs[rs.subtype=='rail'].geometry]+[g.buffer(26) for g in rs[rs['class']=='motorway'].geometry]; P=P.buffer(-6); P=P.difference(shapely.union_all(res)) if res else P; P=shapely.MultiPolygon([q for q in parts(P) if q.area>8000])
    r=np.array(shapely.minimum_rotated_rectangle(P).exterior.coords); e=r[1:3]-r[:2]; v=e[np.argmax(np.hypot(*e.T))]; th=np.degrees(np.arctan2(v[1],v[0])); O=P.centroid; L=af.rotate(P,-th,origin=O); x0,y0,x1,y1=L.bounds; st=Y['street']; bl,bs=Y['block']['long'],Y['block']['short']
    B=[]; ys=y0; row=0; mid=(y0+y1)/2; spine_done=False
    while ys<y1:
        w=st['collector'] if row%st['collector_every']==0 else st['local']
        if not spine_done and ys+bs>mid: w=st['spine']; spine_done=True; sy=(ys-w/2)
        off=0 if (row//st['collector_every'])%2==0 else bl/2; xs=x0-off-(bl/3); col=0
        while xs<x1: gap=st['collector'] if col%4==0 else st['local']; xs+=gap; B.append((row,col,box(xs,ys+w,xs+bl,ys+w+bs))); xs+=bl; col+=1
        ys+=w+bs; row+=1
    G=[]
    for r_,c_,b in B:
        for q in parts(b.intersection(L)):
            if q.area>900 and q.buffer(-11).area>0: G.append(dict(row=r_,geometry=q.buffer(-2,join_style=2).buffer(2,join_style=2)))
    G=[g for g in G if g['geometry'].geom_type=='Polygon']; ctr=Point(O.x,mid); R=max(Point(g['geometry'].centroid).distance(ctr) for g in G); G.sort(key=lambda g:g['geometry'].centroid.distance(ctr)); full=[i for i,g in enumerate(G) if g['geometry'].area>bl*bs*.9]
    role={full[0]:'square and market'}; far=lambda t,ok:next((i for i in sorted(ok,key=lambda i:abs(G[i]['geometry'].centroid.distance(ctr)/R-t)) if i not in role),None); role[far(.05,full)]='mosque, clinic and library'
    a=far(.38,full); role[a]='school'; nb=[i for i in full if i not in role and G[i]['geometry'].distance(G[a]['geometry'])<20]; nb and role.__setitem__(nb[0],'school'); p=[i for i in full if i not in role and all(G[i]['geometry'].distance(G[j]['geometry'])>70 for j in role)]; p=sorted(p,key=lambda i:abs(G[i]['geometry'].centroid.distance(ctr)/R-.55))
    done=[]
    for i in p:
        if len(done)>=Y['park_pairs'] or i in role or any(G[i]['geometry'].distance(G[j]['geometry'])<170 for j in done): continue
        done.append(i); role[i]='park'; nb=[j for j in full if j not in role and G[j]['geometry'].distance(G[i]['geometry'])<20]; nb and role.__setitem__(nb[0],'park')
    rem=[i for i in range(len(G)) if i not in role]; small=sorted(rem,key=lambda i:G[i]['geometry'].area)[:max(2,len(G)//16)]; [role.__setitem__(i,'pocket garden') for i in small]; u=[i for i in rem if i not in role]; role[max(u,key=lambda i:G[i]['geometry'].centroid.distance(ctr))]='utility yard and depot'
    bd=[]
    def add(g,kind,st_): [bd.append(dict(kind=kind,storeys=st_,geometry=q)) for q in parts(g) if q.area>60]
    for i,g in enumerate(G):
        b=g['geometry']; t=b.centroid.distance(ctr)/R; k_=role.get(i,'homes'); g['role']=k_
        if k_=='homes':
            sto=s['storeys'][0 if t<.33 else 1 if t<.66 else 2]
            if t>=s['row_from']:
                g['role']='row houses'; z=b.buffer(-2.5,join_style=2); a,b_,c__,d_=z.bounds; lane=box(a,(b_+d_)/2-6,c__,(b_+d_)/2+6); w=z.difference(lane); 
                for q in parts(w): q=q.difference(box(a+(c__-a)/2-2.5,b_-5,a+(c__-a)/2+2.5,d_+5)); [add(x.intersection(box(a,b_,c__,b_+13).union(box(a,d_-13,c__,d_))),'row houses',3) for x in parts(q)]
            else:
                z=b.buffer(-2.5,join_style=2); ring=z.difference(z.buffer(-12.5,join_style=2)); a,b_,c__,d_=z.bounds; mx,my=(a+c__)/2,(b_+d_)/2; cut=shapely.union_all([box(mx-3.5,b_-1,mx+3.5,b_+14),box(a-1,my-3.5,a+14,my+3.5),box(c__-14,d_-14,c__+1,d_-7)]); add(ring.difference(cut),'courtyard flats, shops below' if t<.33 else 'courtyard flats',sto); g['role']='courtyard block'
        elif k_=='school': z=b.buffer(-6,join_style=2); a,b_,c__,d_=z.bounds; add(z.intersection(box(a,b_,c__,b_+14).union(box(a,b_,a+14,d_))),'school',3)
        elif k_.startswith('mosque'): z=b.buffer(-5,join_style=2); a,b_,c__,d_=z.bounds; add(box(a,b_+8,a+26,b_+34).intersection(z),'mosque',1); add(box(c__-34,b_,c__,b_+18).intersection(z),'clinic and library',4)
        elif k_.startswith('square'): z=b.buffer(-4,join_style=2); a,b_,c__,d_=z.bounds; add(box(a,d_-11,a+50,d_).intersection(z),'market hall',1)
        elif k_.startswith('util'): add(b.buffer(-12,join_style=2).buffer(-2),'utilities',2)
    back=lambda g:af.rotate(g,th,origin=O); Bd=gpd.GeoDataFrame(bd,crs=32643); foot=Bd.area; fl=foot*Bd.storeys; homes=Bd.kind.str.contains('flats'); rowh=Bd.kind=='row houses'; ff=fl[homes].sum(); res=ff*(1-s['office']-s['retail']); du=res*U['net_to_gross']/U[s['flat']]+fl[rowh].sum()*.9/U['row_m2']; jobs=ff*s['office']*.85/U['job_m2_office']+ff*s['retail']*.85/U['job_m2_retail']+fl[~homes&~rowh].sum()/45+du*.04; ac=P0.area/AC; blk=sum(g['geometry'].area for g in G); op=sum(g['geometry'].area for g in G if g['role'] in('park','pocket garden','square and market'))
    M.append(dict(id=k,name=s['name'],use=s['use'],acres=round(ac,1),blocks=len(G),dwellings=round(du,-1),gross_du_ac=round(du/ac,1),net_du_ac=round(du/(sum(g['geometry'].area for g in G if g['role'] in('courtyard block','row houses'))/AC),1),town_du_ac=round(du/ac*Y['town_share'],1),model_du_ac=H[s['use']]['du_ac'],people_ha=round(du*.94*5.2/(P0.area/1e4)),FAR_net=round(fl.sum()/blk,2),FAR_gross=round(fl.sum()/P0.area,2),coverage=round(foot.sum()/blk,2),jobs_ac=round(jobs/ac,1),model_jobs_ac=H[s['use']]['jobs_ac'],streets_pct=round(100*(1-blk/P0.area)),open_pct=round(100*op/P0.area),open_m2_person=round(op/(du*.94*5.2),1),school_places=int(sum(1 for g in G if g['role']=='school')*900),max_storeys=int(Bd.storeys.max())))
    F+= [dict(site=k,layer='site',kind=s['name'],storeys=0,geometry=P0)]+[dict(site=k,layer='block',kind=g['role'],storeys=0,geometry=back(g['geometry'])) for g in G]+[dict(site=k,layer='building',kind=x.kind,storeys=int(x.storeys),geometry=back(x.geometry)) for x in Bd.itertuples()]+[dict(site=k,layer='spine',kind='tree-lined main street',storeys=0,geometry=back(LineString([(x0-20,sy+st['spine']/2+.0),(x1+20,sy+st['spine']/2)]).intersection(L)))]
D=pd.DataFrame(M); D.to_csv('r2/data/processed/neighbourhoods.csv',index=False); print(D.T.to_string()); N=gpd.GeoDataFrame(F,crs=32643); N.to_file('r2/data/processed/neighbourhoods.gpkg')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f,ax=plt.subplots(1,3,figsize=(27,10))
for a,k in zip(ax,Y['sites']): q=N[N.site==k]; q[q.layer=='site'].plot(ax=a,color='#eee'); q[q.layer=='block'].plot(ax=a,column='kind',cmap='Pastel1',legend=True,legend_kwds=dict(fontsize=7)); q[q.layer=='building'].plot(ax=a,column='storeys',cmap='OrRd'); q[q.layer=='spine'].plot(ax=a,color='g'); a.set_title(k)
f.savefig('r2/qa/nb.jpg',dpi=65,bbox_inches='tight')
