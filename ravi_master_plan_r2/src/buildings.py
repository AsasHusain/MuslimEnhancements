"""Building footprints -> 10 m coverage, counts and settlement mask; test of R1 'no displacement' claim."""
import pyarrow.parquet as pq,geopandas as gpd,numpy as np,shapely
from rasterio.transform import from_origin
from scipy import ndimage as ni
X0,Y1,H,W=405000,3516000,4800,5500
t=pq.read_table('r2/data/raw/buildings.parquet',columns=['geometry']); g=gpd.GeoSeries(shapely.from_wkb(t['geometry'].to_numpy()),crs=4326).to_crs(32643)
a=g.area.to_numpy(); c=shapely.centroid(g.values); x,y=shapely.get_x(c),shapely.get_y(c); ok=(x>X0)&(x<X0+W*10)&(y<Y1)&(y>Y1-H*10); a,x,y=a[ok],x[ok],y[ok]
j=((x-X0)//10).astype(int); i=((Y1-y)//10).astype(int); n=np.bincount(i*W+j,minlength=H*W).reshape(H,W).astype('u1'); s=np.bincount(i*W+j,weights=a,minlength=H*W).reshape(H,W).astype('f4')
cov=ni.uniform_filter(s,9)/100; m=ni.binary_closing(cov>.12,iterations=3); l,k=ni.label(m); z=np.bincount(l.ravel()); z[0]=0; bn=np.bincount(l.ravel(),n.ravel()); setl=m&(z[l]>=80)&(bn[l]>=15)
np.savez_compressed('r2/data/processed/buildings10.npz',n=n,area=s,settle=setl,cov=cov.astype('f2')); np.savez_compressed('r2/data/processed/bpts.npz',x=x.astype('f4'),y=y.astype('f8'),a=a.astype('f4'))
P=np.load('data/plan10.npz'); zc=P['z']; pk=(zc>0)&(zc<20); AC=.02471054
print('buildings in frame',len(a),'settle ac',setl.sum()*AC,'R1 zone counts:')
for q in np.unique(zc): print(q,int(n[zc==q].sum()),round((zc==q).sum()*AC),round((setl&(zc==q)).sum()*AC),end=' | ')
print('\npark total',n[pk].sum())
