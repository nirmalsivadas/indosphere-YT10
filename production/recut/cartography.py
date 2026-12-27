"""Type and projection for the five QGIS renders. Positions in a 1080 x 1404 map viewport."""
from prepare import *
import cv2 as cv, numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
meta={
'Pallava':('The Pallava realm','c. 650 CE    /    SOUTHERN INDIA','Kanchi was the capital. Vatapi was briefly occupied.',78.4,13.15,12,
[('CHALUKYAS',355,293),('VENGI',838,389),('WESTERN',344,654),('GANGAS',344,694),('PALLAVAS',560,826),('PANDYAS',548,1038),('LANKA',767,1180)],
[(192,445),(832,622),(873,754),(340,990),(222,808)]),
'Chola':('The Chola Empire','c. 1025 CE    /    RAJENDRA I','Hatching marks Kerala campaigns. Vengi was allied.',78.88,12.05,13.7,
[('WESTERN',324,250),('CHALUKYAS',324,295),('VENGI',772,340),('CHOLAS',465,551),('KERALA',220,809),('LANKA',858,920),('ROHANA',742,1168)],
[(358,752),(856,803),(403,936),(775,590),(887,1054),(468,402)]),
'Pala':('The Pala kingdom','c. 850 CE    /    DEVAPALA','Nalanda linked Bihar to Buddhist courts overseas.',86.5,24.35,18,
[('PRATIHARAS',212,593),('PALAS',585,666),('KAMARUPA',888,493),('RASHTRAKUTAS',199,1028),('Bay of Bengal',746,980)],
[(420,748),(180,462),(715,580),(748,830)]),
'Khmer':('Angkor and its rivals','c. 1200 CE    /    MAINLAND SOUTHEAST ASIA','Hatching shows wider Khmer influence.',102.12,16.2,18.4,
[('PAGAN',147,534),('DAI VIET',767,524),('KHMER REALM',593,957),('CHAMPA',944,730),('Gulf of Thailand',502,1102)],
[(568,877),(625,704),(307,835),(941,925),(804,328),(156,343),(350,490)]),
'Java':('Majapahit','c. 1365 CE    /    JAVA','Hatching marks Bali under Majapahit influence.',111.63,-7.46,15.8,
[('SUNDA',205,690),('MAJAPAHIT',578,776),('BALI',835,835),('Java Sea',556,460)],
[(732,623),(432,876),(420,580)])}
@lru_cache(maxsize=40)
def font(face,n):return ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',n)
def label(d,pos,s,n,face='georgiab',fill='#fff5d4',edge='#102c30',width=3):
 d.text(pos,s,anchor='mm',font=font(face,n),fill=fill,stroke_width=width,stroke_fill=edge)
@lru_cache(maxsize=5)
def tile(key):
 title,date,note,lon,lat,w,names,loc=meta[key]
 im=Image.open('production/geo/periods/'+key+'.png').convert('RGB').resize((1080,1404),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(im)
 sites=read('production/geo/periods/'+key+'_cities.geojson')['features']
 for v,xy in zip(sites,loc):
  a,b=v['geometry']['coordinates'];x=round(540+1080*(a-lon)/w);y=round(702-1080*(b-lat)/w)
  name=v['properties']['name']
  d.line([(x,y),xy],fill='#fff2bb',width=5)
  d.line([(x,y),xy],fill='#302315',width=2)
  for r,col in [(13,'#fff2bf'),(10,'#0f3034'),(6,'#cf5d2d')]:d.ellipse((x-r,y-r,x+r,y+r),fill=col)
 for v,xy in zip(sites,loc):label(d,xy,v['properties']['name'],35,'segoeuib','#fff9dc','#122a2d',3)
 for s,x,y in names:
  if s[1].islower():label(d,(x,y),s,38,'georgiai','#f9e6b6','#133841',2)
  else:label(d,(x,y),s,39 if s in ['CHOLAS','PALLAVAS','PALAS','KHMER REALM'] else 32,'georgiab','#2c1c10','#ffedc4',2)
 return cv.cvtColor(np.asarray(im),cv.COLOR_RGB2BGR)
@lru_cache(maxsize=5)
def plate(key):
 title,date,note,*_=meta[key]
 im=Image.new('RGB',(1080,1920),'#0b292d');d=ImageDraw.Draw(im)
 label(d,(540,97),date,31,'segoeuib','#e7bf76',width=0)
 label(d,(540,193),title,68,width=0)
 d.line((176,260,904,260),fill='#c7a76f',width=2)
 label(d,(540,1432),note,36,'georgiai',width=0)
 label(d,(540,1510),'APPROXIMATE EXTENTS     /     SELECTED CITIES',26,'segoeuib','#e7bf76',width=0)
 return cv.cvtColor(np.asarray(im),cv.COLOR_RGB2BGR)
j=np.arange(1404)
mask=np.repeat(np.minimum(np.clip((j-35)/185,0,1),np.clip((1318-j)/175,0,1))[:,None],1080,1).astype('f')
mask=mask*mask*(3-2*mask)
def political(key,u):
 z=1+.039*u
 a=cv.warpAffine(tile(key),np.array([[z,0,540*(1-z)],[0,z,702*(1-z)]],dtype='f'),(1080,1404),flags=cv.INTER_CUBIC)
 b=plate(key).copy();r=b[138:1542]
 cv.blendLinear(a,r,mask,1-mask,dst=r)
 return b
if __name__=='__main__':
 cv.imwrite('cache/atlas.jpg',np.hstack([cv.resize(political(k,.65),(295,524),interpolation=cv.INTER_AREA)for k in meta]),[cv.IMWRITE_JPEG_QUALITY,96])
