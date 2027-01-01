# lettering and lines over the painted reserve
import sys; MO=sys.argv[1]; sys.path[:0]=['hg/src','hg/pt']; import numpy as np,cv2
src=open('hg/src/gm.py').read(); i=src.index("roads(m,1.1,False)"); j=src.index("save(R,"); pre,post=src[:i],src[i:j]
if MO=='cls': post=''
sys.argv=['gm.py','main' if MO=='cls' else MO]; exec(pre)
if MO=='cls': np.save('hg/tmp/cls.npy',cls); sys.exit()
im_=cv2.imread(f'hg/tmp/pt_{MO}.png')[...,::-1]; m.im=(im_/255.).astype('f4'); 
import brush as BR
def swatch(v,w,h_,r_,_c={}):
    C={1:'#2f5b3a',2:'#5f7a3c',3:'#8a8450',4:'#b08f5a',5:'#d0ad62',6:'#c6bf62',7:'#7f9f58',8:'#3f7a48',9:'#c08a62',10:'#e6c592',12:'#1f7f94',13:'#ecd3a0',14:'#8c8a4e'}; q=np.empty((h_*2,w*2,3),'f4'); q[:]=BR.hx(C[v]); q*=(1+.14*np.linspace(-1,1,w*2)[None,:,None]).astype('f4'); c,hh,_=BR.paint(q,sizes=(20,11,6),fid=(0,.0,.0),ext=np.full(q.shape[:2],.5,'f4')+.3*np.sin(np.arange(w*2)/40).astype('f4'),jit=.1,hv=.035,seed=v); rs=np.random.default_rng(v)
    T={1:(40,13,['#3c7a46','#2f6a40','#4b8a5c']),8:(34,12,['#3c7a46','#5a9450','#4b8a5c','#6fa055']),2:(26,11,['#6a8a3e','#5a7a38','#86a04c']),3:(30,8,['#8a8a4a','#77803f','#a09a5a']),14:(12,8,['#6c7c3c','#80883f']),4:(8,5,['#7a8446','#8c8c4a'])}
    if v in T: n,R_,co=T[v]; BR.crowns(c,hh,rs.uniform(0,w*2,n),rs.uniform(0,h_*2,n),rs.uniform(.7,1.2,n)*R_,co,seed=v,n=16,size=.34)
    i=Image.fromarray((BR.light(c,hh,.6)*255).astype('u1')).resize((w,h_),Image.LANCZOS); return i
_lg=legend.__code__; 
import types; src_=t_src=open('cm/src/rend.py').read(); exec('def legend'+src_.split('\ndef legend')[1].split('\ndef save')[0].replace("if v==12: Q.paste(Image.new('RGB',sw,'#39708c'),(x,y)); d.rectangle((x,y,x+sw[0]-1,y+sw[1]-1),outline='#3a3a36',width=2)","if 0: pass").replace("        elif t=='f': d.line(","        elif t=='dl': [d.line((x+k_*sw[0]/5,cy,x+k_*sw[0]/5+sw[0]/8,cy),fill=v,width=int(.24*fs)) for k_ in range(5)]\n        elif t=='f': d.line("))
exec(post); R.save(f'hg/art/{MO}.png'); R.thumbnail((4600,3600),Image.LANCZOS); R.save(f'hg/art/{MO}.jpg',quality=90); print('done')
