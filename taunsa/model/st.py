from geo import *; import cv2
z=np.load('ts/x/yr.npz'); S=(z['s']==1); n=S.sum(0); oc=np.load('ts/x/occ10.npy')[200:5200:2,600:2200:2]; c=np.load('ts/x/lc0.npy')[200:5200:2,600:2200:2]
im=np.full(n.shape+(3,),235,'u1'); im[(oc<3)&(n==0)]=(190,225,200); im[(oc<1)&(n==0)]=(120,190,140); im[oc>=3]=(215,225,240); im[oc>=15]=(150,200,240); q=n>0; im[q]=np.stack([250-n[q]*4,190-n[q]*14,120-n[q]*10],-1); s=cv2.resize(im,(1100,3437))
for l,y in enumerate(range(3422,3372,-2)): cv2.putText(s,str(y),(2,int(l*2000/20*1.375)+14),0,.5,(0,0,0),1)
for x in range(668,684,2): cv2.putText(s,str(x),(int((x-668)*50*1.375),30),0,.5,(0,0,0),1)
for a in json.load(open('ts/data/gn.json')):
    if 668e3<a[2]<684e3 and 3376e3<a[3]<3422e3 and a[1] in('PPL','PPLQ','ISL','LCTY','PPLW','ADM4','RESW','FRST') : cv2.putText(s,a[0][:16],(int((a[2]-668e3)/20*1.375),int((3422e3-a[3])/20*1.375)),0,.36,(0,0,170),1)
cv2.imwrite('ts/x/st.png',s[900:3200])
