import sys; sys.path.insert(0,'ts/src'); from geo import *; import cv2; from scipy import ndimage as nd_; from rasterio.features import shapes
K=1000.; PG=lambda p:shapely.Polygon([(x*K,y*K) for x,y in p]).buffer(0)
src=open('ts/src/zones.py').read(); exec(src[src.index('cor='):src.index("z=np.load")])
z=np.load('ts/x/yr.npz'); ys=z['y']; kp=ys!=2022; S=(z['s'][kp]==1); ys=ys[kp]; n=S.sum(0)
# main bund on the east, outer bank on the west
dh=PG([(678.15,3377.25),(678.02,3378.3),(678.45,3378.62),(678.32,3379.3),(678.28,3380.25),(678.6,3380.9),(678.36,3381.45),(678.42,3382.65),(680.52,3382.78),(680.55,3382.0),(680.12,3381.0),(680.05,3379.5),(679.9,3377.6),(678.6,3377.3)])
bb=PG([(676.95,3377.0),(676.55,3377.7),(675.75,3378.35),(675.35,3378.35),(674.75,3379.1),(674.3,3379.75),(673.85,3380.3),(674.6,3380.75),(674.55,3381.6),(674.7,3382.08),(676.45,3382.02),(676.9,3382.0),(677.5,3383.2),(677.75,3383.6),(677.7,3385.0),(678.05,3385.9),(678.8,3385.2),(679.45,3385.1),(679.3,3384.3),(678.9,3383.7),(678.55,3382.75),(678.42,3382.65),(678.36,3381.45),(678.6,3380.9),(678.28,3380.25),(678.32,3379.3),(678.45,3378.62),(678.02,3378.3),(678.15,3377.25),(678.0,3377.05)]).difference(dh)
S10=np.zeros((H,W),'u1'); r0=int((Y1-3422000)/10); S10[r0:r0+5000,600:2200]=cv2.resize(n.astype('u1'),(1600,5000),interpolation=cv2.INTER_NEAREST)
c=np.load('ts/x/lc0.npy')
cor=shapely.union_all([cor.difference(shapely.box(679500,3385500,682500,3389000)).difference(shapely.box(678500,3382800,682000,3386500)).buffer(350),PG([(674.9,3408.6),(674.3,3410),(674.4,3411),(674.9,3413),(675.0,3414.95),(677.0,3414.95),(677.35,3414),(677.8,3412.5),(677.8,3410.6),(677.4,3409.8),(678.0,3408.4)])]).difference(shapely.box(660000,3385000,671500,3391800)).difference(shapely.box(660000,3400500,670600,3410000)).difference(shapely.box(660000,3370000,680000,3377250)).union(bb).union(dh)
RR=ras([cor])>0; now=np.isin(c,[1,2]); wet=RR&((S10>=1)|now|(c==3)); wet=nd_.binary_opening(wet,iterations=2); q=nd_.binary_closing(np.pad(wet,60),iterations=14)[60:-60,60:-60]; l_,k_=nd_.label(q); q=l_==np.bincount(l_.ravel())[1:].argmax()+1; q=nd_.binary_fill_holes(q); q=cv2.GaussianBlur(nd_.binary_dilation(q,iterations=10).astype('f4'),(0,0),14)>.5
C=(q|(ras([bb,dh])>0))&RR; C=cv2.GaussianBlur(C.astype('f4'),(0,0),7)>.5; C|=ras([bb,dh])>0; l_,k_=nd_.label(C); C=l_==np.bincount(l_.ravel())[1:].argmax()+1; C=nd_.binary_fill_holes(C); yy0=Y1-np.arange(H)[:,None]*10; xx0=X0+np.arange(W)[None]*10; C&=~((xx0>679150)&(yy0>3385600)&(yy0<3390500)); C&=~((xx0>679480)&(yy0>3383000)&(yy0<3390500))
riv=C&((S10>=2)|now|((c==3)&(S10>=1))); riv=nd_.binary_closing(riv,iterations=2)&C; riv=cv2.medianBlur(riv.astype('u1'),9)>0
B=ras([bb])>0; D=ras([dh])>0; free=C&~B&~D; riv&=free; land=free&~riv
yy,xx=np.mgrid[0:H,0:W]; X=X0+xx*10+5; Y=Y1-yy*10-5
lab,k=nd_.label(land); sz=np.bincount(lab.ravel()); A_={}
def near(x,y): i=int((Y1-y*K)/10); j=int((x*K-X0)/10); q=lab[i-25:i+25,j-25:j+25]; q=q[q>0]; return np.bincount(q).argmax()
ch=near(675.3,3387.3); sq=near(676.1,3392.8); sh=near(673.9,3397.4); print('ids',ch,sq,sh,near(676.0,3383.2))
cent=nd_.center_of_mass(land,lab,range(1,k+1)); cy=np.array([Y1-a[0]*10 for a in cent]); cx=np.array([X0+a[1]*10 for a in cent]); isl={ch,sq,near(676.0,3383.2)}
west=[i+1 for i in range(k) if cx[i]<675200 and 3379500<cy[i]<3391800 and i+1 not in isl]
M={'Chajrewali Bela':np.isin(lab,list(isl)),'Langah Bela':np.isin(lab,west),'Sheikhan Bela':lab==sh}
rest=land&~np.any([v for v in M.values()],0); M['Bank farms']=rest; M['River']=riv; M['Barrage Bela']=B; M['Dhands']=D; M['All']=C|B|D
b=np.load('ts/x/bc.npy'); ii=((Y1-b[:,1])/10).astype(int),((b[:,0]-X0)/10).astype(int); oc=np.load('ts/x/occ10.npy')
rows=[]
for nme,m in M.items():
    g=shapely.union_all([shapely.geometry.shape(q) for q,v in shapes(m.astype('u1'),m,transform=T)]).simplify(12).buffer(14).buffer(-14); ac=m.sum()*100/AC; rows.append(dict(name=nme,ac=ac,bld=int(m[ii].sum()),crop=float((c[m]==4).mean()),never=float((oc[m]==0).mean()),geometry=g)); print(nme,round(ac),'buildings',rows[-1]['bld'],'crop %.2f water %.2f sand+seasonal %.2f grass %.2f green %.2f'%tuple(x for x in((c[m]==4).mean(),(c[m]==1).mean(),np.isin(c[m],[2,3]).mean(),(c[m]==5).mean(),(c[m]==6).mean())),'dry since 84 %.2f'%rows[-1]['never'])
