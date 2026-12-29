"""One formula template, two outputs: live Excel cells and a numpy mirror. {key} = this row, {key_} = previous row, names = inputs."""
import re,numpy as np,subprocess,os; from openpyxl import Workbook,load_workbook; from openpyxl.styles import Font,PatternFill,Alignment,Border,Side; from openpyxl.utils import get_column_letter as CL; from openpyxl.workbook.defined_name import DefinedName
HF=PatternFill('solid',fgColor='DDE5DE'); BL=Font(name='Arial',size=10,color='1F3FBF'); BK=Font(name='Arial',size=10); BD=Font(name='Arial',size=10,bold=True); TT=Font(name='Arial',size=13,bold=True); th=Side(style='thin',color='999999')
def new(): w=Workbook(); w.remove(w.active); return w
def title(ws,t,sub=''): ws['A1']=t; ws['A1'].font=TT; ws['A2']=sub; ws['A2'].font=Font(name='Arial',size=9,italic=True,color='555555'); ws.sheet_view.showGridLines=False
def head(ws,r,H,c0=1):
    for i,h in enumerate(H): c=ws.cell(r,c0+i,h); c.font=BD; c.fill=HF; c.alignment=Alignment(wrap_text=True,vertical='top'); c.border=Border(bottom=th)
def put(ws,r,c,v,fmt=None,inp=False,b=False): q=ws.cell(r,c,v); q.font=BL if inp else BD if b else BK; q.number_format=fmt or 'General'; return q
def widths(ws,w): [ws.column_dimensions.__getitem__(CL(i+1)).__setattr__('width',x) for i,x in enumerate(w)]
def inputs(wb,D,name='Inputs',t='Inputs',note='Blue cells can be edited. Every sheet recalculates.',extra=('lo','hi')):
    ws=wb.create_sheet(name); title(ws,t,note); head(ws,4,['Name','Value','Unit','Low','High','Kind','Source or reason']); r=5
    for k,q in D.items():
        put(ws,r,1,k); v=q['v']; f='#,##0' if abs(v)>=100 else '0.00##'; put(ws,r,2,v,f,True); put(ws,r,3,q.get('u','')); put(ws,r,4,q.get('lo')); put(ws,r,5,q.get('hi')); put(ws,r,6,q.get('kind','assumption')); put(ws,r,7,q.get('s','')); wb.defined_names[k]=DefinedName(k,attr_text=f"'{name}'!$B${r}"); r+=1
    widths(ws,[16,13,26,9,9,12,95]); ws.freeze_panes='A5'; return ws
P=re.compile(r'\{(\w+?)(_?)\}')
def table(ws,cols,n,r0=6,first=None,fmt='#,##0',total=True):
    """cols: list of (key,header,template,group). Row r0 is year 1; the row above holds year-0 zeros so {key_} always resolves."""
    L={k:CL(i+1) for i,(k,*_) in enumerate(cols)}; head(ws,r0-2,[c[1] for c in cols]); ws.row_dimensions[r0-2].height=62
    for i,c in enumerate(cols): put(ws,r0-1,i+1,0,'#,##0'); 
    for r in range(r0,r0+n):
        for i,(k,h,t,*g) in enumerate(cols):
            f='='+P.sub(lambda m:L[m[1]]+str(r-1 if m[2] else r),t).replace('**','^'); put(ws,r,i+1,f,g[0] if g else fmt)
    if total:
        put(ws,r0+n,1,'Total',b=True)
        for i,(k,h,t,*g) in enumerate(cols): 
            if i and not(g and g[1:]): put(ws,r0+n,i+1,f'=SUM({CL(i+1)}{r0}:{CL(i+1)}{r0+n-1})',fmt,b=True)
    ws.freeze_panes=ws.cell(r0,2); widths(ws,[8]+[13]*(len(cols)-1)); return L
FN=dict(MIN=np.minimum,MAX=np.maximum,IF=np.where,EXP=np.exp,ABS=np.abs)
def mirror(cols,n,env):
    C=[(k,compile(P.sub(lambda m:f"{'p' if m[2] else 'c'}['{m[1]}']",t),k,'eval')) for k,h,t,*g in cols]; p={k:0. for k,_ in C}; out={k:[] for k,_ in C}; E={**FN,**env}
    for i in range(n):
        c={}
        for k,q in C: c[k]=eval(q,E,{'p':p,'c':c}); out[k].append(c[k])
        p=c
    return {k:np.array(np.broadcast_arrays(*v)) if any(np.ndim(x) for x in v) else np.array(v,float) for k,v in out.items()}
def save(wb,f): wb.save(f)
def recalc(files,out):
    subprocess.run(['soffice','--headless','--calc','--convert-to','xlsx:Calc MS Excel 2007 XML','--outdir',out,*files],check=True,capture_output=True,timeout=280)
