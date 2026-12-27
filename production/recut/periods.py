"""Generalised period views, not cadastral borders. Run in QGIS Python."""
from pathlib import Path as P
import json,os
from qgis.core import *
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor
g=P(__file__).resolve().parents[1]/'geo';os.chdir(g)
app=QgsApplication([],False);app.initQgis()
p=QgsProject();assert p.read(str(g/'Indosphere.qgz'))
def geofile(f):return next(QgsVectorLayer(str(g/(f+'.geojson')),f,'ogr').getFeatures()).geometry()
ocean=geofile('ocean');lake=geofile('Tonle_Sap')
base=[next(l for l in p.mapLayers().values() if l.source().replace('\\','/').split('/')[-1].split('|')[0]==path) for path in ['Tonle_Sap.geojson','rivers.geojson','ocean.geojson','relief.tif']]
colors=['bc4123','258470','7352a1','bd7f18','365d93','a34252']
def view(tag,x,y,width,period,zones,sites):
 group=p.layerTreeRoot().insertGroup(0,tag+' | '+period)
 ls=[];occupied=QgsGeometry()
 for name,c,points in zones:
  pts=[QgsPointXY(*map(float,v.split(','))) for v in points.split()]
  geo=QgsGeometry.fromPolygonXY([pts+pts[:1]]).smooth(2,.13).makeValid().difference(ocean).difference(lake)
  if not occupied.isNull():geo=geo.difference(occupied)
  geo=geo.makeValid();assert not geo.isEmpty() and geo.isGeosValid(),name
  occupied=geo if occupied.isNull() else occupied.combine(geo)
  fname=g/'periods'/(tag+'_'+name.replace(' ','_')+'.geojson')
  fname.write_text(json.dumps(dict(type='FeatureCollection',features=[dict(type='Feature',geometry=json.loads(geo.asJson(6)),properties=dict(name=name,date=period,interpretation='approximate reach' if c<6 else 'wider influence or disputed'))])))
  layer=QgsVectorLayer(str(fname),name,'ogr');assert layer.isValid()
  col='#'+colors[c%6];symbol=QgsFillSymbol.createSimple(dict(color=col,outline_color='#543627',outline_width='0.56',outline_style='dash',style='solid' if c<6 else 'b_diagonal'))
  layer.renderer().setSymbol(symbol);layer.setOpacity(.72 if c<6 else .9)
  p.addMapLayer(layer,False);group.addLayer(layer);ls.append(layer)
 f=g/'periods'/(tag+'_cities.geojson')
 f.write_text(json.dumps(dict(type='FeatureCollection',features=[dict(type='Feature',geometry=dict(type='Point',coordinates=[a,b]),properties=dict(name=n,period=period)) for n,a,b in sites])))
 v=QgsVectorLayer(str(f),tag+' cities','ogr');assert v.isValid()
 v.renderer().setSymbol(QgsMarkerSymbol.createSimple(dict(name='circle',color='#fff0b6',outline_color='#402719',size='3')))
 lab=QgsPalLayerSettings();lab.fieldName='name';v.setLabeling(QgsVectorLayerSimpleLabeling(lab));v.setLabelsEnabled(True)
 p.addMapLayer(v,False);group.insertLayer(0,v);group.setItemVisibilityChecked(False)
 extent=QgsRectangle(x-width/2,y-width*0.65,x+width/2,y+width*.65)
 b=QgsBookmark();b.setName(tag+' '+period);b.setExtent(QgsReferencedRectangle(extent,p.crs()));p.bookmarkManager().addBookmark(b)
 ms=QgsMapSettings();ms.setOutputSize(QSize(1620,2106));ms.setDestinationCrs(p.crs());ms.setExtent(extent);ms.setFlag(QgsMapSettings.Antialiasing,True);ms.setBackgroundColor(QColor('#205461'));ms.setLayers(ls+base)
 job=QgsMapRendererSequentialJob(ms);job.start();job.waitForFinished();assert not job.errors() and job.renderedImage().save('periods/'+tag+'.png')
 print(tag,len(ls),flush=True)
view('Pallava',78.4,13.15,12,'c. 650 CE',[
('Pallavas',0,'77.6,13.3 78,14.4 79.35,14.9 81.5,14.75 81.2,10.65 79,10.75 78.3,10.94 77.7,11.8'),
('Western Gangas',1,'75.5,13.7 76.6,14.6 77.7,14.2 78.2,12.2 77.6,11.35 76,11.7'),
('Pandyas',2,'76.95,10.83 78.5,10.8 80.1,10.8 79.4,9.3 77.65,7.6 76.96,8.7'),
('Eastern Chalukyas',3,'79.5,15.7 80.3,17.55 83.7,18.6 84.7,17.8 82,15.4 80.3,15.46'),
('Chalukyas of Vatapi',4,'72,20.8 76,21 79.6,20.6 80.15,17.4 79.4,16.2 77.5,14.3 75.5,13.7 73.4,13.65')],[('Vatapi',75.68,15.92),('Kanchipuram',79.7,12.83),('Mamallapuram',80.19,12.62),('Madurai',78.12,9.92),('Talakad',77.03,12.19)])
view('Chola',78.88,12.05,13.7,'c. 1025 CE',[
('Chola dominion',0,'75.65,12.4 75.8,13.85 76.25,14.98 77.4,15.22 78.3,14.72 79.3,14.84 80.75,15.56 81.3,12 79.9,10.1 78.7,8.6 77.5,7.6 77.16,8.8 77.35,10 76.6,10.9 76.4,11.5'),
('Chola Lanka',0,'79.45,10.04 80.45,10.3 82,8.6 81.7,7.5 80.62,7.42 79.5,6.9'),
('Kerala campaigns',6,'74.5,12.48 75.7,12.24 76.82,11.52 77.38,10.22 77.24,8 76.55,8'),
('Vengi',3,'79.36,15.13 79.8,16.6 80.94,17.5 83.7,18.84 85.35,18.54 83.6,15.54 81.25,15.2'),
('Western Chalukyas',1,'72.25,21.12 77.3,21.28 80,19.66 80.55,17.5 79.3,15.2 78.2,14.95 77,15.4 75.74,14.38 74.15,14.17'),
('Rohana',2,'80.58,7.4 82.26,7.75 82,5.66 80.26,5.65 80.16,6.6')],[('Thanjavur',79.13,10.78),('Nagapattinam',79.84,10.77),('Madurai',78.12,9.92),('Kanchi',79.7,12.83),('Polonnaruwa',81,7.95),('Manyakheta',77.15,17.19)])

