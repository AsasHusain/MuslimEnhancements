import numpy as np,cv2
z=np.load('ch/x/landsat.npz'); Y=z['y']; A=z['a'].astype('f4'); x0,y1=712000,3616000
g,n,s,r=A[:,1],A[:,3],A[:,4],A[:,0]; W=((g-s)/(g+s+1))
def th(i): # Landsat 5 raw counts and Landsat 8 counts both separate water at the low infrared side
    v=n[i][n[i]>0]; return None
wat=[]
for i in range(len(Y)):
    a=A[i]; ok=a[0]>0; q=(a[3]/(a[1]+1))   # near infrared against green
    t=np.percentile(q[20:900,20:840][ok[20:900,20:840]],[1,50]); w=(a[3]<a[1]*(.95 if Y[i]>2012 else .9))&(a[4]<np.percentile(a[4][ok],22)); wat.append(w&ok)
wat=np.stack(wat); bx=np.s_[:, (y1-3606000)//30:(y1-3590500)//30,(716000-x0)//30:(736000-x0)//30]; ac=900/4046.86
for i in range(len(Y)): print(Y[i],z['d'][i],round(wat[i][bx[1:]].sum()*ac),end='; ')
T=[]
for y in(1987,1994,2000,2009,2015,2021):
    i=list(Y).index(y); im=np.stack([A[i][2],A[i][1],A[i][0]],-1)[bx[1:]]; lo=np.percentile(im,1,(0,1)); hi=np.percentile(im,99,(0,1)); im=(np.clip((im-lo)/(hi-lo),0,1)**.8*255).astype('u1').copy(); im=cv2.resize(im,None,fx=1.25,fy=1.25); cv2.putText(im,str(z['d'][i]),(8,24),0,.7,(0,255,255),2); T.append(im)
cv2.imwrite('ch/tmp/silt.png',np.vstack([np.hstack(T[:3]),np.hstack(T[3:])]))
