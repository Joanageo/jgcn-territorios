from pathlib import Path
import geopandas as gp
import pandas as pd
import os,subprocess,sys
os.chdir(Path(__file__).resolve().parent)
dest=Path('derivados/carga')
dest.mkdir(exist_ok=True)
def csv(n):
 return pd.read_csv('derivados/diversidade/'+n+'.csv',dtype=str)
def colocar(n,d):
 assert not d.isna().any().any() or n=='terras_indigenas'
 d.to_csv(dest/(n+'.csv'),index=False,header=False)
 print(n,len(d))
p=csv('indicadores')
p=p[p.uf!='BR']
colocar('estados',p[['codigo','nome','uf']])
m=gp.read_file('../bases-juruena/BR_Municipios_2025.zip',ignore_geometry=True)
colocar('municipios',m[['CD_MUN','NM_MUN','SIGLA_UF']])
colocar('populacao_indigena',p[['uf','populacao','base2','fala2','base5','fala5','etnias','linguas5']])
for f,t,b in [('etnias_uf','povos_indigenas','etnias_uf'),('linguas2_uf','linguas_indigenas','linguas_uf')]:
 d=csv(f)
 colocar(t,d[['codigo','nome']].drop_duplicates())
 colocar(b,d[['uf','codigo','declaracoes']])
def camada(k):
 a=gp.read_file('derivados/auditoria.gpkg',layer=k)
 assert a.crs.to_epsg()==4674
 a['geom']='SRID=4674;'+a.geometry.to_wkt(rounding_precision=-1)
 return a
a=camada('TI')
raw=gp.read_file('originais/Funai/TI.zip',ignore_geometry=True)
a=a.merge(raw[['terrai_cod','modalidade','data_atual']],validate='1:1',on='terrai_cod')
a['data_atual']=pd.to_datetime(a.data_atual,format='%d/%m/%Y').dt.date
colocar('situacao_fundiaria',a[['fase_ti']].drop_duplicates())
colocar('terras_indigenas',a[['terrai_cod','terrai_nom','modalidade','fase_ti','data_atual','geom']])
a=a.assign(uf=a.uf_sigla.str.split(',')).explode('uf')
a.uf=a.uf.str.strip()
colocar('terras_uf',a[['terrai_cod','uf']])
i=camada('LI')
q=camada('LQ')
for d in (i,q):
 assert (d.CD_MUNIC.str[:2]==d.CD_UF).all()
colocar('localidades_indigenas',i[['CD_LI','CD_MUNIC']].drop_duplicates())
colocar('ocorrencias_indigenas',i[['ID_LI','CD_LI','revisar','geom']])
colocar('comunidades_quilombolas',q[['IDCQ0001']].drop_duplicates())
colocar('localidades_quilombolas',q[['CD_LQ','IDCQ0001','CD_MUNIC','revisar','geom']])
