import sys; sys.path.insert(0,'jl/src'); from base import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
z=np.load('jl/data/s2.npz'); v=dict(a.split('=') for a in sys.argv[1:]); x0,y0,x1,y1=map(int,v['b'].split(',')); d=v.get('d','20261117')
im=np.dstack([np.clip(z[f'{d}_{k}']/m,0,1)**.75 for k,m in(('B04',2400),('B03',2200),('B02',2000))]) if v.get('m')!='fc' else np.dstack([np.clip(z[f'{d}_{k}']/m,0,1) for k,m in(('B08',4500),('B04',2400),('B03',2200))])
fig,a=plt.subplots(figsize=(18,18*(y1-y0)/(x1-x0)+.6)); a.imshow(im,extent=(B[0],B[2],B[1],B[3]),interpolation='lanczos')
import os
if v.get('o','1')=='1':
    w=rd('water'); w[w.geom_type.str.contains('Line')].plot(ax=a,color='cyan',lw=1); rd('segment').query("subtype=='rail'").plot(ax=a,color='k',lw=1.4)
    la=rd('land'); la[la['class'].isin(['forest','wood'])].boundary.plot(ax=a,color='lime',lw=1)
    p=rd('division'); [a.text(r.geometry.x,r.geometry.y,r.en,color='w',fontsize=9,ha='center',clip_on=True) for r in p.itertuples() if r.en]
    q=rd('place'); q=q[q.within(shapely.box(x0,y0,x1,y1))]; q=q[q.en.str.contains(v.get('q','Park|Garden|Forest|Lake|Zoo|Farm|Shrine|Darbar|Memorial|Museum|Wagah|Station|Golf|Resort'),case=False,na=False)]
    for r in q.itertuples(): a.plot(r.geometry.x,r.geometry.y,'y.',ms=5); a.text(r.geometry.x,r.geometry.y,r.en[:28],color='yellow',fontsize=7,clip_on=True)
a.set_xlim(x0,x1); a.set_ylim(y0,y1); s=int(v.get('s',500)); a.set_xticks(range(x0,x1+1,s)); a.set_yticks(range(y0,y1+1,s)); a.grid(alpha=.25); a.tick_params(labelsize=7); a.ticklabel_format(useOffset=False,style='plain'); plt.tight_layout(); plt.savefig(v['f'],dpi=100)
