import rasterio,sys
from rasterio.windows import from_bounds
from rasterio.merge import merge
BB=(73.80,31.12,74.78,31.88); n=sys.argv[1]
U={'jrc_occurrence':['https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_70E_40Nv1_4_2021.tif'],
'jrc_extent':['https://storage.googleapis.com/global-surface-water/downloads2021/extent/extent_70E_40Nv1_4_2021.tif'],
'jrc_transitions':['https://storage.googleapis.com/global-surface-water/downloads2021/transitions/transitions_70E_40Nv1_4_2021.tif'],
'dem':[f'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N31_00_E0{e}_00_DEM/Copernicus_DSM_COG_10_N31_00_E0{e}_00_DEM.tif' for e in(73,74)],
'worldcover':['https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N30E072_Map.tif','https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N30E075_Map.tif']}[n]
if n=='worldcover': U=U[:1]
ds=[rasterio.open('/vsicurl/'+u) for u in U]
a,tr=merge(ds,bounds=BB); p=ds[0].profile; p.update(driver='GTiff',height=a.shape[1],width=a.shape[2],transform=tr,compress='deflate',tiled=True)
for k in('blockxsize','blockysize'):p.pop(k,None)
rasterio.open(f'data/raster/{n}.tif','w',**p).write(a); print(n,a.shape,a.min(),a.max())
