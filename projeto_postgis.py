from pathlib import Path
import os,zipfile
from qgis.core import QgsApplication,QgsProject,QgsVectorLayer,QgsDataSourceUri,QgsCoordinateReferenceSystem,QgsReferencedRectangle,QgsRectangle
from qgis.PyQt.QtGui import QColor
os.chdir(Path(__file__).resolve().parent)
app=QgsApplication([],False)
app.initQgis()
p=QgsProject.instance()
p.setCrs(QgsCoordinateReferenceSystem('EPSG:4674'))
tables=[
 ('terras_indigenas','Funai | Terras indígenas 2026','codigo','#367c75',668),
 ('mapa_quilombolas','IBGE | Localidades quilombolas 2022','codigo','#a84724',8441),
 ('mapa_ocorrencias','IBGE | Ocorrências indígenas 2022','id','#54217f',10958),
 ('painel_uf','Indicadores por UF','codigo',None,27)]
for t,label,key,color,n in tables:
 uri=QgsDataSourceUri()
 uri.setConnection('127.0.0.1','5433','geolab','joana','')
 uri.setDataSource('territorios',t,'geom' if color else '','',key)
 a=QgsVectorLayer(uri.uri(False),label,'postgres')
 assert a.isValid() and a.featureCount()==n,(t,a.featureCount(),a.error().summary())
 assert next(a.getFeatures()).isValid()
 if color:
  a.renderer().symbol().setColor(QColor(color))
  if t!='terras_indigenas':a.renderer().symbol().setSize(1.2)
 p.addMapLayer(a)
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(QgsRectangle(-75,-35,-32,6),p.crs()))
f=str(Path('Territorios-PostGIS.qgz').resolve())
assert p.write(f)
p.clear()
assert p.read(f)
assert sorted(x.featureCount() for x in p.mapLayers().values())==[27,668,8441,10958]
with zipfile.ZipFile(f) as z:
 assert all(b'password=' not in z.read(n) for n in z.namelist() if n.endswith('.qgs'))
print('OK PostGIS + QGIS')
p.clear()
