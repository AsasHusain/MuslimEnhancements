# a true view: the real hills seen from a real place, before paint
import sys; sys.path[:0]=['hg/pt']; import numpy as np,cv2,view
Q=np.load('hg/data/dem.npy').astype('f8'); rng=np.random.default_rng(2)
def nz(h,w,s): q=cv2.GaussianBlur(rng.standard_normal((h,w)).astype('f4'),(0,0),s); return q/q.std()
Z=cv2.resize(Q,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); Zs=cv2.GaussianBlur(Z,(0,0),2)
gy,gx=np.gradient(Zs,5); sl=np.hypot(gx,gy); 
def crag(s,a): q=1-np.abs(nz(*Z.shape,s)); return (q-q.mean())*a
Zc=(crag(22,11)+crag(10,6.5)+crag(5,3.2)+crag(2.4,1.3))*np.clip((sl-.12)/.4,0,1); Z2=Zs+Zc
import numba as nb
@nb.njit(parallel=True,cache=True)
def shade(Z,lx,ly,el,c):
    "1 in sun, 0 in the shadow another hill throws"
    h,w=Z.shape; o=np.ones((h,w),np.float32); t=np.tan(el)
    for i in nb.prange(h):
        for j in range(w):
            z=Z[i,j]; d=3.; m=1.
            while d<330:
                a=int(i-ly*d); b=int(j+lx*d)
                if a<0 or b<0 or a>=h or b>=w: break
                g=(z+d*c*t-Z[a,b])/(d*c*.05+2)
                if g<m: m=g
                if m<0: break
                d*=1.045; d+=.6
            o[i,j]=max(m,0.)
    return o
def look(ex,ey,up,tx,ty,pit,fov,W,H,far=16000,zx=1.25):
    i,j=int((2834000-ey)/5),int((ex-745000)/5); ez=Z2[i,j]*zx+up; az=np.arctan2(tx-ex,ty-ey); D,P=view.cast(Z2,745000.,2834000.,5.,ex,ey,ez,az,np.radians(pit),np.radians(fov),W,H,far,zx); return D,P,az,ez
if __name__=='__main__':
    for n,a in enumerate(((755200,2823150,60,752900,2824250,2,62),(754400,2823300,140,752700,2824350,0,60),(756900,2822900,260,752900,2824400,-3,55),(753560,2824300,45,752700,2824260,6,70))):
        D,P,az,ez=look(*a,900,520); x=((P[...,0]-745000)/5).astype(int); y=((2834000-P[...,1])/5).astype(int); L=np.clip(.35+.9*(-gx*-.8+gy*.5)/np.sqrt(1+sl**2)*1+.2,0,1); im=L[y.clip(0,5199),x.clip(0,4399)]*np.exp(-D/15000)+.75*(1-np.exp(-D/15000)); im[np.isnan(D)]=1; cv2.imwrite(f'hg/tmp/sc{n}.png',im*255); print(n,round(ez),np.nanmax(D))
