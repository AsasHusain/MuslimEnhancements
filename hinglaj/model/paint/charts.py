# the five charts, laid in with a flat brush; the numbers are the same
import sys; sys.path[:0]=['hg/pt']; import fig as FG,brush as BR,re; s=open('hg/src/charts.py').read()
def sub(a,b): global s; assert a in s,a[:60]; s=s.replace(a,b)
sub("a.plot(np.arange(N)/24,Q[:N]/1000,color=c,lw=2)","a.fill_between(np.arange(N)/24,Q[:N]/1000,0,color={'#b3261e':'#c4452f'}.get(c,'#3c7a46'),lw=0,zorder=2 if c=='#b3261e' else 2.5); a.plot(np.arange(N)/24,Q[:N]/1000,color=c,lw=1.6,zorder=2.6); QQ.append(Q[:N]/1000)"); sub("f,a=plt.subplots(figsize=(7.4,3.1)); N=24*12;","QQ=[]; f,a=plt.subplots(figsize=(7.4,3.1)); N=24*12;")
sub("edgecolor='white',lw=1.2","edgecolor='none'"); sub("alpha=.16,lw=0); a.fill","lw=0); a.fill"); sub("where=yv>=0,color='#2c6b3c',alpha=.16","where=yv>=0,color='#7da365'"); sub("where=yv<0,color='#b3261e'","where=yv<0,color='#d98a6c'"); sub("lw=.8); a.fill_between","lw=.8,zorder=4); a.fill_between"); sub("color='#2c6b3c',lw=2)\nfor v,t","color='#1f5230',lw=2.6)\nfor v,t")
sub("color='#ddd',lw=.6,ymax=.93,zorder=0","color='#ddd',lw=.6,ymax=.93,zorder=4.5,alpha=.0"); sub("color='#b5651d',lw=.7,zorder=1","color='#8a4a1c',lw=.8,zorder=4.2")
sub("'#6f8f5c'","'#7f9c4e'"); sub("'#c9a877'","'#dba85a'"); sub("'#4d9098'","'#2f8296'"); sub("'#e6cfa8'","'#efcf96'")
sub(",6.1,26)",",8.55,112)"); sub("a.set_xlim(0,12); a.set_ylim(0,225)","a.annotate('',(10.95,1),(9.9,98),arrowprops=dict(arrowstyle='-',lw=.7,color='#444',shrinkA=0,shrinkB=0)); a.set_xlim(0,12); a.set_ylim(0,225)"); sub("bbox=dict(fc='white',ec='none',pad=.8),zorder=2","bbox=dict(fc='white',ec='none',pad=.8),zorder=5")
def crowd(c,h,m,H):
    import numpy as np
    r=np.random.default_rng(2); q=QQ[0]; n=int(q.sum()/24*6.5); t=r.choice(len(q),n,p=q/q.sum()); x=(t+r.random(n))/24; y=r.random(n)**.9*q[t]; g_=y>9; x,y,t=x[g_],y[g_],t[g_]; n=len(x); P=a.transData.transform(np.c_[x,y])*330/f.dpi; X,Y=P[:,0],H-P[:,1]; o=np.argsort(Y); X,Y=X[o],Y[o]
    pal=np.array([BR.hx(v) for v in('#f7efdd','#f2dfb4','#8f1f1c','#e07a2e','#e9b04a')])[r.choice(5,n,p=(.34,.2,.2,.16,.1))]; BR.dabs(c,h,X,Y+4,np.full(n,4.6),pal,np.full(n,1.57)+r.normal(0,.12,n),ln=3.,jit=.06); BR.dabs(c,h,X,Y-5.5,np.full(n,2.6),np.tile(BR.hx('#4a2c20'),(n,1)),np.zeros(n),asp=.9,ln=1.8)
O=dict(crowd=dict(after=crowd,ang=1.45),income=dict(ang=0.,length=14),price=dict(ang=0.,length=14,sizes=(24,13,6,3.2)),earn=dict(ang=1.2,length=7),year=dict(ang=0.,length=14))
s=re.sub(r"f\.savefig\('hg/doc/fig/(\w+)\.png',dpi=330\)",r"FG.chart(f,330,'hg/art/\1',a,**O['\1'])",s); exec(s)
