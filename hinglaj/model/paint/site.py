# the temple valley, painted: real slopes, hipped roofs lit from the north west, every tree a cluster of dabs
import sys; sys.path[:0]=['hg/pt']; import fig as FG,brush as BR; DPI=int(sys.argv[1]) if len(sys.argv)>1 else 290
s=open('hg/src/site.py').read(); s=s[:s.index("f.savefig('hg/doc/fig/site.png'")]
def sub(a,b,n=None):
    global s; assert a in s,a[:60]; s=s.replace(a,b)
sub('lost children, cloth loans','lost children, spare dress')
sub("lo,hi=np.array([.80,.72,.60]),np.array([.965,.935,.865]); im=lo+(hi-lo)*(sh[...,None]**.85); flat=np.array([.945,.915,.845]);","v_=d/7.5+.5*np.sin(np.arange(d.shape[1])/70)[None]; bd=(np.sin(v_*2)*.5+np.sin(v_*5.3)*.3)*np.clip(st*1.3-.35,0,1); u_=np.clip(sh*1.12-.06+bd*.10,0,1)[...,None]; lo,hi=np.array([.44,.33,.38]),np.array([.99,.80,.55]); mid=np.array([.80,.56,.40]); im=np.where(u_<.55,lo+(mid-lo)*u_/.55,mid+(hi-mid)*(u_-.55)/.45); flat=np.array([.93,.80,.60]);")
sub("colors='#8b7355',linewidths=.28","colors='#8b7355',linewidths=0")
sub("colors='#7a6246',linewidths=.6","colors='#5c4432',linewidths=.5,alpha=.55")
sub("fontsize=6.2","fontsize=6.6")
sub("poly(flood,'#7fb0c0','none',z=1.6,alpha=.28)","poly(flood,'#8fb39a','none',z=1.6,alpha=.55)"); sub("poly(bed,'#ddd2bd','#a08e70',.5,z=2)","poly(bed,'#efdcb6','#a08458',.5,z=2)"); sub("poly(wl.buffer(1.5),'#6fa3ad','none',z=2.1)","poly(wl.buffer(2.3),'#2f8296','none',z=2.1)")
sub("fc='#b8a98c',ec='none',zorder=2.05","fc=rng.choice(['#b89f78','#fbeccb','#a08a6e']),ec='none',zorder=2.05")
sub("'#f4ead6','#8c7a5e',.7,z=2.5","'#f6e2bb','#8c6a44',.7,z=2.5"); sub("'#f7efdf','#8c7a5e',.6,z=2.5","'#f8e8c8','#8c6a44',.6,z=2.5"); sub("fc='#efe2c8'):\n","fc='#f0d3a2'):\n")
# hipped roofs with four planes of light
sub("    if hip:\n","    if hip and not isinstance(fc,tuple):\n"); sub("        for s_,t_ in((A_,B_)","        g0=np.array(matplotlib.colors.to_rgb(fc)); cc=np.array(c_).mean(0)\n        for tri in((c_[0],c_[1],B_,A_),(c_[1],c_[2],B_),(c_[2],c_[3],A_,B_),(c_[3],c_[0],A_)):\n            q_=np.array(tri); n_=q_[:2].mean(0)-cc; n_/=np.hypot(*n_); l=n_@np.array([-.7,.7]); pg=shapely.Polygon(q_).intersection(g); poly(pg,tuple(np.clip(g0*(1+.30*l)+(0 if l>0 else -l*np.array([0,0,.07])),0,1)),'none',z=z+.02)\n        for s_,t_ in((A_,B_)")
sub("house(g,'#cfc6b6','#5c5346')","house(g,'#d3bfa3','#4a3c34')"); sub("'#d98e4a','#3a1d0c',z=4.5","'#d2702f','#3a1d0c',z=4.5"); sub("house(NEW[k],'#e9b25f'","house(NEW[k],'#eeb04a'"); sub("house(nv,'#e9b25f'","house(nv,'#eeb04a'"); sub("house(yj,'#e9b25f'","house(yj,'#eeb04a'"); sub("house(hp,'#e9b25f'","house(hp,'#eeb04a'")
sub("poly(af.translate(g,sh,-sh),'#3a2e20','none',z=z-.3,alpha=.35)","poly(shapely.union_all([af.translate(g,u*sh*1.5,-u*sh*1.5) for u in np.linspace(.1,1,6)]),'#43304a','none',z=z-.3,alpha=.55)")
i=s.index("pts.append((x,y,r_)); cc="); j=s.index("\nGR=",i); s=s[:i]+"pts.append((x,y,r_)); TR.append((x,y,r_,cols[rng.integers(len(cols))]))"+s[j:]; s=s.replace("USE={};","TR=[]; USE={};")
sub("a.add_patch(Circle((x,y),rng.uniform(.7,1.6),fc='#8f9a68',ec='#6a7449',lw=.2,zorder=2.3)); n+=1","TH.append((x,y,rng.uniform(1.,2.2))); n+=1"); s=s.replace("TR=[];","TR=[]; TH=[];")
for a,b in(("('#d98e4a','#3a1d0c','-'","('#d2702f','#3a1d0c','-'"),("('#e9b25f','#3a1d0c','-'","('#eeb04a','#3a1d0c','-'"),("('#cfc6b6','#5c5346','-'","('#d3bfa3','#4a3c34','-'"),("('#7fb0c0','#3f7d92'","('#8fb39a','#3f7d92'")): sub(a,b)
s=s.replace("alpha=.6 if i==4 else 1","alpha=.8 if i==4 else 1"); exec(s)
from matplotlib.lines import Line2D; from matplotlib.contour import ContourSet
LT=lambda x: x.get_zorder()>=6.9 or (isinstance(x,Line2D) and x.is_dashed()) or isinstance(x,ContourSet) or (isinstance(x,MP) and x.get_linestyle() not in('-','solid'))
def ext(H,W,B_):
    x0,y0,x1,y1=B_[0]; r0,r1=int(ex[3]-Y1),int(ex[3]-Y0); c0,c1=int(X0-ex[0]),int(X1-ex[0]); g1,g2=[cv2.resize(cv2.GaussianBlur(q_[r0:r1,c0:c1].astype('f4'),(0,0),5),(x1-x0,y1-y0)) for q_ in(gy,gx)]; o=np.zeros((H,W),'f4'); o[y0:y1,x0:x1]=np.arctan2(g1,g2); return o