def gorge(out,cam,W,H,sun=(-.35,-.85),elev=17,warm=1.,seed=5,scale=1.,light=.55,river=True):
    import brush as BR,time; t0=time.time(); D,P,az,ez=look(*cam,W,H); rng=np.random.default_rng(seed); sky=np.isnan(D); D=np.where(sky,2e4,D); ix=((P[...,0]-745000)/5); iy=((2834000-P[...,1])/5); S=lambda a:cv2.remap(a.astype('f4'),ix.astype('f4'),iy.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    lx,ly=np.array(sun)/np.hypot(*sun); el=np.radians(elev); cs=S(cv2.GaussianBlur(shade(Z2,lx,ly,el,5.),(0,0),.8)); st=np.sin(Zs/13+nz(*Zs.shape,60)*2.2+nz(*Zs.shape,14)*.5)*np.clip(sl/.5-.5,0,1); gy2,gx2=np.gradient(Z2,5); a=S(gx2)*1.25; b_=S(gy2)*1.25; n=np.sqrt(1+a*a+b_*b_); sh=((-a*lx+b_*ly)*np.cos(el)+np.sin(el))/n; sh=np.where(sh>0,sh,0)*cs
    cls=np.load('hg/tmp/cls.npy'); bb=(745300,2815700,762500,2830500); cx=(P[...,0]-bb[0])/(bb[2]-bb[0])*cls.shape[1]; cy=(bb[3]-P[...,1])/(bb[3]-bb[1])*cls.shape[0]; k=cv2.remap(cls.astype('u1'),cx.astype('f4'),cy.astype('f4'),cv2.INTER_NEAREST,borderValue=9)
    C={1:'#4c7044',2:'#7b8748',3:'#938a58',4:'#b8925e',5:'#d3b06c',6:'#c9bf70',7:'#8ba363',8:'#547f4c',9:'#c48e66',10:'#e6c798',12:'#3f93a3',13:'#ecd6ab',14:'#9a9558',0:'#c89a70'}; r=np.zeros((H,W,3),'f4')
    for q,c in C.items(): r[k==q]=BR.hx(c)
    r=cv2.GaussianBlur(r,(0,0),2.5*scale); stp=S(sl); r=r*(1-np.clip(stp-.35,0,.6)[...,None])+BR.hx('#c98d63')*np.clip(stp-.35,0,.6)[...,None]; r*=(1+.09*S(st)[...,None]); amb=np.clip(.52+.22*S(cv2.GaussianBlur((Zs-cv2.GaussianBlur(Zs,(0,0),30)).astype('f4'),(0,0),2))/22-.10*a,.3,.9)[...,None]; L=np.clip(sh/.62,0,1.15)[...,None]; r=r*(amb*np.array([.74,.74,1.02])*.92+L*np.array([.98,.80,.56])*.98*warm)+(1-np.clip(L,0,1))*np.array([.035,.03,.085])
    fog=(1-np.exp(-np.maximum(D-400,0)/6500))[...,None]; r=r*(1-fog)+np.array([.80,.67,.66])*fog*.92+r*0
    v=np.linspace(0,1,H)[:,None,None]; hz=np.argmax(~sky,0).mean()/H; t=np.clip(v/max(hz,.05),0,1)**1.25; s_=np.array([.36,.52,.68])*(1-t)+np.array([1.,.83,.62])*t; yy,xx=np.mgrid[0:H,0:W]; cl=np.zeros((H,W),'f4')
    for q,(sx,sy) in enumerate(((330,40),(150,17),(60,7))): cl+=cv2.GaussianBlur(rng.standard_normal((H,W)).astype('f4'),(0,0),sigmaX=sx*scale,sigmaY=sy*scale)*[sx*sy*.9,sx*sy*.45,sx*sy*.22][q]**.5*3 if 0 else (lambda g:g/g.std()*[.6,.35,.18][q])(cv2.GaussianBlur(rng.standard_normal((H,W)).astype('f4'),(0,0),sigmaX=sx*scale,sigmaY=sy*scale))
    cm=np.clip(cl-.25,0,1)[...,None]; s_=s_*(1-cm*.8)+(np.array([1.,.90,.80])*(1-.25*(1-t))-np.clip(cl-.9,0,1)[...,None]*np.array([.22,.25,.14]))*cm*.8; r=np.where(sky[...,None],s_,r).astype('f4')
    # strokes: fall of each slope on the ground, drift of the wind in the sky
    e=S(cv2.GaussianBlur(gx.astype('f4'),(0,0),6)),S(cv2.GaussianBlur(gy.astype('f4'),(0,0),6)); f=W/2/np.tan(np.radians(cam[6])/2); ca,sa=np.cos(az),np.sin(az); dx,dy=-e[0],e[1]; rt=dx*ca-dy*sa; fw=dx*sa+dy*ca; dz=-(e[0]**2+e[1]**2); u=rt; w_=-dz*1.25+fw*np.maximum((ez-S(Zs)*1.25)/np.maximum(D,50),0)*-1; th=np.arctan2(w_+1e-4,u+1e-5); th=np.where(sky,.10*np.sin(xx/(190*scale))-.05,th).astype('f4'); cosx,sinx=cv2.GaussianBlur(np.cos(2*th),(0,0),7*scale),cv2.GaussianBlur(np.sin(2*th),(0,0),7*scale); th=(np.arctan2(sinx,cosx)/2).astype('f4')
    c,h,n=BR.paint(r,ground=(.60,.40,.28),sizes=tuple(s*scale for s in(40,21,11,6,3.2)),ext=th,w=np.full((H,W),.95),jit=.07,hv=.028,length=8.5,fid=(0,.045,.05,.07,.095),dens=1.5,wob=.14); print('strokes',n,round(time.time()-t0))
    return c,h,D,P,k,sky,az,ez,BR,f,t0,L[...,0]
def project(x,y,cam,az,ez,W,H,f,dz=0):
    i=((2834000-np.asarray(y))/5).astype(int).clip(0,5199); j=((np.asarray(x)-745000)/5).astype(int).clip(0,4399); z=Z2[i,j]*1.25+dz; dx=x-cam[0]; dy=y-cam[1]; fw=dx*np.sin(az)+dy*np.cos(az); rt=dx*np.cos(az)-dy*np.sin(az); return W/2+f*rt/fw, H/2-f*np.tan(np.arctan((z-ez)/fw)-np.radians(cam[5])), fw
