import sys; sys.path.insert(0,'ch/src'); from geo import *; import cv2; from scipy import ndimage as N; from rasterio.features import shapes
K=1000.; PG=lambda p:shapely.Polygon([(x*K,y*K) for x,y in p]).buffer(0)
c=np.load('ch/x/lc0.npy'); oc=np.load('ch/x/occ10.npy'); z=np.load('ch/x/yr.npz'); B=(714000,3588000,738000,3630000); ys=z['y']; S=z['s']
S10=np.zeros((H,W),'u1'); n=(S==1).sum(0).astype('u1'); r0=(Y1-B[3])//10; c0=(B[0]-X0)//10; S10[r0:r0+4200,c0:c0+2400]=cv2.resize(n,(2400,4200),interpolation=cv2.INTER_NEAREST)
# the old lake bowl, bank to bank, to the line of crops at the north
bowl=PG([(722.55,3591.1),(724.35,3591.15),(726.3,3590.95),(727.9,3590.35),(729.2,3589.6),(730.0,3589.85),(731.0,3590.35),(731.55,3591.1),(731.78,3592.3),(731.8,3593.4),(732.35,3594.2),(732.9,3595.3),(733.12,3596.6),(733.35,3597.7),(733.75,3598.45),(734.25,3598.95),(734.7,3599.6),(735.1,3600.6),(735.25,3602.2),(735.5,3603.6),(735.7,3605.2),(735.55,3606.6),(733.9,3606.5),(732.0,3606.3),(730.1,3606.1),(729.0,3606.3),(728.6,3606.3),(727.4,3605.4),(726.0,3604.9),(725.3,3604.3),(725.0,3603.4),(724.2,3603.2),(723.2,3604.0),(722.2,3604.1),(721.4,3603.0),(720.3,3602.2),(720.2,3601.3),(720.3,3600.2),(719.6,3599.2),(719.45,3598.3),(719.25,3597.3),(718.95,3596.5),(718.75,3595.6),(718.5,3594.9),(718.55,3593.7),(718.8,3592.95),(718.95,3592.85),(719.8,3592.85),(721.5,3592.15),(722.3,3591.6)])
bowl10=ras([bowl])>0
wet=np.isin(c,[1,2])|(S10>=1)
WL=ras([PG([(718.3,3592.5),(721.55,3592.0),(721.95,3594.15),(720.75,3596.1),(720.3,3596.0),(718.9,3596.3),(718.4,3595)])])>0
EL=ras([PG([(724.3,3591.1),(726.3,3590.9),(729.3,3589.4),(730.5,3589.8),(732,3590.5),(732.1,3593.6),(732.1,3594.3),(731.3,3594.2),(731.0,3595.6),(730.2,3596.3),(729.3,3595.9),(728.6,3595.5),(727.6,3595.0),(727.0,3594.4),(726.6,3594.2),(726.4,3594.2),(725.4,3593.1),(724.5,3592.3)])])>0
wl=WL&bowl10; el=EL&bowl10&((c<=2)|(oc>50)); el=N.binary_closing(el,iterations=8)&EL&bowl10
arm=PG([(719,3598),(721,3598),(724.6,3602.9),(724.2,3604.6),(723.3,3606.2),(723.4,3609),(723,3612),(723.2,3613.6),(720.8,3613.6),(720.8,3608),(721,3604),(719,3601)]).union(PG([(723.6,3604.2),(724.4,3603.2),(725.5,3603),(728.7,3602.6),(729.0,3601),(727.2,3598.5),(729.2,3604.9),(730.6,3607.2),(730.3,3609.2),(728.6,3610.8),(728.4,3613.6),(726,3613.6),(726.0,3611.5),(727.3,3609),(727.8,3607.3),(724.5,3605.5)]))
ARM=ras([arm])>0
riv=(bowl10|ARM)&~wl&~el&((S10>=2)|(c==1)|((c==2)&(S10>=1))|((c==3)&(S10>=1)))
yy,xx=np.mgrid[0:H,0:W]; X=X0+xx*10+5; Y=Y1-yy*10-5
riv&=~((X>728900)&(Y<3606400)&(Y>3594600)&(X<733000)); riv=N.binary_closing(np.pad(riv,20),iterations=4)[20:-20,20:-20]&(bowl10|ARM)&~wl&~el; riv=N.binary_opening(riv,iterations=1); core=N.binary_opening(riv,iterations=5); core=N.binary_dilation(core,iterations=7); riv&=core|ARM|(X>733000); riv|=(S10>=6)&bowl10&~wl&~el&(X>722000)&(X<729300); riv=cv2.medianBlur(riv.astype('u1'),7)>0; l,k=N.label(riv); sz=np.bincount(l.ravel()); riv=(l>0)&(sz[l]>800)
ho=~N.binary_dilation(riv); l,k=N.label(~riv); sz=np.bincount(l.ravel()); riv|=(sz[l]<500)&~riv
sh=bowl10&(Y<3594000)&(X>727000); el|=sh&N.binary_dilation(el,iterations=5); bowl10&=~(sh&~el); riv&=bowl10|ARM; riv&=~el; land=bowl10&~riv&~wl&~el
fr=PG([(725.0,3603.0),(726.4,3603.0),(727.5,3602.8),(728.6,3602.9),(729.3,3602.6),(730.0,3603.4),(730.7,3603.9),(731.9,3604.3),(732.9,3604.0),(733.9,3603.4),(734.6,3603.0),(735.4,3603.1),(736,3607),(724,3607)])
CL=(ras([fr])>0)&land&(X>725000)
mid=PG([(722.4,3593.0),(723.1,3592.9),(723.5,3594.8),(724.3,3596.2),(725.9,3596.9),(726.5,3597.6),(726.8,3599.4),(727.6,3600.0),(728.5,3600.9),(728.55,3602.0),(727.6,3602.75),(724.7,3603.0),(723,3604.4),(719,3603),(719,3597.5),(720.6,3597),(721.6,3595.6)])
CL|=land&(X>726500)&(X<729000)&(Y>3602450)&(Y<3603500); SL=(ras([mid])>0)&land&~CL
rest=land&~CL&~SL; BS=rest&(X>725300); WB=rest&~BS
HL=ras([PG([(716.5,3604.35),(717.5,3603.5),(718.3,3601.6),(718.9,3599.9),(719.33,3598.75),(719.1,3598.1),(718.2,3597.75),(717.75,3596.9),(717.6,3595.9),(717.55,3594.9),(717.0,3594.1),(716.4,3593.0),(716.0,3592.1),(714.6,3591.75),(712.9,3591.0),(711.9,3591.0),(711.9,3592.6),(713.0,3593.8),(713.6,3595.5),(713.9,3597.5),(714.0,3600.0),(713.95,3602.8),(714.2,3605.1),(714.8,3605.7),(715.7,3605.3),(716.0,3604.7)])])>0; HL&=~bowl10
M={'Chashma Jheel':el,'Kafirkot Jheel':wl,'Bansumbal Bela':BS|(WB&(X>724000)),'Silwan Bela':SL|(WB&(X<=724000)),'Chak Lawa':CL,'River':riv,'Kafirkot Hills':HL}; M['All']=np.any(list(M.values()),0)
b=np.load('ch/x/bc.npy'); ii=((Y1-b[:,1])/10).astype(int).clip(0,H-1),((b[:,0]-X0)/10).astype(int).clip(0,W-1)
f=np.load('ch/data/s2_feb.npy'); m_=np.load('ch/data/s2_may.npy'); w_=np.load('ch/data/s2_win.npy'); F,Mm,Wn=nd(f),nd(m_),nd(w_); crop=(F>.42)&(F-Mm>.15)&(mw(f)<0); crop=N.binary_opening(crop,iterations=1); np.save('ch/x/crop.npy',crop)
rows=[]
for nme,m in M.items():
    g=shapely.union_all([shapely.geometry.shape(q) for q,v in shapes(m.astype('u1'),m,transform=T)]).simplify(12).buffer(14).buffer(-14); ac=m.sum()*100/AC; rows.append(dict(name=nme,ac=ac,bld=int(m[ii].sum()),crop=float((crop&m).sum()*100/AC),geometry=g)); print(nme,round(ac),'bld',rows[-1]['bld'],'crop ac',round(rows[-1]['crop']),'never wet since84 %.2f'%(oc[m]==0).mean(),'>25%% %.2f'%(oc[m]>=25).mean())
gpd.GeoDataFrame(rows,crs=32642).to_file('ch/data/zones.gpkg'); np.savez_compressed('ch/x/z.npz',**{k.replace(' ','_'):v for k,v in M.items()},S10=S10,bowl=bowl10)
a=w_; im=np.stack([a[2],a[1],a[0]],-1).astype('f4'); lo=np.percentile(im[::20,::20],1,(0,1)); hi=np.percentile(im[::20,::20],99,(0,1)); im=np.clip((im-lo)/(hi-lo),0,1)**.75*255
P=dict(zip(M,[(230,120,0),(230,120,0),(60,200,60),(0,220,220),(0,0,230),(230,60,160),(120,120,250)]))
for k_,v in P.items():
    e=M[k_]; im[e]=im[e]*.7+np.array(v)*.3; ed=e&~N.binary_erosion(e,iterations=3); im[ed]=v
s=np.s_[2200:4750,500:3000]; cv2.imwrite('ch/tmp/z.png',cv2.resize(im[s].astype('u1'),(1700,1734),interpolation=cv2.INTER_AREA))
