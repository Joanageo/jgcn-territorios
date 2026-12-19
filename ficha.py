"""Cálculos sobre limites de origem, nunca sobre a geometria simplificada da tela."""
import json,os,hashlib
from pathlib import Path
from functools import lru_cache
import pandas as pd,geopandas as gp,shapely as sh,numpy as np
from pyproj import Transformer
os.chdir(Path(__file__).resolve().parent)
base=Path('../bases-juruena')
ti=gp.read_file('originais/Funai/TI.zip')
assert ti.crs.to_epsg()==4674 and ti.terrai_cod.nunique()==len(ti)==668 and ti.is_valid.all()
uc=gp.read_file(base/'uc.zip',layer='cnuc_26_07_31')
assert uc.crs==ti.crs and len(uc)==3406 and uc.is_valid.all()
f=pd.read_csv(base/'focos2025.zip',parse_dates=['data_pas'])
assert len(f)==f.foco_id.nunique()==136393 and f.data_pas.dt.year.eq(2025).all()
p=gp.GeoSeries(gp.points_from_xy(f.lon,f.lat),crs=4326).to_crs(4674)
assert p.is_valid.all()
mes=f.data_pas.dt.month.to_numpy()
bbox=sh.box(-60.12,-14.76,-55.24,-7.07)
# Área equivalente de Albers para o Brasil. A unidade de saída é m².
albers='+proj=aea +lat_1=-2 +lat_2=-22 +lat_0=-12 +lon_0=-54 +ellps=GRS80 +units=m'
@lru_cache(None)
def proj(dest):return Transformer.from_crs(4674,dest,always_xy=True).transform
def transformar(g,d):return sh.transform(g,proj(d),interleaved=False)
prodes=[]
for year in range(2020,2026):
 path=base/f'prodes-{year}.json'
 doc=json.loads(path.read_bytes())
 a=gp.read_file(path)
 assert len(a)==int(doc['totalFeatures'])==a.uuid.nunique() and a.year.astype(int).eq(year).all() and a.crs==ti.crs
 a.geometry=a.make_valid()
 prodes.append(a)
def hectares(g):return round(transformar(g,albers).area/10000,3)
def serie(g):
 if not bbox.covers(g):return None
 result=[]
 for a in prodes:
  ids=a.sindex.query(g,predicate='intersects')
  result.append(hectares(sh.union_all(sh.intersection(a.geometry.array[ids],g))) if len(ids) else 0)
 return result
saida=[]
for i,r in ti.iterrows():
 g=r.geometry
 # Pré-seleção ampla. A distância final usa todos os vértices da TI no fuso UTM local.
 x,y=g.centroid.coords[0]
 srid=(32600 if y>=0 else 32700)+int((x+180)//6)+1
 box=sh.box(*np.add(g.bounds,[-.35,-.35,.35,.35]))
 gu=transformar(g,srid)
 ids=p.sindex.query(box)
 pts=p.array[ids]
 dentro=sh.covers(g,pts)
 dist=sh.distance(gu,transformar(pts,srid))
 def mensal(mask):return np.bincount(mes[ids[mask]],minlength=13)[1:].tolist()
 focos=[mensal(dentro)]+[mensal((~dentro)&(dist<=km*1000)) for km in [5,10,20]]
 assert all(a<=b<=c for a,b,c in zip(*focos[1:]))
 candidatos=uc.sindex.query(box)
 proximas=[]
 for j in candidatos:
  u=uc.geometry.iloc[j]
  if g.intersects(u):km=0
  else:km=gu.distance(transformar(u,srid))/1000
  if km<=20:proximas.append([round(km,3),uc.nome_uc.iloc[j],uc.categoria.iloc[j]])
 area=hectares(g)
 assert area>0
 serie_ha=serie(g)
 if serie_ha is not None:assert all(0<=v<=area for v in serie_ha)
 saida.append(dict(id=int(r.terrai_cod),nome=r.terrai_nom,uf=r.uf_sigla,municipios=r.municipio_,fase=r.fase_ti,modalidade=r.modalidade,ha=area,focos=focos,ucs=sorted(proximas),prodes=serie_ha))
 if i%100==0:print(i,flush=True)
print('com série',sum(z['prodes']!=None for z in saida))
for z in saida:
 if z['nome'] in ('Manoki','Erikpatsá','Xukuru'):print(z['nome'],z['ha'],list(map(sum,z['focos'])),z['prodes'])
out=Path('webgis/territorios.js')
out.with_suffix('.tmp').write_text('const fichas='+json.dumps(saida,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';',encoding='utf8')
out.with_suffix('.tmp').replace(out)
