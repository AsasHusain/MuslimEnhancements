import sys; sys.path.insert(0,'ts/src'); import numpy as np,cv2,geopandas as gpd,shapely; from look import rd
o=np.load('ts/data/gsw_occurrence.npy'); print(o.shape); X0,Y1=652000,3482000
im=np.full(o.shape+(3,),255,'u1'); cm=cv2.applyColorMap((np.clip(o,0,100)*2.3).astype('u1'),cv2.COLORMAP_VIRIDIS); im[o>0]=cm[o>0]
B=gpd.read_parquet if 0 else None
def P(x,y): return int((x-X0)/30),int((Y1-y)/30)
L=rd('land_use').to_crs(32642)
for t,c in(('land_use',(0,140,0)),('land',(0,90,160)),('water',(200,80,0))):
    for r in rd(t).to_crs(32642).itertuples():
        for g in getattr(r.geometry,'geoms',[r.geometry]):
            if g.geom_type=='Polygon' and (t!='water' and r.Index>=0 and g.area>1e6): cv2.polylines(im,[np.array([P(*p[:2]) for p in g.exterior.coords])],True,c,2)
for r in rd('division').to_crs(32642).itertuples():
    if r.geometry.geom_type=='Point': cv2.putText(im,''.join(c for c in str(r.en if isinstance(r.en,str) else r.name) if ord(c)<128)[:18],P(r.geometry.x,r.geometry.y),0,.55,(0,0,160),1)
cv2.imwrite('ts/x/occ.png',im); cv2.imwrite('ts/x/occ1.png',im[:2800]); cv2.imwrite('ts/x/occ2.png',im[2700:])
U=L[L.area>1e6]; print([(r.cls if 0 else U.loc[r.Index,'class'],r.en or r.name,round(r.geometry.area/4046.86),round(r.geometry.centroid.x/1e3,1),round(r.geometry.centroid.y/1e3,1)) for r in U.itertuples()])
