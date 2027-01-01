# paint a drawing made with matplotlib: the drawing becomes the sketch, the brush lays the strokes, the lettering goes on last
import numpy as np,cv2,io,brush as BR; from PIL import Image; import matplotlib.text as mt
def shots(f,dpi,letter,chart=False):
    from matplotlib.axis import Axis; from matplotlib.legend import Legend; from matplotlib.spines import Spine
    A=[a for x in f.axes for a in x.get_children() if a is not x.patch and (chart or a not in x.spines.values())]+list(f.texts); T=[a for a in A if (isinstance(a,mt.Text) or letter(a) or chart and isinstance(a,(Axis,Legend,Spine))) and a.get_visible()]; Oth=[a for a in A if a not in T and a.get_visible()]; ax_=[]
    def snap(tr):
        b=io.BytesIO(); f.savefig(b,dpi=dpi,transparent=tr); return np.array(Image.open(b).convert('RGBA')).astype('f4')/255
    [a.set_visible(False) for a in T]; art=snap(False)[...,:3]; [a.set_visible(True) for a in T]
    fr=[] if chart else [(s,s.get_visible()) for x in f.axes for s in x.spines.values()]; [s.set_visible(False) for s,_ in fr]; [a.set_visible(False) for a in Oth]; ink=snap(True); [a.set_visible(True) for a in Oth]; [s.set_visible(v) for s,v in fr]; return art,ink
