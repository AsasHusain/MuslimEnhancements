import sys; sys.path.insert(0,'ch/src'); from geo import *
z=np.load('ch/x/yr.npz'); ys=z['y']; kp=~np.isin(ys,[2019,2021]); S=z['s'][kp]==1; ys=ys[kp]; q=np.load('ch/x/z.npz'); r0=(Y1-3630000)//10; c0=(714000-X0)//10
d=lambda k:q[k][r0:r0+4200,c0:c0+2400][::2,::2]; Cc=d('All')&~d('Kafirkot_Hills')&~d('Chashma_Jheel')&~d('Kafirkot_Jheel'); f=400/AC; cr={}
for i,a in enumerate(ys):
    for j,e in enumerate(ys):
        if j>i: l=~S[i]&Cc; cr.setdefault(int(e-a),[]).append(float((l&S[i+1:j+1].any(0)).sum()/l.sum()))
R={k:[float(np.mean(v)),min(v),max(v)] for k,v in sorted(cr.items())}; print({k:[round(x,3) for x in v] for k,v in R.items()})
Y=[(int(ys[i+1]),int(ys[i+1]-ys[i]),float((~S[i]&S[i+1]&Cc).sum()*f),float((S[i]&~S[i+1]&Cc).sum()*f)) for i in range(len(ys)-1)]; print([tuple(round(v) for v in y) for y in Y]); P={}
for k in('Bansumbal_Bela','Silwan_Bela','Chak_Lawa'): D=d(k); l=~S[0]&D; P[k]=float((l&S.any(0)).sum()/l.sum()); print(k,P[k])
json.dump(dict(surv=R,yearly=Y,parts=P),open('ch/data/river.json','w'))
# crops of March 2026 that the river covers in Dec 2026
c=np.load('ch/x/crop.npy'); w=np.load('ch/data/s2_win.npy'); w=mw(w)>.05; o=np.load('ch/x/occ10.npy'); L={}
for k in('Bansumbal_Bela','Silwan_Bela','Chak_Lawa','River'): m=q[k]; L[k]=[float((c&m).sum()*100/AC),float((c&m&w).sum()*100/AC),float((c&m&(o>=5)).sum()*100/AC)]
print(L); json.dump(L,open('ch/data/loss.json','w'))
