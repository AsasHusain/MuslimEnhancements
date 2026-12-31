import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt,numpy as np,pandas as pd,glob; from matplotlib import font_manager as fm
[fm.fontManager.addfont(f) for f in glob.glob('**/InterDisplay-*.otf',recursive=True)[:20]+glob.glob('/usr/share/fonts/**/InterDisplay-*.otf',recursive=True)]; plt.rcParams.update({'font.family':['Inter Display','DejaVu Sans'],'font.size':10,'axes.spines.top':0,'axes.spines.right':0,'text.color':'#25292c','axes.edgecolor':'#9aa1a6'})
O='r3/fig/'; I='#25292c'
def section():
    f,ax=plt.subplots(2,1,figsize=(11,7.4),gridspec_kw=dict(hspace=.5))
    bank=lambda a,s,h=4.6:a.fill(s*np.array([485,500,526,564,580,650,650]),[-3.5,0,h,h,8.5 if h<6 else 9.2,8.5 if h<6 else 9.2,-3.5],color='#cbb79a',lw=0,zorder=3)
    # city pond: 1 unit = metres, bed at 0, pond 7.0
    x=np.array([-530,-478,-380,-300,-255,-60,-42,42,60,300,390,530]); z=np.array([6.2,6.3,6.1,5.6,0,0,7.6,7.6,0,0,0,.2]); z=np.array([6.4,6.4,6.2,5.8,.3,.3,8,8,.3,.3,.3,.3]); a=ax[0]
    a.fill_between([-530,530],[.3,.3],[7,7],color='#a9cfe6',lw=0); a.fill_between(x,-3.5,z,color='#d9c8a4',lw=0); a.fill_between([-42,42],[7.7,7.7],[8,8],color='#efd28a',lw=0); [bank(a,s,7.7) for s in(-1,1)]; rng=np.random.default_rng(1)
    for v in rng.uniform(-495,-310,70): a.plot([v,v+2],[6.1,7.4+rng.uniform(0,.9)],color='#3f8f6f',lw=1)
    a.set_title('City pond, above barrage 1',loc='left',fontweight='semibold',fontsize=13); a.text(180,3.4,'Open water,\nup to 7 m deep',ha='center',va='center'); a.text(-400,9.3,'Reed shelf, 0 to 1 m deep,\nmade from RUDA’s bed fill',ha='center',va='bottom') if 0 else a.text(-330,9.2,'Reed shelf, 0 to 1 m deep,\nmade from RUDA’s bed fill',ha='center',va='bottom'); a.text(0,9,'Nesting island,\nbare sand and gravel',ha='center',va='bottom'); a.text(470,7.25,'Pond level 695 ft',ha='right',color='#174f7c'); [x.text(s*546,10.2,'Lower promenade,\nplanted',ha='center',fontsize=9) for x in ax for s in(-1,1)]
    a=ax[1]; X=[-530,-480,-440,-330,-300,-215,-190,-150,-120,-60,-40,45,70,120,240,275,530]; Zz=[0.6,0.5,.4,.3,-.6,-.6,.3,.2,.1,-1.0,-1.6,-1.6,-.9,.5,.6,.3,.5]
    a.fill_between([-314,-206],[-.65,-.65],[-.15,-.15],color='#6fb39f',lw=0); a.fill_between([-75,75],[-1.6,-1.6],[-.55,-.55],color='#3f86b8',lw=0); a.fill_between(X,-3.5,Zz,color='#d9c8a4',lw=0); a.plot([95,120,240,268],[-.05,.5,.6,.4],color='#e0a526',lw=5,solid_capstyle='butt'); a.plot([-520,520],[7.6,7.6],color='#174f7c',lw=1.2,ls=(0,(6,4))); a.text(-490,7.8,'Design flood, about 7 to 8 m above the bed (screening estimate)',color='#174f7c',va='bottom')
    for v in np.r_[rng.uniform(-495,-310,60),rng.uniform(-205,-125,25),rng.uniform(285,495,60)]: h=np.interp(v,X,Zz); a.plot([v,v+1.5],[h,h+rng.uniform(.4,.9)],color='#7a9a3a',lw=1)
    [bank(a,s) for s in(-1,1)]; a.set_title('Free river, below barrage 1',loc='left',fontweight='semibold',fontsize=13)
    for x0,t,y in((0,'Low-flow channel,\n65 to 210 m wide',2.2),(-250,'Backwater, joined\ndownstream',2.2),(180,'Bare sandbank',2.2),(-420,'Grass berm',2.2),(392,'Grass berm',2.2)): a.annotate(t,(x0,np.interp(x0,X,Zz)+.7),(x0,y+.6),ha='center',va='bottom',arrowprops=dict(arrowstyle='-',color='#6a7075',lw=.8))
    for a in ax:
        a.set_xlim(-650,650); a.set_ylim(-3.5,12.2); a.set_yticks([0,5,10],['0','5','10 m']); a.set_xticks([-500,-250,0,250,500],['500 m','250','0','250','500 m']); [None for s in(-1,1) for p,h,t in((546,7.7 if a is ax[0] else 4.6,''),)]
    f.text(.5,.02,'Heights are drawn about 25 times larger than widths. Promenade width, bank height and pond level are RUDA’s. The height of the lower promenade is assumed.',ha='center',fontsize=9,color='#5b6368'); f.savefig(O+'section.png',dpi=200,bbox_inches='tight')
