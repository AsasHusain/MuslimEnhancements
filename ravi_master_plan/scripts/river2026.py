"""2026 low-flow channel centreline: least-cost path over Sentinel-2 water index (17 Nov 2026), Syphon -> Hudiara confluence."""
import rasterio,numpy as np,geopandas as gpd,shapely
from skimage.graph import route_through_array
from scipy import ndimage as ni
X0,Y0,X1,Y1=412000,3472000,452000,3513000
with rasterio.open('data/raster/s2_20261117.tif') as s:
    a=s.read(window=rasterio.windows.from_bounds(X0,Y0,X1,Y1,s.transform)).astype('f4')
a=a[:,:a.shape[1]//2*2,:a.shape[2]//2*2].reshape(5,a.shape[1]//2,2,a.shape[2]//2,2).mean((2,4))
nd=(a[1]-a[4])/(a[1]+a[4]+1); wat=nd>0.05; dt=ni.distance_transform_edt(wat); cost=np.where(wat,1+6/(1+dt),60)
cl=gpd.read_file('data/base.gpkg',layer='centreline').geometry[0]
from rasterio.features import rasterize; from rasterio.transform import from_origin
m=rasterize([(cl.buffer(2600),1)],nd.shape,transform=from_origin(X0,Y1,20,20)); cost[m==0]=5000
rc=lambda p:(int((Y1-p[1])//20),int((p[0]-X0)//20)); p,c=route_through_array(cost,rc(cl.coords[0]),rc(cl.coords[-1]),fully_connected=True,geometric=True)
p=np.array(p,float); xy=np.c_[X0+p[:,1]*20+10,Y1-p[:,0]*20-10]; xy=np.c_[ni.gaussian_filter1d(xy[:,0],6,mode='nearest'),ni.gaussian_filter1d(xy[:,1],6,mode='nearest')]
L=shapely.LineString(xy).simplify(5); gpd.GeoDataFrame(geometry=[L],crs=32643).to_file('data/river2026.gpkg'); print('2026 river km',round(L.length/1000,2),'on water %',round(wat[tuple(p.astype(int).T)].mean()*100))
for k in range(0,int(L.length)+1,2000): q=L.interpolate(k); print(k//1000,round(q.x),round(q.y),end=' | ')
