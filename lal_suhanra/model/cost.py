import openpyxl,subprocess,json,geopandas as gpd; from openpyxl.styles import Font,PatternFill,Alignment; from openpyxl.utils import get_column_letter as L
Z=gpd.read_file('ls/data/zones.gpkg').set_index('name'); FD=json.load(open('ls/data/food.json')); w=openpyxl.Workbook(); a=w.active; a.title='Assumptions'; B=Font(bold=True); a.append(['Assumption','Unit','Low','Middle','High','Basis'])
R=[('Grass that stock can eat inside Panjkot','tonnes a year',1400,round(FD['avg']),3700,'Mean of dry and wet season grass on 20 Cholistan sites, 263 and 370 kg a hectare, half of it eaten. Low and high follow dry and wet years'),
('Share of Panjkot grass inside the 2022 fence','share',*[round(Z.ac['2022 fence']/Z.ac['Panjkot'],3)]*3,'Measured from satellite pictures'),
('Price of dry fodder','Rs a tonne',18000,25000,35000,'Estimate. About Rs 1,000 a maund in the middle'),
('Back rent, years owed on the 2022 fence','years',4,5,5,'The fence shows in the October 2022 picture and not in October 2021'),
('Rent for invited village land','Rs an acre a year',300,700,1500,'Estimate. Herds stay on the land. Mara conservancies in Kenya are reported at $15 to $30 an acre on far better grass'),
('Large pond of 3.85 million gallons','Rs each',18e6,30e6,50e6,'Estimate. The design is PCRWR’s. No current tender price was found'),
('Clean and deepen one old toba','Rs each',1.5e6,3e6,6e6,'Estimate'),('Solar pump, pipe and trough','Rs each',4e6,7e6,12e6,'Estimate'),
('Herd vet service','Rs a year',15e6,28e6,45e6,'Estimate. Two vets, eight assistants, vaccines'),('Loss payments for wolf, crop and accident','Rs a year',8e6,18e6,35e6,'Estimate. Paid within 14 days'),
('Clinic, school and women’s fund','Rs a year',25e6,45e6,80e6,'Estimate. Spent by the village boards'),('Lawyers and survey for village titles','Rs in all',40e6,80e6,150e6,'Estimate'),
('Heavy fence','Rs a km',10e6,14e6,20e6,'As in the Changa Manga plan'),('Repair and gate the existing fence','Rs a km',1.5e6,3e6,5e6,'Estimate'),('Crop fence on the farm edge','Rs a km',3e6,5e6,8e6,'Estimate'),
('Bridge over the Desert Branch','Rs',250e6,450e6,800e6,'Estimate. No engineer has drawn or priced it'),('Lake dredging, gates and islands','Rs',500e6,900e6,1600e6,'Estimate'),('Forest back to native trees','Rs an acre',60000,90000,150000,'Estimate, with three years of care'),
('Watch post','Rs each',6e6,10e6,15e6,'As in the Changa Manga plan'),('Vehicles, camels, cameras, radio','Rs',200e6,320e6,520e6,'Estimate. Replaced once'),('Pens and animal hospital','Rs',180e6,300e6,480e6,'Estimate'),
('One rhino from abroad','Rs',16e6,27.6e6,50e6,'As in the Changa Manga plan'),('One wild ass from abroad','Rs',4e6,8e6,16e6,'Estimate. India holds the only wild herd, so this waits on a treaty or a zoo line'),('One barasingha from abroad','Rs',2.2e6,4e6,8e6,'Estimate'),('Pakistani deer and antelope','Rs each',150000,300000,600000,'Estimate'),
('Staff','Rs a person a month',65000,80000,105000,'As in the Changa Manga plan'),('Other running','share of staff cost',.4,.5,.65,'Fuel, fence repair, vets, water'),('Hides, paths, village camps','Rs',200e6,380e6,650e6,'Estimate. The camps belong to the villages'),('Science and counts','Rs a year',20e6,35e6,60e6,'Estimate'),('Contingency','share',.1,.15,.2,'Estimate'),('Rupees to the dollar','Rs',276,276,276,'Late December 2026')]
[a.append(r) for r in R]; ref={r[0]:i+2 for i,r in enumerate(R)}; A=lambda k,c:f"Assumptions!${c}${ref[k]}"
q=w.create_sheet('Quantities'); lad=round((Z.geometry['Ladam Sar'].length+Z.geometry['Ladam Sar East'].length)/1000,1)
Q=[('Heavy fence, Ladam Sar','km',lad),('Existing fence to repair and gate','km',round(Z.geometry['Panjkot'].length/1000,1)),('Crop fence on the farm edge','km',28),('Invited village land, if all of it joins','acres',round(Z.ac['Invited'],-2)),('Large ponds','number',12),('Old tobas cleaned','number',44),('Solar pumps and troughs','number',16),('Forest replanted with native trees','acres',9000),('Watch posts','number',14),('Rhinos from abroad','number',14),('Wild asses from abroad','number',24),('Barasingha from abroad','number',40),('Other deer and antelope','number',365),('Staff, years 1 to 5','number',150),('Staff, years 6 to 10','number',230),('Staff, years 11 to 20','number',280)]
q.append(['Quantity','Unit','Amount']); [q.append(r) for r in Q]; K=lambda n:f"Quantities!$C${2+[x[0] for x in Q].index(n)}"
def sh(n,c):
    s=w.create_sheet(n); X=lambda k:A(k,c); rent=f"{X('Grass that stock can eat inside Panjkot')}*{X('Price of dry fodder')}"; inv=f"{K('Invited village land, if all of it joins')}*{X('Rent for invited village land')}"; stf=lambda y,k:f"{y}*{K(k)}*12*{X('Staff')}*(1+{X('Other running')})"; pw='Vehicles, camels, cameras, radio'; pn='Pens and animal hospital'; dr='Pakistani deer and antelope'
    rows=[('Back rent for the 2022 fence',f"{X('Back rent, years owed on the 2022 fence')}*{rent}*{X('Share of Panjkot grass inside the 2022 fence')}",0,0,0),
    ('Grass rent for Panjkot',*[f"5*{rent}"]*4),('Rent for invited village land',f"1.5*0.3*{inv}",f"5*0.6*{inv}",f"5*{inv}",f"5*{inv}"),
    ('Ponds, pumps and troughs',f"8*{X('Large pond of 3.85 million gallons')}+30*{X('Clean and deepen one old toba')}+10*{X('Solar pump, pipe and trough')}",f"4*{X('Large pond of 3.85 million gallons')}+14*{X('Clean and deepen one old toba')}+6*{X('Solar pump, pipe and trough')}",f"20*{X('Clean and deepen one old toba')}",f"20*{X('Clean and deepen one old toba')}"),
    ('Vets, loss payments, clinic, school, titles',f"5*({X('Herd vet service')}+{X('Clinic, school and women’s fund')})+3*{X('Loss payments for wolf, crop and accident')}+{X('Lawyers and survey for village titles')}",*[f"5*({X('Herd vet service')}+{X('Clinic, school and women’s fund')}+{X('Loss payments for wolf, crop and accident')})"]*3),
    ('Fences and gates',f"{K('Existing fence to repair and gate')}*{X('Repair and gate the existing fence')}+{K('Crop fence on the farm edge')}*{X('Crop fence on the farm edge')}+0.4*{K('Heavy fence, Ladam Sar')}*{X('Heavy fence')}",f"0.6*{K('Heavy fence, Ladam Sar')}*{X('Heavy fence')}",0,0),
    ('Bridge over the canal',0,X('Bridge over the Desert Branch'),0,0),('Lake and gates',f"0.5*{X('Lake dredging, gates and islands')}",f"0.5*{X('Lake dredging, gates and islands')}",0,f"0.1*{X('Lake dredging, gates and islands')}"),
    ('Native forest',*[f"{y}*{K('Forest replanted with native trees')}*{X('Forest back to native trees')}" for y in(.2,.35,.35,.1)]),
    ('Posts, vehicles, cameras',f"8*{X('Watch post')}+0.4*{X(pw)}",f"6*{X('Watch post')}+0.2*{X(pw)}",f"0.2*{X(pw)}",f"0.2*{X(pw)}"),
    ('Animals, pens, hospital',f"0.6*{X(pn)}+{K('Other deer and antelope')}*{X(dr)}",f"0.4*{X(pn)}+9/14*{K('Rhinos from abroad')}*{X('One rhino from abroad')}+{K('Wild asses from abroad')}*{X('One wild ass from abroad')}+{K('Barasingha from abroad')}*{X('One barasingha from abroad')}",f"5/14*{K('Rhinos from abroad')}*{X('One rhino from abroad')}",f"0.1*{X(pn)}"),
    ('Rangers, vets, running',stf(4,'Staff, years 1 to 5'),stf(5,'Staff, years 6 to 10'),stf(5,'Staff, years 11 to 20'),stf(5,'Staff, years 11 to 20')),
    ('Hides, paths, village camps',*[f"{y}*{X('Hides, paths, village camps')}" for y in(.35,.4,.2,.15)]),('Science and counts',*[f"5*{X('Science and counts')}"]*4)]
    s.append(['Rs million','Years 1 to 5','Years 6 to 10','Years 11 to 15','Years 16 to 20','Twenty years'])
    for r in rows: k=s.max_row+1; s.append([r[0]]+[f"=({x})/1000000" for x in r[1:]]+[f'=SUM(B{k}:E{k})'])
    e=s.max_row; s.append(['Contingency']+[f"=SUM({x}2:{x}{e})*{X('Contingency')}" for x in'BCDE']+[f'=SUM(B{e+1}:E{e+1})']); s.append(['Total']+[f'=SUM({x}2:{x}{e+1})' for x in'BCDEF']); s.append(['Total, US$ million']+[f"={x}{e+2}/{X('Rupees to the dollar')}" for x in'BCDEF']); s.append(['Of which paid to or spent for the villages']+[f'=SUM({x}2:{x}6)' for x in'BCDEF']); s.append([])
    s.append(['Running cost a year from year 11',None,None,None,None,f"=(({stf(1,'Staff, years 11 to 20')})+{rent}+{inv}+{X('Herd vet service')}+{X('Loss payments for wolf, crop and accident')}+{X('Clinic, school and women’s fund')}+{X('Science and counts')}+4*{X('Clean and deepen one old toba')})/1000000*(1+{X('Contingency')})"]); s.append(['Of which rent and services to the villages',None,None,None,None,f"=({rent}+{inv}+{X('Herd vet service')}+{X('Loss payments for wolf, crop and accident')}+{X('Clinic, school and women’s fund')}+4*{X('Clean and deepen one old toba')})/1000000"]); return e+7