gpd.GeoDataFrame(rows,crs=32642).to_file('ts/data/zones.gpkg'); np.savez_compressed('ts/x/z.npz',**{k.replace(' ','_'):v for k,v in M.items()},S10=S10)
# how long land lasts: dry ground inside the corridor in December of year a, and how much of it the river has crossed by each later December
Cc=C[r0:r0+5000,600:2200][::2,::2]; print('year water ac',{int(y):round((s&Cc).sum()*400/AC) for y,s in zip(ys,S)})
cr={}
for i,a in enumerate(ys):
    for j,e in enumerate(ys):
        if j>i: l=~S[i]&Cc; cr.setdefault(int(e-a),[]).append(float((l&S[i+1:j+1].any(0)).sum()/l.sum()))
R={k_:[float(np.mean(v)),min(v),max(v)] for k_,v in sorted(cr.items())}; print('crossed after k years',{k_:[round(x,3) for x in v] for k_,v in R.items()})
l=~S[0]&Cc; w=S[0]&Cc; L=~S[-1]&Cc; print('dry 2017',l.sum()*400/AC,'never crossed by 2026',(l&~S.any(0)).sum()*400/AC,'taken and still water 2026',(l&S[-1]).sum()*400/AC,'taken and given back',(l&S.any(0)&~S[-1]).sum()*400/AC,'water 2017 now dry',(w&L).sum()*400/AC)
yearly=[(int(ys[i+1]),int(ys[i+1]-ys[i]),float((~S[i]&S[i+1]&Cc).sum()*400/AC),float((S[i]&~S[i+1]&Cc).sum()*400/AC)) for i in range(len(ys)-1)]; print('taken, given',[tuple(round(v) for v in y) for y in yearly])
json.dump(dict(surv=R,yearly=yearly,zones={r['name']:{k_:v for k_,v in r.items() if k_ not in('geometry','name')} for r in rows}),open('ts/data/river.json','w'))
o=oc[C|B|D]; print('since 1984: dry always',(o==0).mean(),' wet <5',((o>0)&(o<5)).mean(),'5-25',((o>=5)&(o<25)).mean(),'>=25',(o>=25).mean())
P=dict(zip(M,[(90,200,240),(120,160,220),(150,220,150),(200,200,200),(200,150,90),(60,120,60),(180,120,200)])); im=np.full((H,W,3),255,'u1')
for k_,v in P.items(): im[M[k_]]=v
cv2.imwrite('ts/x/z.png',cv2.resize(im[800:4750,650:2050],(1000,2750),interpolation=cv2.INTER_AREA))
