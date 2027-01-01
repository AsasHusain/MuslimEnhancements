import sys; sys.path.insert(0,'ch/src'); from geo import *; import cv2; from scipy import ndimage as N
B=(710000,3587000,738000,3616000); h,w=5800,5600; z=np.load('ch/x/z.npz'); r0=(Y1-B[3])//10; c0=(B[0]-X0)//10; sl=np.s_[r0:r0+h//2,c0:c0+w//2]
up=lambda a,i=cv2.INTER_CUBIC:cv2.resize(a.astype('f4'),(w,h),interpolation=i); sm=lambda a,s:cv2.GaussianBlur(a.astype('f4'),(0,0),s)
S=np.load('ch/hr/ch_sr.npy',mmap_mode='r'); r,g,b,n=[np.asarray(S[i],'f4') for i in range(4)]; wi=(g-n)/(g+n+1); vi=(n-r)/(n+r+1); br=(r+g+b)/3
Z={k:sm(up(z[k][sl]),2)>.5 for k in('Chashma_Jheel','Kafirkot_Jheel','Bansumbal_Bela','Silwan_Bela','Chak_Lawa','River','Kafirkot_Hills','All')}; A=Z['All']
c=up(np.load('ch/x/lc0.npy')[sl],cv2.INTER_NEAREST).astype('u1'); oc=sm(up(np.load('ch/x/occ10.npy')[sl]),8); S10=up(z['S10'][sl],cv2.INTER_NEAREST); crop=up(np.load('ch/x/crop.npy')[sl],cv2.INTER_NEAREST)>0
a=np.load('ch/data/s2_win.npy'); wm=up(mw(a)[sl]); del a; hl=Z['Kafirkot_Hills']; wat=((wm>.05)|(sm(wi,.8)>.10))&~hl; wat=N.binary_opening(wat,iterations=1); wat=N.median_filter(wat.astype('u1'),5)>0
rg=np.random.default_rng(7); z_=lambda q:(q-q.mean())/q.std(); nz=lambda s:z_(cv2.resize(cv2.GaussianBlur(rg.standard_normal((h//4,w//4)).astype('f4'),(0,0),s/4),(w,h),interpolation=cv2.INTER_CUBIC))
n1=nz(80)*.45+nz(30)*.5+nz(10)*.5; n2=nz(60)*.55+nz(20)*.5+nz(8)*.25
bar=sm(br,1.5); v2=sm(vi,1.5); t=np.percentile(bar[Z['River']&~wat][::50],[50,70]); sand=(v2<.17)&~wat&((c==3)|(c==2)|(S10>0))&(bar>t[0]*.9)&Z['River']
red=sm(r/(g+1),1.5); R0=z_(red[Z['Bansumbal_Bela']&~wat][::30]); rs=red[Z['Bansumbal_Bela']&~wat]; rq=(red-rs.mean())/rs.std(); print('red',rs.mean(),rs.std())
dw=cv2.distanceTransform((~wat).astype('u1'),cv2.DIST_L2,5)*5; hi=z_(np.clip(-oc,-60,0))
O=np.zeros((h,w),'u1'); bowl=A&~hl
# what grows now leads: red brown is tamarisk in winter, dull green near the lake is reed
q=rq*.8+n1*.35; d=Z['Bansumbal_Bela']|Z['Silwan_Bela']|Z['Chak_Lawa']
O[bowl]=5; O[d&(q>.55)]=3; O[d&(n2>1.05)&(hi>-.2)]=6
q2=hi*.7+n1*.75; old=(crop|(c==4))&d; O[old]=5; O[old&(n2<-.9)]=3; O[old&(n2>1.0)]=6; O[old&(q2>.75)]=8; O[old&(q2>1.35)]=2; O[old&(q2>1.95)]=1
O[d&(dw<85+50*n2)&(n1>-.15)&(hi>-.6)]=8; O[d&(q2>1.55)&~old]=2
yy=(B[3]-np.arange(h)[:,None]*5); xx=(B[0]+np.arange(w)[None]*5); lake=Z['Chashma_Jheel']|Z['Kafirkot_Jheel']; dl=cv2.distanceTransform((~(lake&wat)).astype('u1'),cv2.DIST_L2,5)*5
O[d&(dl<420+420*n1)&(xx>726500)]=7; O[d&(oc+9*n1>19)&(rq<.9)&(xx>728600)&(yy<3601800)]=7; O[d&(dw<32+30*n1)&(n2>.2)]=7
O[lake&~wat]=7; O[lake&~wat&(n1>.8)]=5
rv=Z['River']; O[rv]=np.where(n2[rv]>.6,3,5); O[rv&(dw<60+40*n2)&(S10<2)&(n1>.2)]=8; O[rv&(S10==0)&(n1>.9)]=8
O[sand&A]=10; O[wat&A]=12
cl=Z['Chak_Lawa']&(crop|(c==4)); cl=N.binary_closing(cl,iterations=4)&Z['Chak_Lawa']&~wat; O[cl]=13
# hills: phulai and sanatha in the gullies, bare rock between, wood on shaded ground
lo=sm(br,2)/sm(br,40); O[hl]=9; t4=np.percentile(v2[hl][::30],[22,70]); O[hl&((v2>t4[0])|(lo<.88))]=4; O[hl&((v2>t4[1])|(lo<.78))&(n1>-.3)]=14
O=np.where(A,N.median_filter(O,5),0).astype('u1'); np.savez_compressed('ch/hr/patch_ch.npz',o=O)
NM={1:'shisham',2:'kikar wood',3:'tamarisk',5:'tall grass',6:'short grass',7:'reed',8:'poplar',9:'rock',4:'scrub',14:'phulai wood',10:'sand',12:'water',13:'farm plots'}; tb={}
for k in Z:
    u,cn=np.unique(O[Z[k]],return_counts=True); tb[k.replace('_',' ')]={NM[int(x)]:int(round(y*25/AC)) for x,y in zip(u,cn) if x}; print(k,tb[k.replace('_',' ')],sum(tb[k.replace('_',' ')].values()))
json.dump(tb,open('ch/data/des.json','w'))
C={0:(235,235,235),1:(30,70,35),2:(90,125,60),3:(140,120,110),4:(170,165,120),9:(200,185,170),14:(100,120,70),5:(205,185,110),6:(225,215,160),7:(110,160,110),8:(60,110,80),10:(248,240,225),12:(60,120,170)}; v=np.array([C.get(i,(255,0,0)) for i in range(256)],'u1')[O[::4,::4]]; cv2.imwrite('ch/tmp/cls.png',v[...,::-1])
