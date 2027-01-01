import sys; sys.path.insert(0,'hg/src'); import numpy as np,cv2,json,shapely,geopandas as gpd; from scipy import ndimage as N; from rasterio.features import rasterize,shapes; from rasterio.transform import from_origin; import geo
B=(745000,2808000,767000,2834000); w,h=4400,5200; T=from_origin(B[0],B[3],5,5); K=1000.; PG=lambda p:shapely.Polygon([(x*K,y*K) for x,y in p]).buffer(0); ra=lambda g:rasterize([(q,1) for q in (g if isinstance(g,list) else [g]) if not q.is_empty],(h,w),transform=T)>0
q=np.load('hg/data/hyd.npz'); up=lambda a,i=cv2.INTER_CUBIC:cv2.resize(a.astype('f4'),(w,h),interpolation=i); cr=lambda a:a[(2840000-B[3])//20:(2840000-B[1])//20,(B[0]-735000)//20:(B[2]-735000)//20]
D=up(N.gaussian_filter(cr(q['dem']),.8)); A=up(cr(q['acc']),cv2.INTER_NEAREST); gy,gx=np.gradient(cv2.GaussianBlur(D,(0,0),6),5); sl=np.hypot(gx,gy)*100
S=np.load('hg/hr/sr.npy'); r,g,b,n=[S[i].astype('f4') for i in range(4)]; nd=(n-r)/(n+r+1); wi=(g-n)/(g+n+1)
ALL=PG([(746.2,2821.0),(746.0,2823.4),(746.5,2826.4),(748.5,2828.6),(752.6,2829.3),(756.3,2829.8),(758.7,2828.2),(761.0,2826.7),(761.8,2824.8),(760.4,2822.8),(759.3,2821.6),(758.45,2820.45),(756.6,2818.95),(755.55,2818.25),(755.55,2817.15),(754.9,2817.1),(753.5,2817.25),(751.6,2816.7),(749.9,2817.9),(747.6,2819.7)])
wr=geo.rd('water'); rv=[x for x in wr[(wr.geom_type.isin(['Polygon','MultiPolygon']))&(wr['class']=='river')].geometry]; RV=shapely.union_all(rv).intersection(shapely.box(*B)); riv=ra(RV)
lin=wr[wr.names.map(lambda n:isinstance(n,dict) and n.get('primary')=='Hingol River')].geometry.union_all().intersection(shapely.box(*B)); riv|=ra(lin.buffer(70)); dr=cv2.distanceTransform((~riv).astype('u1'),cv2.DIST_L2,5)*5
m=np.load('hg/data/catch.npy'); VAL=ra(shapely.LineString([(753250,2824330),(753520,2824410),(753680,2824230),(753740,2823930),(753950,2823620),(754350,2823440),(754700,2823320),(755050,2823400),(755250,2823150)]).buffer(330)); C=(up(cr(m),cv2.INTER_LINEAR)>.5)|VAL
CAMP=PG([(754.95,2819.62),(755.9,2819.36),(756.62,2819.62),(756.72,2820.1),(756.45,2820.5),(755.55,2820.28),(754.98,2819.98)])
al=ra(ALL); camp=ra(CAMP); flat=(cv2.GaussianBlur(sl,(0,0),12)<9)
rg=np.random.default_rng(7); z_=lambda q:(q-q.mean())/q.std(); nz=lambda s:z_(cv2.resize(cv2.GaussianBlur(rg.standard_normal((h//4,w//4)).astype('f4'),(0,0),s/4),(w,h),interpolation=cv2.INTER_CUBIC)); n1=nz(70)*.45+nz(26)*.5+nz(9)*.5; n2=nz(50)*.55+nz(18)*.5+nz(7)*.3
rw=al&((dr<560+230*n1)&(D<26)&(sl<14)|riv)&~camp&~C; rw=N.binary_opening(N.binary_closing(rw,iterations=8),iterations=8)|(riv&al)
val=C&al&~rw; pl=al&~rw&~val&~camp&N.binary_opening(flat,iterations=12); pl=N.binary_closing(pl,iterations=10)&al&~rw&~val&~camp; core=al&~rw&~val&~camp&~pl
Z={'Mandir Ghati':val,'Hingol Riverwood':rw,'Yatri Nagar':camp,'Koh core':core,'Village plains':pl}; rows=[]
b_=geo.rd('building'); c=b_.geometry.centroid; ii=((B[3]-c.y)/5).astype(int),((c.x-B[0])/5).astype(int); ok=(ii[0]>=0)&(ii[0]<h)&(ii[1]>=0)&(ii[1]<w)
for k,a in Z.items():
    l,nn=N.label(a); sz=np.bincount(l.ravel())
    geom=shapely.union_all([shapely.geometry.shape(s) for s,v in shapes(a.astype('u1'),a,transform=T)]).simplify(10).buffer(20).buffer(-20); bl=int(a[ii[0][ok],ii[1][ok]].sum()); rows.append(dict(name=k,ac=a.sum()*25/4046.86,bld=bl,geometry=geom)); print(k,round(a.sum()*25/4046.86),'acres',round(a.sum()*25/1e6,1),'km2 buildings',bl)
rows.append(dict(name='All',ac=al.sum()*25/4046.86,bld=sum(x['bld'] for x in rows),geometry=ALL)); print('All',rows[-1]['ac'],rows[-1]['bld']); gpd.GeoDataFrame(rows,crs=32641).to_file('hg/data/zones.gpkg')
v2=cv2.GaussianBlur(nd,(0,0),1.3); lum=(r+g+b)/3; sh=cv2.GaussianBlur(lum,(0,0),2)/cv2.GaussianBlur(lum,(0,0),40); pr=cv2.GaussianBlur(D,(0,0),30)-D  # hollow
O=np.zeros((h,w),'u1'); O[al]=9; hill=core|val
O[hill&((pr+5*n1>4)|(v2>.11))]=4; O[hill&(pr+6*n1>13)&(sl<80)]=14; O[hill&(A>.25)&(sl<45)]=14
O[pl]=10; O[pl&(n1>.25)]=5; O[pl&((A>.15)|(n2>1.15)|(v2>.2))]=14; O[pl&(pr>1.5)&(n1>-.2)]=5
O[rw]=5; O[rw&(n2>.15)]=3; O[rw&(v2>.22)]=3; O[rw&(n1>.55)]=2; O[rw&(dr>0)&(dr<120+70*n1)]=8; O[rw&(v2>.33)]=8
O[riv&al]=10; O[riv&al&(v2>.16)]=3; O[riv&al&(v2>.3)]=7
st=ra(shapely.LineString([(752350,2824120),(752700,2824100),(752900,2824200),(753050,2824275),(753240,2824262),(753340,2824325),(753450,2824410),(753580,2824375),(753680,2824200),(753740,2823930),(753850,2823700),(754100,2823560),(754350,2823440),(754700,2823320),(755050,2823480),(755300,2823200),(755470,2822960)]).buffer(45)); O[st&val]=8; O[st&val&(n2>.55)]=2
O[ra(shapely.union_all([shapely.Point(753200,2824290).buffer(110),shapely.Point(753650,2824330).buffer(70)]))&(sl<40)]=1
wat=(cv2.GaussianBlur(wi,(0,0),.8)>.02)&(dr<30); wat=N.median_filter(wat.astype('u1'),5)>0; O[wat]=12; O[camp]=13
fl=[x for x in geo.rd('land_use').query("`class`=='farmland'").geometry]; O[ra(fl)&al]=6
O=np.where(al,N.median_filter(O,5),np.where(wat,12,0)).astype('u1'); np.savez_compressed('hg/hr/patch_hg.npz',o=O)
NM={1:'grove',2:'kikar',3:'tamarisk',4:'hill scrub',5:'grass',6:'farm',7:'reed',8:'bahan wood',9:'rock',10:'open ground',12:'water',13:'camp',14:'jand and gugal'}; tb={}
for k,a in {**Z,'All':al}.items(): u,cn=np.unique(O[a],return_counts=True); tb[k]={NM.get(int(x),'0'):int(round(y*25/4046.86)) for x,y in zip(u,cn)}; print(k,tb[k])
json.dump(tb,open('hg/data/des.json','w'))
