"""River and reserve layout on a 10 m grid, drawn from recorded landforms: today's water and bars, four older river courses, the 1984-2021 water record and present vegetation."""
import numpy as np,geopandas as gpd,shapely,rasterio,json
from scipy import ndimage as ni; from scipy.spatial import cKDTree; from skimage.graph import MCP_Geometric; from rasterio.features import rasterize,shapes; from rasterio.transform import from_origin; from rasterio.warp import reproject,Resampling
G='r3/gis/ruda_ecology.gpkg'; P='r2/gis/ravi_plan_r2.gpkg'; T=from_origin(405000,3516000,10,10); SH=(4800,5500); g_=ni.gaussian_filter; r=lambda g:rasterize([(x,1) for x in (g if hasattr(g,'__iter__') else [g]) if x is not None and not x.is_empty],SH,transform=T).astype(bool)
def ras(f,b=1,res=Resampling.bilinear):
    o=np.zeros(SH,'f4'); s=rasterio.open(f); reproject(rasterio.band(s,b),o,dst_transform=T,dst_crs='EPSG:32643',resampling=res); return o
def noise(s,seed):  # smooth random field, mean 0 sd 1, several scales
    n=0
    for k,w in((s,1),(s/2.2,.55),(s/5,.3)): q=g_(np.random.default_rng(seed+int(k)).standard_normal(SH).astype('f4'),k); n=n+w*q/q.std()
    return n/n.std()
def keep(m,ac): l,_=ni.label(m); a=np.bincount(l.ravel()); a[0]=0; return a[l]*.0247105>=ac
def sm(m,s=1.3,t=.5): return g_(m.astype('f4'),s)>t
from skimage.morphology import skeletonize
def threads(m,seed,mn=45,ex=None):   # centre lines of old courses, given a natural, varying width
    k=skeletonize(sm(m,2.2,.45)&m)
    for _ in range(14): n=ni.convolve(k.astype('u1'),np.ones((3,3)),mode='constant')*k; k&=~(n==2)          # prune short spurs
    l,_=ni.label(k,np.ones((3,3))); a=np.bincount(l.ravel()); a[0]=0; k=a[l]>mn; dd=ni.distance_transform_edt(~k); return sm(dd<np.clip(1.9+.9*noise(7,seed),.9,4.2),.9)
