import geopandas as gpd,numpy as np,shapely,rasterio,networkx as nx
from scipy import ndimage as ni
from rasterio.features import shapes
r=gpd.read_file('data/baseline.gpkg',layer='river_osm'); L=r[(r.geom_type=='LineString')&r.name.isin(['دریائے راوی','Ravi'])]
for i,q in zip(L.index,L.geometry): print(i,'start',np.round(q.coords[0]),'end',np.round(q.coords[-1]),round(q.length/1000,1))
d=gpd.read_file('data/baseline.gpkg',layer='drains'); h=d[d.name.fillna('').str.contains('Hudiara|دیگ|بھیڈ|Laila|روہائی')]
for n,q in zip(h.name,h.geometry): print(n,np.round(q.coords[0]),np.round(q.coords[-1]),round(q.length/1000,1))
RV=L.union_all(); near=d[d.distance(RV)<900]
for n,c,q in zip(near.name,near['class'],near.geometry): 
    e=min(q.coords[0],q.coords[-1],key=lambda p:RV.distance(shapely.Point(p))); print('near river',n,c,round(q.length/1000,1),np.round(e),round(RV.distance(shapely.Point(e))))
# official full channel from warped plan (20 m)
w=np.load('data/georef/p65_utm20.npy').astype(int); R,G,B=w[...,0],w[...,1],w[...,2]
c=np.array([[1175,190],[1100,238],[1045,262],[1030,310],[985,335],[945,370],[905,400],[865,430],[830,455],[790,472],[750,500],[720,540],[700,580],[660,630],[610,680],[570,720],[530,770],[485,820],[470,855],[430,895],[405,935],[385,965],[375,1010],[340,1035]]); cl=shapely.LineString(np.c_[405000+(c[:,0]-72)*40.68,3516000-(c[:,1]-28)*40.64])
from rasterio.features import rasterize; from rasterio.transform import from_origin; tr=from_origin(405000,3516000,20,20)
nr=rasterize([(cl.buffer(900),1)],R.shape,transform=tr)==1; m=nr&(R>185)&(B>215)&(B-R>8)&(G>205); m=ni.binary_opening(ni.binary_closing(m,iterations=5),iterations=5)
P=[shapely.geometry.shape(q) for q,v in shapes(m.astype('uint8'),m,transform=tr)]; u=shapely.union_all([p for p in P if p.area>2e5]).buffer(140).buffer(-140).simplify(20); print('official full channel acres',round(u.area/4046.86),u.geom_type,len(getattr(u,'geoms',[u])))
gpd.GeoDataFrame(geometry=[u],crs=32643).to_file('data/georef/ruda.gpkg',layer='official_channel_full')
