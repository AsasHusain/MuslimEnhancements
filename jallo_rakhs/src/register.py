import sys; sys.path.insert(0,'jl/src'); from base import *; from openpyxl import Workbook; from openpyxl.styles import Font,PatternFill,Alignment,Border,Side; from openpyxl.utils import get_column_letter as gl
P=gpd.read_file('jl/gis/jallo.gpkg',layer='plots'); SH={'h1':'broadleaf woodland','h2':'thorn woodland','h3':'grassland','h4':'wet meadow','h5':'pond','h6':'orchard','h7':'visitor meadow','h8':'hay meadow','h9':'nesting island','h10':'reed bed','h11':'settling pond'}
P['quiet']=P.quiet.astype(str).isin(['True','1','1.0'])
RN={'JF':'Jallo Forest','RT':'Rakh Tirrah','RD':'Rakh Dhuri','LP':'Lila Pur','MN':'Manhala Wetlands','PD':'Padday Grove','IC':'Ichogil Mouth','WS':'Wasoyan Hay Meadows','HD':'Hudiara Cleaning Marsh'}
def now(r):
    v=[(r.trees,'trees'),(r.crop2,'crops in both seasons'),(r.crop1,'one-season crops or fallow'),(r.bare,'bare ground'),(r.built,'buildings'),(r.water,'water')]; v=[x for x in sorted(v,reverse=True) if x[0]>=12][:3]; return ', '.join(f'{a:.0f}% {b}' for a,b in v)
def mix(r):
    v=sorted([(r[k],n) for k,n in SH.items() if r[k]>=6],reverse=True)[:4]; return ', '.join(f'{a:.0f}% {b}' for a,b in v)
def why(r):
    o=[]
    if r.res=='JF': o.append('Existing forest: keep every healthy tree, underplant with native species' if r.trees>50 else 'Existing open area in the park: improve, no new buildings')
    if r.h5+r.h4>=20 and r.res!='JF': o.append('Pond and reed edge; needs digging and a share of canal water')
    if r.h10+r.h11>=20: o.append('Takes a side-flow of drain water; closed to grazing, fishing and fodder cutting')
    if r.h7>=20: o.append('Open to visitors: picnics, play, toilets')
    if r.h6>=20: o.append('Next to homes: fruit, nursery beds and shade run by the village')
    if r.res!='JF':
        if r.h1>=50: o.append('Dense planting of broadleaf natives')
        elif r.h2>=50: o.append('Rakh thorn trees, sown and planted; little water after year three')
        elif r.h3>=50 and r.res!='WS': o.append('Native grass, grazed in turns by village herds')
    if r.res=='WS': o.append('Close to the border: farming goes on, hay cut late, less spray, no new structures')
    if r.quiet: o.append('In the quiet core: no paths')
    if r.bare>15 and r.res=='LP': o.append('Bare ground, possibly old clay workings; test soil first')
    return '. '.join(o) or 'Mixed edge plot: grass, thorn and trees'
