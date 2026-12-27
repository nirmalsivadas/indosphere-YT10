import sys,os
from pathlib import Path
g=Path(__file__).resolve().parent;sys.path.insert(0,str(g));os.chdir(g)
from scenes import *
from qgis.core import *
app=QgsApplication([],False);app.initQgis()
p=QgsProject();assert p.read(str(g/'Indosphere.qgz'))
for v in p.mapLayers().values():assert v.isValid(),v.name()
print('QGIS layers',len(p.mapLayers()),'bookmarks',len(p.bookmarkManager().bookmarks()))
o=next(p.mapLayersByName('Indian and Pacific oceans')[0].getFeatures()).geometry()
for n,(k,ps) in R.items():
 if k not in ['trade','raid','sphere','migration']:continue
 l=QgsGeometry.fromPolylineXY([QgsPointXY(*p) for p in ps])
 z=l.difference(o)
 print(n,round(z.length(),2),z.asWkt(2)[:390])
p.clear();app.exitQgis()