Z=gpd.read_file(G,layer='ruda_zoning_2024_corrected').set_index('zone').geometry; LN=gpd.read_file(G,layer='ecology_lines'); J=json.load(open('r3/data/design.json')); bs=[b*1000 for b in J['barrage_km']]; fs=J['forest_start_km']*1000; L=shapely.line_merge(LN[LN.kind=='centreline'].geometry.iloc[0]) if LN[LN.kind=='centreline'].geometry.iloc[0].geom_type!='LineString' else LN[LN.kind=='centreline'].geometry.iloc[0]
ch=shapely.union_all([Z['river'],Z['river through forest'],Z['wooded island']]).buffer(80).buffer(-80); ch=shapely.Polygon(max(shapely.get_parts(ch),key=lambda g:g.area).exterior); CH=r(ch); X=np.arange(0,L.length,10); C=np.array([L.interpolate(v).coords[0] for v in X]); d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]
near=r(ch.buffer(600)); yy,xx=np.nonzero(near); xy=np.c_[405005+xx*10.,3515995-yy*10.]; _,i=cKDTree(C).query(xy); al=np.full(SH,-1,'f4'); of=np.full(SH,9999,'f4'); al[yy,xx]=X[i]; v=xy-C[i]; of[yy,xx]=v[:,1]*d[i,0]-v[:,0]*d[i,1]
so_=ni.gaussian_filter1d; IN=CH&(np.abs(of)<418)            # RUDA's flood bank and promenade band stays clear
h=gpd.read_file(P,layer='river_history'); hw={int(y):r(h[(h.year.astype(str)==str(y))&(h.kind=='water')].geometry) for y in(1989,1999,2009,2018,2026)}; occ=g_(np.nan_to_num(np.where(ras('data/raster/jrc_occurrence.tif')>100,0,ras('data/raster/jrc_occurrence.tif'))),1.5)/100
S2='data/raster/s2_20261117.tif'; R,N=ras(S2,1),ras(S2,4); nd=(N-R)/(N+R+1e-6); br=ras(S2,1); now=np.load('r2/data/processed/habitat20.npz')['now'].repeat(2,0).repeat(2,1); p10=np.load('data/plan10.npz'); bk=gpd.read_file(P,layer='river_works_lines'); bk=bk[bk['type']=='embankment'].buffer(110); sand=p10['sand'] if p10['sand'].shape==SH else now==2; bu=now==7
sand=sand&~(r(bk)&(np.arange(SH[0])[:,None]>3300)); O=np.zeros(SH,'u1')            # 1 low-flow river 2 bare bar 3 side channel/backwater 4 short grass 5 tall grass, tamarisk 6 forest 7 farmland kept 8 deep pond 9 shallow pond 10 reeds 11 island
W26=hw[2026]
# free river ------------------------------------------------------------
fr=IN&(al>bs[0]+120)&(al<fs+60); cst=1/(.03+1.0*W26+.25*hw[2018]+.12*hw[2009]+.35*occ)+.4*(np.abs(of)/420)**6; cst=np.where(fr&(np.abs(of)<405),g_(cst.astype('f4'),1),1e5); cr=np.where(fr&(np.abs(of)<405)&W26&(al<bs[0]+400)); a=(int(np.median(cr[0])),int(np.median(cr[1]))); cr=np.where(fr&W26&(al>fs-80)&(np.abs(of)<405)); b=(int(np.median(cr[0])),int(np.median(cr[1])))
M=MCP_Geometric(cst); M.find_costs([a],[b]); w=np.array(M.traceback(b)).astype(float); w=ni.gaussian_filter1d(w,14,axis=0,mode='nearest'); t1=np.gradient(w,axis=0); k=np.abs(np.gradient(np.unwrap(np.arctan2(t1[:,0],t1[:,1])))); k=ni.gaussian_filter1d(k,10); n1=ni.gaussian_filter1d(np.random.default_rng(4).standard_normal(len(w)),16); n1/=n1.std(); wd=np.clip(105+22*n1+55*k/np.percentile(k,95),65,210)
grid=np.zeros(SH,bool); 
for (y,x),q in zip(w,wd): u=int(q/20)+1; Y,Xx=int(round(y)),int(round(x)); s=np.s_[Y-u:Y+u+1,Xx-u:Xx+u+1]; gy,gx=np.ogrid[-u:u+1,-u:u+1]; grid[s]|=((gy+Y-y)**2+(gx+Xx-x)**2)<(q/20)**2
main=sm((grid|(W26&ni.binary_dilation(grid,iterations=9)))&fr,1.6); main=keep(main,20)
old=np.maximum.reduce([hw[2018]*1.,hw[2009]*.9,hw[1999]*.75,hw[1989]*.75]); sc=(g_(old.astype('f4'),2)+.8*np.clip(occ,0,.6)+.12*noise(9,11))*~ni.binary_dilation(main,iterations=4); wet=W26&~main; side=fr&~main&(threads(fr&(sc>.62)&~ni.binary_dilation(main,iterations=3),3)|sm(wet,1.2)); side=keep(side,.8)
bar=keep(sm(fr&sand&~main&~side,1.1),.8)
gr=fr&~main&~side&~bar; tall=gr&((g_(nd,2)+.05*noise(6,3))>np.percentile(nd[gr],52)); O[gr]=4; O[tall]=5; O[bar]=2; O[side]=3; O[main]=1
# city pond ---------------------------------------------------------------
po=CH&(np.abs(of)<445)&(al<bs[0]-120)&(al>=0); e=ni.distance_transform_edt(po)*10; hi=g_((sand|(now==3)).astype('f4'),5)-.9*g_(W26.astype('f4'),6)-.25*g_(hw[2018].astype('f4'),5); endt=np.clip((bs[0]-900-al)/500,0,1)*np.clip((al-250)/500,0,1); lee=noise(13,21)
f1=(1.15*np.exp(-(e/150)**2)+.75*hi+.24*lee)*endt; f1=np.where(e<40,np.maximum(f1,.25*lee+.35),f1); reed=po&(f1>.93); cut=threads(po&(g_(old.astype('f4'),1.3)>.5)&~(g_(W26.astype('f4'),3)>.5),13,60); reed&=~cut; reed=keep(sm(reed,1.4),1.5); shal=po&~reed&((f1>.66)|cut&ni.binary_dilation(reed,iterations=6)); shal=sm(shal,1.4)&~reed
mid=po&(e>230)&(endt>.9)&(np.abs(of)<330); isl=mid&((hi+.1*noise(7,5))>.74); isl=keep(sm(isl,1.6),1.2); isl&=~ni.binary_dilation(reed,iterations=4)
rim=ni.binary_dilation(isl,iterations=5)&po&~isl&~reed; O[po]=8; O[shal]=9; O[rim]=9; O[reed]=10; O[isl]=11
# river forest -----------------------------------------------------------
fz=r(shapely.union_all([Z['river through forest'],*[q for q in shapely.get_parts(Z['forest']) if q.centroid.y<3480500]]))|(CH&(al>=fs+40)); fz&=~(O>0); wr=fz&W26; sd=keep(sm(fz&sand&~wr,1.1),.6); o2=(g_(old.astype('f4'),2)+.8*np.clip(occ,0,.6)+.12*noise(9,31)); sw=fz&~wr&threads(fz&(o2>.66)&~ni.binary_dilation(wr,iterations=3),7); sd&=~sw
rest=fz&~wr&~sd&~sw; tree=(now==4)|(g_(nd,1.5)>.55); gl=rest&~tree&(noise(16,8)>.75); O[rest]=6; O[gl]=5; O[sw]=3; O[sd]=2; O[wr]=1
# Syphon basin -----------------------------------------------------------
sb=r(Z['pond'])&~(O>0); wr=sb&W26; sd=keep(sm(sb&sand&~wr,1.1),.6); o3=(g_(old.astype('f4'),2)+.8*np.clip(occ,0,.6)+.12*noise(9,41)); sw=sb&~wr&threads(sb&(o3>.6)&~ni.binary_dilation(wr,iterations=3),9); sd&=~sw; dw=ni.distance_transform_edt(~(W26|(old>.7)|sand))*10+140*noise(26,51); rest=sb&~wr&~sd&~sw; O[rest]=7; O[rest&(dw<620)]=5; O[rest&(dw<330)]=4; O[rest&(sm(now==4,2)|(dw<560)&(noise(12,61)>1.15))]=6; O[sw]=3; O[sd]=2; O[wr]=1; 
np.savez_compressed('r3/data/river10.npz',O=O,al=al,of=of); A=.02471054
for nm,q in(('pond',po),('free',fr),('forest',fz),('syphon',sb)): print(nm,{int(k):round((O[q]==k).sum()*A) for k in np.unique(O[q])})
NM={1:'river',2:'bare sandbank',3:'side channel or backwater',4:'short grass',5:'tall grass and tamarisk',6:'river forest',7:'farmland kept',8:'deep pond',9:'shallow pond',10:'reedbed',11:'nesting island'}; RE=[('city pond',po),('free river',fr),('Rakh Jhok',fz),('Syphon',sb)]; rows=[]
for nm,q in RE:
    a=np.where(q,O,0).astype('u1'); vs=[(shapely.geometry.shape(s),int(v)) for s,v in shapes(a,a>0,transform=T)]; ge=shapely.coverage_simplify([v[0] for v in vs],8); rows+=[dict(reach=nm,cls=NM[v[1]],geometry=k) for v,k in zip(vs,ge)]
q=gpd.GeoDataFrame(rows,crs=32643).dissolve(['reach','cls']).reset_index(); q['acres']=q.area/4046.8564; q.to_file(G,layer='river_layout')
gpd.GeoDataFrame([dict(name='low-flow line',geometry=shapely.LineString(np.c_[405005+w[:,1]*10,3515995-w[:,0]*10]).simplify(5))],crs=32643).to_file(G,layer='low_flow_line')
