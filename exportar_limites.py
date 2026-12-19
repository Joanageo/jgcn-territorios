"""Exporta contornos públicos nacionais para visualização offline."""
import os,json,hashlib
from pathlib import Path
import geopandas as gp
import shapely
from shapely.geometry import mapping
os.chdir(Path(__file__).resolve().parent)
url='https://geoservicos.ibge.gov.br/geoserver/CGMAT/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=CGMAT:qg_2022_620_territorioquilombola__v02&outputFormat=application/json&srsName=EPSG:4326'
tq=Path('originais/IBGE/TQ2022.geojson')
if not tq.exists():
 import requests
 r=requests.get(url,timeout=120)
 r.raise_for_status()
 assert len(r.json()['features'])==495
 tq.write_bytes(r.content)
fontes=[
 ('ti',Path('originais/Funai/TI.zip'),None,4674,'terrai_cod','terrai_nom','fase_ti','modalidade',668),
 ('uc',Path('../bases-juruena/uc.zip'),'cnuc_26_07_31',4674,'cd_cnuc','nome_uc','grupo','categoria',3406),
 ('tq',tq,None,4326,'cd_tq','nm_tq','status',None,495)]
out={}; log={}
for k,f,l,epsg,key,name,status,extra,n in fontes:
 a=gp.read_file(f,layer=l)
 assert len(a)==a[key].nunique()==n and a.crs.to_epsg()==epsg
 assert a.is_valid.all() and not a.is_empty.any() and a[name].notna().all()
 if k=='uc':assert (a.situacao=='Ativo').all()
 if k=='ti':
  assert set(a[key])==set(gp.read_file('derivados/auditoria.gpkg',layer='TI',ignore_geometry=True)[key])
 a=a.to_crs(4326)
 # Só para visualização. A precisão é reduzida depois de simplificar.
 g=a.geometry.simplify(.003,preserve_topology=True)
 h=shapely.set_precision(g.array,.00001)
 shapes=[y if not y.is_empty and y.geom_type==x.geom_type and len(y.geoms if hasattr(y,'geoms') else [y])==len(x.geoms if hasattr(x,'geoms') else [x]) else x for x,y in zip(g,h)]
 print(k,"fallback",sum(not z.is_valid or z.is_empty for z in shapes),flush=True)
 shapes=[z if z.is_valid and not z.is_empty else raw for z,raw in zip(shapes,a.geometry)]
 assert all(z.is_valid and not z.is_empty and z.geom_type in ('Polygon','MultiPolygon') for z in shapes)
 out[k]=[dict(type='Feature',properties=dict(codigo=str(r[key]),nome=r[name],classe=r[status],tipo=r[extra] if extra else ''),geometry=mapping(z)) for (_,r),z in zip(a.iterrows(),shapes)]
 log[k]=dict(arquivo=str(f),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),epsg=epsg,camada=l,registros=n,vertices=int(shapely.get_num_coordinates(shapes).sum()))
 print(k,log[k]['vertices'],flush=True)
log['url_IBGE']=url
Path('derivados/web/camadas.json').write_text(json.dumps(log,indent=2),encoding='utf8')
p=Path('webgis/limites.js')
p.with_suffix('.tmp').write_text('const limites='+json.dumps(out,separators=(',',':'),ensure_ascii=False,allow_nan=False)+';',encoding='utf8')
p.with_suffix('.tmp').replace(p)


