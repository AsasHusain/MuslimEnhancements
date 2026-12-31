from geo import *; import cv2; from scipy import ndimage as N
Z=gpd.read_file('ls/data/zones.gpkg').set_index('name').geometry; B=(196000,3228000,240000,3268000); h,w=8000,8800; T5=from_origin(B[0],B[3],5,5); R=lambda g:rasterize([(g,1)],(h,w),transform=T5)>0
sl=(slice((Y1-B[3])//10,(Y1-B[1])//10),slice((B[0]-X0)//10,(B[2]-X0)//10)); up=lambda a:cv2.resize(a.astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)
nx=np.zeros((h//2,w//2),'f4')-1; mn=np.zeros_like(nx)+9; wet=np.zeros_like(nx)
for k in('sep','feb','may','win'):
    a=np.asarray(s2(k,'r')[(slice(None),)+sl]); d=nd(a); nx=np.maximum(nx,d); mn=np.minimum(mn,d); wet=np.maximum(wet,mw(a)) if k!='x' else wet
S=np.load('ls/hr/ls_sr.npy',mmap_mode='r'); r=np.asarray(S[0],'f4'); g=np.asarray(S[1],'f4'); bl=np.asarray(S[2],'f4'); br=(r+g+bl)/3; sand=(r-bl)/(r+bl); nx=up(nx); mn=up(mn); wet=up(wet)
sm=lambda a,s:cv2.GaussianBlur(a,(0,0),s); loc=sm(br,2)/sm(br,60); np.save('ls/x/feat.npy',np.stack([nx[::4,::4],mn[::4,::4],wet[::4,::4],sm(br,1.2)[::4,::4],sm(sand,1.2)[::4,::4],loc[::4,::4]]))
A=R(Z['All'])|R(Z['Invited']); m=A&~R(Z['Ladam Sar'])&~R(Z['Ladam Sar East'])&~R(Z['North Forest'])&~R(Z['South Forest']); q=lambda a,p:np.percentile(a[m][::50],p); print('nx',q(nx,[5,25,50,75,95]),'br',q(br,[5,25,50,75,95]),'sand',q(sand,[2,5,10,25,50,75,95]),'loc',q(loc,[2,10,50,90,98]))
b1=sm(br,1.); s1=sm(sand,1.5); n1=sm(nx,1.2); O=np.full((h,w),5,'u1')            # dune grassland unless the picture says otherwise
sq=lambda p:q(s1,p); s2_=sm(sand,3); lo2=sm(br,2)/sm(br,45); O[(s2_<sq(17))]=6; O[(s2_<sq(9))&(n1<.2)]=9; O[(b1>q(b1,86))&(s2_<sq(24))&(n1<.17)]=10; O[(b1>q(b1,95))&(n1<.17)]=10
O[(lo2<.90)&(O==5)]=4; O[(lo2<.86)&(O==6)]=9; O[n1>.21]=3; O[n1>.36]=2; O[n1>.52]=1
lad=R(Z['Ladam Sar'])|R(Z['Ladam Sar East']); fo=R(Z['North Forest'])|R(Z['South Forest']); O[fo&(n1>.34)]=2; O[fo&(n1>.46)]=1; O[fo&(n1<=.34)&(n1>.2)]=3
t=lad; O[t]=np.where(n1[t]>.52,2,np.where(n1[t]>.24,11,np.where(s1[t]<sq(12),9,6)))
pl=R(Z['Ladam Sar']); ws=sm(wet,9); cen=np.zeros((h,w),'f4'); cy,cx=np.mgrid[0:h,0:w].astype('f4'); X=B[0]+cx*5; Y=B[3]-cy*5; 
z_=lambda a:(a-a[pl].mean())/a[pl].std(); rg=np.random.default_rng(11); lo_=lambda n,g:z_(cv2.resize(cv2.GaussianBlur(rg.standard_normal((h//8,w//8)).astype('f4'),(0,0),n/8),(w,h),interpolation=cv2.INTER_CUBIC))*g
sc=.35*z_(sm(ws,8))+lo_(70,.55)+lo_(28,.42)+lo_(12,.16)-3.2*np.maximum(0,np.hypot((X-202250-(Y-3250900)*.12)/1500,(Y-3250900)/3000)-.75); sc[~pl]=-9; th=np.sort(sc[pl])[::-1][int(1650*AC/25)]; wa=(sc>th)&pl; wa=N.binary_opening(wa,iterations=1); wa=N.binary_closing(wa,iterations=3); L,k=N.label(wa); z=N.sum(wa,L,range(1,k+1)); wa=np.isin(L,1+np.flatnonzero(z>500)); fine=cv2.GaussianBlur(np.random.default_rng(2).standard_normal((h,w)).astype('f4'),(0,0),9); fine/=fine.std()
dist=N.distance_transform_edt(~wa); O[pl&(dist<26+16*fine)&~wa]=7; O[wa]=12; isl=wa&(N.distance_transform_edt(wa)>14)&(fine>2.3); O[isl]=7
D=json.load(open('ls/data/gn.json')) if 0 else None
O=np.where(A,N.median_filter(O,5),0).astype('u1'); np.savez_compressed('ls/hr/patch_ls.npz',o=O)
NMs={1:'shisham',2:'frash/jand wood',3:'savanna',4:'phog',5:'dune grass',6:'clay grass',7:'reed',9:'lana',10:'dahar',11:'tall grass',12:'water'}
tb={}
for n in('Ladam Sar','Ladam Sar East','North Forest','South Forest','Panjkot','Shared Rohi','Invited'):
    k=O[R(Z[n])]; tb[n]={NMs.get(int(v),str(v)):int(round(c*25/AC)) for v,c in zip(*np.unique(k,return_counts=True)) if v}; print(n,tb[n])
import json; json.dump(tb,open('ls/data/des.json','w'))
C={0:(60,60,60),1:(40,80,40),2:(80,125,70),3:(150,160,80),4:(150,130,70),5:(215,185,120),6:(205,200,165),7:(120,160,90),9:(170,165,130),10:(250,248,240),11:(190,180,70),12:(60,120,170)}
v=np.array([C.get(i,(255,0,0)) for i in range(256)],'u1')[O[::5,::5]]; cv2.imwrite('ls/x/cls.png',v[...,::-1])
