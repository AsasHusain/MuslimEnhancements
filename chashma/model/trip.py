import sys; sys.path.insert(0,'ch/src'); from lrend import *
b=(717500,3590200,735900,3608000); w,h=1380,1335; z=np.load('ch/x/spring.npz'); y=list(z['y']); T=from_origin(712000,3616000,30,30); TO=from_origin(b[0],b[3],(b[2]-b[0])/w,(b[3]-b[1])/h); out=[]
def view(A,T0,sm):
    o=np.zeros((4,h,w),'f4'); [reproject(A[i].astype('f4'),o[i],src_transform=T0,src_crs=32642,dst_transform=TO,dst_crs=32642,src_nodata=0,resampling=Resampling.cubic) for i in range(4)]
    im=np.moveaxis(o,0,-1); lo=np.percentile(im[::5,::5],1,(0,1)); hi=np.percentile(im[::5,::5],99,(0,1)); im=np.clip((im-lo)/(hi-lo),0,1)**.8; N_,R_,G_,B_=[im[...,k] for k in range(4)]; v=np.stack([R_,.72*G_+.28*N_,.9*B_+.1*G_],-1); gy=v.mean(-1,keepdims=True); v=np.clip(gy+(v-gy)*.95,0,1)**.95; return Image.fromarray((v*255).astype('u1'))
for yr,t in((1990,'14 March 1990'),(2010,'5 March 2010')): i=y.index(yr); a=z['a'][i]; out.append((view([a[3],a[0],a[1],a[2]],T,1),t))
f=np.load('ch/data/s2_feb.npy'); out.append((view([f[3],f[0],f[1],f[2]],from_origin(706000,3636000,10,10),0),'23 March 2026'))
W=Image.new('RGB',(w*3+60,h+80),'#fff'); d=ImageDraw.Draw(W)
for j,(P,t) in enumerate(out): W.paste(P,(j*(w+30),80)); d.text((j*(w+30),60),t,font=F('Medium',54),fill='#1c1c1c',anchor='ls')
p=w/((b[2]-b[0])/5000); d.line((40,h+40,40+p,h+40),fill='#fff',width=9); d.text((40,h+26),'5 km',font=F('Medium',46),fill='#fff',stroke_width=3,stroke_fill='#222',anchor='ls')
W.save('ch/doc/fig/moves.jpg',quality=93); W.resize((1900,int(1900*W.height/W.width)),Image.LANCZOS).save('ch/tmp/f_moves.png')
