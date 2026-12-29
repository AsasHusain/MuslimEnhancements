import zarr,numpy as np,pandas as pd,s3fs
fs=s3fs.S3FileSystem(anon=True); g=zarr.open(s3fs.S3Map('nasa-power/merra2/temporal/power_merra2_monthly_temporal_utc.zarr',s3=fs),mode='r')
la,lo=g['lat'][:],g['lon'][:]; i,j=abs(la-31.58).argmin(),abs(lo-74.3).argmin(); T=g['time']; u=T.attrs['units']; t=pd.to_datetime(T[:],unit='D',origin=u.split('since ')[1]) if 'days' in u else pd.to_datetime(T[:],unit='h',origin=u.split('since ')[1])
print(la[i],lo[j],u,len(t),[k for k in g.array_keys() if k.startswith(('PREC','T2M','WS2','RH2','EV','TS'))])
D=pd.DataFrame(index=t)
for v in('PRECTOTCORR','T2M','T2M_MAX','T2M_MIN','WS2M','RH2M'):
    a=g[v]; d=a.attrs.get('_ARRAY_DIMENSIONS',['time','lat','lon']); ix=tuple(slice(None) if q=='time' else (int(i) if q=='lat' else int(j)) for q in d); D[v]=a[ix].astype(float); print(v,a.attrs.get('units'),a.shape,d)
D.to_csv('r2/data/processed/climate_monthly.csv'); print(D.groupby(D.index.month).mean().round(2))
