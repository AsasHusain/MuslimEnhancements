from geo import *; import cv2
f,m,a,w=[np.load(f'ch/data/s2_{n}.npy') for n in('feb','may','aug','win')]; F,M,A,Wn=[nd(x) for x in(f,m,a,w)]; ww=[mw(x) for x in(f,m,a,w)]
wat=sum((x>0.05).astype(int) for x in ww); bright=(w[0]>1500)&(Wn<.18)
perm=(wat>=3); seas=(wat>=1)&~perm
crop=(F>.45)&(M<.32)|((Wn>.42)&(M<.32))|((F>.45)&(Wn<.3))|(np.maximum(F,Wn)-M>.28)
tree=(np.minimum.reduce([F,M,A,Wn])>.38)
c=np.zeros(F.shape,'u1'); c[:]=5; c[np.maximum.reduce([F,M,A,Wn])<.25]=3; c[tree]=6; c[crop]=4; c[seas]=2; c[seas&crop]=4; c[perm]=1  # 1 water 2 seasonal 3 sand 4 crop 5 grass/scrub 6 green all year
c=cv2.medianBlur(c,5); np.save('ch/x/lc0.npy',c)
oc=np.load('ch/data/gsw_occurrence.npy'); x0=(X0-700000)//30; y0=(3650000-Y1)//30; oc=oc[y0:y0+H//3+1,x0:x0+W//3]; oc=cv2.resize(oc,(W,H),interpolation=cv2.INTER_NEAREST) if oc.shape!=(H//3,W//3) else cv2.resize(oc,(W,H),interpolation=cv2.INTER_NEAREST)
np.save('ch/x/occ10.npy',oc)
P=np.array([[255,255,255],[60,110,190],[130,190,230],[235,225,200],[240,200,90],[150,150,60],[30,110,50]],'u1'); im=P[c]; im=np.ascontiguousarray(im[...,::-1])
import pyarrow.parquet as pq; t=pq.read_table('ch/data/ov_building.parquet',columns=['bbox']).to_pydict()['bbox']; from pyproj import Transformer as TR; bx=np.array([((q['xmin']+q['xmax'])/2,(q['ymin']+q['ymax'])/2) for q in t]); bx=np.c_[TR.from_crs(4326,32642,always_xy=True).transform(bx[:,0],bx[:,1])]; i=(bx[:,0]>X0)&(bx[:,0]<X1)&(bx[:,1]>Y0)&(bx[:,1]<Y1); bx=bx[i]; np.save('ch/x/bc.npy',bx)
im[((Y1-bx[:,1])/10).astype(int).clip(0,H-1),((bx[:,0]-X0)/10).astype(int).clip(0,W-1)]=(0,0,200)
s=cv2.resize(im[:,800:3200],(1200,2600),interpolation=cv2.INTER_AREA)
for k in range(0,52,2): cv2.putText(s,str(int(Y1/1000-k)),(2,int(k*50)+12),0,.45,(0,0,0),1)
for k in range(0,22,2): cv2.putText(s,str(int((X0+8000)/1000+k)),(int(k*50),30),0,.45,(0,0,0),1)
cv2.imwrite('ch/x/lc.png',s[300:]); print(len(bx))
