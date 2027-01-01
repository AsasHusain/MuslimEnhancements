import openpyxl,subprocess,json,geopandas as gpd; from openpyxl.styles import Font,PatternFill,Alignment; from openpyxl.utils import get_column_letter as L
Z=gpd.read_file('ts/data/zones.gpkg').set_index('name'); w=openpyxl.Workbook(); a=w.active; a.title='Assumptions'; B=Font(bold=True); a.append(['Assumption','Unit','Low','Middle','High','Basis'])
R=[('Rent for a farmed acre that goes wild','Rs an acre a year',50000,75000,150000,'Middle is about three times the margin on one wheat crop at 35 maunds, Rs 4,500 a maund and a cost of Rs 3,761 a maund. High is the market rate quoted in Dawn in 2026 for better land'),
('Share of the offered land whose farmers agree','share',.3,.5,1,'Unknown until the vote'),
('Farmed plots inside the old sanctuary','acres',1200,1836,2400,'Crops seen in the satellite picture of 15 March 2026 at Bhairwala and Matilwala'),
('Crop land the river takes in a year','acres',600,1080,2500,'1,075 acres with a crop in March 2026 lay under the river in December 2026'),
('River-loss payment','Rs an acre, once',40000,60000,100000,'Estimate. About one season of wheat, before costs, is Rs 157,500'),
('Rebuilt home with a title, Basti Shaikhan','Rs each',1.5e6,2.5e6,4e6,'Estimate. Raised brick house, latrine, water and light'),('Land titles and lawyers','Rs in all',40e6,80e6,150e6,'Estimate'),
('Fee to the province in place of the fishing contract','Rs a year',10e6,25e6,60e6,'Estimate. The auction price for this reach was not found'),('New nets, boats and boat sheds','Rs in all',60e6,120e6,220e6,'Estimate'),('Pay for pools kept free of nets','Rs a year',10e6,20e6,40e6,'Estimate. Eight pools'),
('Flood mound for people and herds','Rs each',60e6,110e6,200e6,'Estimate. About 2 hectares of flat top, 6 m high, with ramps, hand pumps and shade'),('Health boat, schools and women’s fund','Rs a year',25e6,45e6,80e6,'Estimate. Spent by the river people’s own council'),('Herd vets and payments for crop and stock loss','Rs a year',20e6,40e6,75e6,'Estimate. Paid within 14 days'),
('Flood mound for animals','Rs each',45e6,80e6,150e6,'Estimate. About 1.2 hectares of flat top, 6 m high. An official in Assam gave Rs 7.4 million Indian for a hectare in 2019'),('Heavy fence at the Dhands','Rs a km',10e6,14e6,20e6,'As in the Changa Manga plan'),('Drop fence','Rs a km',.8e6,1.3e6,2.5e6,'Estimate. Two live wires on light posts, taken down before each flood'),('Drop fence, yearly cost','share of first cost',.2,.3,.45,'Estimate'),
('Dhand gates, channels and dredging','Rs',200e6,400e6,800e6,'Estimate'),('Native trees and grass','Rs an acre',60000,90000,150000,'Estimate, with three years of care'),('Canal screens and dolphin rescue boats','Rs',60e6,130e6,280e6,'Estimate. No engineer has drawn or priced them'),
('Watch post','Rs each',6e6,10e6,15e6,'As in the Changa Manga plan'),('River station with two boats','Rs each',15e6,25e6,40e6,'Estimate'),('Vehicles, boats, cameras, radio','Rs',200e6,320e6,520e6,'Estimate. Replaced once'),('Pens, hospital and gharial house','Rs',230e6,400e6,700e6,'Estimate'),
('One rhino from abroad','Rs',16e6,27.6e6,50e6,'As in the Changa Manga plan'),('One wild buffalo from abroad','Rs',3e6,6e6,12e6,'Estimate. Nepal or India'),('One barasingha from abroad','Rs',2.2e6,4e6,8e6,'Estimate'),('One young gharial','Rs',200000,400000,900000,'Estimate. Eggs or young from Nepal or India'),('Pakistani deer and nilgai','Rs each',150000,300000,600000,'Estimate'),
('Staff','Rs a person a month',65000,80000,105000,'As in the Changa Manga plan'),('Other running','share of staff cost',.45,.55,.7,'Fuel, boats, fence, vets'),('Hides, paths, houseboats','Rs',180e6,340e6,600e6,'Estimate. The houseboats belong to the river families'),('Science and counts','Rs a year',20e6,35e6,60e6,'Estimate'),('Contingency','share',.1,.15,.2,'Estimate'),('Rupees to the dollar','Rs',276,276,276,'Late December 2026')]
[a.append(r) for r in R]; ref={r[0]:i+2 for i,r in enumerate(R)}; A=lambda k,c:f"Assumptions!${c}${ref[k]}"
q=w.create_sheet('Quantities'); FN=json.load(open('ts/data/fence.json'))
Q=[('Farmed islands offered rent','acres',8824),('Homes rebuilt at Basti Shaikhan','number',200),('Flood mounds for people','number',4),('Flood mounds for animals','number',10),('Heavy fence','km',round(FN['dh'],1)),('Drop fence','km',round(FN['drop'],1)),('Trees and grass planted','acres',3000),('Watch posts','number',14),('River stations','number',4),('Rhinos from abroad','number',16),('Wild buffalo from abroad','number',17),('Barasingha from abroad','number',54),('Young gharial','number',300),('Other deer and antelope','number',93),('Staff, years 1 to 5','number',150),('Staff, years 6 to 10','number',210),('Staff, years 11 to 20','number',250)]
q.append(['Quantity','Unit','Amount']); [q.append(r) for r in Q]; K=lambda n:f"Quantities!$C${2+[x[0] for x in Q].index(n)}"
def sh(n,c):
    s=w.create_sheet(n); X=lambda k:A(k,c); core=f"{X('Farmed plots inside the old sanctuary')}*{X('Rent for a farmed acre that goes wild')}"; inv=f"{K('Farmed islands offered rent')}*{X('Share of the offered land whose farmers agree')}*{X('Rent for a farmed acre that goes wild')}"; loss=f"{X('Crop land the river takes in a year')}*{X('River-loss payment')}"; fish=f"{X('Fee to the province in place of the fishing contract')}+{X('Pay for pools kept free of nets')}"; soc=f"{X('Health boat, schools and women’s fund')}+{X('Herd vets and payments for crop and stock loss')}"; dfy=f"{K('Drop fence')}*{X('Drop fence')}*{X('Drop fence, yearly cost')}"
    stf=lambda y,k:f"{y}*{K(k)}*12*{X('Staff')}*(1+{X('Other running')})"; pw='Vehicles, boats, cameras, radio'; pn='Pens, hospital and gharial house'; dr='Pakistani deer and nilgai'; G=f"{K('Young gharial')}*{X('One young gharial')}"
    rows=[('Basti Shaikhan rebuilt, titles, lawyers',f"{K('Homes rebuilt at Basti Shaikhan')}*{X('Rebuilt home with a title, Basti Shaikhan')}+0.7*{X('Land titles and lawyers')}",f"0.3*{X('Land titles and lawyers')}",0,0),
    ('Rent for farm plots that go wild',f"3*{core}",f"5*({core})+4*({inv})",f"5*({core}+{inv})",f"5*({core}+{inv})"),
    ('River-loss payments',*[f"{y}*{loss}" for y in(4,5,5,5)]),
    ('Fishing rights, nets, boats, pools',f"{X('New nets, boats and boat sheds')}+4*({fish})",*[f"5*({fish})"]*2,f"5*({fish})+0.5*{X('New nets, boats and boat sheds')}"),
    ('Flood mounds for people and herds',f"{K('Flood mounds for people')}*{X('Flood mound for people and herds')}",0,f"0.1*{K('Flood mounds for people')}*{X('Flood mound for people and herds')}",f"0.1*{K('Flood mounds for people')}*{X('Flood mound for people and herds')}"),
    ('Health boat, schools, vets, loss payments',*[f"5*({soc})"]*4),
    ('Flood mounds for animals',f"0.6*{K('Flood mounds for animals')}*{X('Flood mound for animals')}",f"0.4*{K('Flood mounds for animals')}*{X('Flood mound for animals')}",*[f"0.1*{K('Flood mounds for animals')}*{X('Flood mound for animals')}"]*2),
    ('Fences',f"{K('Heavy fence')}*{X('Heavy fence at the Dhands')}+0.5*{K('Drop fence')}*{X('Drop fence')}+2*{dfy}",f"0.5*{K('Drop fence')}*{X('Drop fence')}+5*{dfy}",f"5*{dfy}",f"5*{dfy}+0.3*{K('Heavy fence')}*{X('Heavy fence at the Dhands')}"),
    ('Dhands, trees and grass',f"0.6*{X('Dhand gates, channels and dredging')}+0.3*{K('Trees and grass planted')}*{X('Native trees and grass')}",f"0.4*{X('Dhand gates, channels and dredging')}+0.4*{K('Trees and grass planted')}*{X('Native trees and grass')}",f"0.3*{K('Trees and grass planted')}*{X('Native trees and grass')}",f"0.1*{X('Dhand gates, channels and dredging')}"),
    ('Canal screens and dolphin rescue',f"0.7*{X('Canal screens and dolphin rescue boats')}",f"0.3*{X('Canal screens and dolphin rescue boats')}",*[f"0.15*{X('Canal screens and dolphin rescue boats')}"]*2),
    ('Posts, river stations, vehicles, cameras',f"9*{X('Watch post')}+{K('River stations')}*{X('River station with two boats')}+0.4*{X(pw)}",f"5*{X('Watch post')}+0.2*{X(pw)}",f"0.2*{X(pw)}",f"0.2*{X(pw)}"),
    ('Animals, pens, hospital, gharial house',f"0.6*{X(pn)}+{K('Other deer and antelope')}*{X(dr)}+0.1*{G}",f"0.4*{X(pn)}+10/16*{K('Rhinos from abroad')}*{X('One rhino from abroad')}+{K('Wild buffalo from abroad')}*{X('One wild buffalo from abroad')}+{K('Barasingha from abroad')}*{X('One barasingha from abroad')}+0.5*{G}",f"6/16*{K('Rhinos from abroad')}*{X('One rhino from abroad')}+0.4*{G}",f"0.1*{X(pn)}"),
    ('Rangers, boatmen, vets, running',stf(4,'Staff, years 1 to 5'),stf(5,'Staff, years 6 to 10'),stf(5,'Staff, years 11 to 20'),stf(5,'Staff, years 11 to 20')),
    ('Hides, paths, houseboats',*[f"{y}*{X('Hides, paths, houseboats')}" for y in(.35,.4,.2,.15)]),('Science and counts',*[f"5*{X('Science and counts')}"]*4)]
    s.append(['Rs million','Years 1 to 5','Years 6 to 10','Years 11 to 15','Years 16 to 20','Twenty years'])
    for r in rows: k=s.max_row+1; s.append([r[0]]+[f"=({x})/1000000" for x in r[1:]]+[f'=SUM(B{k}:E{k})'])
    e=s.max_row; s.append(['Contingency']+[f"=SUM({x}2:{x}{e})*{X('Contingency')}" for x in'BCDE']+[f'=SUM(B{e+1}:E{e+1})']); s.append(['Total']+[f'=SUM({x}2:{x}{e+1})' for x in'BCDEF']); s.append(['Total, US$ million']+[f"={x}{e+2}/{X('Rupees to the dollar')}" for x in'BCDEF']); s.append(['Of which paid to or spent for the river people and farmers']+[f'=SUM({x}2:{x}7)' for x in'BCDEF']); s.append([])
    s.append(['Running cost a year from year 11',None,None,None,None,f"=(({stf(1,'Staff, years 11 to 20')})+{core}+{inv}+{loss}+{fish}+{soc}+{dfy}+{X('Science and counts')})/1000000*(1+{X('Contingency')})"]); s.append(['Of which rent and services to people',None,None,None,None,f"=({core}+{inv}+{loss}+{X('Pay for pools kept free of nets')}+{soc})/1000000"]); return e+7
