import csv,json; from pyproj import Transformer; U=Transformer.from_crs(4326,32642,always_xy=True); q=[]
for r in csv.reader(open('ls/data/gn/PK.txt'),delimiter='\t',quoting=3):
    if 32.2<float(r[4])<33.0 and 71.05<float(r[5])<71.75: x,y=U.transform(float(r[5]),float(r[4])); q.append((r[1],r[7],round(x),round(y),r[3][:120]))
json.dump(q,open('ch/data/gn.json','w')); print(len(q))
for n,t,x,y,_ in sorted(q,key=lambda z:-z[3]):
    if 3584e3<y<3636e3 and 708e3<x<740e3: print(f'{n}|{t}|{x/1e3:.1f},{y/1e3:.1f}',end='; ')
