"""Cria uma cópia cartográfica offline. Não lê coordenadas de localidades."""
import csv,json,hashlib,os
from pathlib import Path
from collections import defaultdict
import geopandas as gp
from shapely.geometry import mapping,MultiPolygon
import shapely
os.chdir(Path(__file__).resolve().parent)
def rows(n):
 with open('derivados/web/'+n+'.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def malha(n,q):
 p=Path('originais/IBGE/'+n+'2022.json')
 url='https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application/vnd.geo+json&qualidade='+q+'&intrarregiao='+n+'&periodo=2022'
 if not p.exists():
  import requests
  r=requests.get(url,timeout=90);r.raise_for_status()
  assert r.json()['type']=='FeatureCollection'
  p.write_bytes(r.content)
 a=gp.read_file(p)
 assert a.crs.to_epsg()==4326 and a.codarea.is_unique
 log[n]=dict(url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),reparos=a.loc[~a.is_valid,'codarea'].tolist())
 for i in a.index[~a.is_valid]:
  g=shapely.make_valid(a.geometry[i])
  polys=[z for z in shapely.get_parts(g) if z.geom_type in ('Polygon','MultiPolygon')]
  a.at[i,'geometry']=shapely.union_all(polys)
 assert a.is_valid.all() and not a.is_empty.any() and a.geom_type.isin(['Polygon','MultiPolygon']).all()
 return a
def num(v):
 return None if v=='' else float(v) if '.' in v else int(v)
def feature(g,p):return dict(type='Feature',geometry=mapping(g),properties=p)
log={}
uf={x['codigo']:x for x in rows('uf')}
mun={x['codigo']:x for x in rows('municipios')}
br=[];local=defaultdict(list)
for c,g in malha('UF','intermediaria').itertuples(index=False,name=None):
 d=uf[c]
 p={k:num(v) for k,v in d.items() if k not in ['codigo','uf','nome']}
 for k,v in zip(['li','lq','cq'],['localidades_indigenas_2022','localidades_quilombolas_2022','comunidades_2022']):p[k]=p.pop(v)
 br.append(feature(g,dict(p,nome=d['nome'],uf=d['uf'],codigo=c)))
for c,g in malha('municipio','minima').itertuples(index=False,name=None):
 d=mun.pop(c)
 assert d['uf']==uf[c[:2]]['uf']
 local[d['uf']].append(feature(g,dict(codigo=c,nome=d['nome'],**{k:num(d[k]) for k in ['li','lq','cq']})))
assert len(br)==len(local)==27 and sum(map(len,local.values()))==5570
assert all(not d[k] for d in mun.values() for k in ['li','lq','cq'])
log['sem_malha_2022']=list(mun)
for f in br:
 p=f['properties']
 for k in ['li','lq','cq']:
  assert sum(x['properties'][k] or 0 for x in local[p['uf']])==(p[k] or 0)
fases=rows('fases')
assert sum(int(x['n']) for x in fases if x['uf']=='BR')==668
for x in fases:x['n']=int(x['n'])
out=Path('webgis/dados.js')
out.with_suffix('.tmp').write_text('const atlas='+json.dumps(dict(br=br,local=local,fases=fases),ensure_ascii=False,separators=(',',':'),allow_nan=False)+';',encoding='utf8')
out.with_suffix('.tmp').replace(out)
Path('derivados/web/conferencia.json').write_text(json.dumps(log,indent=2))
print(log)

# Chave de categoria independente por tema. Só registros de UF com 20+ declarações.
busca=rows('busca')
for r in busca:
 r['brasil']=int(r['brasil']) if r['brasil'] else None
 r['estados']=json.loads(r['estados'] or '{}')
 assert set(r['estados'])<=set(local)
 assert all(v>=20 for v in r['estados'].values())
 assert sum(r['estados'].values())<=(r['brasil'] or 0)
assert len({(r['grupo'],r['codigo']) for r in busca})==len(busca)==686
for grupo,n in [('etnia',391),('lingua',295)]:
 assert sum(r['grupo']==grupo for r in busca)==n
p=Path('webgis/catalogo.js')
p.with_suffix('.tmp').write_text('const catalogo='+json.dumps(busca,separators=(',',':'),ensure_ascii=False)+';',encoding='utf8')
p.with_suffix('.tmp').replace(p)