for n,c in(('Low','C'),('Middle','D'),('High','E')): rr=sh(n,c)
g=w.create_sheet('Income'); g.append(['Income in year 20','Group','Unit','Low number','Middle number','High number','Low price, Rs','Middle price, Rs','High price, Rs','Low, Rs million','Middle, Rs million','High, Rs million','Share to people before costs','To people, low','To people, middle','To people, high','Basis'])
V,H,N,P='Visitors','Hunting and angling','Land, fish and craft','Partners'
IN=[('Pakistani visitors: gate and bund road',V,'visitors',60000,150000,300000,200,400,700,.35,'Estimate. No published count of present visitors was found'),
('Dolphin boats, rowed by river families',V,'seats',8000,30000,80000,1200,2200,4000,.8,'Estimate. Seats, not boats. Engines off near dolphins'),
('Foreign visitors: gate and safari fee',V,'visitors',300,2500,9000,5000,14000,25000,.35,'Estimate. Akagera earned about $84, or Rs 23,000, from each visitor in 2025'),
('Houseboat and sandbank camps, owned by river families',V,'guest nights',1200,5500,16000,7000,13000,22000,.8,'Estimate. Two camps. Obhan Camp is open October to March, Sandbank Camp October to January'),
('Small luxury camp at Lumbarwala, rent of 18% of the room price',V,'room nights',150,800,2200,18000,32400,60000,.35,'Estimate. Dry season only, no permanent building'),
('Lodges on the bank, rent of 12%',V,'room nights',3000,7500,16000,2000,3200,5500,.35,'Estimate. The state opened a resort at the barrage in November 2026'),
('Hides, otter and crane mornings, night drives',V,'places',500,2200,6000,5000,8000,14000,.5,'Estimate. The guides are river people'),
('Rhino and gharial tagging days',V,'groups',1,6,14,800000,1500000,3000000,.35,'Estimate. Only when the vet needs the animal in hand anyway'),
('Hog deer licences, old males',H,'licences',2,8,14,600000,1300000,1900000,.8,'Hunts in Pakistan are advertised at $6,000 to $7,000 with the outfitter'),
('Hog deer, extra paid at auction for two licences',H,'licences',0,2,2,1000000,2500000,6000000,.8,'Estimate'),
('Nilgai licences, old bulls',H,'licences',0,1,2,250000,1200000,1900000,.8,'Punjab set Rs 250,000 for a Pakistani hunter in an earlier season. Texas asks $5,000 to $7,500'),
('Boar and partridge days on farm land',H,'days',150,700,1500,8000,15000,25000,.8,'Estimate. Helps the crops'),
('Catch-and-release angling with a river guide',H,'days',200,1000,3000,3000,6000,12000,.8,'Estimate. Outside the eight pools'),
('Fish from the dhands and from community ponds',N,'lump',1,1,1,15e6,45e6,110e6,.7,'Estimate. Fixed catch, native rohu, mori and singhari'),
('Kana and reed craft, honey, mark on river goods',N,'lump',1,1,1,3e6,12e6,35e6,.8,'Estimate. Families keep the sale price. This is the levy and the bulk reed sale'),
('Fish seed of native kinds for other waters',N,'lump',1,1,1,2e6,10e6,30e6,.5,'Estimate'),
('Animals for other parks',N,'animals',10,45,90,150000,250000,450000,.35,'Estimate. No pets'),
('Carbon in river forest',P,'tonnes',0,14000,40000,1400,2200,4000,.6,'Estimate. Middle is about $8 a tonne'),
('Nature credits',P,'lump',0,1,1,0,6e6,45e6,.6,'World sales may reach only about $3.5 million in 2026'),
('Dolphin and gharial sponsors, film, companies',P,'lump',1,1,1,20e6,80e6,280e6,.35,'Estimate')]
for r in IN: i=g.max_row+1; g.append(list(r[:9])+[f'=D{i}*G{i}/1000000',f'=E{i}*H{i}/1000000',f'=F{i}*I{i}/1000000',r[9],f'=J{i}*M{i}',f'=K{i}*M{i}',f'=L{i}*M{i}',r[10]])
e=g.max_row; N8=[None]*8; tri=lambda f:[f(x) for x in'JKL']+[None]+[f(x) for x in'NOP']
g.append(['All income']+N8+tri(lambda x:f'=SUM({x}2:{x}{e})'))
for t in(V,H,N,P): g.append(['Of which '+t.lower()]+N8+tri(lambda x:f'=SUMIF($B$2:$B${e},"{t}",{x}2:{x}{e})'))
g.append(['Left for the reserve']+N8+[f'={x}{e+1}-{y}{e+1}' for x,y in zip('JKL','NOP')]); g.append(['Running cost']+N8+[f"={n}!F{rr-1+0}" for n in('Low','Middle','High')]); g.append(['Of which rent and services to people']+N8+[f"={n}!F{rr}" for n in('Low','Middle','High')]); r0=e+6
g.append(['Share of running cost covered by the reserve’s part']+N8+[f'={x}{r0}/{x}{r0+1}' for x in'JKL']); g.append(['All that reaches river people and farmers a year']+N8+[f'={x}{r0+2}+{y}{e+1}' for x,y in zip('JKL','NOP')])
ed=w.create_sheet('Endowment'); ed.append(['Endowment, so rent to people never waits for a ministry','Low','Middle','High'])
ed.append(['Gap in a normal year, Rs million']+[f'=MAX(0,Income!{x}{r0+1}-Income!{x}{r0})' for x in'JKL']); ed.append(['Gap when income halves, Rs million']+[f'=MAX(0,Income!{x}{r0+1}-Income!{x}{r0}/2)' for x in'JKL']); ed.append(['Yearly draw after inflation',.04,.04,.04]); ed.append(['Fund for a normal year, Rs million']+[f'={x}2/{x}4' for x in'BCD']); ed.append(['Fund for a bad year, Rs million']+[f'={x}3/{x}4' for x in'BCD']); ed.append(['Fund for a bad year, US$ million']+[f'={x}6/276' for x in'BCD']); ed.append(['Fund for rent and services to people alone, US$ million']+[f'=Income!{x}{r0+2}/{y}4/276' for x,y in zip('JKL','BCD')])
for s in w:
    for c in s[1]: c.font=B; c.fill=PatternFill('solid',fgColor='E9E9E5'); c.alignment=Alignment(wrap_text=True,vertical='top')
    s.freeze_panes='B2'; s.column_dimensions['A'].width=62
    for j in range(2,18): s.column_dimensions[L(j)].width=16
    for r in s.iter_rows(min_row=2,min_col=2):
        for c in r: c.number_format='0.00' if (s.title=='Assumptions' and isinstance(c.value,float) and c.value<1) or (s.title=='Income' and c.column==13) else '#,##0.0' if s.title in('Quantities','Income') and c.column>9 else '#,##0'
    if s.title=='Assumptions': s.column_dimensions['F'].width=100; [setattr(c,'font',Font(color='0000CC')) for r in s.iter_rows(min_row=2,min_col=3,max_col=5) for c in r]
    if s.title=='Income': s.column_dimensions['Q'].width=95; [setattr(s.cell(r0+3,c),'number_format','0%') for c in(10,11,12)]
    if s.title=='Endowment': [setattr(s.cell(4,c),'number_format','0%') for c in(2,3,4)]
w.save('ts/prop/Taunsa_Costs_and_Income.xlsx'); subprocess.run('cd ts/prop && soffice --headless --convert-to xlsx --outdir calc Taunsa_Costs_and_Income.xlsx >/dev/null 2>&1',shell=True)
v=openpyxl.load_workbook('ts/prop/calc/Taunsa_Costs_and_Income.xlsx',data_only=True); print('ERR',[(s.title,c.coordinate) for s in v for r in s for c in r if isinstance(c.value,str) and c.value.startswith(('#','Err'))])
o={s.title:[[c.value for c in r] for r in s] for s in v}; json.dump(o,open('ts/data/cost.json','w')); f=lambda r:[x if isinstance(x,str) or x is None else round(x) for x in r]
[print(f(r)) for r in o['Middle']]; [print(n,f(r)) for n in('Low','High') for r in o[n][-7:]]
[print([r[0][:44]]+[x if x is None or isinstance(x,str) else round(x,2) for x in r[9:16]]) for r in o['Income'][1:]]; [print(r) for r in o['Endowment']]