def calendar():
    R=[('Terns and plovers nest on bare sand','#e0a526',[(2,6)]),('Softshell turtles nest (sources differ)','#8a6d3b',[(8,13)]),('Wallago and carps move and spawn','#2f6fa8',[(5,9)]),('Wintering ducks and waders','#35a08c',[(10,13),(1,4)]),('Barrages 2 and 3: gates clear of water','#5b4a86',[(1,13)]),('Barrage 1: open for flood and silt','#5b4a86',[(7,9)]),('Barrage 1: pond held steady','#8fb9d6',[(1,7),(9.5,13)]),('No boats or dogs on bars and islands','#c4622d',[(2,7),(8,13)]),('No net fishing, spawning closure','#c4622d',[(6,9)])]
    f,a=plt.subplots(figsize=(11,4.3)); 
    for i,(t,c,s) in enumerate(R[::-1]): [a.barh(i,b-x0,left=x0,height=.56,color=c) for x0,b in s]
    a.set_yticks(range(len(R)),[r[0] for r in R[::-1]]); a.set_xlim(1,13); a.set_xticks(np.arange(1.5,13),['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']); a.tick_params(length=0); a.xaxis.tick_top(); [a.axvline(v,color='#e3e6e8',lw=.8,zorder=0) for v in range(1,14)]; [a.spines[k].set_visible(False) for k in a.spines]; a.axhline(4.5,color='#9aa1a6',lw=1); f.savefig(O+'calendar.png',dpi=200,bbox_inches='tight')
def habitat():
    t=pd.read_csv('r3/data/habitat3.csv').set_index('guild').drop('Fish (carps, catfishes)'); t=t.sort_values('today'); f,a=plt.subplots(figsize=(10,6)); y=np.arange(len(t))*1.0
    for k,(c,col,n) in enumerate((('today','#7d8f9b','Today'),('ruda','#c4622d','RUDA as drawn, fully built'),('ecology','#1f6fb5','RUDA with the ecology measures'))):
        a.barh(y+.27-.27*k,t[c],height=.24,color=col,label=n); [a.text(v+120,yy+.27-.27*k,f'{v:,.0f}',va='center',fontsize=8.5) for v,yy in zip(t[c],y)]
    a.set_yticks(y,t.index); a.tick_params(length=0); a.set_xticks([]); a.spines['bottom'].set_visible(False); a.legend(frameon=False,loc='lower right'); a.set_title('Acres of suitable habitat inside RUDA’s zoned area',loc='left',fontweight='semibold'); f.savefig(O+'habitat.png',dpi=200,bbox_inches='tight')
if __name__=='__main__': section(); calendar(); habitat()
