"""Screening arithmetic only. Not a hydraulic model."""
import numpy as np,json
c=.0283168; ft=.3048; S=json.load(open('r2/data/processed/river_options.json'))['slope_m_km']/1000
Q,w,d,v=1718*c,306*ft,3.94*ft,1.8*ft; R=w*d/(w+2*d); n=R**(2/3)*S**.5/v; print('slope',S,'n from PCRWR gauging',n,'area*v',w*d*v/c)
def depth(q,W): 
    lo,hi=0,20
    for _ in range(60): m=(lo+hi)/2; f=W*m*(W*m/(W+2*m))**(2/3)*S**.5/n; lo,hi=(m,hi) if f<q*c else (lo,m)
    return m,q*c/(W*m)
T=[]
for q in(300,450,1000,1371,1638,3000):
    a,b=depth(q,1000),depth(q,150); T.append(dict(cusecs=q,flat_depth=a[0],flat_v=a[1],low_depth=b[0],low_v=b[1])); print(q,[round(x,2) for x in a+b])
# pond residence: 1000 m wide wedge, 14 km, 695 ft at barrage over 672 ft floor, bed rising upstream
D=(695-672)*ft; L=14000; h=np.maximum(D-S*np.linspace(0,L,200),0); V=h.mean()*L*1000; print('pond volume Mm3',V/1e6,'EIA 0.22 MAF Mm3',.22*1233.48); res={q:(V/(q*c)/86400,.22e6*1233.48/(q*c)/86400) for q in(300,1371,1638,12315)}; print({k:[round(x) for x in v] for k,v in res.items()})
# flood screening
Qf=586000*c
def stage(parts,nn=None):  # parts: width, bed offset, n
    lo,hi=0,20
    for _ in range(60):
        m=(lo+hi)/2; f=sum(W*max(m-z,0)**(5/3)*Sf**.5/k for W,z,k in parts); lo,hi=(m,hi) if f<Qf else (lo,m)
    return m
Sf=S; base=stage([(1000,0,.025)]); 
# widths from the 10 m layout, free river reach: shares of 836 m inside the banks; 164 m of clear toe strip beside them
LO=[(153,-1.3,.025),(127,.3,.025),(64,-.5,.035),(164,.2,.03)]
C={'Flat bed, no plants':[(1000,0,.025)],
'Layout as drawn, half the grass kept short':LO+[(243,.3,.032),(249,.3,.055)],
'Same, with grass berms cut 0.5 m lower':LO+[(243,-.2,.032),(249,-.2,.055)],
'Tall grass also grazed or cut short by June':LO+[(492,.3,.032)],
'Berms cut 0.5 m lower and all grass kept short':LO+[(492,-.2,.032)],
'Not maintained: scrub on all grass and side channels':[(153,-1.3,.025),(127,.3,.07),(64,-.5,.07),(164,.2,.05),(492,.3,.09)]}
F={k:stage(p) for k,p in C.items()}; print({k:(round(x,2),round(x-base,2)) for k,x in F.items()})
json.dump(dict(slope=S,n=n,table=T,pond_Mm3=V/1e6,maf_Mm3=.22*1233.48,res={str(k):v for k,v in res.items()},flood=F,base=base),open('r3/data/river_calc.json','w'),indent=1)
