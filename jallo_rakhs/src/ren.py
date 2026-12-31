import sys; sys.path.insert(0,'jl/src'); from base import *
import cv2,glob,functools; from PIL import Image,ImageDraw,ImageFont; from shapely.geometry import box,Point,LineString
F_=glob.glob('/usr/share/fonts/**/Inter*.otf',recursive=True)+glob.glob('/tmp/claude-0/s/057566166854/scratchpad/**/Inter*.otf',recursive=True)
@functools.lru_cache(None)
def F(w,s):
    p=[f for f in F_ if f.endswith(f'InterDisplay-{w}.otf')] or [f for f in F_ if f.endswith(f'Inter-{w}.otf')]; return ImageFont.truetype(p[0],int(s))
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],'f4')
HC={1:'#4c8453',2:'#9aa257',3:'#dcd08a',4:'#8fbf9f',5:'#4f97bf',6:'#d99a55',7:'#c3dd7c',8:'#e6e0a4',9:'#efe3b0',10:'#5fae93',11:'#7f9fb4'}
HN={1:'Broadleaf woodland',2:'Rakh thorn woodland',3:'Grassland with scattered trees',4:'Wet meadow and reeds',5:'Pond',6:'Village orchard and nursery',7:'Visitor meadow',8:'Hay meadow, low-spray farming',10:'Reed bed for cleaning water',11:'Settling pond'}
G='jl/gis/jallo.gpkg'; LY={k:gpd.read_file(G,layer=k) for k in('plots','links','trails','gates','hides','reserves','quiet','homes_kept')}
D_=np.load('jl/data/design.npz'); O=D_['O']; farm=D_['farm']; pk=D_['pk']; z=np.load('jl/data/s2.npz'); LC=np.load('jl/data/lc.npz')
@functools.lru_cache(None)
def lay(n): return rd(n)
from rasterio import features as _f; from rasterio.transform import from_bounds as _fb
PKP=shapely.union_all([shapely.geometry.shape(g) for g,v in _f.shapes(pk.astype('u1'),mask=pk,transform=_fb(*B,2600,3000))]).simplify(12)
class M:
    def __init__(s,x0,y0,x1,y1,res):
        s.b=(x0,y0,x1,y1); s.r=res; s.W=int((x1-x0)/res); s.H=int((y1-y0)/res); s.im=np.ones((s.H,s.W,3),'f4')*hx('#f4efe3'); s.box=box(*s.b); s.taken=[]; s.rng=np.random.default_rng(3)
        gx=(x0+(np.arange(s.W)+.5)*res-B[0])/10-.5; gy=(B[3]-(y1-(np.arange(s.H)+.5)*res))/10-.5; s.mx,s.my=np.meshgrid(gx.astype('f4'),gy.astype('f4'))
    def samp(s,a,it=cv2.INTER_CUBIC): return cv2.remap(a.astype('f4'),s.mx,s.my,it,borderMode=cv2.BORDER_REPLICATE)
    def px(s,c): c=np.asarray(c)[...,:2]; return np.stack([(c[...,0]-s.b[0])/s.r,(s.b[3]-c[...,1])/s.r],-1)
    def put(s,m,c,a=1.): m=np.clip(m,0,1)[...,None]*a; s.im=s.im*(1-m)+(hx(c) if isinstance(c,str) else c)*m
    def mask(s,gs):
        m=np.zeros((s.H,s.W),'u1')
        for g in gs:
            for p in shapely.get_parts(g):
                if p.geom_type!='Polygon' or p.is_empty: continue
                bx=p.bounds
                if bx[0]>s.b[2] or bx[2]<s.b[0] or bx[1]>s.b[3] or bx[3]<s.b[1]: continue
                e=np.round(s.px(p.exterior.coords)*16).astype('i4')
                if not len(p.interiors): cv2.fillPoly(m,[e],255,cv2.LINE_AA,4); continue
                x0,y0=np.maximum(e.min(0)//16-2,0); x1=min(s.W,e[:,0].max()//16+3); y1=min(s.H,e[:,1].max()//16+3)
                if x1<=x0 or y1<=y0: continue
                t=np.zeros((y1-y0,x1-x0),'u1'); o=np.array([x0,y0])*16; cv2.fillPoly(t,[(e-o).astype('i4')],255,cv2.LINE_AA,4)
                for i in p.interiors: cv2.fillPoly(t,[(np.round(s.px(i.coords)*16)-o).astype('i4')],0,cv2.LINE_AA,4)
                m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],t)
        return m.astype('f4')/255
    def fill(s,gs,c,a=1.): s.put(s.mask(gs),c,a)
    def lmask(s,gs,w,dash=None):
        m=np.zeros((s.H,s.W),'u1'); w=max(1,int(round(w)))
        for g in gs:
            for l in shapely.get_parts(shapely.line_merge(g) if g.geom_type=='MultiLineString' else g):
                if l.geom_type!='LineString' or not l.intersects(s.box): continue
                if dash:
                    a,b_=dash[0]*s.r,dash[1]*s.r; L=l.length; k=0; segs=[]
                    while k<L: segs.append(shapely.ops.substring(l,k,min(k+a,L))); k+=a+b_
                else: segs=[l]
                for q in segs:
                    if q.geom_type=='LineString': cv2.polylines(m,[np.round(s.px(q.coords)*16).astype('i4')],False,255,w,cv2.LINE_AA,4)
        return m.astype('f4')/255
    def line(s,gs,c,w,case=None,dash=None,a=1.):
        if case: s.put(s.lmask(gs,w+2*case[1],None if len(case)<3 else dash),case[0],a)
        s.put(s.lmask(gs,w,dash),c,a)
    def ground(s,farmtint=True):
        g=z['20260215_B03'].astype('f4'); v=(z['20260215_B08'].astype('f4')-z['20260215_B04'])/(z['20260215_B08'].astype('f4')+z['20260215_B04']+1); t=s.samp(np.clip((v-.45)*.11,-.05,.04)); 
        s.pkm=np.clip(s.samp(cv2.GaussianBlur(pk.astype('f4'),(0,0),1.2)),0,1)
        t=np.maximum(t,-.004); s.im=s.im-t[...,None]*np.array([1.1,.35,1.3],'f4')
        if farmtint: f=np.clip((s.samp(cv2.GaussianBlur(farm.astype('f4'),(0,0),1.6))-.5)*4+.5,0,1); s.put(f*s.pkm,'#d3e0ae',.62)
    def towns(s,c='#a89886',a=.85,glow=True):
        b=lay('building'); b=b[b.intersects(s.box)]
        if glow: d=cv2.GaussianBlur(np.minimum(LC['bf'].astype('f4'),1),(0,0),5); s.put(np.clip(s.samp(d)*2.2-.12,0,.75),'#ddd2c3')
        s.fill(b.geometry,c,a)
    def roads(s,k=1.,minor=True):
        r=lay('segment'); r=r[(r.subtype=='road')&r.intersects(s.box)]
        if minor: q=r[r['class'].isin(['unclassified','residential','track','path','living_street','service'])].geometry; s.line(q,'#ffffff',1.3*k,a=.75)
        t=r[r['class'].isin(['tertiary'])].geometry; s.line(t,'#ffffff',3*k,('#c9bfae',.8*k)); t=r[r['class'].isin(['primary','trunk','secondary','motorway'])].geometry; s.line(t,'#fbe3b0',5*k,('#b9a684',1*k))
        l=lay('segment'); l=l[(l.subtype=='rail')&l.intersects(s.box)].geometry; s.line(l,'#4b4b4b',3*k); s.line(l,'#ffffff',1.4*k,dash=(9*k,9*k))
    def canals(s,k=1.,labels=False):
        w=lay('water'); w=w[w.intersects(s.box)]; w=w.assign(geometry=w.geometry.intersection(PKP)); l=w[w.geom_type.str.contains('Line')]; big=l[l.en.isin(['Banbawali Ravi Bedian Canal','Lahore Branch Canal','BRB Canal','Ravi River'])]; hd=l[l.en.isin(['Hudiara Drain','Hudiara drain'])]; st=l[l.en.isin(['Ichogil Canal','ایچوگل نہر','Manhala Defence Canal'])]; o=l[~l.index.isin(list(big.index)+list(hd.index)+list(st.index))]
        s.line(o.geometry,'#7fb3cf',2*k); s.line(hd.geometry,'#7c6f8f',4.5*k,('#ffffff',1*k)); s.line(st.geometry,'#4f97bf',4.5*k,('#ffffff',1*k)); s.line(big.geometry,'#4f97bf',7*k,('#ffffff',1.2*k)); s.fill(w[w.geom_type.str.contains('Poly')&~w['class'].isin(['canal'])].geometry,'#4f97bf')
    def trees(s,m,n,col,rad,a=.9,sh=True):
        """scatter tree crowns where mask m is high; n crowns per hectare"""
        N=int(s.W*s.H*s.r*s.r/1e4*n); x=s.rng.uniform(0,s.W,N); y=s.rng.uniform(0,s.H,N); ok=m[y.astype(int),x.astype(int)]>.6; x,y=x[ok],y[ok]; R=s.rng.uniform(rad[0],rad[1],len(x))/s.r; c=s.rng.integers(0,len(col),len(x)); f=16
        for j,cc in enumerate(['#1f3a24']*sh+list(col)):
            t=np.zeros((s.H,s.W),'u1'); q=range(len(x)) if (sh and j==0) else np.where(c==j-sh)[0]; o=.35 if (sh and j==0) else 0
            for i in q: cv2.circle(t,(int((x[i]+o*R[i])*f),int((y[i]+o*R[i])*f)),max(8,int(R[i]*f)),255,-1,cv2.LINE_AA,4)
            s.put(t.astype('f4')/255,cc,.38 if (sh and j==0) else a)
    def habitats(s,tree=1.,only=None):
        P=np.stack([np.clip(s.samp(cv2.GaussianBlur((O==k).astype('f4'),(0,0),.85)),0,1) for k in range(12)]); on=1-P[0]; q=P[1:]**5; q/=q.sum(0)+1e-9; col=sum(q[k-1][...,None]*hx(HC[k]) for k in HC)
        rm=s.mask(LY['reserves'].geometry); s.hm=rm; s.im=s.im*(1-rm[...,None])+col*rm[...,None]
        wt=(q[4]+q[10])*rm; d=cv2.distanceTransform((wt>.5).astype('u1'),cv2.DIST_L2,5)*s.r; s.put(((wt>.5)&(d<14)).astype('f4')*cv2.GaussianBlur((wt>.5).astype('f4'),(0,0),1),'#9ccbe0',.7)
        s.q=q*rm; hs=1-s.mask(LY['homes_kept'].geometry)*.0
        if tree:
            s.trees(s.q[0],26*tree,['#3c7345','#5b9560','#467c4a','#6ca06a'],(5,10)); s.trees(s.q[1],13*tree,['#7c8a3f','#8f9a4c','#6d7d3c'],(3.5,6.5)); s.trees(s.q[2],1.6*tree,['#6f8c46','#80994f'],(5,8.5)); s.trees(s.q[3],3*tree,['#5d9c7e','#4f8d70'],(2.5,4.5),sh=False); s.trees(s.q[8],14*tree,['#5b9560'],(3,5)); s.trees(s.q[6],1.8*tree,['#5b9560'],(6,9))
            # orchards in rows
            t=np.zeros((s.H,s.W),'u1'); st=17/s.r
            for y in np.arange(0,s.H,st):
                for x in np.arange(0,s.W,st):
                    if s.q[5][int(y),int(x)]>.6: cv2.circle(t,(int(x*16),int(y*16)),int(5.5/s.r*16),255,-1,cv2.LINE_AA,4)
            s.put(t.astype('f4')/255,'#8a7a34',.8)
    def links(s,tree=1.):
        m=s.mask(LY['links'].geometry); s.put(m,'#8fb878',.95); s.trees(m,24*tree,['#3c7345','#5b9560','#6ca06a'],(5,9))
    def outline(s,w=3,c='#1d4a2d'): s.line([g.boundary for g in LY['reserves'].geometry.buffer(1)],c,w,('#fffdf6',w*.7))
    def india(s,txt=True):
        m=1-s.pkm; s.put(m,'#ebe8e0',1); bd=rd('division_boundary').query("subtype=='country'").geometry.intersection(s.box.buffer(200)); s.line(bd,'#8d8579',3.2,dash=(26,12)); 
    # ---- text
    def start(s): s.p=Image.fromarray((np.clip(s.im,0,1)*255).astype('u1')); s.d=ImageDraw.Draw(s.p)
    def text(s,x,y,t,size,w='Medium',c='#22302a',halo='#fbf8ef',hw=None,anchor='mm',px=False,force=True,gap=0):
        f=F(w,size); X,Y=(x,y) if px else s.px((x,y)); bb=s.d.multiline_textbbox((X,Y),t,font=f,anchor=anchor,align='center',spacing=size*.18); bb=(bb[0]-5,bb[1]-4,bb[2]+5,bb[3]+4)
        if not force and (any(a[0]<bb[2] and a[2]>bb[0] and a[1]<bb[3] and a[3]>bb[1] for a in s.taken) or bb[0]<8 or bb[2]>s.W-8 or bb[1]<8 or bb[3]>s.H-8): return False
        s.taken.append(bb); s.d.multiline_text((X,Y),t,font=f,fill=c,anchor=anchor,align='center',spacing=size*.18,stroke_width=int(hw if hw is not None else max(2,size*.13)) if halo else 0,stroke_fill=halo); return True
    def scale(s,x,y,km,size=30,c='#22302a'):
        L=km*1000/s.r; s.d.rectangle((x,y,x+L/2,y+10),fill=c); s.d.rectangle((x+L/2,y,x+L,y+10),outline=c,width=2,fill='#fff'); 
        for i,t in enumerate(['0',f'{km/2:g}',f'{km:g} km']): s.d.text((x+L/2*i,y+16),t,font=F('Medium',size),fill=c,anchor='ma')
    def north(s,x,y,h=60,c='#22302a'): s.d.polygon([(x,y-h),(x-h*.32,y),(x,y-h*.2),(x+h*.32,y)],fill=c); s.d.text((x,y+8),'N',font=F('SemiBold',h*.5),fill=c,anchor='ma')
