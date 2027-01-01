import pyarrow.parquet as pq,shapely,geopandas as gpd
def rd(t):
    d=pq.read_table(f'ts/data/ov_{t}.parquet').to_pandas(); d['name']=d.names.map(lambda n:(n or {}).get('primary') if n is not None else None); d['en']=d.names.map(lambda n:dict((n or {}).get('common') or []).get('en') if n is not None and n.get('common') is not None else None)
    return gpd.GeoDataFrame(d,geometry=shapely.from_wkb(d.geometry),crs=4326)
if __name__=='__main__':
    for t in('land_use','land','water'):
        L=rd(t); L['ac']=L.to_crs(32642).area/4046.86; L['km']=L.to_crs(32642).length/1000; print('==',t,L['class'].value_counts().to_dict())
        Q=L[(L.ac>300)|L.name.notna()].sort_values('ac',ascending=False).head(60)
        for r in Q.itertuples(): c=r.geometry.representative_point(); print(L.loc[r.Index,'class'],'|',r.en or r.name,'|',round(r.ac),round(r.km),round(c.y,3),round(c.x,3),end=' ; ')
        print()
    D=rd('division'); D=D[D.geometry.within(shapely.box(71.75,29.05,72.6,29.6))]; print([(r.en or r.name,round(r.geometry.y,3),round(r.geometry.x,3)) for r in D.itertuples()])
    P=rd('place'); P=P[P.name.fillna('').str.contains('suhanra|sohanra|houbara|rhino|desert|safari|lake|derawar|jeep|toba|wildlife|breeding|cholistan|islamia|solar',case=False)]; print([(r.name,round(r.geometry.y,3),round(r.geometry.x,3)) for r in P.itertuples()])