def boxes(f,axs,H,W): return [(int(W*p.x0),int(H*(1-p.y1)),int(W*p.x1),int(H*(1-p.y0))) for p in (a.get_position() for a in axs)]
def over(c,ink): a=ink[...,3:]; return c*(1-a)+ink[...,:3]*a
def paper(H,W,seed=3,tone='#fbf7ec'):
    r=np.random.default_rng(seed); g=cv2.GaussianBlur(r.standard_normal((H,W)).astype('f4'),(0,0),1.1); g/=g.std(); g2=cv2.GaussianBlur(r.standard_normal((H//8+1,W//8+1)).astype('f4'),(0,0),14); g2=cv2.resize(g2/g2.std(),(W,H)); return np.clip(BR.hx(tone)+(.0045*g+.004*g2)[...,None],0,1)
def ragged(H,W,b,amp=7,seed=4):
    "a painted field with the loose edge of a brush instead of a ruled frame"
    r=np.random.default_rng(seed); m=np.zeros((H,W),'f4'); x0,y0,x1,y1=b; m[y0:y1,x0:x1]=1; n=cv2.GaussianBlur(r.standard_normal((H,W)).astype('f4'),(0,0),sigmaX=26,sigmaY=5); n2=cv2.GaussianBlur(r.standard_normal((H,W)).astype('f4'),(0,0),3); m=cv2.GaussianBlur(m,(0,0),amp); m=m+(.17*n/n.std()+.05*n2/n2.std())*4*m*(1-m); return np.clip((m-.5)*5+.5,0,1)[...,None]
def compose(f,dpi,path,axs,letter=lambda a:a.get_zorder()>=11,sizes=(30,16,9,5,2.4),ext=None,line=.55,rag=6,k=.55,after=None,pre=None,seed=3,jit=.07,hv=.028,fid=(0,.045,.055,.07,.085),length=8,ground='#c79a6a',sat=1.06,w=.6,white=False,detail=None,wax=(),rel=.16,bris=.18):
    art,ink=shots(f,dpi,letter); H,W=art.shape[:2]; B_=boxes(f,axs,H,W); ref=art.copy()
    if pre: ref=pre(ref,B_)
    m=np.zeros((H,W,1),'f4'); hit=np.zeros((H,W),bool)
    for i,b in enumerate(B_): m=np.maximum(m,ragged(H,W,(b[0]+rag,b[1]+rag,b[2]-rag,b[3]-rag),rag,seed+i)); hit[max(0,b[1]-12):b[3]+12,max(0,b[0]-12):b[2]+12]=True
    if white: wh=cv2.GaussianBlur((art.min(-1)<.985).astype('f4'),(0,0),2.5); m=m*np.clip((wh-.25)*3,0,1)[...,None]
    for a_ in boxes(f,wax,H,W): wh=cv2.GaussianBlur((art.min(-1)<.975).astype('f4'),(0,0),1.6); z=np.zeros((H,W),bool); z[max(0,a_[1]):a_[3],max(0,a_[0]):a_[2]]=True; hit|=z; m=np.maximum(m,(np.clip((wh-.3)*3.2,0,1)*z)[...,None])
    if ext is None: yy,xx=np.mgrid[0:H,0:W]; ext=(.22*np.sin(xx/310+yy/520)+.16*np.sin(yy/170-xx/700)).astype('f4')
    elif callable(ext): ext=ext(H,W,B_)
    c,h,n=BR.paint(ref,ground=BR.hx(ground),sizes=sizes,ext=ext,w=np.full((H,W),w),mask=hit,jit=jit,hv=hv,length=length,fid=fid,seed=seed,rel=rel,bris=bris)
    if after: after(c,h,f,axs,dpi,H)
    c=BR.light(c,h,k); L=ref.mean(-1); d=np.clip(cv2.GaussianBlur(L,(0,0),3.2)-L-.03,0,.5)[...,None]; c=c*(1-np.clip(d*3.2,0,.85)*line); c=BR.grade(c,sat,1.02); c=c*m+(1-m)*np.where(hit[...,None],1,art); o=np.clip(over(c,ink),0,1); im=Image.fromarray((o*255+.5).astype('u1')); im.save(path+'.png'); im.save(path+'.jpg',quality=91); print(path,im.size,'strokes',n,flush=True); return im
def topx(a,f,dpi,H,x,y): p=a.transData.transform(np.c_[x,y])*dpi/f.dpi; return p[:,0],H-p[:,1]

def chart(f,dpi,path,a,after=None,ang=0.,letter=lambda a:a.get_zorder()>=4,sizes=(20,11,6,3.2),seed=3,waver=.05,rough=1.,length=9):
    "a chart laid in with a flat brush. Lengths and heights stay as drawn; only the last two pixels of each edge are loose"
    art,ink=shots(f,dpi,letter,True); H,W=art.shape[:2]; r=np.random.default_rng(seed); wh=(art.min(-1)<.97).astype('f4'); n=cv2.GaussianBlur(r.standard_normal((H,W)).astype('f4'),(0,0),sigmaX=14 if ang==0 else 2,sigmaY=1.5 if ang==0 else 12); n/=n.std(); b=cv2.GaussianBlur(wh,(0,0),2.2); m=np.clip((b+.10*rough*n*4*b*(1-b)-.5)*4+.5,0,1)[...,None]
    col=cv2.inpaint((art*255).astype('u1'),(wh<.5).astype('u1'),9,cv2.INPAINT_TELEA).astype('f4')/255; hit=cv2.dilate(wh,np.ones((25,25)))>0; yy,xx=np.mgrid[0:H,0:W]; ext=(ang+waver*np.sin(xx/90+yy/23)).astype('f4')
    c,h,k=BR.paint(col,ground=BR.hx('#a8663f'),sizes=sizes,ext=ext,w=np.full((H,W),.97),mask=hit,jit=.12,hv=.035,length=length,fid=(0,.0,.06,.07),seed=seed,rel=.2,bris=.24,shrink=.85)
    if after: after(c,h,m,H)
    c=BR.grade(BR.light(c,h,.7),1.08,1.02)*m+(1-m); o=np.clip(over(c,ink),0,1); im=Image.fromarray((o*255+.5).astype('u1')); im.save(path+'.png'); im.save(path+'.jpg',quality=92); print(path,im.size,'strokes',k,flush=True)
