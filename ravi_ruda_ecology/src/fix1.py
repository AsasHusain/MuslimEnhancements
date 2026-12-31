import numpy as np,json
from PIL import Image
a=np.asarray(Image.open('docs/ruda2/rc_plan.jpg').convert('RGB')).astype(int); F=np.load('data/georef/hs03_F.npy'); print(a.shape,F.shape)
# colours in low part
sub=Image.open('docs/ruda2/rc_plan.jpg').convert('RGB').crop((180,1150,1000,1790)); sub.resize((1640,1280),Image.LANCZOS).save('pv/low_o.png')
d=lambda c:np.sqrt(((a-np.array(c))**2).sum(2))
m=np.zeros(a.shape,'u1')+235; m[d((130,193,102))<26]=(20,120,20); m[d((126,204,40))<30]=(120,230,60); m[d((166,184,42))<24]=(170,150,0); m[(a[...,0]>190)&(a[...,1]<80)&(a[...,2]<90)]=(255,0,0); m[d((157,231,253))<26]=(60,150,255); m[d((190,226,246))<20]=(60,60,200)
Image.fromarray(m[1150:1790,180:1000]).resize((1640,1280),Image.NEAREST).save('pv/low_c.png')
Image.fromarray(m[20:900,900:2045]).save('pv/up_c.png'); Image.fromarray(a[20:900,900:2045].astype('u1')).save('pv/up_o.png')
