# perspective of real ground. Returns distance, ground position and height for each pixel
import numpy as np,numba as nb
@nb.njit(cache=True,parallel=True,fastmath=True)
def cast(Z,X0,Y1,c,ex,ey,ez,az,pit,fov,W,H,far,zx):
    D=np.full((H,W),np.nan,np.float32); P=np.zeros((H,W,2),np.float32); hh,ww=Z.shape; f=W/2/np.tan(fov/2)
    for u in nb.prange(W):
        a=az+np.arctan((u-W/2)/f); ca=np.sin(a); cb=np.cos(a); k=np.cos(a-az); d=60.; top=H-1
        while d<far and top>=0:
            x=ex+ca*d; y=ey+cb*d; fx=(x-X0)/c-.5; fy=(Y1-y)/c-.5; i=int(fy); j=int(fx)
            if i<0 or j<0 or i>=hh-1 or j>=ww-1: break
            p=fy-i; q=fx-j; z=(Z[i,j]*(1-q)+Z[i,j+1]*q)*(1-p)+(Z[i+1,j]*(1-q)+Z[i+1,j+1]*q)*p
            e=(z*zx-ez)/(d*k); v=int(H/2-f*np.tan(np.arctan(e)-pit))
            if v<=top:
                for r in range(top,max(v,0)-1,-1): D[r,u]=d; P[r,u,0]=x; P[r,u,1]=y
                top=v-1
            d+=max(1.5,d*.0012)
    return D,P