def after(c,h,f,axs,dpi,H):
    k=dpi*16.5*.976/990; X,Y=FG.topx(a,f,dpi,H,[t[0] for t in TH[::2]],[t[1] for t in TH[::2]]); BR.crowns(c,h,X,Y,np.array([t[2] for t in TH[::2]])*k*np.random.default_rng(1).uniform(.7,1.5,len(TH[::2])),['#8a9450','#747f44','#a3a05c'],n=9,size=.4,seed=4)
    G=sorted(TR,key=lambda t:-t[1]); X,Y=FG.topx(a,f,dpi,H,[t[0] for t in G],[t[1] for t in G]); dark=np.array([t[3] in('#3f6f46','#4b7d4c') for t in G])
    for m,co in((~dark,['#5d8a42','#4c7c40','#7c9a4a','#6a9458','#8ca552']),(dark,['#2f6a40','#3c7746','#4a8448'])): BR.crowns(c,h,X[m],Y[m],np.array([t[2] for t in G])[m]*k*1.06,co,n=34,size=.27,seed=7)
q=DPI/290; FG.compose(f,DPI,'hg/art/site',[a],LT,wax=[k],ext=ext,w=.8,sizes=tuple(v*q for v in(38,20,10,5.5,2.6)),after=after,line=.45,ground='#a9683f')
