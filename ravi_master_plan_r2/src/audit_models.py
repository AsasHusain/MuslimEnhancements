"""Recalculate every workbook in LibreOffice, scan for errors, compare with the Python mirror, dump key values for maps and reports."""
import sys; sys.path.insert(0,'r2/src'); from xl import *; import glob,json
fs=sorted(glob.glob('pv/xl/*.xlsx')); recalc(fs,'r2/models'); bad=0; V={}
for f in fs:
    nm=os.path.basename(f); w=load_workbook('r2/models/'+nm,data_only=True); wf=load_workbook('r2/models/'+nm); nf=0
    for ws in wf:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value,str) and c.value.startswith('='):
                    nf+=1; v=w[ws.title][c.coordinate].value
                    if v is None or (isinstance(v,str) and v.startswith('#')) or (isinstance(v,str) and 'Err' in v): bad+=1; print('BAD',nm,ws.title,c.coordinate,c.value[:80],v)
    print(nm,'formulas',nf,'sheets',len(wf.sheetnames)); V[nm]={s.title:[[c.value for c in r] for r in s.iter_rows(max_row=70 if s.title not in('A','B','C','D','E','F','Cells') else 1)] for s in w}
J=json.load(open('r2/data/processed/finance.json')); m=0
s=V['financial_model.xlsx']['Summary']; c=V['social_cost_benefit_model.xlsx']['Summary']
for i,k in enumerate('ABCDEF'):
    for r,q in((4,'capex'),(5,'opex'),(6,'income'),(7,'net'),(8,'npv'),(9,'npv_town'),(10,'npv_public'),(11,'peak')): m=max(m,abs(s[r][1+i]*1000/J['base'][k][0][q]-1))
    m=max(m,abs(c[6][1+i]*1000-J['base'][k][1]['npv'])/1e5)
print('errors',bad,'largest relative difference LibreOffice vs Python',m); json.dump(V,open('r2/data/processed/models.json','w'),default=str); assert bad==0 and m<1e-6