view('Khmer',102.12,16.2,18.4,'c. 1200 CE',[
('Khmer realm',0,'99.25,13.2 100.3,15.33 101.65,15.27 102.65,16.22 105.45,16.2 106.88,14.8 106.75,12.55 107.7,11 106.2,9 104.35,9.4 102.4,11.74 100.3,12.5'),
('Khmer reach',6,'98.72,12.15 99.15,16.2 100.16,17.5 102.34,16.75 105.74,17.39 106.4,16.35 106.9,13.72 104.4,11 100.3,11.45'),
('Pagan',1,'93.2,20.72 94.74,23.99 96.8,23.5 97.48,20.25 97.1,18.4 98.43,16.2 97.7,14.38 94,15.3 93.9,18.62'),
('Dai Viet',4,'103.4,21.33 105.1,22.64 108.6,21.73 108.8,19.25 107.4,17.05 106.33,17.02 104.91,18.55 104.77,20.07'),
('Cham lands',2,'106.45,16.97 107.9,16.9 110.4,14.51 109.7,10.8 108.62,10.54 107.78,11.52 108,13.69 107.6,15.62'),
('Hariphunchai',3,'98.36,19.05 99.42,19.33 100.18,18.15 99.61,17.35 98.47,17.64')],[('Angkor',103.87,13.43),('Phimai',102.49,15.22),('Lopburi',100.61,14.8),('Vijaya',109.1,13.88),('Thang Long',105.85,21.03),('Pagan',94.86,21.17),('Lamphun',99,18.58)])
view('Pala',86.5,24.35,18,'c. 850 CE',[
('Palas',0,'82.86,25.9 84.5,27.1 88.51,26.94 90.42,26.15 91.04,24.2 90.4,22.35 87.6,21.3 86.07,23.33 83.4,24.36'),
('Pratiharas',1,'72,29.81 80.17,29.6 83.37,27.01 82.31,24.34 78,23.25 76.5,22.31 73.21,22.4'),
('Kamarupa',2,'90.2,26.86 92.84,27.23 95.2,27.81 95,26.82 92.12,25.75 90.65,25.81'),
('Rashtrakutas',4,'73,20.9 77,21.53 80.45,20.62 80.4,17.32 78.72,15.12 74,14.67')],[('Nalanda',85.44,25.14),('Kannauj',79.92,27.05),('Paharpur',88.98,25.03),('Tamralipti',87.92,22.3)])
view('Java',111.63,-7.46,15.8,'c. 1365 CE',[
('Majapahit',0,'108.9,-6.4 111,-6.18 113.1,-6.7 114.56,-7.32 114.54,-9 111.6,-8.93 109,-8.32'),
('Sunda',1,'104.85,-6.13 106.2,-5.55 108.7,-5.68 109.1,-7.9 107,-8.29 105,-7.55'),
('Bali under Majapahit',6,'114.54,-8 115.79,-7.82 115.8,-8.85 114.57,-8.89')],[('Trowulan',112.38,-7.55),('Kediri',112.01,-7.81),('Tuban',112.06,-6.9)])
# Expanded route-map overlay with northern Sri Lanka included.
route=[]
for n in ['Chola_dominion','Chola_Lanka']:
 v=QgsVectorLayer(str(g/'periods'/('Chola_'+n+'.geojson')),n,'ogr');assert v.isValid()
 v.renderer().setSymbol(QgsFillSymbol.createSimple(dict(color='#bd421e',outline_color='#692d23',outline_width='0.4',outline_style='dash')))
 v.setOpacity(.78);route.append(v)
x,y,u,w,h=json.loads(P('grid.json').read_text())['M08-22']
ms=QgsMapSettings();ms.setOutputSize(QSize(w,h));ms.setDestinationCrs(p.crs());ms.setExtent(QgsRectangle(x-w*u/2,y-h*u/2,x+w*u/2,y+h*u/2));ms.setLayers(route);ms.setBackgroundColor(QColor('transparent'))
job=QgsMapRendererSequentialJob(ms);job.start();job.waitForFinished();assert job.renderedImage().save('periods/Expedition.png')
assert p.write(str(g/'Indosphere_Expanded.qgz'))
pp=QgsProject();assert pp.read(str(g/'Indosphere_Expanded.qgz'));assert all(v.isValid() for v in pp.mapLayers().values())
print('Validated',len(pp.mapLayers()),'layers')
pp.clear();p.clear();del job,ms,route,v,base,pp,p;app.exitQgis()

