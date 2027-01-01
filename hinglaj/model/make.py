import json; b=open('hg/prop/body.md').read(); C=json.load(open('hg/data/cost.json')); f=lambda v:f'{v:,.0f}' if v else ''
M=C['Middle']; i1=next(i for i,r in enumerate(M) if r[0]=='Total'); K='| Item | Years 1 to 5 | Years 6 to 10 | Years 11 to 15 | Years 16 to 20 | Twenty years |\n|:--------------------------|---:|---:|---:|---:|---:|\n'
for r in M[1:i1]: K+='| '+r[0]+' | '+' | '.join(f(r[j]) for j in range(1,6))+' |\n'
K+='| **Total** | '+' | '.join(f'**{M[i1][j]:,.0f}**' for j in range(1,6))+' |\n| **US$ million** | '+' | '.join(f'**{M[i1+1][j]:.0f}**' for j in range(1,6))+' |'; b=b.replace('@@COST@@',K)
I=C['Income']; E=C['Endowment']; L='| Group | Low | Middle | High |\n|:--------------------------|---:|---:|---:|\n'; G=(('Overseas journeys, after their own costs',(0,3)),('Other spending by overseas pilgrims',(1,2)),('Gifts and offerings in Pakistan',(6,7,14)),('Ceremonies and prasad by post',(4,5)),('Visitors and guest camps',(8,9)),('Crafts and food',(10,11,12)),('Sponsors',(13,)))
for n,k in G: L+=f'| {n} | '+' | '.join(f'{sum(I[j+1][c] for j in k):,.0f}' for c in(7,8,9))+' |\n'
g=lambda n:next(r for r in I if r[0]==n)[7:10]
L+='| **All income** | '+' | '.join(f'**{v:,.0f}**' for v in g('All income'))+' |\n'+''.join(f'| {n} | '+' | '.join(f'{v:,.0f}' for v in g(n))+' |\n' for n in('To makers and villages','To the shrine and reserve'))+'| Running cost of one year | '+' | '.join(f'{v:,.0f}' for v in E[1][1:4])+' |\n| **Left over** | '+' | '.join(f'**{v:,.0f}**' if v>0 else f'**short by {-v:,.0f}**' for v in E[3][1:4])+' |'
b=b.replace('@@INC@@',L); assert '@@' not in b; open('hg/prop/body_f.md','w').write(b); open('hg/prop/letter.md','w').write(''); print(L)
