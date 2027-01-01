import urllib.request,json,re
from concurrent.futures import ThreadPoolExecutor as TP
def ls(pfx):
    out=[];tok=''
    for _ in range(6):
        u=f'https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o?prefix={pfx}&delimiter=/&maxResults=1000'+(f'&pageToken={tok}' if tok else '')
        j=json.load(urllib.request.urlopen(u,timeout=40)); out+=j.get('prefixes',[]); tok=j.get('nextPageToken')
        if not tok: break
    return out
for s in('LT05','LE07','LC08'):
    for p in('150','151','152'):
        try: o=ls(f'{s}/01/{p}/037/'); d=sorted({x.split('_')[3] for x in o if '_' in x}); print(s,p,len(o),[x for x in d if x[4:6] in('11','12','01')][:40])
        except Exception as e: print(s,p,e)
