import numpy as np,cv2,json
X0,X1,Y0,Y1=706000,744000,3584000,3636000
a=np.load('ch/data/s2_win.npy').astype('f4'); im=np.stack([a[2],a[1],a[0]],-1); v=a[0]>0
lo=np.percentile(im[v][::50],1,0); hi=np.percentile(im[v][::50],99,0); im=(np.clip((im-lo)/(hi-lo),0,1)**.75*255).astype('u1')
oc=np.load('ch/data/gsw_occurrence.npy'); oc=oc[(3650000-Y1)//30:(3650000-Y0)//30,(X0-700000)//30:(X1-700000)//30]; pal=np.full(oc.shape+(3,),240,'u1'); m=oc>0; t=oc.clip(0,100)/100.; pal[m]=np.stack([235-60*t[m],225-140*t[m],190-170*t[m]],-1)
j=json.load(open('ch/data/gn.json'))
def ann(s,k):
    for y in range(3586,3636,4): cv2.putText(s,str(y),(2,int((Y1/1000-y)*k)),0,.5,(0,0,255),1)
    for x in range(708,744,4): cv2.putText(s,str(x),(int((x-706)*k),14),0,.5,(0,0,255),1)
    return s
k=33; A=ann(cv2.resize(im,(38*k,52*k),interpolation=cv2.INTER_AREA),k); C=ann(cv2.resize(pal,(38*k,52*k),interpolation=cv2.INTER_AREA),k)
cv2.imwrite('ch/tmp/v0.png',np.hstack([A,C])[int(8*k):])
