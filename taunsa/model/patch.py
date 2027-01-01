import sys; sys.path.insert(0,'ts/src'); from geo import *; import cv2; from scipy import ndimage as N
B=(664000,3372000,688000,3418000); h,w=9200,4800; z=np.load('ts/x/z.npz'); r0=(Y1-B[3])//10; c0=(B[0]-X0)//10; sl=np.s_[r0:r0+h//2,c0:c0+w//2]
up=lambda a,i=cv2.INTER_CUBIC:cv2.resize(a.astype('f4'),(w,h),interpolation=i); sm=lambda a,s:cv2.GaussianBlur(a.astype('f4'),(0,0),s)
S=np.load('ts/hr/ts_sr.npy',mmap_mode='r'); r,g,b,n=[np.asarray(S[i],'f4') for i in range(4)]; wi=(g-n)/(g+n+1); vi=(n-r)/(n+r+1); br=(r+g+b)/3
Z={k:sm(up(z[k][sl]),2)>.5 for k in('Barrage_Bela','Dhands','Chajrewali_Bela','Langah_Bela','Sheikhan_Bela','Bank_farms','River','All')}; A=Z['All']
c=up(np.load('ts/x/lc0.npy')[sl],cv2.INTER_NEAREST).astype('u1'); oc=sm(up(np.load('ts/x/occ10.npy')[sl]),8); S10=up(z['S10'][sl],cv2.INTER_NEAREST)
a=np.load('ts/data/s2_win.npy'); wm=up(mw(a)[sl]); del a; wat=((wm>.03)|(sm(wi,.8)>.06)); wat=N.binary_opening(wat,iterations=1); wat=N.median_filter(wat.astype('u1'),5)>0
bar=sm(br,1.5); t=np.percentile(bar[A&~wat][::50],[50,70,85]); print('br',t); v2=sm(vi,1.5); sand=(v2<.17)&~wat&((c==3)|(c==2)|(S10>0)|(bar>t[1]))
rg=np.random.default_rng(5); z_=lambda q:(q-q.mean())/q.std(); nz=lambda s:z_(cv2.resize(cv2.GaussianBlur(rg.standard_normal((h//4,w//4)).astype('f4'),(0,0),s/4),(w,h),interpolation=cv2.INTER_CUBIC))
n1=nz(80)*.45+nz(30)*.5+nz(10)*.5; n2=nz(60)*.55+nz(20)*.5+nz(8)*.25; tx=z_(np.clip(sm(br,2)/sm(br,30),.6,1.5))
dw=cv2.distanceTransform((~wat).astype('u1'),cv2.DIST_L2,5)*5; dl=cv2.distanceTransform(((~wat)&~sand).astype('u1'),cv2.DIST_L2,5)*5
rid=sm(br,1.3)-sm(br,22); rid=rid/rid[A].std(); rid=sm(np.clip(rid,-3,3),2); hi=z_(np.clip(-oc,-60,0))*.5+np.clip(dl/500,0,2)*.35; hi=hi+.38*Z['Chajrewali_Bela']+.18*Z['Langah_Bela']; O=np.zeros((h,w),'u1')
wild=Z['Barrage_Bela']|Z['Dhands']|Z['Chajrewali_Bela']|Z['Langah_Bela']|Z['River']
# wild ground: young grass near the river, tamarisk, then poplar, then shisham on the highest old ground, with lawns between
q=hi+n1*.75-.16*tx; O[wild]=5; O[wild&(q>.45)]=3; O[wild&(q>.85)]=2; O[wild&(q>1.35)]=1; O[wild&(n2>1.0)&(q>-.3)]=6; O[wild&(rid>.42)&(hi>-.3)&(S10<2)]=8; O[wild&(rid>.42)&(hi>-.3)&(S10<2)&(n2>.3)]=2; O[wild&(rid<-.75)&(q<1)&(S10<2)]=3; O[wild&(n2<-1.25)&(q<.9)]=3; O[wild&(dw<70+45*n2)&(n1>-.1)&(hi>-.25)]=8; O[wild&(dw<38+30*n1)&(n2>.35)&(S10<5)]=7
rv=Z['River']; O[rv&(S10>=1)&(O!=7)]=np.where(n2[rv&(S10>=1)&(O!=7)]>.75,3,5)
dh=Z['Dhands']; low=dh&(sm(up(mw(np.load('ts/data/s2_aug.npy'))[sl]),3)>-.28); print('dhand low',low.sum()/dh.sum()); O[dh]=np.where(q[dh]>1.0,2,np.where(q[dh]>.5,3,np.where(n2[dh]>.9,6,5))); O[dh&(dw<110+70*n1)]=7
# the island at the barrage keeps what grows there today
bb=Z['Barrage_Bela']&(c!=4); rd=bb&(v2<.33); O[bb&(v2>.42)]=3; O[bb&(v2>.5)]=8; k=bb&(v2<=.42)&(v2>.22); O[k]=np.where(n2[k]>1.2,6,np.where(n1[k]>.95,2,np.where(n1[k]<-.9,3,5)))
farm=Z['Sheikhan_Bela']|Z['Bank_farms']|(Z['River']&(c==4)&(np.arange(h)[:,None]<(B[3]-3391200)/5)); O[farm]=13; eg=cv2.distanceTransform(farm.astype('u1'),cv2.DIST_L2,5)*5; m=farm&(eg<75+55*n1)&(dw<420); O[m]=np.where(n2[m]>.55,8,np.where(n2[m]<-.6,3,5))
O[sand&A&~(farm&(eg>120))]=10; O[wat&A]=12
O=np.where(A,N.median_filter(O,5),0).astype('u1'); np.savez_compressed('ts/hr/patch_ts.npz',o=O)
NM={1:'shisham',2:'kikar wood',3:'tamarisk',5:'tall grass',6:'short grass',7:'reed',8:'poplar',10:'sand',12:'water',13:'farm plots'}; yc=B[3]-np.arange(h)[:,None]*5-2.5; tb={}
Z['River, lower']=Z['River']&(yc<3391200); Z['River, upper']=Z['River']&(yc>=3391200)
for k in Z:
    u,cn=np.unique(O[Z[k]],return_counts=True); tb[k.replace('_',' ')]={NM[int(x)]:int(round(y*25/AC)) for x,y in zip(u,cn) if x}; print(k,tb[k.replace('_',' ')],sum(tb[k.replace('_',' ')].values()))
json.dump(tb,open('ts/data/des.json','w'))
C={0:(235,235,235),1:(30,70,35),2:(90,125,60),3:(140,120,110),5:(205,185,110),6:(225,215,160),7:(110,160,110),8:(60,110,80),10:(248,240,225),12:(60,120,170),13:(200,140,80)}; v=np.array([C.get(i,(255,0,0)) for i in range(256)],'u1')[O[500:8400:5,1000:4200:5]]; cv2.imwrite('ts/x/cls.png',v[...,::-1])
