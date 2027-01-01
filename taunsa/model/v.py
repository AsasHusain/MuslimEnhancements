import sys,numpy as np,cv2; x0,x1,y0,y1=[float(v)*1e3 for v in sys.argv[1:5]]; S=np.load('ts/hr/ts_sr.npy',mmap_mode='r'); s=np.s_[int((3418e3-y1)/5):int((3418e3-y0)/5),int((x0-664e3)/5):int((x1-664e3)/5)]
im=np.stack([S[i][s] for i in((2,1,0) if len(sys.argv)<7 else (1,0,3))],-1).astype('f4'); lo=np.percentile(im,1,(0,1)); hi=np.percentile(im,99,(0,1)); im=(np.clip((im-lo)/(hi-lo),0,1)**.8*255).astype('u1'); k=1500/max(im.shape); im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA).copy(); p=k/5
for x in range(int(x0),int(x1),1000): cv2.line(im,(int((x-x0)*p),0),(int((x-x0)*p),8),(0,255,255),1); cv2.putText(im,str(x//1000),(int((x-x0)*p)+2,18),0,.42,(0,255,255),1)
for y in range(int(y0),int(y1),1000): cv2.line(im,(0,int((y1-y)*p)),(8,int((y1-y)*p)),(0,255,255),1); cv2.putText(im,str(y//1000),(10,int((y1-y)*p)+4),0,.42,(0,255,255),1)
cv2.imwrite(sys.argv[5],im)