for n,c in(('Low','C'),('Middle','D'),('High','E')): rr=sh(n,c)
g=w.create_sheet('Income'); g.append(['Income in year 20','Group','Unit','Low number','Middle number','High number','Low price, Rs','Middle price, Rs','High price, Rs','Low, Rs million','Middle, Rs million','High, Rs million','Village share before costs','To villages, low','To villages, middle','To villages, high','Basis'])
V,H,N,P='Visitors','Hunting and falconry','Land and produce','Partners'
IN=[('Pakistani visitors: gate, jeep, boat',V,'visitors',80000,200000,350000,300,500,800,.35,'Estimate. No published count of present visitors was found'),
('Foreign visitors: gate and safari fee',V,'visitors',800,4000,14000,5000,14000,25000,.35,'Estimate. Akagera earned about $84, or Rs 23,000, from each visitor in 2025'),
('Village camps on Sanjhi Rohi: stars, music, camel safari',V,'guest nights',3000,14000,40000,6000,11000,18000,.8,'Estimate. Two camps owned by the villages. The Rohi night sky, Saraiki and Marwari song'),
('Luxury camp at Panjkot, rent of 18% of the room price',V,'room nights',300,1300,3200,18000,32400,60000,.35,'Estimate. Middle: 10 tents, 130 nights, Rs 180,000 a night'),
('Lodges at the forest gate, rent of 12%',V,'room nights',4000,9000,18000,2400,3600,6000,.35,'Estimate'),
('Photo hides, dune walks with trackers, night drives',V,'places',600,2500,7000,5000,8000,14000,.5,'Estimate. The trackers are herders'),
('Rhino and wild ass collaring days',V,'groups',1,6,14,800000,1500000,3000000,.35,'Estimate. Only when the vet needs the animal down anyway'),
('Levy on the Cholistan Jeep Rally and desert events',V,'lump',1,1,1,2e6,12e6,40e6,.8,'Estimate. The rally draws crowds every February and pays the desert nothing that could be found'),
('Blackbuck licences, old males',H,'licences',3,8,10,400000,900000,1500000,.8,'Texas ranches ask $3,450 to $5,500. Middle is about $3,300'),
('Hog deer licences, old males',H,'licences',2,5,6,600000,1300000,1900000,.8,'Hunts in Pakistan are advertised at $6,000 to $7,000 with the outfitter'),
('Nilgai licences, old bulls',H,'licences',1,3,3,250000,1200000,1900000,.8,'Punjab set Rs 250,000 for a Pakistani hunter in an earlier season. Texas asks $5,000 to $7,500'),
('Desert set: extra paid at auction for blackbuck, nilgai, hog deer and boar',H,'sets',0,2,4,2000000,5000000,12000000,.8,'Estimate'),
('Boar, partridge and sandgrouse days on farm land',H,'days',100,500,1000,8000,15000,25000,.8,'Estimate'),
('Falconry weeks on village land, farm-bred birds only',H,'parties',0,4,12,5000000,20000000,45000000,.8,'Estimate, very uncertain. The reported houbara permit is $100,000, or Rs 28 million, for each guest and area'),
('Fee from farmers who keep free herds',H,'farm groups',1,8,25,500000,1500000,3000000,.5,'Estimate. The Texas model'),
('Animals for other parks',N,'animals',10,40,90,150000,250000,450000,.35,'Estimate. No pets'),
('Rohi brand: levy on camel milk, ghee, wool, ralli quilts',N,'lump',1,1,1,2e6,12e6,40e6,.8,'Estimate. The families keep the sale price. This is the two per cent levy only'),
('Fish on a fixed catch, honey, cut grass and reed',N,'lump',1,1,1,15e6,40e6,90e6,.5,'Estimate. Fish and honey contracts exist in the park today'),
('Old eucalyptus and mesquite, sold as the forest is replanted',N,'acres cut',200,300,450,150000,250000,400000,.35,'Estimate. Ends when the replanting ends'),
('Rent from solar farms on bare land outside the park',N,'acres',0,300,1000,60000,120000,250000,.5,'Estimate. Quaid-e-Azam Solar Park stands a few kilometres west of the lake'),
('Carbon in soil, phog and forest',P,'tonnes',0,15000,40000,1400,2200,4000,.6,'Estimate. Middle is about $8 a tonne'),
('Nature credits',P,'lump',0,1,1,0,6e6,45e6,.6,'World sales may reach only about $3.5 million in 2026'),
('Gulf, company and film partners',P,'lump',1,1,1,20e6,80e6,300e6,.35,'Estimate. The Abu Dhabi breeding centre has worked here since 2015')]
for r in IN: i=g.max_row+1; g.append(list(r[:9])+[f'=D{i}*G{i}/1000000',f'=E{i}*H{i}/1000000',f'=F{i}*I{i}/1000000',r[9],f'=J{i}*M{i}',f'=K{i}*M{i}',f'=L{i}*M{i}',r[10]])
e=g.max_row; N8=[None]*8; tri=lambda f:[f(x) for x in'JKL']+[None]+[f(x) for x in'NOP']
g.append(['All income']+N8+tri(lambda x:f'=SUM({x}2:{x}{e})'))
for t in(V,H,N,P): g.append(['Of which '+t.lower()]+N8+tri(lambda x:f'=SUMIF($B$2:$B${e},"{t}",{x}2:{x}{e})'))
g.append(['Left for the reserve']+N8+[f'={x}{e+1}-{y}{e+1}' for x,y in zip('JKL','NOP')]); g.append(['Running cost']+N8+[f"={n}!F{rr-1+0}" for n in('Low','Middle','High')]); g.append(['Of which rent and services to villages']+N8+[f"={n}!F{rr}" for n in('Low','Middle','High')]); r0=e+6
g.append(['Share of running cost covered by the reserve’s part']+N8+[f'={x}{r0}/{x}{r0+1}' for x in'JKL']); g.append(['All that reaches the villages a year']+N8+[f'={x}{r0+2}+{y}{e+1}' for x,y in zip('JKL','NOP')])
ed=w.create_sheet('Endowment'); ed.append(['Endowment, so rent to the villages never waits for a ministry','Low','Middle','High'])
ed.append(['Gap in a normal year, Rs million']+[f'=MAX(0,Income!{x}{r0+1}-Income!{x}{r0})' for x in'JKL']); ed.append(['Gap when income halves, Rs million']+[f'=MAX(0,Income!{x}{r0+1}-Income!{x}{r0}/2)' for x in'JKL']); ed.append(['Yearly draw after inflation',.04,.04,.04]); ed.append(['Fund for a normal year, Rs million']+[f'={x}2/{x}4' for x in'BCD']); ed.append(['Fund for a bad year, Rs million']+[f'={x}3/{x}4' for x in'BCD']); ed.append(['Fund for a bad year, US$ million']+[f'={x}6/276' for x in'BCD']); ed.append(['Fund for village rent and services alone, US$ million']+[f'=Income!{x}{r0+2}/{y}4/276' for x,y in zip('JKL','BCD')])
for s in w:
    for c in s[1]: c.font=B; c.fill=PatternFill('solid',fgColor='E9E9E5'); c.alignment=Alignment(wrap_text=True,vertical='top')
    s.freeze_panes='B2'; s.column_dimensions['A'].width=62
    for j in range(2,18): s.column_dimensions[L(j)].width=16
    for r in s.iter_rows(min_row=2,min_col=2):
        for c in r: c.number_format='0.00' if (s.title=='Assumptions' and isinstance(c.value,float) and c.value<1) or (s.title=='Income' and c.column==13) else '#,##0.0' if s.title in('Quantities','Income') and c.column>9 else '#,##0'
    if s.title=='Assumptions': s.column_dimensions['F'].width=100; [setattr(c,'font',Font(color='0000CC')) for r in s.iter_rows(min_row=2,min_col=3,max_col=5) for c in r]
    if s.title=='Income': s.column_dimensions['Q'].width=95; [setattr(s.cell(r0+3,c),'number_format','0%') for c in(10,11,12)]
    if s.title=='Endowment': [setattr(s.cell(4,c),'number_format','0%') for c in(2,3,4)]
w.save('ls/prop/Lal_Suhanra_Costs_and_Income.xlsx'); subprocess.run('cd ls/prop && soffice --headless --convert-to xlsx --outdir calc Lal_Suhanra_Costs_and_Income.xlsx >/dev/null 2>&1',shell=True)
v=openpyxl.load_workbook('ls/prop/calc/Lal_Suhanra_Costs_and_Income.xlsx',data_only=True); print('ERR',[(s.title,c.coordinate) for s in v for r in s for c in r if isinstance(c.value,str) and c.value.startswith(('#','Err'))])
o={s.title:[[c.value for c in r] for r in s] for s in v}; json.dump(o,open('ls/data/cost.json','w')); f=lambda r:[x if isinstance(x,str) or x is None else round(x) for x in r]
[print(f(r)) for r in o['Middle']]; [print(n,f(r)) for n in('Low','High') for r in o[n][-7:]]
[print([r[0][:44]]+[x if x is None or isinstance(x,str) else round(x,2) for x in r[9:16]]) for r in o['Income'][1:]]; [print(r) for r in o['Endowment']]
