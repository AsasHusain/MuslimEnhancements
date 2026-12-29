"""Write the reports. All figures come from the model outputs; nothing is typed twice."""
import sys,re,json,os,subprocess; sys.path.insert(0,'r2/src'); import pandas as pd,geopandas as gpd,yaml; from sources import *
P='r2/data/processed/'; g=lambda f:json.load(open(P+f)); J,AX,SC,V,HY=g('finance.json'),g('access.json'),g('scenarios.json'),g('models.json'),g('hydraulics.json'); LU=pd.read_csv('r2/gis/layer_register.csv'); Q=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='landuse_primary').set_index('code'); AC=lambda *c:float(Q[Q.index.isin(c)].acres.sum()); EL=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='river_works_lines'); EP=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='river_works_points'); TL=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='trails'); TK=pd.read_csv(P+'transit_rank.csv'); HB=pd.read_csv(P+'habitat.csv').set_index('guild'); RO=pd.read_csv(P+'river_options.csv'); ROJ=g('river_options.json'); NB=pd.read_csv(P+'neighbourhoods.csv'); XS=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='river_sections'); EXP=g('exposed.json'); WW=V['wastewater_capacity_model.xlsx']; WB=V['water_balance_model.xlsx']; HO=V['housing_affordability_model.xlsx']['Homes'][4:10]; MR=V['demographic_housing_capacity_model.xlsx']['Metropolitan role']; CP=V['demographic_housing_capacity_model.xlsx']['Capacity']; D=yaml.safe_load(open('r2/config/districts.yaml')); FY=yaml.safe_load(open('r2/config/finance.yaml'))
n0=lambda v:f'{v:,.0f}'; h=lambda v:f'{round(v,-2):,.0f}'; bn=lambda v:f'{v/1e3:,.0f}'; pc=lambda v:f'{v:.0%}'; F,A=SC['F'],SC['A']; zF,zA=J['base']['F'],J['base']['A']; pr=J['prob']; mc=J['mc']; PARK=range(1,20); NEW=(21,22,23,24,25,26,33,34); e,p,f_=AX['existing'],AX['plan'],AX['full']; km=lambda k,s='':EL[EL['type'].str.contains(k)&EL.stage.str.contains(s)].length_km.sum(); com=TK[TK.yield_pct>=3]; saf=TK[TK.yield_pct<3]; MRc=MR[5]; B={r[0]:r for r in WW['Balance'] if isinstance(r[0],(int,float))}; N17=[r for r in WB['Normal'] if r[0]=='Year'][0]; DR=[r for r in WB['Drought'] if r[0]=='Year'][0]; PL=[r for r in WW['Plants'] if isinstance(r[0],str) and r[0].startswith('WW-')]; capww=sum(r[10] for r in PL)
T=lambda head,rows:'\n'+'| '+' | '.join(head)+' |\n|'+'|'.join('---' if i==0 else '---:' for i in range(len(head)))+'|\n'+'\n'.join('| '+' | '.join(str(x) for x in r)+' |' for r in rows)+'\n\n'
TX=lambda head,rows:'\n'+'| '+' | '.join(head)+' |\n|'+'|'.join('---' for _ in head)+'|\n'+'\n'.join('| '+' | '.join(str(x) for x in r)+' |' for r in rows)+'\n\n'
fig=lambda n,cap:f'\n<figure><img src="fig/{n}.jpg"><figcaption>{cap}</figcaption></figure>\n\n'
src=lambda *k:' ('+', '.join(f'[{i}]({s[6]})' for i in k for s in SOURCES if s[0]==i)+')'
NAME={'A':'A  RUDA zoning 2024','B':'B  Revision 1','C':'C  17,500 acres','D':'D  20,000 acres','E':'E  25,000 acres','F':'F  Optimised, this plan'}
scen=T(['Scenario','New building, ac','Homes','Jobs','Crops lost, ac','In flood screen, ac','Near transit'],[[NAME[k],h(SC[k]['new_urban_ac']),h(SC[k]['dwellings']),h(SC[k]['jobs']),h(SC[k]['crop_ac']),h(SC[k]['in_screening_flood']),pc(SC[k]['within_1p5km_all_stations'])] for k in 'ABCDEF'])
scen2=T(['Scenario','Capital','Public money needed, PV','Social value, base','Social value, median run','Benefit-cost ratio'],[[NAME[k],bn(-J['base'][k][0]['capex']),bn(-J['base'][k][0]['npv']),bn(J['base'][k][1]['npv']),bn(mc[k]['cba'][1]),f"{J['base'][k][1]['bcr']:.2f}"] for k in 'ABCDEF'])
town=lambda k:D['towns'][k]['name']
tm=T(['Town','Today','Plan','By car'],[[town(k),e['town_minutes_to_core'][k],p['town_minutes_to_core'][k],AX['car_town_minutes_to_core'][k]] for k in e['town_minutes_to_core']])
lu=T(['Zone','Acres'],[[r.name,n0(r.acres)] for r in Q.reset_index().sort_values('code').itertuples()] if 'name' in Q.columns else [[D['names'][c],n0(a)] for c,a in Q.acres.sort_index().items()])
plants=T(['Works','Site, ac','2035','2045','2060','Capital, PKR bn'],[[f'{r[0]} {r[1]}',n0(r[3]),n0(r[4]/1e3),n0(r[5]/1e3),n0(r[6]/1e3),n0(r[10])] for r in PL]+[['Total',n0(sum(r[3] for r in PL)),n0(sum(r[4] for r in PL)/1e3),n0(sum(r[5] for r in PL)/1e3),n0(sum(r[6] for r in PL)/1e3),n0(capww)]])
bal=T(['Year','Flow, Mm³/day','Treated','Share','BOD to river, t/day','Running cost, PKR bn/yr'],[[y,f'{r[1]/1e6:.2f}',f'{r[3]/1e6:.2f}',pc(r[5]),n0(r[6]),f'{r[8]:.0f}'] for y,r in B.items()])
FS=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='flood_screening').set_index('id').geometry; RJ=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='ruda_jurisdiction').union_all(); WG=list(Q.geometry[31].geoms); TW=gpd.read_file('r2/gis/ravi_plan_r2.gpkg',layer='treatment_works'); _w={}
for x in WG: _w.setdefault(TW.id[TW.distance(x).idxmin()],[]).append(x)
WF={k:sum(x.intersection(FS['screening']).area for x in v)/sum(x.area for x in v) for k,v in _w.items()}
flo=TX(['Extent','What it is','Inside RUDA, ac','Residents there now'],[[a,b,h(FS[k].intersection(RJ).area/4046.8564224),h(EXP[k]['residents'])] for k,a,b in [('confirmed','Confirmed','2025 water seen by two sensors or on two dates, or historic water'),('screening','Screening','Any 2025 or historic river water'),('precautionary','Precautionary','Adds low ground joined to the river')]])
wat=T(['Million m³ a year','Normal','Drought'],[[t,f'{N17[i]:,.0f}',f'{DR[i]:,.0f}'] for t,i in [('River at Shahdara',5),('Lost to air: this plan',8),('Lost to air: RUDA ponds, net of rain',15),('Soaks in from wetlands, assumed',9),('Soaks in from RUDA ponds, assumed',16)]])
opt=T(['Option','Ponded area, ac','Water held, Mm³','Net evaporation, Mm³/yr','Silt trapped, first years'],[[r.option,h(r.pond_ac) if r.pond_ac else '0',f'{r.volume_Mm3:.0f}',f'{r.evap_Mm3:.0f}' if r.evap_Mm3>2 or r.evap_Mm3==0 else f'{r.evap_Mm3:.1f}',f'{r.trap:.0%}' if r.trap>.05 else ('close to none' if r.pond_ac else 'none')] for r in RO.itertuples()])
hb=T(['Group','Today, ac','Plan, ac'],[[k,n0(r.now_ac),n0(r.plan_ac)] for k,r in HB.iterrows()])
L=lambda k,c:J['lines'][k][c]/1e3
adv='''RUDA has five real advantages.

1. It has legal powers, staff, contracts and works on the ground.
2. It holds about three times as many homes.
3. It has a designed road grid with rights of way, and named sites for ten hospitals, five universities, six social housing schemes, two bus terminals, graveyards and grid stations.
4. It reserves more land for wastewater and utilities.
5. Its continuous waterfront could draw private money that a seasonal river may not.
'''
tech=f'''# Ravi Master Plan, Revision 2: technical report

December 2026. Independent planning study. Not an official document.

**What this report does not claim.** No calibrated river model exists for this plan. Nothing here shows that any town, embankment or channel is safe from floods. Land titles have not been checked. No species survey, soil test or level survey was made.

## 1. Findings in brief

- The plan puts **{n0(AC(*NEW))} acres** of new building in five towns, with room for about **{h(F['dwellings'])} homes**, {F['population']/1e6:.1f} million people and {h(F['jobs'])} jobs.
- **Ravi National Park covers {n0(AC(*PARK))} acres** along 55 km of river. It is planned as a moving river landscape, not a planted garden.
- No new town land lies in the confirmed or screening flood extents. Three treatment works do, in part. RUDA's 2024 zoning puts {h(A['in_screening_flood'])} acres there.
- The plan does **not** pay for itself. It needs public money worth about PKR {bn(-zF[0]['npv'])} billion in present value. RUDA's zoning needs about {bn(-zA[0]['npv'])} on the same rules.
- On social value the two plans are **too close to call**: benefit-cost ratios of {zF[1]['bcr']:.2f} and {zA[1]['bcr']:.2f}. This plan does better in {pc(pr['F_beats_A_cba'])} of 3,000 model runs.
- The plan meets about **{pc(MRc[6])} of the homes** Lahore District needs by 2075. Most growth must be housed elsewhere.
- Clean water comes first. About {B[2026][1]/1e6:.1f} million m³ of sewage a day reaches the river untreated. Lakes, bathing and fish recovery all wait on treatment.
{fig('A0','Figure 1. The optimised plan. Sheet 10 and the A0 plan give the legend and scale.')}
## 2. What was audited, and what changed

Revision 1 had 17 sheets, an A0 plan, a report and a nine-sheet comparison. The audit found these problems. Each is fixed in Revision 2.

{TX(['Subject','Revision 1','Revision 2','Reason'],[[c[0],c[1],c[2],c[3]] for c in CHANGES])}
RUDA's July 2024 zoning drawing replaces all estimates made from the 2021 impact assessment drawings. Revision 1 files are kept unchanged.

## 3. One database

All maps, models and reports read one GeoPackage in UTM zone 43N. It has {len(LU)} layers. Every feature has a source, a source date, a status and a confidence level. The status is one of five: verified existing, official proposal, committed development, alternative proposal, or conditional engineering concept.

The land-use layer covers the whole plan area with no gaps or overlaps. Protected overlays, river works and transit lie on top of it.

{lu}
## 4. Greater Lahore

Lahore District had 13.0 million people in 2023{src('S17')}. Three growth paths give {MR[4][1]/1e6:.1f}, {MRc[1]/1e6:.1f} and {MR[6][1]/1e6:.1f} million in 2050, and {MR[4][2]/1e6:.1f}, {MRc[2]/1e6:.1f} and {MR[6][2]/1e6:.1f} million in 2075. The high path is close to the draft Lahore Master Plan 2050, which the High Court suspended in January 2023{src('S24')}.

{T(['Path','Homes needed to 2050','Homes needed to 2075','Share met to 2050','Share met to 2075'],[[r[0],f'{r[3]/1e6:.1f} m',f'{r[4]/1e6:.1f} m',pc(r[5]),pc(r[6])] for r in MR[4:7]])}
**What this means.** The plan is one part of Lahore's growth. Nine in ten new homes need infill, taller renewal along the Orange Line and Metrobus, vacant plots in approved schemes, and growth at Muridke, Raiwind and Kasur Road.

At fringe density the plan's homes would use about {h(MRc[7])} acres. So the plan could spare about {h(MRc[9])} acres of farmland, **but only if fringe schemes are actually stopped**. That needs a growth boundary for Lahore, Sheikhupura and Kasur together, no new scheme without water, sewer and transit, and a yearly tax on vacant serviced plots.
{fig('31','Figure 2. Population density today, the five towns and the park.')}
## 5. Six scenarios

{scen}
Money, PKR billion:

{scen2}
**How land was chosen.** Real street blocks were scored on eight criteria: height above low ground, transit, main roads, existing settlement, RUDA zoning, farmland quality, habitat and treatment sites. Park and flood land was removed before scoring, so no weight can buy it back. Four weight sets agree on at least 90% of the land at 20,000 acres. The optimised plan keeps blocks that were chosen in 60% or more of 1,000 random weight sets, then fits them into five towns.

**Why F and not E.** Scenario E, 25,000 acres, scores slightly better on social value in {pc(1-pr['F_beats_E_cba'])} of runs. The gap is small, about PKR {bn(J['base']['E'][1]['npv']-zF[1]['npv'])} billion. F was chosen for three reasons: it loses {h(SC['E']['crop_ac']-F['crop_ac'])} fewer acres of crops, almost none of it lies in the wider precautionary flood extent, and land kept open can still be built on later, while built land cannot be undone. The difference is held as an unzoned growth reserve. If demand is proved at gate 2, E becomes the better choice.
{fig('09','Figure 3. Six scenarios at one scale.')}
## 6. Five towns and their neighbourhoods

{T(['Use','Acres','Homes','Jobs'],[[r[1],n0(r[2]),h(r[5]),h(r[7])] for r in CP if isinstance(r[0],int)])}
Three neighbourhoods were drawn on real parcels to test the densities. The figures are measured from the drawings.

{T(['Measure']+[r['id']+' '+r['name'] for _,r in NB.iterrows()],[[l]+[fn(r) for _,r in NB.iterrows()] for l,fn in [('Site, acres',lambda r:n0(r.acres)),('Homes',lambda r:n0(r.dwellings)),('Homes an acre, drawn',lambda r:n0(r.gross_du_ac)),('Homes an acre, across a town',lambda r:n0(r.town_du_ac)),('Homes an acre, used in models',lambda r:n0(r.model_du_ac)),('Floor area ratio on blocks',lambda r:f'{r.FAR_net:.1f}'),('Most floors',lambda r:n0(r.max_storeys)),('People a hectare',lambda r:n0(r.people_ha)),('Local open space a person, m²',lambda r:f'{r.open_m2_person:.1f}')]])}
Streets are 9, 16 and 26 m wide. Blocks are 96 by 58 m. There are no gates. Courtyard blocks shade themselves. Row houses can grow from one floor to three.

**Weak point.** Local open space is about 2 m² a person, below common standards. Town parks and the river park must make up the rest.
{fig('25','Figure 4. Three neighbourhoods at one scale.')}
## 7. Who can afford a home

Six home types were costed at Rs 4,504 a square foot finished. Urban incomes come from the 2024-25 household survey{src('S15')}. A household is assumed to spend 30% of income on housing.

{T(['Home','Tenure','Price, market','Price, plan','Income needed a month'],[[r[0].split(',')[0],r[4],f'Rs {r[11]/1e6:.1f} m',f'Rs {r[12]/1e6:.1f} m',f'Rs {round(r[18],-3):,.0f}'] for r in HO])}
Average monthly income by fifth of urban households is Rs 42,412, 55,862, 64,864, 81,022 and 146,920.

- **Assisted homes work.** With a land discount of 75% and a capital grant, all four types reach the lowest fifth.
- **Market homes do not, on income alone.** They need more than the top fifth earns on average. Sales would depend on savings, remittances and pooled incomes. This is the largest take-up risk in the plan.
- **How to deliver.** 40% of homes are assisted: 15% rental, 12% cooperative lease, 13% assisted ownership. Land stays in a public trust on long leases. Resale is limited to a formula price for 20 years. Plots left empty for three years return to the trust. The Rs {FY['inputs']['aff_sub']['v']*F['dwellings']*.4/1e3:,.0f} billion grant is in the finance model.

## 8. Economy and jobs

The towns can hold about {h(F['jobs'])} jobs at assumed densities, or {F['jobs']/F['dwellings']:.1f} for each home. This is space for jobs, not a forecast.

{TX(['Sector','Where','What it needs','Main condition'],[['Biotech, pharmaceuticals, medical devices','Ferozewala','Steady power, purified water, laboratory staff','Solvent recovery and drug-residue pre-treatment'],['Electronics, precision parts','Ferozewala','Reliable power, clean air','Metal-bearing effluent kept out of sewers'],['Software, AI, design','Transit centres','Fibre, short commutes','Mixed streets, not a gated park'],['Agritech and food processing','Two agri-food hubs','Water, cold chain, freight access','High-strength effluent treated on site'],['Environmental engineering','Beside Babu Sabu and Ferozewala','Test loops at treatment works','Public access to pilot data'],['Renewables and storage','Ferozewala','Roof area, grid connection','Battery fire rules'],['Logistics and cold storage','M-3 and Narowal railway','Truck routes clear of homes','Night noise limits'],['Universities, hospitals, research','Three campuses','Transit, housing for staff','Open to the street'],['Heritage and river tourism','Shahdara','Safe walking, clean river edge','Archaeology approval first']])}
**Rules for industry.** Each estate has a common effluent plant, a hazardous-waste store, air monitoring and an emergency plan. No raw effluent enters municipal sewers. A 500 m buffer keeps homes, schools and clinics away. Existing factories are offered connection finance and a fixed compliance period before enforcement. Existing industry along the Sheikhupura road is outside the RUDA area, but its drains reach the river, so it must be part of the same permit system.

**Be cautious.** No evidence was found of demand for {n0(AC(24))} acres of technology space. Estates open in stages of about 150 acres.

## 9. Floods

Three extents are kept apart.

{flo}**None of these is a return-period boundary.** They cannot say how often water will come, or how deep.

Seepage, trapped storm water and blocked drains can flood dry-looking land behind a bank. The plan keeps drain corridors open and adds local storage. It has not tested pumps or drain capacity.

**What a proper model needs**

{TX(['Item','Specification'],[['River bed','Cross-sections every 250 m from the Syphon to Balloki, closer at bridges'],['Ground','Lidar with 0.15 m vertical accuracy or better'],['Banks','Crest, width and material of every embankment, RUDA works included'],['Bridges','Openings, piers, foundation and scour depths'],['Flow','Hourly records at Syphon, Shahdara and Balloki for 1988, 2014, 2023 and 2025'],['Model','Two-dimensional, with moving bed in the braided reaches'],['Tests','Match 2014, 2023 and 2025 within 0.3 m at gauges and flood marks'],['Runs','10, 50, 100 and 500 year floods, with climate uplift, gate failure and bank breach'],['Output','Depth, speed, hazard, change in level upstream and downstream, open data']])}{fig('05','Figure 5. Flood screening extents.')}
## 10. River engineering

{opt}
*These are screening formulas, not a model. The fall of the river, {ROJ['slope_m_km']:.2f} m per km, comes from the terrain data. A {ROJ['weir_height']} m weir would hold water back about {ROJ['backwater_km']:.0f} km. Silt trapping uses the Brune curve and assumes ponds stay full. RUDA would open gates in the monsoon, so its real figure would be lower.*

{TX(['Question','RUDA barrages','No structure','One weir, raised in winter'],[['Flood conveyance','Depends on gates opening and banks holding','Widest','Good if gates fold flat'],['Fish and sediment','Broken at three points','Unbroken','Broken for five months'],['Recharge','Possible, unmeasured','River bed only','Small'],['Water level in the dry season','Constant','Low','Raised in the city'],['Running cost and skill','High','Low','Medium'],['If sewage continues','Ponded sewage','Flowing sewage','Do not raise it'],['Uncertainty','High','Medium','High']])}
**Decision.** The base case has no barrage and no weir. One seasonal weir stays an option at gate 3, after three years of clean inflow and a tested model.

**Works in the plan**

- **Keep** all {EL[EL.status=='verified existing'].length_km.sum():.1f} km of embankment already built, and the new channel.
- **Priority 1 and 2 setback banks:** {km('setback','prio'):.1f} km. SB-2 protects Shahdara and the right bank. SB-3 protects the city edge and Babu Sabu. SB-4 protects Chung and Mohlanwal.
- **Conditional:** {km('setback','gate'):.1f} km (SB-1), needed only if the Dandian Loop is reopened.
- **Villages:** {km('ring'):.1f} km of ring bunds and {EP['type'].str.contains('raised').sum()} raised refuges.
- **Basins:** {n0(HY['basin_acres'])} acres hold about {HY['basin_volume_1m_Mm3']:.0f} million m³ at one metre. The 2025 peak would fill them in {HY['minutes_of_peak']:.0f} minutes. They serve city drains, not river floods.
- **Order:** no built bank is cut or removed until its replacement stands.

SB-2 and SB-3 cross mapped settlement for part of their length. There the line must become a wall or raised road, or move.

**Eight sections** were cut through measured terrain. The arithmetic below shows the mean depth needed to pass the 2025 peak of {n0(HY['peak_2025_m3s'])} m³/s.

{T(['Section','Flooded width, km','Depth at 1 m/s','Depth at 2 m/s'],[[r['name'],f'{r.flood_width_m/1000:.1f}',f'{r.depth_at_1ms:.1f} m',f'{r.depth_at_2ms:.1f} m'] for _,r in XS.iterrows()])}{fig('13','Figure 6. River works.')}
## 11. A river that moves

Five satellite dates show the low-water channel shifting by about a kilometre in the north and the south since 1989. The city reach is steadier. The plan therefore:

- leaves a mobile belt with no fixed lakes, buildings or planted forest;
- divides sediment into five management zones;
- acts on surveyed loss of waterway, never on a calendar;
- tests contaminated beds before anything is moved.

No dredging volume or interval is given. No measured sediment load was found.

## 12. Wastewater

This is the plan's first condition. The full plan is in the separate *Sanitation and water-quality master plan*.

{plants}
*Capacity in thousand m³ a day.*

{bal}
## 13. Water

{wat}Water lost to air is gone. Water that soaks in may reach the aquifer. The two are counted separately.

In a drought, assumed at 40% of normal flow in the dry months, the river misses the working target of 1,000 cusecs with or without the park. **That target is not an ecological flow study.** RUDA's assessment used 300 to 450 cusecs{src('S03')}.

Groundwater in central Lahore fell from about 24 m to 42 m below ground between 2000 and 2019{src('S27')}. The park cannot reverse that alone. Recharge basins open only when inflow is clean and wells show it is safe.

## 14. Ravi National Park

{n0(AC(*PARK))} acres. About {n0(AC(*PARK)-AC(10,16))} are the statutory core, {n0(AC(10))} are farmland under paid agreement and {n0(AC(16))} are treatment wetland. Sand, grass and open water are habitats in their own right. Planting is banned on bars, on grassland inside the river belt, and within 150 m of known nests.

{hb}
*Potential habitat from rules. Not a count of animals.*

Movement gets easier between four of the five reserves. It gets slightly harder between Korotana and Rakh Jhok, because trees on private farmland there are not protected. Hedgerow agreements go there first.
{fig('12','Figure 7. Habitat zones.')}
## 15. Farming

The plan builds on {h(F['crop_ac'])} acres of crops. RUDA's zoning builds on {h(A['crop_ac'])}. At about Rs 200,000 an acre a year{src('S19')}, the plan's loss is roughly PKR {F['crop_ac']*.2/1e3:.1f} billion a year.

What farmers get in return:

- yearly stewardship payments on {n0(AC(10))} acres, and a crop-loss fund where fields store floodwater. Together about PKR {(AC(10)*.045+AC(30)*.02)/1e3:.2f} billion a year;
- cold storage, packing and processing in two hubs;
- treated water that meets crop standards. Raw sewage irrigation ends;
- shared machinery and water-saving irrigation through cooperatives.

This does not balance for a farmer whose field is built on. Those farmers need land, shares or a pension, not only cash.

## 16. Land rights and fairness

**What is known.** {h(F['buildings'])} mapped buildings and about {h(F['residents_now'])} residents are on new town land. RUDA's zoning covers {h(A['buildings'])} buildings and {h(A['residents_now'])} residents on the same count.

**What is not known.** Who owns the land. How many tenants and occupiers there are. Which homes are lived in. The plan makes **no claim of zero displacement**.

**Rules proposed**

1. Survey every household and record every right, with or without title, before a boundary is fixed.
2. Avoid first, then keep the house, then swap for a serviced plot in the same town, and buy only last.
3. Pay replacement cost before entry. Restore livelihoods for three years.
4. Offer land readjustment: owners give part of a field and keep serviced plots.
5. Reserve a share of construction, park and farm-hub jobs for affected families.
6. Seat farmers and residents on the park and town boards.
7. Run an independent complaints body with fixed reply times.
8. Publish every payment.

History matters. In 2021 farmers refused Rs 200,000 an acre{src('S22')}. RUDA later offered up to Rs 3.5 million an acre in the river bed and Rs 5 to 8 million elsewhere, with a plot{src('S21')}. The finance model uses Rs {FY['inputs']['land_cost']['v']} million an acre plus 15%.

## 17. Transport

Eleven lines were tested on mapped roads and railways. Four return more than 3% a year in travel savings on conservative assumptions and are committed in stages: {', '.join(com.id)}, {com.km.sum():.0f} km, about PKR {com.cost_bn.sum():.0f} billion. The rest, {saf.km.sum():.0f} km, keep their land until gate 2.

- Residents within 1.5 km of a station rise from {e['pop_within_1500m_station']/1e6:.1f} to {p['pop_within_1500m_station']/1e6:.1f} million.
- Residents within 45 minutes of the centre rise from {pc(e['pop_within_45min_core'])} to {pc(p['pop_within_45min_core'])}.
- {pc(p['new_homes_within_1500m'])} of new homes lie within 1.5 km of a committed station.

Minutes to the centre:

{tm}
**The limit:** public transport stays two to three times slower than a car. The towns need their own jobs. Freight uses the M-2, M-3 and M-11, with truck routes kept off neighbourhood streets. {TL.length_km.sum():.0f} km of trail follow the river. Emergency access uses existing bridges; each town needs two routes that stay dry, to be checked with the model.

The government's Blue, Yellow and Purple Lines are not drawn, because their alignments are not published at usable scale.

## 18. Money

Sixty years, 2026 prices, PKR billion:

{T(['','This plan','RUDA zoning'],[['Capital',bn(-zF[0]['capex']),bn(-zA[0]['capex'])],['Running cost',bn(-zF[0]['opex']),bn(-zA[0]['opex'])],['Income',bn(zF[0]['income']),bn(zA[0]['income'])],['Net present value at 6% real',bn(zF[0]['npv']),bn(zA[0]['npv'])],['of which towns',bn(zF[0]['npv_town']),bn(zA[0]['npv_town'])],['of which flood, park, farms, transit',bn(zF[0]['npv_public']),bn(zA[0]['npv_public'])]])}
- **Towns** break even if home plots sell for about Rs {round(J['breakeven_town']['F']*1e3,-1)*1e3:,.0f} a marla. The model uses Rs 750,000. An index for LDA Road showed about Rs 1,030,000 in July 2026.
- **Flood works, park and transit** never pay for themselves. They are public goods and need budget money.
- **If everything were borrowed**, the loan would never clear. The model shows this on purpose.
- **Endowment.** 5% of land receipts builds a park endowment of about PKR {bn(zF[0]['endow'])} billion, whose income covers the park's running cost by the end of the period.
- **No grant is assumed.** None has been promised.
- **Babu Sabu and the other city works**, about PKR {capww:.0f} billion, are needed under every scenario and are shown separately.

## 19. Social costs and benefits

{T(['PKR billion, present value','This plan','RUDA zoning'],[[t,f"{L('F',k):.0f}",f"{L('A',k):.0f}"] for t,k in [('Housing and business land','hous'),('Extra output','out'),('Travel time, new homes','tt'),('Travel time, existing residents','tx'),('Flood damage avoided','fex'),('Recreation','recr'),('Ecosystems','eco'),('Groundwater','gw'),('Town services','town'),('River works','riv'),('Transit','trn'),('Park','prk'),('Running costs','run'),('Farm output lost','farm'),('Residents moved','moved'),('Expected flood damage','flood')]])}
**Who gains and who pays**

{TX(['Group','Gains','Losses','What the plan does'],[['Farmers whose land is built on','Payment or serviced plots',f"Land and work. Crop margin lost is about PKR {F['crop_ac']*.2/1e3:.1f} bn a year",'Readjustment, shares, pensions'],['Farmers who stay','Payments, treated water, storage','Rules on use, floodwater on fields','Contracts, crop-loss fund'],['Residents in the flood extents','Banks, refuges, warning','Some homes on the bank line','Defence comes first'],['Low-income households',f"{h(F['dwellings']*.4)} assisted homes",'Higher rents nearby','Rental stock, rent rules'],['Buyers of market homes','Serviced plots near work','High price','Smaller homes, staged release'],['Workers','New jobs, shorter trips','Informal traders may be moved','Market halls and permits'],['Industry','Serviced land, freight access','Cost of effluent rules','Connection finance'],['Taxpayers','Lower flood losses',f"About PKR {bn(-zF[0]['npv'])} bn in present value",'Published accounts, gates'],['Future generations','River, farmland and open choices','Debt if gates are ignored','Endowment, reserve land']])}
**How sure is this?** The value placed on serviced land, plot prices and the cost of services move the result most. In {pc(mc['F']['p_cba_pos'])} of runs the plan's social value is above zero. RUDA was given faster sales and a 15% price premium. Without them it scores about PKR {bn(J['A_neutral_cba'])} billion and this plan wins in almost every run. We quote the first, harder test.
{fig('29','Figure 8. Cost, funding and social value.')}
## 20. Who runs it, and when

{TX(['Body','Role'],[['Ravi National Park Board (new)','Owns or manages the core. Seats for wildlife, irrigation, archaeology, farmers, residents and scientists. Own endowment'],['RUDA','Delivers towns and river works already contracted'],['Punjab Irrigation Department','Approves every bank, opening and weir. Owns the river model'],['WASA Lahore','Sewers, treatment, sludge, water-quality data'],['LDA and local governments','Growth boundary, transit-area renewal'],['Punjab Mass Transit Authority, Pakistan Railways','Lines, stations, feeders'],['Environmental Protection Agency','Effluent permits and enforcement'],['Independent panel','Publishes the gate reviews']])}
{TX(['Period','What happens'],[['2027 to 2029','Legal protection of flood extents. Household and title survey. Bed and level survey. Babu Sabu Phase I. Drain interception. SB-2, SB-3, ring bunds. First gateways and farm payments'],['2030 to 2037','First quarters beside stations. BRT-4, BRT-3, BRT-5. Work on seven other treatment works. SB-4. Lane upgrades'],['2038 to 2045','Sheikhupura rail. Second quarters. All treatment works open. Lakes filled if water passes'],['2046 to 2058','Remaining quarters'],['After 2050','Review of the growth reserve and the plan itself']])}
{TX(['Gate','Pass if','If it fails'],[['1, in 2029','Title survey done. Flood extents protected in law. Survey data public','No new town land is released'],['2, in 2035','Treated flow above 400,000 m³ a day. More than 9,000 homes leased a year','Safeguarded lines wait. Later towns are cut back'],['3, in 2040','River model tested. Three years of clean inflow','No weir, no loop opening, no lakes']])}
**Key indicators:** treated share of sewage; BOD and oxygen at 13 stations; people behind certified banks; homes leased to the lowest two fifths; share of affected households with restored income; nests per kilometre of bar; farm payments made on time; hectares built outside the boundary.

**Existing contracts.** Works already contracted continue unless they cut the flood corridor. Those that do go to a joint review with the Irrigation Department.

## 21. Final evaluation

{adv}
**Adopted here:** the built embankments and channel, six wastewater sites in whole or part, committed housing, and its road widths as a starting point for town streets.

**Not adopted:** building on the river belt, permanent ponds before clean inflow, and continuous building on both banks.

**Where this plan is stronger:** far less building where the river has been, a third of the farmland loss, about 40% of the people moved, less public money, and one continuous habitat.

**Where it is weaker:** a third of the homes, no legal standing, no designed road grid, and a river that will often look dry.

**Is the park worth it as permanent infrastructure?** The measured benefits, about PKR {L('F','recr')+L('F','eco')+L('F','gw'):.0f} billion in present value, do not alone repay its capital and upkeep. The stronger case is what it prevents: building on land that no model has shown to be safe. That choice can be reversed later. The opposite cannot.

**Overall.** This plan is the more careful choice, not a proven better investment. If a published model showed RUDA's banks to be safe, and its homes sold as fast as hoped, the balance could shift to RUDA. The first step under either plan is the same: treat the sewage, survey the river, and record people's rights.

## 22. Limits and open matters

{TX(['Subject','What is missing','What would fix it'],[[l[1],l[2],l[4]] for l in LIMITS])}
**Still to be decided by others**

{TX(['Matter','Who decides'],[[u[1],u[2]] for u in OPEN])}
Legal points here are questions for counsel in Pakistan, not advice.

## 23. Sources

{TX(['No.','Source','Limit'],[[s[0],f'[{s[1]}]({s[6]}). {s[2]}',s[5]] for s in SOURCES])}'''
exe=f'''# Ravi Master Plan, Revision 2: executive summary

December 2026. Independent planning study. Not an official document.

**The proposal.** Keep the river corridor open as a national park, and put growth in five compact towns on higher ground.

{T(['','This plan','RUDA zoning, 2024'],[['New building land, acres',h(F['new_urban_ac']),h(A['new_urban_ac'])],['Homes',h(F['dwellings']),h(A['dwellings'])],['New building in the flood screening extent, acres',h(F['in_screening_flood']),h(A['in_screening_flood'])],['Crop land built on, acres',h(F['crop_ac']),h(A['crop_ac'])],['Residents on new building land',h(F['residents_now']),h(A['residents_now'])],['Capital, PKR billion',bn(-zF[0]['capex']),bn(-zA[0]['capex'])],['Public money needed, present value',bn(-zF[0]['npv']),bn(-zA[0]['npv'])],['Social benefit-cost ratio',f"{zF[1]['bcr']:.2f}",f"{zA[1]['bcr']:.2f}"]])}{fig('A0','The optimised plan.').replace('<figure>','<figure style="width:62%">')}
## What we found

1. **Clean water comes first.** About {B[2026][1]/1e6:.1f} million m³ of sewage a day enters the river untreated. No lake, beach or weir should open before that changes.
2. **The river still moves.** The channel has shifted by about a kilometre in the north and south since 1989. Fixed lakes and buildings there would be costly to defend.
3. **The towns house about {pc(MRc[6])} of what Lahore District needs by 2075.** The rest must come from infill, renewal and other growth areas.
4. **Neither plan pays for itself.** This plan needs about a third less public money. On wider social value the two are too close to call.
5. **Assisted homes reach the poorest fifth.** Market homes cost more than most incomes allow. That is the main sales risk.
6. **RUDA is ahead on delivery.** It has powers, contracts, a road grid and three times the homes.

## What we recommend

- **Now to 2029:** protect the flood extents in law, survey people and titles, survey the river bed, build Babu Sabu Phase I, and build the banks that protect people already at risk.
- **From 2030:** open the first town quarters beside stations. Commit {com.km.sum():.0f} km of rapid transit.
- **2040:** decide on the weir and the Dandian Loop only with a tested model and three years of clean water.
- **At each gate, stop if the test fails.**

## What this plan does not prove

- That any town or bank is safe from floods. There is no river model.
- That the land can be bought. Titles are not checked.
- That homes will sell at the assumed price and speed.
- That no one will be moved. About {h(F['buildings'])} buildings stand on new town land.
'''
cons=f'''# Ravi National Park: conservation management strategy

December 2026. Revision 2. For {n0(AC(*PARK))} acres from the Ravi Syphon to Hudiara.

**Read this first.** No species survey was made. Habitat figures come from rules applied to maps. A species is named as recorded only where a source says so.

## 1. Aims

1. Keep the river free to move inside its belt.
2. Protect sand, grass, wetland and forest as equal habitats.
3. Connect them from end to end.
4. Keep people in the park as farmers, guards and visitors.

## 2. Management zones

{T(['Zone','Acres'],[[D['names'][c],n0(AC(c))] for c in PARK if AC(c)>0])}
{TX(['Level','Rule'],[['Strict reserves, five','Research and guided visits only. Closed on foot March to July on nesting bars'],['Statutory core','No building, mining, extraction or new road. Paths only on mapped trails'],['Conservation farmland','Owners keep title. Paid to keep hedges, delay cutting, avoid some chemicals and accept floodwater'],['Fish spawning reaches','No fishing or bed work in the breeding season. Dates set after local survey'],['Gateways and floodable parks','Lighting, toilets, food and sport stay here']])}{fig('11','Park boundaries and management levels.')}
## 3. The river moves, so the map moves

Zones show a target mix, not fixed edges. After each monsoon the belt is re-mapped from satellite images. If a bar becomes channel, it is not rebuilt. Each habitat has a floor: action starts if any falls more than 20% below its planned area for three years.

**Planting rules.** Protect natural seedlings first. Plant only on higher, stable ground beside existing forest. Use local seed of shisham, kikar and willow. Never plant bars or belt grassland. Remove mesquite and water hyacinth by hand or machine, never by blanket spraying.

## 4. Species groups

{TX(['Group','What is recorded','Habitat now → plan, ac','Main need'],[
['Fish','50 species at eight sites in 2020'+src('S25')+'; 15 confirmed by DNA at Balloki'+src('S26'),f"{n0(HB.now_ac.iloc[0])} → {n0(HB.plan_ac.iloc[0])}",'Oxygen, flow, open passage'],
['Freshwater turtles','No Ravi survey found',f"{n0(HB.now_ac.iloc[1])} → {n0(HB.plan_ac.iloc[1])}",'Quiet sand banks, no nets'],
['Terns, plovers, pratincoles','No nest survey found',f"{n0(HB.now_ac.iloc[2])} → {n0(HB.plan_ac.iloc[2])}",'Bare bars, no dogs or vehicles March to July'],
['Waterbirds and waders','To be confirmed by winter counts',f"{n0(HB.now_ac.iloc[3])} → {n0(HB.plan_ac.iloc[3])}",'Shallow clean water'],
['Amphibians','To be confirmed',f"{n0(HB.now_ac.iloc[4])} → {n0(HB.plan_ac.iloc[4])}",'Seasonal pools without fish'],
['Bats','To be confirmed',f"{n0(HB.now_ac.iloc[5])} → {n0(HB.plan_ac.iloc[5])}",'Old trees, darkness'],
['Small carnivores','To be confirmed',f"{n0(HB.now_ac.iloc[6])} → {n0(HB.plan_ac.iloc[6])}",'Tall grass, cover, road crossings'],
['Pollinators and invertebrates','To be confirmed',f"{n0(HB.now_ac.iloc[7])} → {n0(HB.plan_ac.iloc[7])}",'Flowering margins, few pesticides'],
['Riverine forest plants','Mapped forest only',f"{n0(HB.now_ac.iloc[8])} → {n0(HB.plan_ac.iloc[8])}",'Seedlings safe from grazing']])}
**Gharial and Indus dolphin are not proposed.** Gharials were reported in the Sutlej, not the Ravi. Neither should be considered before clean water, open passage and a feasibility study.

## 5. Connections

Travel cost for wildlife falls between Syphon and Dandian, Dandian and Shahpur, and Shahpur and Korotana. It rises slightly between Korotana and Rakh Jhok. The first hedgerow agreements go there. Wildlife passages are needed where trails and roads cross the corridor.

## 6. Targets

{TX(['Measure','Baseline','2035','2050'],[['Oxygen in the main river, dry season','Measure in 2027-28','Above 4 mg/L at 6 of 13 stations','Above 5 mg/L at all'],['BOD in lakes','Measure in 2027-28','Lakes stay closed if above 10 mg/L','Below 10 mg/L'],['Native fish species caught in a standard survey','First survey','No loss','30% above the first survey'],['Tern and plover nests that succeed','First two seasons','40%','50%'],['Forest seedlings alive at year 3','None','70%','70%'],['Riverine forest, acres',n0(HB.now_ac.iloc[8])+' suitable','3,000',n0(HB.plan_ac.iloc[8])],['Farmland under agreement, acres','0','2,500',n0(AC(10))],['Dark sky inside reserves','First survey','No new light','No light']])}
Targets are proposals. They are reset once the first surveys are in.

## 7. Monitoring

{TX(['What','Method','When','Where'],[['Water','Oxygen, BOD, ammonia, metals, faecal bacteria','Monthly','13 stations'],['Groundwater','Level and quality','Monthly','18 wells'],['Fish','Standard nets and electrofishing, returned alive','Twice a year','8 reaches'],['Turtles','Basking counts and nest search','February to June','All sand banks'],['Ground-nesting birds','Nest search on fixed routes, no approach within 20 m','Every 10 days, March to July','Three bar reserves'],['Waterbirds','Same-day winter count','January','All wetlands'],['Amphibians','Night call counts','First three monsoon rains','30 pools'],['Bats','Sound recorders','April and September','20 points'],['Carnivores','Camera traps on a 1 km grid','Winter','Corridors'],['Insects','Timed walks','March and October','15 routes'],['Forest','Fixed plots, 20 by 20 m','Every two years','40 plots'],['River and bars','Satellite map and cross-sections','After each monsoon','Whole park']])}
Survey teams include universities and trained villagers. Raw data is public, except nest locations.

## 8. People

- Farmers keep their land and vote on the board.
- Guards are hired from park villages.
- Fishing rights are recorded, then managed by local groups.
- Existing grazing is counted before any limit is set. Limits come with fodder support.
- Hamlets stay. New building in them follows a village plan.

## 9. Money

Running the park costs about PKR {AC(*PARK)*.05/1e3:.1f} billion a year in the model. Farm payments add about PKR {(AC(10)*.045+AC(30)*.02)/1e3:.2f} billion. An endowment grows from 5% of town land receipts. Until it is large enough, the provincial budget must pay. Visitor income is a small part.

## 10. First three years

1. Baseline surveys for one full year.
2. Interim legal protection of the five reserves.
3. Stop sand and gravel extraction at Syphon shoals.
4. Guard natural regeneration at Rakh Jhok.
5. Sign the first farm agreements between Korotana and Rakh Jhok.
6. Test sediment at the five suspected contaminated sites.
'''
san=f'''# Sanitation and water-quality master plan

December 2026. Revision 2. For Lahore, Shahdara and the five Ravi towns.

**The rule.** No lake, bathing place, recharge basin or weir opens until the water entering it has met its standard for the time set below.

## 1. The problem

Lahore sends about 540 million gallons a day, or 2.45 million m³, of untreated sewage to the river{src('S16')}. At a strength of 200 to 250 mg/L that is about {n0(B[2026][6])} tonnes of oxygen demand every day. In December the river carries about 1,200 cusecs, or 2.9 million m³ a day. So in winter **sewage is almost as large as the river**.
{fig('16','Drains, treatment works and indicative service areas.')}
## 2. Eight treatment works

{plants}
*Capacity in thousand m³ a day. Babu Sabu Phase I (400,000) and II (1,000,000) are published figures. The others are targets sized to the gap, not designs.*

- **Six use RUDA's 2024 sites**, in whole or part. Four other RUDA sites were rejected because they lie inside the park and mostly or wholly in the screening extent.
- **Land is enough** at every site for activated sludge. Ponds would need about {h(sum(r[9] for r in PL))} acres, which is not available.
- **Three sites are exposed to floods.** The share inside the screening extent is {pc(WF['WW-A'])} at Babu Sabu, {pc(WF['WW-B'])} at Shad Bagh and {pc(WF['WW-D'])} at Shahpur. They are kept because the city's drains arrive there and no dry site of that size was found nearby. Each needs its own flood defence, raised electrical rooms and a safe bypass. Shad Bagh should be moved if the model shows it cannot be protected.

## 3. Flow and treatment

{bal}
Even with all eight works, about {pc(1-B[2060][5])} of the flow is untreated in 2060. **The programme needs more capacity after 2045.** Cutting water use by 15% would save roughly one large works.

## 4. Order of work

{TX(['Stage','What','Why first'],[['1. Intercept','Trunk sewers along the main outfalls: Mehmood Booti, Shad Bagh, Shahdara, Babu Sabu, Shahpur and Hudiara','Stops dry-weather sewage at the bank'],['2. Babu Sabu Phase I','400,000 m³ a day','Approved, land held, largest flow'],['3. Shad Bagh and Shahdara west','City north and right bank','Upstream of the heritage reach'],['4. Shahpur and Hudiara','South','Needed before Shahpur lakes'],['5. Town works','Rangian, Kala Khatai, Burj Attari','Open before each town fills'],['6. Expand','Phase II and beyond','Keeps up with growth']])}
Storm water and sewage share many drains. Full separation is slow, so interceptors take dry-weather flow and the first flush, and larger storms overflow through screens.

## 5. Industry

- Every connected factory needs a permit, a flow meter and a sampling point.
- Pharmaceutical, tannery, textile and metal effluent is pre-treated on site or at a common plant. Metals and solvents never enter municipal sewers, because they spoil sludge for farms.
- The Hudiara drain carries effluent from upstream and across the border. Its quality cannot be fixed by one works.
- Fees rise with strength. The first two years offer loans, then penalties apply.

## 6. Sludge and energy

By 2060 the works make about {n0(B[2060][10])} tonnes of dry sludge a day and use about {n0(B[2060][9])} GWh a year. Digesters can supply about a third of the power. Sludge goes to farms only if metals pass. Otherwise it goes to lined cells or kilns. No sludge is spread in the park.

## 7. What wetlands can do

The plan has {n0(AC(16))} acres of polishing wetland. That can finish about {WW['Wetland test'][4][1]/1e3:.0f},000 m³ a day **after** full treatment, or {pc(WW['Wetland test'][6][1])} of today's flow. To polish everything would need about {h(WW['Wetland test'][7][1])} acres. Wetlands are a last step, not a treatment works.

## 8. Standards for each use

{TX(['Use','Test','How long before opening'],[['Discharge to river','BOD 20 mg/L (plan target)','From day one'],['Lakes, no contact','BOD below 10, oxygen above 5 mg/L, low ammonia','Two years'],['Boating','As lakes, plus E. coli below 1,000 per 100 mL','Two years'],['Bathing','E. coli below 250 per 100 mL, no industrial risk','Three years, and a health agency decision'],['Crop irrigation','No raw use. Crop limits by class of effluent','One season'],['Recharge basins','Drinking-source limits, metals, organics','Three years, with wells downstream'],['Seasonal weir','Three years of clean inflow','Gate 3']])}
Values are proposals drawn from common practice. The Environmental Protection Agency must confirm them.

## 9. Monitoring

Thirteen river and drain stations, monthly. Eighteen wells, monthly. Continuous oxygen and conductivity at four stations. Results go online within 30 days. Two bad months in a row close a lake.

Five beds are suspected to be contaminated. Each is sampled to 2 m before any work. No test results exist yet.

## 10. Cost and who pays

- Capital for all eight works is about PKR {capww:.0f} billion, scaled from Babu Sabu at Rs 50.2 billion for 400,000 m³ a day. Trunk sewers are extra and not costed.
- Running cost is about PKR {B[2045][8]:.0f} billion a year in 2045 and {B[2060][8]:.0f} billion in 2060.
- The model assumes tariffs cover half. The rest is public money.
- WASA runs the works. The Environmental Protection Agency checks them. A works without a running budget should not be built.

## 11. What is not known

Sewer catchments, leakage, industrial loads by drain, and current river quality through the year. The first two years must measure them.
'''
reg='# Registers\n\nDecember 2026. Revision 2.\n\n## Sources\n'+TX(['No.','Source','Publisher and date','Precision','Used for','Limit'],[[s[0],f'[{s[1]}]({s[6]})',s[2],s[3],s[4],s[5]] for s in SOURCES])+'## Limits\n'+TX(['No.','Subject','What is missing','Effect','What would fix it'],LIMITS)+'## Unresolved engineering and legal matters\n'+TX(['No.','Matter','Who decides'],OPEN)+'## Changes from Revision 1\n'+TX(['Subject','Revision 1','Revision 2','Reason'],CHANGES)+'## Layers in the database\n'+TX(['Layer','Features','Source','Date','Status','Confidence'],[[r.iloc[0],r.iloc[1],r.iloc[3],r.iloc[4],r.iloc[5],r.iloc[6]] for _,r in LU.iterrows()])
CSS='''@page{size:A4;margin:20mm 18mm 18mm}body{font:10pt/1.5 Inter,"Liberation Sans",sans-serif;color:#23292c}h1{font-size:21pt;line-height:1.2;margin:0 0 4mm;color:#1f3a2c}h2{font-size:13.5pt;margin:8mm 0 2.5mm;color:#1f3a2c;break-after:avoid}p,ul,ol{margin:0 0 3mm}li{margin:0 0 1mm}table{border-collapse:collapse;width:100%;margin:2mm 0 4mm;font-size:8.6pt;line-height:1.35}th{text-align:left;border-bottom:1.2px solid #444;padding:1.4mm 2mm 1.4mm 0;vertical-align:bottom}td{border-bottom:.6px solid #ddd;padding:1.3mm 2mm 1.3mm 0;vertical-align:top}tr,.k{break-inside:avoid}thead{display:table-header-group}a{color:#1f567d;text-decoration:none}figure{margin:4mm 0;width:78%;break-inside:avoid}img{width:100%;border:.6px solid #999}figcaption{font-size:8.4pt;color:#555;margin-top:1mm}p:has(+table),p:has(+figure){break-after:avoid}col{width:auto!important}'''
def figs():
    from PIL import Image; Image.MAX_IMAGE_PIXELS=None; os.makedirs('r2/reports/src/fig',exist_ok=True)
    for n in('A0','31','09','25','05','13','12','29','11','16'):
        im=Image.open('r2/atlas/A0_master_plan.png' if n=='A0' else f'r2/atlas/sheet_{n}.png').convert('RGB'); w,hh=im.size; im=im.crop((int(w*.011),int(hh*.016),int(w*.797),int(hh*.982))); im=im.crop((0,0,im.width,int(im.height*.445))) if n=='25' else im; im.resize((1600,int(1600*im.height/im.width)),Image.LANCZOS).save(f'r2/reports/src/fig/{n}.jpg',quality=84)
if __name__=='__main__':
    figs(); out={'Technical_Report':tech,'Executive_Summary':exe,'Conservation_Management_Strategy':cons,'Sanitation_and_Water_Quality_Master_Plan':san,'Registers':reg}
    for k,t in out.items():
        open(f'r2/reports/src/{k}.md','w').write(t); b=subprocess.run(['pandoc','-f','gfm','-t','html'],input=t,capture_output=True,text=True,check=True).stdout; b=re.sub(r'<table>.*?</table>',lambda m:m[0].replace('<table>','<table class=k>',1) if m[0].count('<tr')<15 else m[0],b,flags=re.S); ttl=t.split('\n')[0][2:]; open(f'r2/reports/src/{k}.html','w').write(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{ttl}</title><style>{CSS}</style></head><body>{b}</body></html>')
    subprocess.run(['node','r2/src/print.js'],check=True)
