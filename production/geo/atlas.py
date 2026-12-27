"""PyQGIS atlas. Adapted from Arab-Indian Wars atlas.py and Chola R6."""
import sys,os,json
from pathlib import Path as P
from qgis.core import *
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor
g=P(__file__).resolve().parent;sys.path.insert(0,str(g));os.chdir(g)
from scenes import *
def dump(path,x):P(path).write_text(json.dumps(x,ensure_ascii=False),'utf8')
def feature(geom,**props):return dict(type='Feature',geometry=json.loads(geom.asJson(7)),properties=props)
def line(points):return QgsGeometry.fromPolylineXY([QgsPointXY(*a) for a in points])
def point(x,y):return QgsGeometry.fromPointXY(QgsPointXY(x,y))
def geo(n,items):
 f=g/(n+'.geojson');dump(f,dict(type='FeatureCollection',features=items));return str(f)
def shape(s):
 ps=[QgsPointXY(*map(float,a.split(','))) for a in s.split()]
 return QgsGeometry.fromPolygonXY([ps+[ps[0]]]).makeValid()
def main():
 p=QgsProject();crs=QgsCoordinateReferenceSystem('EPSG:4326');p.setCrs(crs)
 def add(path,n,symbol,vis=True,group=None):
  v=QgsVectorLayer(path,n,'ogr');assert v.isValid(),n
  v.renderer().setSymbol(symbol)
  p.addMapLayer(v,False);(group or p.layerTreeRoot()).insertLayer(0,v).setItemVisibilityChecked(vis)
  return v
 def fill(c,edge='no',width='.3',stroke='#51372c',style='solid'):
  return QgsFillSymbol.createSimple(dict(color=c,outline_color=stroke,outline_style=edge,outline_width=width,style=style))
 def stroke(c,w,style='solid'):return QgsLineSymbol.createSimple(dict(line_color=c,line_width=str(w),line_style=style))
 relief=QgsRasterLayer(str(g/'relief.tif'),'Natural Earth · engraved relief');assert relief.isValid();p.addMapLayer(relief)
 oc=QgsVectorLayer(str(g/'source/ne_10m_ocean.shp'),'Ocean','ogr')
 box=QgsRectangle(59,-32,145,54);extent=QgsGeometry.fromRect(box)
 sea=next(oc.getFeatures()).geometry().intersection(extent);assert not sea.isEmpty()
 ocean=add(geo('ocean',[feature(sea,source='Natural Earth 10m')]),'Indian and Pacific oceans',fill('#205461','solid','0.5','#f9dea1'))
 water=QgsVectorLayer(str(g/'source/ne_10m_rivers_lake_centerlines.shp'),'water','ogr')
 streams=[]
 for f in water.getFeatures(QgsFeatureRequest().setFilterRect(box)):
  if int(f['scalerank'] or 10)<=7 or str(f['name']) in ('Mekong','Irrawaddy','Mahakam','Chao Phraya'):
   streams.append(feature(f.geometry(),river=str(f['name'])))
 river=add(geo('rivers',streams),'Rivers',stroke('#428392',.26));river.setOpacity(.8)
 lake=shape('103.55,13.15 103.72,13.22 103.94,13.12 104.18,12.95 104.32,12.68 104.53,12.48 104.47,12.43 104.20,12.53 103.89,12.77 103.61,12.89').smooth(2,.2)
 sap=add(geo('Tonle_Sap',[feature(lake,seasonal=True)]),'Tonle Sap · seasonal outline',fill('#387887'))
 country=QgsVectorLayer('C:/Program Files/QGIS 3.44.16/apps/qgis-ltr/resources/data/world_map.gpkg|layername=countries','modern','ogr')
 modern=[]
 if country.isValid():
  tr=QgsCoordinateTransform(country.crs(),crs,p.transformContext())
  for f in country.getFeatures():
   cg=f.geometry();cg.transform(tr)
   if not cg.intersects(QgsRectangle(67,-13,130,33)):continue
   b=cg.intersection(extent)
   if not b.isEmpty():modern.append(feature(b,period='present'))
 assert modern
 borders=add(geo('present',modern),'Present-day context only',fill('0,0,0,0','dot','.5','#493625'),False)
 borders.setOpacity(.52)
 # Schematic urban plan for the metropolitan inset
 works=[]
 for n,x,y,w,h in [('West Baray',103.794,13.432,.073,.019),('East Baray',103.916,13.443,.067,.017),('Srah Srang',103.904,13.43,.007,.0034),('North Baray',103.89,13.464,.031,.008)]:
  works.append(feature(QgsGeometry.fromRect(QgsRectangle(x-w/2,y-h/2,x+w/2,y+h/2)),name=n))
 bar=add(geo('reservoirs',works),'Angkor · reservoirs',fill('#367681','solid','.4','#18474c'),False)
 canals=add(geo('canals',[feature(line(a),type='indicative channel') for a in [[(103.90,13.51),(103.88,13.466),(103.874,13.441),(103.875,13.41),(103.855,13.35),(103.83,13.28)],[(103.751,13.43),(103.75,13.401),(103.87,13.398),(103.951,13.40)],[(103.91,13.44),(103.91,13.4),(103.91,13.35)]]]),'Angkor · schematic canals',stroke('#287389',.85),False)
 urban=add(geo('enclosures',[feature(QgsGeometry.fromRect(QgsRectangle(x-w,y-h,x+w,y+h)),name=n) for n,x,y,w,h in [('Angkor Thom',103.859,13.447,.014,.014),('Angkor Wat',103.866,13.412,.0075,.0063)]]),'Temple and city enclosures',fill('#bb7341','solid','1','#70431c'),False)
 forms={
 'Gupta':('754793','source','78,27 81,28 87,26 87,24.2 82,23.8 79,25'),
 'Pallavas':('ac4d28','source','78.1,14 80.8,14.3 80.4,11.4 78.5,11.6 78,12.7'),
 'Cholas':('c34b28','core','77.3,12.9 78.1,14 80.55,13.9 80.7,9.3 78.3,8.2 77.5,8.4 77.1,11'),
 'Palas':('267160','source','83,25.9 87,27 90.5,26 91,23.4 88,22 85,23 83,24'),
 'Kutai':('b96628','cluster','115.95,.55 116.7,.64 117.8,-.57 117.7,-1.15 116,-.63'),
 'Tarumanagara':('9f402e','cluster','105.75,-5.8 108.5,-5.8 108,-7.05 106.6,-7.22 105.6,-6.7'),
 'Funan':('b45526','cluster','104.2,11.8 105,12.3 106.2,11.9 106.8,10.9 106.7,9.4 105,9.1 104.25,10.1'),
 'Champa':('685394','cluster','107.5,17.1 109.5,16 110,12 109.3,11.35 108.65,11.52 108.4,13.6 107.68,15 107.12,16.27'),
 'Pyu':('207469','cluster','94.5,22.45 95.88,23.3 96.5,22 95.91,20 95.55,18.46 94.9,18.45 94.7,20.5'),
 'Pagan':('b55326','core','94,22.7 96,23.5 96.5,22.1 96.1,19 95.5,18.45 94.75,18.6 94.16,20.4'),
 'Chenla':('ae5737','cluster','104,13.58 105.4,14.9 106.17,14.45 106.32,12.7 105,12 104.22,12.65'),
 'Dvaravati':('247660','cluster','99.2,15.4 100.6,16 101.6,14.85 101,13.2 100.08,12.83 99.21,13.5'),
 'Kulen':('aa5230','cluster','103.56,13.39 103.79,13.63 104.15,13.71 104.33,13.55 104.14,13.26 103.72,13.22'),
 'Angkor':('ac572a','core','103.15,13.43 103.55,14.32 104.72,14.1 105.6,13.29 105,12.2 104.1,12.17 103,12.58'),
 'Dai_Viet':('1a796d','core','104,21.7 105.3,22.4 107.45,21.7 107.5,20.65 106.05,18.02 105.35,18.76 104.83,20.49'),
 'Straits':('dea446','sphere','99,6.6 100.5,6.5 100.1,5 102,3 104.4,1.5 106,1.6 107,-2 106.3,-4 104,-3 103.7,.2 98,4.7'),
 'Mataram':('347f71','core','110.11,-7.49 110.32,-7.32 110.64,-7.56 110.62,-7.9 110.23,-7.93 110.07,-7.68'),
 'Majapahit':('b44e24','core','111.2,-7.1 112,-6.75 113.4,-7.6 113.1,-8.15 111.8,-8.25 111.17,-7.86'),
 'Claims':('9e522a','claim','114.36,-8.34 115.06,-7.92 115.62,-8.18 115.74,-8.54 115.07,-8.83'),
 'Sukhothai':('8d4032','core','98.85,17.7 100.5,17.7 100.66,16.58 99.65,16.2 98.98,16.74'),
 'Lan_Xang':('6e5597','cluster','101.6,20.64 102.74,20.9 103.8,19.48 103.21,18.22 104.5,16.55 103.5,16.4 101.8,17.9'),
 'Ayutthaya':('277969','core','99.54,15.95 100.85,15.88 101.45,14 100.68,13.27 99.64,13.54'),
 'Ava':('a6582b','core','94.5,22.8 96.22,23 96.67,21.36 95.81,20.2 94.65,20.69'),
 'Demak':('287955','core','110.2,-6.64 111.23,-6.56 111.5,-7.15 110.19,-7.19')}
 zones={};grp=p.layerTreeRoot().insertGroup(0,'Selected cores and spheres · enable by date')
 for n,(c,k,coords) in forms.items():
  h=shape(coords).smooth(2,.17).difference(sea).difference(lake).makeValid();assert not h.isEmpty() and h.isGeosValid(),n
  periods=' / '.join(s['date'] for s in S if n in s['zones'])
  layer=add(geo(n,[feature(h,name=n,kind=k,period=periods or '12th century',precision='generalised, not surveyed')]),n+' · '+k,fill('#'+c,'solid' if k=='core' else 'dash','.92','#'+c,'b_diagonal' if k=='claim' else 'solid'),False,grp)
  layer.setOpacity(dict(core=.71,cluster=.38,claim=1,source=.47,sphere=.32)[k]);zones[n]=layer
 grp=p.layerTreeRoot().insertGroup(0,'Connections · paths are indicative')
 colors=dict(trade='#e39b29',raid='#bf3117',religion='#825bbb',script='#ad4388',culture='#1c887b',migration='#168aaa',sphere='#e0a126',claim='#a43f1d',wind='#218ba2')
 for k,c in colors.items():
  add(geo(k+'_routes',[feature(line(a),key=n,kind=k,shots=', '.join(s['id'] for s in S if n in s['routes'])) for n,(kind,a) in R.items() if k==kind]),k,stroke(c,.88,'dash' if k in ('claim','raid') else 'dot' if k in ('culture','religion','script') else 'solid'),k=='trade',grp)
 z=add(geo('sites',[feature(point(*v),name=name(n),key=n,kind=types[n]) for n,v in sites.items()]),'Cities, sites and regions',QgsMarkerSymbol.createSimple({'name':'circle','color':'#a84920','size':'2.2'}))
 lab=QgsPalLayerSettings();lab.fieldName='name';fmt=QgsTextFormat();fmt.setSize(10);buf=QgsTextBufferSettings();buf.setEnabled(True);buf.setSize(.8);buf.setColor(QColor('#fff3d3'));fmt.setBuffer(buf);lab.setFormat(fmt);z.setLabeling(QgsVectorLayerSimpleLabeling(lab));z.setLabelsEnabled(True)
 grid={}
 for s in S:
  x,y,w=s['cam'];u=w/1350;W,H=1620,2840;rect=QgsRectangle(x-W*u/2,y-H*u/2,x+W*u/2,y+H*u/2)
  key=s['id'];b=QgsBookmark();b.setName(key+' '+s['title']);b.setExtent(QgsReferencedRectangle(rect,crs));p.bookmarkManager().addBookmark(b)
  grid[key]=[x,y,u,W,H]
  ms=QgsMapSettings();ms.setOutputSize(QSize(W,H));ms.setDestinationCrs(crs);ms.setExtent(rect);ms.setFlag(QgsMapSettings.Antialiasing,True)
  def render(tag,layers,clear=False):
   dest=g/'plates'/(key+tag+'.png')
   if dest.exists() and '--refresh' not in sys.argv:return
   ms.setBackgroundColor(QColor('transparent' if clear else '#205461'));ms.setLayers(layers)
   task=QgsMapRendererSequentialJob(ms);task.start();task.waitForFinished()
   assert not task.errors() and task.renderedImage().save(str(dest)),str(task.errors())
  base=([borders] if s['special']=='modern' and s['cue']!=78 else [])+[sap,river,ocean,relief]
  render('',base)
  for n in s['zones']+(['Angkor'] if s['cue']==30 else []):render('_'+n,[zones[n]],True)
  if s['special']=='water':
   for n,v in [('canals',canals),('baray',bar),('walls',urban)]:render('_'+n,[v],True)
  print(key,flush=True)
 dump('grid.json',grid);dump('domains.json',forms)
 p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(QgsRectangle(70,-12,131,30),crs))
 assert p.write(str(g/'Indosphere.qgz'))
 pp=QgsProject();assert pp.read(str(g/'Indosphere.qgz'));assert all(v.isValid() for v in pp.mapLayers().values())
 print('Valid layers',len(pp.mapLayers()),flush=True)
if __name__=='__main__':
 app=QgsApplication([],False);app.initQgis();main();app.exitQgis()
