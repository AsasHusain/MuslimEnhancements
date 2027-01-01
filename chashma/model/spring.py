import numpy as np,cv2,json,re,urllib.request; from scipy import ndimage as N
z=np.load('ch/x/spring.npz'); Y=z['y']; A=z['a'].astype('f4'); M=np.load('ch/x/z.npz'); h,w=933,866
def dn(m): q=np.zeros((h*3,w*3),'u1'); s=m[(3636000-3616000)//10:,(712000-706000)//10:][:h*3,:w*3]; q[:s.shape[0],:s.shape[1]]=s; return cv2.resize(q.astype('f4'),(w,h),interpolation=cv2.INTER_AREA)>.5
land=dn(M['Bansumbal_Bela']|M['Silwan_Bela']|M['Chak_Lawa']|M['River']); P={k:dn(M[k]) for k in('Bansumbal_Bela','Silwan_Bela','Chak_Lawa')}; ac=900/4046.86; R=[]
for i,y in enumerate(Y):
    a=A[i]
    if y>2012: r=(a[0]*2e-5-.1);n=(a[3]*2e-5-.1)
    else: r=(a[0]*1.0398-2.21)/1536*4.9; n=(a[3]*.8726-2.386)/1031*4.9      # Landsat 5 gains, top of atmosphere
    v=(n-r)/(n+r+1e-6); c=(v>.33)&(n>.12); c=N.binary_opening(c); ok=(a[0]>0)[land].mean(); R.append((int(y),str(z['d'][i]),round(c[land].sum()*ac),*[round(c[P[k]].sum()*ac) for k in P],round(float(np.percentile(v[land],50)),3))); print(R[-1],round(ok,2))
json.dump(R,open('ch/data/spring.json','w'))
T=[]
for y in(1990,2001,2010,2014,2018,2021):
    i=list(Y).index(y); im=np.stack([A[i][1],A[i][0],A[i][3]],-1)[300:900,200:800]; lo=np.percentile(im,1,(0,1)); hi=np.percentile(im,99,(0,1)); im=(np.clip((im-lo)/(hi-lo),0,1)**.8*255).astype('u1').copy(); cv2.putText(im,str(z['d'][i]),(8,24),0,.7,(0,255,255),2); T.append(im)
cv2.imwrite('ch/tmp/spring.png',np.vstack([np.hstack(T[:3]),np.hstack(T[3:])]))
