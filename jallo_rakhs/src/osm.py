import requests,json,time,os
from collections import Counter
B="31.44,74.38,31.70,74.66"
P={'nat':f'way["waterway"]({B});way["natural"]({B});relation["natural"]({B});way["leisure"]({B});relation["leisure"]({B});','land':f'way["landuse"]({B});relation["landuse"]({B});way["military"]({B});way["man_made"]({B});','pt':f'node["place"]({B});nwr["historic"]({B});nwr["tourism"]({B});nwr["amenity"~"school|college|university|hospital|clinic|place_of_worship"]({B});way["railway"]({B});','bd':f'relation["boundary"="administrative"]["admin_level"="2"]({B});way["boundary"]({B});','rd':f'way["highway"~"motorway|trunk|primary|secondary|tertiary|unclassified"]({B});','rs':f'way["highway"~"residential|track|path|living"]({B});'}
for k,q in P.items():
    f=f'jl/data/o_{k}.json'
    if os.path.exists(f): continue
    for a in range(4):
        try:
            r=requests.get('https://overpass-api.de/api/interpreter',params=dict(data=f'[out:json][timeout:60];({q});out geom;'),headers={'User-Agent':'mapping-study/1.0'},timeout=70)
            if r.ok and r.content[:1]==b'{': open(f,'wb').write(r.content); print(k,len(r.content),flush=True); break
            print(k,r.status_code,flush=True)
        except Exception as e: print(k,type(e).__name__,flush=True)
        time.sleep(5)
