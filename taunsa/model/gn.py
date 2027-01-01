import csv,json; from pyproj import Transformer; U=Transformer.from_crs(4326,32642,always_xy=True); q=[]
for r in csv.reader(open('ls/data/gn/PK.txt'),delimiter='\t',quoting=3):
    if 30.3<float(r[4])<31.1 and 70.6<float(r[5])<71.1: x,y=U.transform(float(r[5]),float(r[4])); q.append((r[1],r[7],round(x),round(y),r[3][:120]))
json.dump(q,open('ts/data/gn.json','w')); print(len(q))
for n,t,x,y,_ in sorted(q,key=lambda z:-z[3]):
    if 3372e3<y<3420e3 and 665e3<x<686e3: print(f'{n}|{t}|{x/1e3:.1f},{y/1e3:.1f}',end='; ')
