import pandas as pd, geopandas as gp,json,hashlib,warnings
from pathlib import Path
out=Path('derivados')
out.mkdir(exist_ok=True)
base=Path('originais')
fontes=json.loads(Path('fontes.json').read_text(encoding='utf-8-sig'))
pd.DataFrame([[n,url,(base/n).stat().st_size,hashlib.sha256((base/n).read_bytes()).hexdigest()] for n,url in fontes.items()],columns=['arquivo','url','bytes','sha256']).to_csv(out/'manifesto.csv',index=False)
uf=dict(zip('11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53'.split(),'RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF'.split()))
tab=pd.DataFrame(index=sorted(uf.values()))
audit=[]
for k,key in [('LI','CD_LI'),('LQ','IDCQ0001'),('TI','terrai_cod')]:
    f=base/('Funai' if k=='TI' else 'IBGE')/(k+'.zip')
    with warnings.catch_warnings(record=True) as ws:
        a=gp.read_file(f)
    assert a.crs.to_epsg()==4674
    row=dict(base=k,linhas=len(a),chave=key,distintos=a[key].nunique(),sem_chave=a[key].isna().sum(),crs=a.crs.to_string(),tipo='/'.join(a.geom_type.unique()),invalidas=(~a.is_valid).sum(),vazias=a.is_empty.sum(),nulas=a.geometry.isna().sum(),avisos=len(ws))
    if k!='TI':
        a['uf']=a.CD_UF.astype(str).map(uf)
        assert a.uf.notna().all()
        tab[k+'_registros']=a.groupby('uf').size()
        tab[k+'_codigos']=a.groupby('uf')[key].nunique()
        lat,lon=('LAT','LONG') if k=='LI' else ('Lat_d','Long_d')
        xy=a[[lon,lat]].apply(pd.to_numeric,errors='coerce')
        row['xy_ausente']=xy.isna().any(axis=1).sum()
        row['xy_divergente_1e_5_grau']=((xy[lon]-a.geometry.x).abs().gt(1e-5)|(xy[lat]-a.geometry.y).abs().gt(1e-5)).sum()
        row['codigos_multiuf']=(a.groupby(key).uf.nunique()>1).sum()
        row['municipios']=a.CD_MUNIC.nunique()
    else:
        b=a.assign(uf=a.uf_sigla.str.split(',')).explode('uf')
        b.uf=b.uf.str.strip()
        print('UF fora do padrão',set(b.uf)-set(tab.index))
        tab['TI_codigos']=b.groupby('uf')[key].nunique()
        a.fase_ti.value_counts(dropna=False).to_csv(out/'fases.csv')
        print('datas TI',pd.to_datetime(a.data_atual,dayfirst=True,errors='coerce').max(),a.data_atual.isna().sum())
    audit.append(row)
pd.DataFrame(audit).to_csv(out/'qualidade.csv',index=False)
c=pd.read_excel(base/'Palmares/Certificadas.xlsx',header=2)
tab['FCP_linhas']=c.groupby('UF').size()
print('FCP',len(c),c.iloc[:,4].nunique(),c.iloc[:,4].isna().sum(),c.iloc[:,2].astype(str).str.contains(r'\|').sum())
tab=tab.astype('Int64')
tab.to_csv(out/'estados.csv',index_label='UF')
print(tab.loc[['PE','MT','AM']])
from shapely import get_coordinates
import zipfile
for k,lat,lon,key in [('LI','LAT','LONG','ID_LI'),('LQ','Lat_d','Long_d','CD_LQ')]:
    with warnings.catch_warnings(record=True):
        a=gp.read_file(base/('IBGE/'+k+'.zip'))
    dx=(a[lon].astype(float)-a.geometry.x).abs()
    dy=(a[lat].astype(float)-a.geometry.y).abs()
    a.loc[(dx>1e-5)|(dy>1e-5),[key,'CD_UF']].to_csv(out/(k+'_revisar.csv'),index=False)
    assert a[key].is_unique and a[key].notna().all()
assert tab.LI_registros.sum()==10958 and tab.LQ_registros.sum()==8441
assert tab.LI_codigos.sum()==8579 and tab.LQ_codigos.sum()==7666
assert tab.FCP_linhas.sum()==3158
for n in fontes:
    if n.endswith(('.xlsx','.zip')):
        with zipfile.ZipFile(base/n) as z:assert not z.testzip()
for k,cols in [('LI',['ID_LI','CD_LI','CD_UF','CD_MUNIC']),('LQ',['CD_LQ','IDCQ0001','CD_UF','CD_MUNIC']),('TI',['terrai_cod','terrai_nom','fase_ti','uf_sigla'])]:
    f=base/('Funai' if k=='TI' else 'IBGE')/(k+'.zip')
    a=gp.read_file(f,columns=cols)
    if k!='TI':
        erros=pd.read_csv(out/(k+'_revisar.csv'),dtype=str)
        a['revisar']=a[cols[0]].astype(str).isin(erros[cols[0]])
        assert a.revisar.sum()==len(erros)
    a.to_file(out/'auditoria.gpkg',layer=k,driver='GPKG')
