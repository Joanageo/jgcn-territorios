"""Contornos didáticos. Não entram em nenhum cálculo."""
import geopandas as gp,shapely as sh,json
from pathlib import Path
from pyproj import Transformer
from functools import lru_cache
@lru_cache(None)
def transform(a,b):return Transformer.from_crs(a,b,always_xy=True).transform
out={}
for r in gp.read_file('originais/Funai/TI.zip').itertuples():
 g=r.geometry
 x,y=g.centroid.coords[0]
 srid=(32600 if y>=0 else 32700)+int((x+180)//6)+1
 geom=sh.transform(g,transform(4674,srid),interleaved=False).simplify(100)
 areas=[]
 for m in [5000,10000,20000]:
  contorno=geom.buffer(m,quad_segs=10).simplify(120)
  b=sh.transform(contorno,transform(srid,4326),interleaved=False)
  assert b.is_valid and not b.is_empty
  areas.append(json.loads(sh.to_geojson(sh.set_precision(b,.00001))))
 out[str(r.terrai_cod)]=areas
Path('webgis/entornos.js').write_text('const entornos='+json.dumps(out,separators=(',',':'))+';',encoding='utf8')
