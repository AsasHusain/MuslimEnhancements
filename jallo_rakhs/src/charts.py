import openpyxl,json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib import font_manager as fm
for f in('STIXTwoText','STIXTwoText-Italic'): fm.fontManager.addfont(f'jl/fonts/{f}.ttf')
plt.rcParams.update({'font.family':'STIX Two Text','font.size':9,'axes.linewidth':.6,'xtick.major.width':.6,'ytick.major.width':.6,'text.color':'#1c1c1c','axes.edgecolor':'#1c1c1c'})
w=openpyxl.load_workbook('jl/pkg/pitch/Rakhs_of_Jallo_Costs.xlsx',data_only=True); A={r[0]:r[2:5] for r in w['Assumptions'].iter_rows(min_row=2,values_only=True)}; F=[r for r in w['1 First year'].iter_rows(min_row=2,values_only=True)]; S=[r for r in w['2 First 300 acres'].iter_rows(min_row=2,values_only=True)]
ph={2:[1,0,0,0,0],3:[.4,.25,.15,.1,.1],4:[.25,.25,.2,.15,.15],5:[.3,.4,.3,0,0],6:[.2]*5,7:[.2]*5,8:[.2]*5}
CAT=['Surveys, meetings and design','Rent and payments to tenants','Planting and restoration','Paths, shade, toilets, hides','Staff, upkeep and wildlife care','Contingency']
def yr(i):
    g=[v for k,v in A.items() if k.startswith('Rent rise')][0][i]; t=S[0][i+1]; q=[(1+g)**n for n in range(5)]; rent=[t*x/sum(q) for x in q]; Y=[[sum(F[j][i+1] for j in range(5)),0,F[5][i+1],0,0,F[6][i+1]]]
    for y in range(5):
        c=[0,rent[y]+S[1][i+1]*ph[2][y],S[2][i+1]*ph[3][y]+S[3][i+1]*ph[4][y],S[4][i+1]*ph[5][y],sum(S[k][i+1] for k in(5,6,7))*.2]; Y.append(c+[sum(c)*.15])
    return Y
L,M,H=yr(0),yr(1),yr(2); T=[[sum(y) for y in Z] for Z in(L,M,H)]; print([[round(x,1) for x in y] for y in M]); print([[round(x) for x in t] for t in T],[round(sum(t),1) for t in T]); json.dump({'M':M,'T':T,'CAT':CAT},open('jl/data/years.json','w'))
C=['#2b66b0','#b5522b','#46a583','#c98f14','#7d4fa8','#c4c4bf']; fig,ax=plt.subplots(figsize=(6.7,3.1)); x=range(1,7)
b=[0]*6
for k,n in enumerate(CAT): v=[y[k] for y in M]; ax.bar(x,v,.56,bottom=b,color=C[k],edgecolor='white',linewidth=.9,label=n); b=[p+q for p,q in zip(b,v)]
for i in range(6): ax.plot([i+1.4]*2,[T[0][i],T[2][i]],color='#1c1c1c',lw=.8); [ax.plot([i+1.36,i+1.44],[t]*2,color='#1c1c1c',lw=.8) for t in(T[0][i],T[2][i])]; ax.text(i+1,b[i]+6,f'{b[i]:.0f}',ha='center',va='bottom',fontsize=9)
ax.set_xticks(list(x)); ax.set_xticklabels([f'Year {i}' for i in x]); ax.set_ylabel('Rs million'); ax.spines[['top','right']].set_visible(False); ax.tick_params(axis='x',length=0); ax.set_ylim(0,max(T[2])*1.05); h,l=ax.get_legend_handles_labels(); ax.legend(h[::-1],l[::-1],frameon=False,fontsize=8.5,loc='center left',bbox_to_anchor=(1.0,.5),handlelength=1.1,handleheight=1.1); fig.tight_layout(); fig.savefig('jl/fig2/budget.png',dpi=330); fig.savefig('jl/tmp/f_budget.png',dpi=170)
G=[('Boundary survey and land records',0,3,0),('Ground, soil and water survey',1,4,0),('Wildlife and visitor counts, four seasons',0,4,0),('Village meetings and tenancy survey',0,4,0),('Design, environmental approval, project paper',2,4,0),('Native planting, first 40 acres in the park',2,4,2),('Leases signed, first rent paid',4,6,1),('Planting the rest of the park',4,24,2),('Restoring the 18 plots',5,16,2),('Paths, shade, toilets, hides',5,16,3),('Grazing by turns, orchard and fodder rules',8,24,4),('Yearly counts and public accounts',4,24,4)]
fig,ax=plt.subplots(figsize=(6.7,3.0))
for i,(n,a,e,c) in enumerate(G): ax.barh(i,e-a,.52,left=a,color=C[c])
ax.set_yticks(range(len(G))); ax.set_yticklabels([g[0] for g in G]); ax.invert_yaxis(); ax.set_xlim(0,24); ax.set_xticks([2+4*i for i in range(6)]); ax.set_xticklabels([f'Year {i+1}' for i in range(6)]); ax.tick_params(length=0); ax.xaxis.tick_top(); ax.spines[['right','bottom','left','top']].set_visible(False); [ax.axvline(4*i,color='#cfcfcb',lw=.6,zorder=0) for i in range(7)]; ax.axvline(4,color='#9c2f1f',lw=1.2); ax.text(4.15,len(G)-.35,'decision to go on',color='#1c1c1c',fontsize=8.5,style='italic',va='center'); ax.set_ylim(len(G)-.1,-.6); fig.tight_layout(); fig.savefig('jl/fig2/time.png',dpi=330); fig.savefig('jl/tmp/f_time.png',dpi=170)
