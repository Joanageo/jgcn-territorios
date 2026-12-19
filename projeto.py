from qgis.core import QgsApplication,QgsProject,QgsVectorLayer,QgsCoordinateReferenceSystem,QgsReferencedRectangle,QgsRectangle
from pathlib import Path
from qgis.PyQt.QtGui import QColor
app=QgsApplication([],False)
app.initQgis()
p=QgsProject.instance()
p.setCrs(QgsCoordinateReferenceSystem('EPSG:4674'))
for k,n,c,count in [('TI','Funai | Terras indígenas','#367c75',668),('LQ','IBGE | Localidades quilombolas 2022','#a84724',8441),('LI','IBGE | Ocorrências indígenas 2022','#54217f',10958)]:
    a=QgsVectorLayer(str(Path('derivados/auditoria.gpkg').resolve())+'|layername='+k,n,'ogr')
    assert a.isValid() and a.featureCount()==count
    a.renderer().symbol().setColor(QColor(c))
    if k!='TI':a.renderer().symbol().setSize(1.2)
    p.addMapLayer(a)
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(QgsRectangle(-75,-35,-32,6),p.crs()))
f=str(Path('Territorios.qgz').resolve())
assert p.write(f)
p.clear()
assert p.read(f) and sum(a.featureCount() for a in p.mapLayers().values())==20067
print('OK QGIS')
p.clear()
