import sys; sys.path.insert(0,'ts/src'); from geo import *; import cv2; from scipy import ndimage as N
z=np.load('ts/x/z.npz'); f,a=np.load('ts/data/s2_feb.npy'),np.load('ts/data/s2_win.npy'); m=np.load('ts/data/s2_may.npy'); F,M=nd(f),nd(m); crop=(F>.45)&(F-M>.2)&(mw(f)<0); crop=N.binary_opening(crop,iterations=1); w=mw(a)>.05; W=nd(a); bare=(W<.16)
for k in('All','Chajrewali_Bela','Langah_Bela','Sheikhan_Bela','River','Barrage_Bela','Dhands','Bank_farms'): q=z[k]; print(k,'crop Mar 2026',round((crop&q).sum()*100/AC),'under water Dec',round((crop&w&q).sum()*100/AC),'water or bare sand connected',round((crop&q&(w|(bare&(a[0]>1500)))).sum()*100/AC))
t=dict(crop=float((crop&z['All']).sum()*100/AC),lost=float((crop&w&z['All']).sum()*100/AC)); json.dump(t,open('ts/data/loss.json','w'))
