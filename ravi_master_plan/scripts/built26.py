"""2026 built-up: Sentinel-2 local texture + low NDVI, tuned against WorldCover 2021 built class."""
import rasterio,numpy as np
from scipy import ndimage as ni
from rasterio.warp import reproject,Resampling
X0,Y0,X1,Y1=405000,3468000,460000,3516000
with rasterio.open('data/raster/s2_20261117.tif') as s: a=s.read(window=rasterio.windows.from_bounds(X0,Y0,X1,Y1,s.transform)).astype('f4'); tr=s.window_transform(rasterio.windows.from_bounds(X0,Y0,X1,Y1,s.transform))
r,g,b,n,w=a; nd=(n-r)/(n+r+1); mw=(g-w)/(g+w+1)
sd=np.sqrt(np.maximum(ni.uniform_filter(r*r,7)-ni.uniform_filter(r,7)**2,0)); v=ni.uniform_filter(nd,9)
wc=np.zeros(r.shape,'uint8')
with rasterio.open('data/raster/worldcover.tif') as s: reproject(rasterio.band(s,1),wc,dst_transform=tr,dst_crs=32643,resampling=Resampling.nearest)
B=wc==50
print('sd pct built',np.percentile(sd[B][::50],[10,25,50]),'crop',np.percentile(sd[wc==40][::50],[50,75,90,95])); print('ndvi built',np.percentile(v[B][::50],[50,75,90]),'crop',np.percentile(v[wc==40][::50],[10,25,50]))
fr=ni.uniform_filter(((sd>np.percentile(sd[B][::50],22))&(v<np.percentile(v[B][::50],90))).astype('f4'),13)
m=(fr>.62)&(mw<0); m=ni.binary_opening(ni.binary_closing(m,iterations=3),iterations=4)
bright=(ni.uniform_filter(r,5)>np.percentile(r[::20,::20],97))&(nd<.15)
print('built21 km2',B.sum()/1e4,'built26 km2',m.sum()/1e4,'recall',(m&B).sum()/B.sum(),'new & was crop km2',(m&(wc==40)).sum()/1e4)
np.savez_compressed('data/g10.npz',built=m|ni.binary_opening(B,iterations=2),wc=wc,ndvi=(nd*100).astype('int8'),mndwi=(mw*100).astype('int8'),red=r.astype('uint16'),bright=bright)
from PIL import Image; im=np.dstack([m*255,B*255,(nd>.4)*120]).astype('uint8'); Image.fromarray(im).resize((1375,1200)).save('prev/built.png')