P['Reserve']=P.res.map(RN); P['Now']=P.apply(now,axis=1); P['Becomes']=P.apply(mix,axis=1); P['Why']=P.apply(why,axis=1); PH={'JF':1,'RT':1,'MN':2,'RD':2,'LP':3,'PD':3,'HD':2,'IC':3,'WS':2}; P['phase']=P.res.map(PH)
c=gpd.GeoSeries([shapely.maximum_inscribed_circle(g).coords[0] and shapely.Point(shapely.maximum_inscribed_circle(g).coords[0]) for g in P.geometry],crs=C).to_crs(4326); P['lat']=c.y.round(5); P['lon']=c.x.round(5)
P=P.sort_values(['phase','res','id'],key=lambda s:s.map({k:i for i,k in enumerate(RN)}) if s.name=='res' else s).reset_index(drop=True); P.to_file('jl/pkg/gis/plots.gpkg'); P.drop(columns='geometry').to_pickle('jl/data/reg.pkl')
wb=Workbook(); ws=wb.active; ws.title='Plots'; H=['Plot','Reserve','Acres','Acres of homes left out','What is there now (2026 satellite)','What it becomes','How it is secured','What is done, and why','Quiet core','Distance to border (km)','Phase','Latitude','Longitude']; ws.append(H)
for r in P.itertuples(): ws.append([r.id,r.Reserve,round(r.acres,1),round(r.stay,1),r.Now,r.Becomes,r.tenure,r.Why,'Yes' if r.quiet else '',r.border_km,r.phase,r.lat,r.lon])
s2=wb.create_sheet('Totals'); n=len(P)+1; ten=list(dict.fromkeys(P.tenure)); s2.append(['Reserve','Plots','Acres']+ten); 
for i,(k,v) in enumerate(RN.items(),2): s2.append([v,f'=COUNTIF(Plots!$B$2:$B${n},A{i})',f'=SUMIF(Plots!$B$2:$B${n},A{i},Plots!$C$2:$C${n})']+[f'=SUMIFS(Plots!$C$2:$C${n},Plots!$B$2:$B${n},$A{i},Plots!$G$2:$G${n},{gl(4+j)}$1)' for j in range(len(ten))])
s2.append(['Total']+[f'=SUM({gl(j)}2:{gl(j)}10)' for j in range(2,4+len(ten))])
s3=wb.create_sheet('Notes'); [s3.append([t]) for t in['Plots are drawn from roads, tracks, canals and the 25-acre square used in Punjab. They are not khasra numbers.','Ownership is unknown. Every plot must be matched to the revenue record before anyone is approached.','Land use is read from four Sentinel-2 images in 2026 (15 February, 1 May, 3 October, 17 November) at 10 m. It has not been checked on the ground.','Homes: every mapped building of 40 square metres or more was cut out with its yard. Small sheds and tubewell huts remain and need a site visit.','"Already public" follows the park as mapped. The legal boundary of the forest must be confirmed.']]
for w,W in((ws,[9,24,8,12,42,46,30,58,9,12,8,10,10]),(s2,[26,8,10]+[22]*5),(s3,[120])):
    for i,x in enumerate(W,1): w.column_dimensions[gl(i)].width=x
    for row in w.iter_rows():
        for q in row: q.font=Font(name='Calibri',size=10.5,bold=(q.row==1 and w is not s3) or (w is s2 and q.row==11),color='FFFFFF' if q.row==1 and w is not s3 else '000000'); q.alignment=Alignment(wrap_text=True,vertical='top')
    if w is not s3:
        for q in w[1]: q.fill=PatternFill('solid',fgColor='1D4A2D')
        w.freeze_panes='B2'
TC={'Already public':'CFE3D2','Buy, or swap for equal land':'F3CFC5',"Owner's choice: sell or lease":'F8E7BE','Owner keeps, planting agreement':'DDD2EA','Stays private, yearly payment':'D0E2F0'}
for r in ws.iter_rows(min_row=2): r[6].fill=PatternFill('solid',fgColor=TC[r[6].value]); r[2].number_format=r[3].number_format='0.0'
for r in s2.iter_rows(min_row=2,min_col=3): 
    for q in r: q.number_format='#,##0'
ws.auto_filter.ref=ws.dimensions; wb.save('jl/pkg/Rakhs_of_Jallo_Plot_Register.xlsx')
for i in(0,40,60,110,150,200,240,270,290): r=P.iloc[i]; print(r.id,round(r.acres),'|',r.Now,'|',r.Becomes,'|',r.tenure,'|',r.Why)
print(len(P)); print(P.groupby('tenure').agg(n=('id','size'),a=('acres','sum'),crop=('crop2','mean')).round(0)); import json; print(json.load(open('jl/data/facts.json'))['bld_kept_inside'])
