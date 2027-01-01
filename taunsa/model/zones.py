# parts of the reserve, cut along real channels from ten Decembers and the 2026 pictures
from geo import *; import cv2; from scipy import ndimage as nd_; from rasterio.features import shapes
cor=shapely.Polygon([(x*1e3,y*1e3) for x,y in [(677.0,3377.45),(675.6,3378.3),(674.9,3379.0),(673.4,3380.3),(672.4,3382.0),(671.75,3383.6),(671.5,3387),(671.75,3390),(671.9,3392.2),(671.2,3393.6),(670.9,3395.2),(670.0,3397),(669.95,3399),(671.0,3400.9),(671.9,3402.6),(672.8,3403.9),(673.9,3403.9),(674.1,3406),(674.35,3409),(676.9,3409),(678.2,3407),(678.3,3403.65),(676.4,3403.5),(676.2,3402.3),(677.2,3401.3),(678.15,3399.9),(678.3,3398.3),(680.0,3397),(681.1,3395.6),(680.9,3394.4),(678.75,3393.4),(678.85,3390.3),(678.6,3388.9),(679.5,3387.1),(679.7,3385.6),(681.4,3388.0),(681.75,3387.2),(680.7,3384.8),(680.55,3383.2),(680.2,3381.0),(679.95,3378.1),(678.15,3377.65)]])
z=np.load('ts/x/yr.npz'); n=(z['s']==1).sum(0).astype('u1'); n10=np.zeros((H,W),'u1'); q=cv2.resize(n,(1600,5000),interpolation=cv2.INTER_NEAREST); r0=int((Y1-3422000)/10); n10[r0:r0+5000,600:2200]=q; yrs=len(z['y'])
c=np.load('ts/x/lc0.npy'); C=ras([cor])>0; now=np.isin(c,[1,2]); riv=C&((n10>=2)|now|((c==3)&(n10>=1))); riv=nd_.binary_closing(riv,iterations=2)&C; riv=cv2.medianBlur(riv.astype('u1'),9)>0
def poly(m): return shapely.union_all([shapely.geometry.shape(g) for g,v in shapes(m.astype('u1'),m,transform=T)])
box=lambda a,b_,c_,d:shapely.box(a*1e3,b_*1e3,c_*1e3,d*1e3)
ponds=shapely.Polygon([(x*1e3,y*1e3) for x,y in[(678.15,3377.6),(678.0,3379.2),(678.45,3381.0),(678.4,3383.2),(679.55,3384.3),(679.5,3385.7),(681.4,3388.1),(681.9,3387.2),(680.8,3384.8),(680.6,3383.2),(680.25,3381.0),(680.0,3378.0)]])
land=C&~riv; Pm=ras([ponds])>0; land&=~Pm
lab,k=nd_.label(land); sz=np.bincount(lab.ravel()); big=[i for i in np.argsort(sz)[::-1] if i and sz[i]>2500]
for i in big[:16]: m=lab==i; yy,xx=np.nonzero(m); print(i,'ac',round(sz[i]*100/AC),'centre',round((X0+xx.mean()*10)/1e3,1),round((Y1-yy.mean()*10)/1e3,1),'y',round((Y1-yy.max()*10)/1e3,1),round((Y1-yy.min()*10)/1e3,1),'farm%.2f grass%.2f sand%.2f tree%.2f'%tuple((c[m]==v).mean() for v in(4,5,3,6)))
np.savez_compressed('ts/x/z0.npz',riv=riv,lab=lab,n10=n10,ponds=Pm,C=C); print('corridor',round(C.sum()*100/AC),'river',round((riv&~Pm).sum()*100/AC),'land',round(land.sum()*100/AC),'ponds',round(Pm.sum()*100/AC))
b=np.load('ts/x/bc.npy'); ii=((Y1-b[:,1])/10).astype(int),((b[:,0]-X0)/10).astype(int); L=lab[ii]; print('buildings in corridor',C[ii].sum(),'on river ground',(riv&~Pm)[ii].sum(),'ponds',Pm[ii].sum(),{int(i):int((L==i).sum()) for i in big[:16]})
oc=np.load('ts/x/occ10.npy'); 
for i in big[:6]: m=lab==i; print(i,'never wet 84-21 %.2f  wet<5%% %.2f <15%% %.2f  >=30%% %.2f'%((oc[m]==0).mean(),(oc[m]<5).mean(),(oc[m]<15).mean(),(oc[m]>=30).mean()))
