import openpyxl, pandas as pd, geopandas as gpd, subprocess, json, shapely
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter as L
P=pd.read_pickle('jl/data/reg.pkl').set_index('id'); G=gpd.read_file('jl/gis/jallo.gpkg',layer='plots').set_index('id')
B=['RT-%02d'%i for i in(2,3,4,5,6,7,8,9,10,11,21,22,23,24,25,26,27,28)]; acB=P.acres[B].sum(); u=G.loc[B].union_all().buffer(12); print('block',acB,'parts',len(shapely.get_parts(u)),'new',P[P.res!='JF'].acres.sum())
W=openpyxl.Workbook(); H=PatternFill('solid',fgColor='163C25'); IN=Font(color='1F4FBF'); 
def sheet(n,head,w):
    s=W.create_sheet(n); s.append(head)
    for c in s[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=H; c.alignment=Alignment(wrap_text=True,vertical='top')
    for i,x in enumerate(w,1): s.column_dimensions[L(i)].width=x
    s.freeze_panes='B2'; return s
W.remove(W.active); A=sheet('Assumptions',['Assumption','Unit','Low','Middle','High','Where it comes from'],[52,16,12,12,12,95]); R={}
def a(k,n,un,l,m,h,src): A.append([n,un,l,m,h,src]); R[k]=A.max_row; [setattr(A.cell(R[k],c),'font',IN) for c in(3,4,5)]
RT=P[P.res=='RT']; NW=P[P.res!='JF']; tn=lambda d,s:round(float(d[d.tenure.str.startswith(s)].acres.sum()),1)
a('block','First block: 18 Rakh Tehra plots','acres',*[round(acB,1)]*3,'Plot register')
a('jf','Jallo Forest as mapped','acres',*[round(P[P.res=='JF'].acres.sum(),1)]*3,'Plot register')
a('rt','All of Rakh Tehra, less owner-kept orchards','acres',*[round(RT.acres.sum()-tn(RT,'Owner keeps'),1)]*3,'Plot register')
a('rtk','Rakh Tehra orchards kept by owners','acres',*[tn(RT,'Owner keeps')]*3,'Plot register')
a('nw','All new plots to buy or lease','acres',*[round(tn(NW,'Buy')+tn(NW,"Owner's"),1)]*3,'Plot register')
a('price','Land price','Rs million/acre',15,20,32,'Portal asking prices: Rs 1.35 to 1.6 crore on Barki Road, about 3.2 crore for one small Jallo plot. Middle is a guess between them')
a('rent','Lease rent, first year','Rs/acre/year',120000,150000,250000,'Middle: about Rs 150,000, quoted by a politician in Dawn. Low and high are assumptions. High includes a premium for a long lease near the city')
a('grow','Rent rise each year','share',.08,.10,.12,'Assumption')
a('ten','One-time payment to tenants and workers','Rs/acre',50000,75000,120000,'Assumption')
a('rest','Restoring farmland: nursery, planting, water, five years of care','Rs/acre',157000,300000,600000,'Low: Plant for Pakistan average, my arithmetic. Middle and high: assumptions')
a('under','Planting native trees inside the existing forest','Rs/acre',60000,120000,250000,'Assumption')
a('staff','Field staff','people',25,35,50,'Assumption')
a('wage','Average cost of one worker, all in','Rs/month',50000,60000,75000,'Assumption, set above the minimum wage')
a('run','Water, tools, vehicles, repairs','Rs million/year',8,14,24,'Assumption')
a('wild','Crop damage payments, dog vaccination, wildlife and visitor counts','Rs million/year',5,9,15,'Assumption')
a('vis','Paths, two bird hides, shade, toilets, drinking water, signs','Rs million',50,90,160,'Assumption')
a('cont','Contingency','share',.15,.15,.15,'Usual allowance')
r=lambda k,c:f"Assumptions!{c}{R[k]}"
F=sheet('1 First year',['First year (Rs million)','Low','Middle','High','What it buys'],[58,12,12,12,80])
for x in[('Forest boundary: 1922 records, field survey, who holds the missing 381 acres',8,15,25,'A signed boundary map'),('Ground survey: levels, soil, groundwater, canal water shares',9,16,28,'Shows where ponds can go'),('Counts of birds, mammals, plants and visitors, four seasons',5,8,12,'The baseline to judge success against'),('Village meetings, ownership and tenancy mapping, lease terms',8,14,22,'Signed letters from owners who are willing'),('Design, environmental approval, legal work, PC-I for the next stage',9,17,28,'A project the province can approve')]: F.append(list(x)); [setattr(F.cell(F.max_row,c),'font',IN) for c in(2,3,4)]
F.append(['Native planting on the first 40 acres inside the park']+[f"=40*{r('under',c)}/1000000" for c in'CDE']+['Something people can see']); F.append(['Contingency']+[f"=SUM({c}2:{c}7)*{r('cont',d)}" for c,d in zip('BCD','CDE')]); F.append(['TOTAL FIRST YEAR']+[f'=SUM({c}2:{c}8)' for c in'BCD'])
S=sheet('2 First 300 acres',['Years 2 to 6 (Rs million, prices rise only for rent)','Low','Middle','High','Notes'],[62,12,12,12,70])
q=[('Rent for five years',lambda c:f"={r('block',c)}*{r('rent',c)}*((1+{r('grow',c)})^5-1)/{r('grow',c)}/1000000",'All 18 plots leased'),('Payments to tenants and farm workers',lambda c:f"={r('block',c)}*{r('ten',c)}/1000000",''),('Restoring the 18 plots',lambda c:f"={r('block',c)}*{r('rest',c)}/1000000",'The pond is dug only if its owner agrees'),('Native planting in the rest of Jallo Forest',lambda c:f"=({r('jf',c)}-40)*{r('under',c)}/1000000",''),('Paths, hides, toilets, shade, water',lambda c:f"={r('vis',c)}",''),('Staff for five years',lambda c:f"={r('staff',c)}*{r('wage',c)}*60/1000000",''),('Water, tools, vehicles, repairs',lambda c:f"=5*{r('run',c)}",''),('Crop damage, dogs, counts',lambda c:f"=5*{r('wild',c)}",'')]
for n,f,t in q: S.append([n]+[f(c) for c in'CDE']+[t])
S.append(['Contingency']+[f"=SUM({c}2:{c}9)*{r('cont',d)}" for c,d in zip('BCD','CDE')]); S.append(['TOTAL FIVE YEARS']+[f'=SUM({c}2:{c}10)' for c in'BCD']); S.append(['For comparison: buying the same plots']+[f"={r('block',c)}*{r('price',c)}" for c in'CDE']+['Land price alone'])
V=sheet('3 Lease or buy',['Rs billion, in 2026 rupees','Low','Middle','High','Notes'],[62,12,12,12,80])
V.append(['Rakh Tehra: buy']+[f"={r('rt',c)}*{r('price',c)}/1000" for c in'CDE']); V.append(['Rakh Tehra: lease for one year']+[f"={r('rt',c)}*{r('rent',c)}/1000000000" for c in'CDE']); V.append(['Rakh Tehra: lease for 30 years']+[f'=30*{c}3' for c in'BCD']+['Rent keeps pace with inflation, no faster. The land goes back to the owner at the end']); V.append(['Rakh Tehra: restore']+[f"={r('rt',c)}*{r('rest',c)}/1000000000" for c in'CDE'])
V.append(['All nine reserves: buy']+[f"={r('nw',c)}*{r('price',c)}/1000" for c in'CDE']); V.append(['All nine reserves: lease for one year']+[f"={r('nw',c)}*{r('rent',c)}/1000000000" for c in'CDE']); V.append(['All nine reserves: lease for 30 years']+[f'=30*{c}7' for c in'BCD']); V.append(['All nine reserves: restore']+[f"={r('nw',c)}*{r('rest',c)}/1000000000" for c in'CDE']); V.append(['Provincial forestry and wildlife development budget, 2026-27',8.1,8.1,8.1,'Punjab P&D Board budget paper']); V.append(['Years of that whole budget needed to buy all nine']+[f'={c}6/{c}10' for c in'BCD']); V.append(['Thirty-year lease as a share of buying, all nine']+[f'={c}8/{c}6' for c in'BCD'])
M_=sheet('4 Budget comparisons',['Scheme in the 2026-27 provincial budget','Total cost, Rs million','2026-27 money, Rs million','Status in the budget paper','Scheme no.'],[80,18,18,26,12])
for x in[('Loi Bher Zoological Garden, Rawalpindi',12000,50,'New, un-approved',2856),('Eco-tourism at Changa Manga and three wetlands',8710.57,1200,'Under way',2851),('Plant for Pakistan',8000,1004.193,'Under way',2852),('Safari Zoo Lahore, second phase',6963.192,100,'Approved Sept 2025',2836),('Anti-smog guns with sprinklers',4074.58,452,'New',2812),('Community conservancies (districts listed do not include Lahore)',3929.298,200,'Approved Sept 2025',2850),('Jallo Bird Park, Experience Zone and Command & Control Center',2500,50,'New, un-approved',2857),('Revamping Lahore Zoo',2034.648,28,'Nearly finished',2831),('CM Punjab Green Credit Program',1000,292,'Under way',2805)]: M_.append(x)
for s in W:
    for row in s.iter_rows(min_row=2):
        for c in row:
            c.alignment=Alignment(wrap_text=True,vertical='top')
            if isinstance(c.value,(int,float,str)) and c.column>1 and (not isinstance(c.value,str) or c.value.startswith('=')): c.number_format={'3':'#,##0.00'}.get(s.title[0],'#,##0.##' if s.title[0]=='A' else '#,##0')
        if str(row[0].value).startswith('TOTAL'): [setattr(c,'font',Font(bold=True)) for c in row]
for c in'BCD': V[f'{c}12'].number_format='0%'
M_.cell(1,5)
for x in M_['E'][1:]: x.number_format='0'
for k in('grow','cont'): [setattr(A.cell(R[k],c),'number_format','0%') for c in(3,4,5)]
o='jl/tmp/Rakhs_of_Jallo_Costs.xlsx'; W.save(o); subprocess.run(['soffice','--headless','--convert-to','xlsx','--outdir','jl/pkg/pitch',o],capture_output=True,timeout=70)
w=openpyxl.load_workbook('jl/pkg/pitch/Rakhs_of_Jallo_Costs.xlsx',data_only=True)
for n in w.sheetnames[:4]:
    print('##',n); [print([round(c,3) if isinstance(c,float) else c for c in r[:5]]) for r in w[n].iter_rows(min_row=2,values_only=True)]
json.dump(B,open('jl/data/block.json','w'))
