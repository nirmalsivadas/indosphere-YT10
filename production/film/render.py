"""Indosphere. Chola R6 camera + Tripartite atlas compositing workflow."""
from pathlib import Path as P
import os,sys,math,json,subprocess as sp,random
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
sys.path.insert(0,str(P(__file__).resolve().parents[1]/'geo'))
from scenes import *
os.chdir(root);cv.setNumThreads(2);G=P('production/geo/plates')
W,H=1080,1920
def rgb(h):return tuple(bytes.fromhex(h)[::-1])
ink='0c2730';cream='fff0cb';gold='f7c16a';red='a83721'
A=cv.LINE_AA
def clamp(x):return max(0,min(1,x))
def ease(x):x=clamp(x);return x*x*(3-2*x)
@lru_cache(400)
def label(txt,sz=40,fg=cream,face='georgiab',edge=ink,sw=0,mx=950):
 if any(c in txt for c in 'ạẠỆệỹỸơƠ'):face='cambriai' if face=='georgiai' else 'cambriab'
 while True:
  f=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',sz)
  l,t,r,b=f.getbbox(txt)
  if r-l<mx:break
  sz-=1
 im=Image.new('RGBA',(r-l+2*sw+6,b-t+2*sw+6))
 ImageDraw.Draw(im).text((3-l+sw,3-t+sw),txt,font=f,fill='#'+fg,stroke_width=sw,stroke_fill='#'+edge)
 return cv.cvtColor(np.array(im),cv.COLOR_RGBA2BGRA)
def paste(im,z,x,y,alpha=1):
 if alpha<=0:return
 h,w=z.shape[:2];x=int(round(x-w/2));y=int(round(y-h/2));x1=max(0,x);y1=max(0,y);x2=min(W,x+w);y2=min(H,y+h)
 if x2<=x1 or y2<=y1:return
 a=im[y1:y2,x1:x2];z=z[y1-y:y2-y,x1-x:x2-x]
 blend=z[:,:,3:]*np.float32(alpha/255)
 a[:]=(a+(z[:,:,:3].astype('f')-a)*blend).astype('uint8')
def text(im,t,x,y,*args,alpha=1):paste(im,label(t,*args),x,y,alpha)
def ln(im,a,b,c,wide=2):cv.line(im,tuple(map(round,a)),tuple(map(round,b)),rgb(c),wide,A)
def circle(im,p,r,c,w=-1):cv.circle(im,tuple(map(round,p)),round(r),rgb(c),w,A)
def poly(im,pts,c):cv.fillPoly(im,[np.int32(pts)],rgb(c),A)
def card(im,x,y,w,h):
 a=im[y:y+h,x:x+w];cv.addWeighted(a,.08,np.full_like(a,rgb(ink)),.92,0,a)
 cv.rectangle(im,(x+5,y+5),(x+w-6,y+h-6),rgb('dcb367'),2,A)
def compass(im,x,y):
 for i in range(8):
  a=i*math.pi/4;r=33 if i%2 else 49
  def pt(u,v):return (x+u*math.sin(a)+v*math.cos(a),y-u*math.cos(a)+v*math.sin(a))
  poly(im,[pt(0,0),pt(11,-8),pt(r,0)],cream);poly(im,[pt(0,0),pt(11,8),pt(r,0)],'ce9248')
 circle(im,(x,y),32,gold,1);circle(im,(x,y),6,ink)
def mark(im,p,k,phase):
 x,y=p;circle(im,p,21+6*math.sin(phase),cream,2);circle(im,p,18,ink);circle(im,p,15,gold)
 if k=='c':
  poly(im,[(x+math.cos(i*math.pi/5)*r,y+math.sin(i*math.pi/5)*r) for i,r in enumerate([13,6]*5)],ink)
 elif k=='p':circle(im,p,10,ink);circle(im,p,5,cream)
 elif k=='i':
  cv.rectangle(im,(x-7,y-10),(x+7,y+10),rgb('743324'),-1)
  for v in (-6,-1,4):ln(im,(x-4,y+v),(x+3,y+v),cream,1)
 elif k=='t':
  poly(im,[(x-11,y+8),(x-6,y),(x,y-13),(x+6,y),(x+11,y+8)],'622e22');ln(im,(x-9,y+4),(x+9,y+4),gold,2)
 else:circle(im,p,9,red)
def ship(im,p,v,war):
 x,y=p;d=1 if v>=0 else -1
 def hull(pts,c):poly(im,[(x+d*a,y+b) for a,b in pts],c)
 hull([(-31,0),(30,-5),(17,13),(-19,13)],ink)
 hull([(-25,3),(24,0),(16,9),(-17,9)],red if war else 'de9345')
 ln(im,(x,y),(x,y-44),ink,5);ln(im,(x,y),(x,y-45),cream,2)
 hull([(3,-41),(23,-11),(3,-7)],cream);hull([(-3,-37),(-22,-10),(-3,-6)],gold)
 ln(im,(x-18,y+15),(x+19,y+15),cream,2)
def distance_path(ps):
 p=np.array(ps,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 u=np.linspace(0,d[-1],max(20,int(d[-1]/3)))
 return np.column_stack([np.interp(u,d,v) for v in p.T])
colors=dict(trade='ffc35f',culture='7cf2c5',religion='d4aeff',script='ff9d98',wind='c8f7ff',claim='f5b675',raid='ff6144',migration='61e8ff',sphere='ffce63')
def route(im,kind,path,u,t):
 if u<=0:return
 p=path[:max(2,int(len(path)*min(1,u)))];c=colors[kind];x,y=map(round,p[-1])
 if kind in ('culture','religion','script'):
  for z in p[::6]:circle(im,z,6,ink);circle(im,z,4,c)
  for z in p[int(t*16)%34::34]:circle(im,z,5,cream)
 elif kind in ('trade','migration','sphere'):
  cv.polylines(im,[np.int32(p)],False,rgb(ink),9,A);cv.polylines(im,[np.int32(p)],False,rgb(c),4,A)
  if kind=='migration':
   for v in range(7+int(t*20)%35,len(p),35):cv.arrowedLine(im,tuple(np.int32(p[v-7])),tuple(np.int32(p[v])),rgb(c),4,A,tipLength=.55)
 elif kind=='wind':
  for v in range(9+int(t*22)%24,len(p),24):cv.arrowedLine(im,tuple(np.int32(p[v-8])),tuple(np.int32(p[v])),rgb(c),3,A,tipLength=.45)
 else:
  for v in range(0,len(p),9):
   z=np.int32(p[v:v+6]);cv.polylines(im,[z],False,rgb(ink),10,A);cv.polylines(im,[z],False,rgb(c),6,A)
 if u<1 and kind in ('trade','raid'):ship(im,(x,y),x-p[-min(8,len(p)),0],kind=='raid')
 if u<1 and kind not in ('trade','raid','wind'):circle(im,(x,y),11,ink);circle(im,(x,y),7,c)
 if u>=1 and kind=='raid':circle(im,(x,y),34+10*math.sin(t*7),'e94825',6)
def sprite(n,alt):
 k=types[n];s=alt.get(n,name(n))
 if k=='g':return label(s.upper(),40,'382716','georgiab',cream,4,385)
 if k=='w':return label(s,39,'154652','georgiai','fff5d9',4,335)
 if k=='k':return label(s.upper(),43,'752915','georgiab','fff0c5',5,385)
 return label(s,40,'16292b','georgiab','fff0ce',4,390)
def overlap(a,b,pad=10):return a[0]-pad<b[2] and b[0]-pad<a[2] and a[1]-pad<b[3] and b[1]-pad<a[3]
def arrange(points,sprites,cap,blocked):
 out={};box=blocked+[(x-25,y-25,x+25,y+25) for n,(x,y) in points.items() if types[n] not in 'gwk']
 for n,(x,y) in points.items():
  h,w=sprites[n].shape[:2];hw=w/2;hh=h/2
  choices=[]
  for dy in [0,-59,59,-116,116,-172,172,-225,225]:
   for dx in [0,hw+43,-hw-43,65,-65,130,-130]:
    cx=np.clip(x+dx,57+hw,1010-hw);cy=np.clip(y+dy,340+hh,cap-hh)
    b=(cx-hw,cy-hh,cx+hw,cy+hh)
    score=(cx-x)**2*.58+(cy-y)**2+1e6*sum(overlap(b,o,17) for o in box)
    choices.append((score,cx,cy,b))
  score,cx,cy,b=min(choices)
  if score>9e5:print('layout check',n,score,flush=True)
  box.append(b);out[n]=(cx,cy)
 return out
def grade(im,w):
 # Stipple, shore halo, meridians, worn edges
 rng=np.random.default_rng(143);b,g,r=cv.split(im)
 sea=np.uint8((r<58)&(b>65))*255
 sh=cv.GaussianBlur(cv.resize(sea,(405,710)),(0,0),6)
 shallow=cv.subtract(sea,cv.resize(sh,(1620,2840)))
 if w<2:im=cv.resize(cv.GaussianBlur(cv.resize(im,(405,710)),(0,0),4 if w<1 else 2.5),(1620,2840),interpolation=cv.INTER_CUBIC)
 grain=rng.normal(0,4,sea.shape).astype('f')+cv.resize(rng.normal(0,2,(355,202)).astype('f'),(1620,2840),interpolation=cv.INTER_CUBIC)
 for j in range(3):im[:,:,j]=np.clip(im[:,:,j]+grain+shallow*(.43,.44,.29)[j],0,255).astype('uint8')
 return im
class Shot:
 def __init__(self,s):
  self.s=s;self.id=s['id'];self.spec=s['special'];self.c=s['cue']
  x,y,w=s['cam'];self.centre=np.array([x,y]);self.scale=np.array([1080/w,-1080/w]);self.length=s['end']-s['start']
  im=grade(cv.imread(str(G/(self.id+'.png'))),w)
  pitch=next(t for t in [.05,.1,.2,.5,1,2,5,10,15,20] if t>w/6)
  u=w/1350
  a=im.copy()
  for i in range(-9,10):
   xx=round(810+(round(x/pitch)*pitch-x+i*pitch)/u);yy=round(1420-(round(y/pitch)*pitch-y+i*pitch)/u)
   ln(a,(xx,0),(xx,2840),cream,2);ln(a,(0,yy),(1620,yy),cream,2)
  cv.addWeighted(im,.84,a,.16,0,im)
  self.im=im;self.zones=[]
  for z in s['zones']+({'water':['baray','canals','walls'],'kulen':['Angkor']}.get(self.spec,[])):
   pic=cv.imread(str(G/(self.id+'_'+z+'.png')),-1)
   left,top,bw,bh=cv.boundingRect(pic[:,:,3]);mask=pic[top:top+bh,left:left+bw,3:].astype('f')/255
   rect=np.s_[top:top+bh,left:left+bw];a=im[rect]
   final=(a+(pic[rect][:,:,:3].astype('f')-a)*mask).astype('uint8')
   self.zones.append((z,rect,final,mask))
  self.anchor=np.array([540,800 if self.spec!='script' else 712])
  self.paths=[(n,R[n][0],distance_path((np.array(R[n][1])-self.centre)*self.scale)) for n in s['routes']]
  self.pts={n:(np.array(sites[n])-self.centre)*self.scale for n in s['labels']}
  alt={}
  if self.c==58:alt['Brunei']='North Borneo'
  if self.c==62:alt['Brunei']='North Borneo'
  if self.c==54:alt['Makassar']='Sulawesi'
  if self.spec=='epics':alt=dict(Ava='Rama Yagan',Vientiane='Phra Lak Phra Lam',Bangkok='Ramakien',Phnom_Penh='Reamker')
  if self.c==21:alt['Tamralipti']='Bengal'
  if self.spec=='stage':alt=dict(Yogyakarta='Wayang kulit',Bangkok='Khon',Angkor='Sbek Thom')
  if self.c==54:alt['Kediri']='Kediri region'
  if self.c==55:alt['Kedah']='Kadaram · Kedah'
  if self.c==27:alt['Pegu']='Pegu region'
  if self.c==78:alt=dict(Rangoon='Rangoon · Burma',Penang='Penang · Malaya')
  self.lab={n:sprite(n,alt) for n in self.pts}
  self.midpoints={n:tuple(p+self.anchor) for n,p in self.pts.items()}
  self.loc=arrange(self.midpoints,self.lab,1030 if self.spec=='script' else 1300,[(770,1035,1015,1310)] if self.spec in ('water','java','laguna','kutai') else [])
  self.inset=None
  if self.spec in ('water','java','laguna','kutai'):
   atlas=cv.imread(str(G/'M01-01.png'))
   z=cv.resize(atlas[880:1830,300:1460],(224,184),interpolation=cv.INTER_AREA)
   px=int((510+(x-99)*22.5)*224/1160);py=int((540-(y-9)*22.5)*184/950)
   circle(z,(px,py),11,cream);circle(z,(px,py),7,'b23421')
   self.inset=z
  grad=np.interp(np.arange(H),[0,130,230,330,420,1200,1320,1420,1530,1920],[1,.98,.87,.24,0,0,.32,.96,1,1])
  self.fade=[(q,cv.merge([np.tile(np.float32(1-grad[q,None]),(1,W))]*3),np.uint8((grad[q,None,None]*np.array(rgb(ink)))).repeat(W,axis=1)) for q in (slice(0,420),slice(1200,H))]
 def frame(self,f):
  u=f/self.length;t=max(0,f)/30;sec=t+self.s['start']/30;spec=self.spec
  v=ease(u)*.45+.55*u;dr=(v-.5)*(-1 if self.c in (4,24,43,54,81) else 1)
  zoom=1+.083*dr;offset=self.anchor+np.array([28*dr,-39*dr]);im=self.im
  if self.zones:
   im=im.copy()
   for j,(z,region,a,mask) in enumerate(self.zones):
    amount=ease((t-.22*j)/.83)
    if spec=='sources':amount=ease((t-1.55*j)/.6)*(1-.7*ease((t-1.55*j-1.45)/.6))
    if spec=='kulen':amount=ease((t-3.16)/2)*.63 if z=='Angkor' else 1-ease((t-3.15)/2)
    if z=='Demak':amount=ease((t-1.14)/.7)
    if z=='walls':amount=ease((t-1.13)/.77)
    if z=='Claims':amount=ease((t-1)/.98)
    if amount>0:
     b=im[region];mix=cv.addWeighted(b,1-amount,a,amount,0);cv.copyTo(mix,np.uint8(mask[:,:,0]>0),b)
  scale=zoom*.8;mat=np.float32([[scale,0,offset[0]-810*scale],[0,scale,offset[1]-1420*scale]])
  o=cv.warpAffine(im,mat,(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  if spec=='water':
   for i in range(8):
    for j in range(4):
     x=round((i*21-314)*zoom+offset[0]);y=round((j*28+95)*zoom+offset[1])
     cv.rectangle(o,(x,y),(x+18,y+24),rgb('9a884f'),1,A)
  for j,(key,kind,ps) in enumerate(self.paths):
   prog=(u-.037-.105*j)/.64
   if key=='raid2':prog=(u-.42)/.41
   if key=='west':prog=(u-.47)/.46
   if key=='temple':prog=(u-.37)/.3
   if key=='raid':prog=(u-.04)/.55
   if key=='wind1':prog=1 if .06<u<.5 else 0
   if key=='wind2':prog=1 if u>.5 else 0
   if spec=='islam':prog=(u-j*.214)/.46
   if spec=='sources':prog=(u-.47)/.4
   if spec=='stage':prog=u/.81
   route(o,kind,ps*zoom+offset,prog,t)
  for j,(n,pt) in enumerate(self.pts.items()):
   delay=.045*j
   if spec=='islam':delay=dict(Pasai=0,Aceh=1.5,Malacca=.55,Demak=1.25,Brunei=1.16,Makassar=2.02)[n]
   if spec=='water' and n in ('Angkor_Thom','Bayon'):delay=2.2
   if spec=='java' and n=='Prambanan':delay=2.25
   if spec=='sources':delay=dict(Nagapattinam=1.35,Nalanda=2.88,Tamralipti=2.95).get(n,0)
   if t<delay:continue
   p=np.rint(pt*zoom+offset).astype(int);x,y=p;cx,cy=self.loc[n]+(p-self.midpoints[n])*.48
   k=types[n];h,w=self.lab[n].shape[:2]
   if k not in 'gwk':
    end=(np.clip(x,cx-w/2+8,cx+w/2-8),np.clip(y,cy-h/2+6,cy+h/2-6))
    if math.dist(end,p)>26:ln(o,p,end,cream,5);ln(o,p,end,ink,2)
    if not (spec=='water' and n=='Angkor_Thom'):mark(o,p,k,t*3+j)
   paste(o,self.lab[n],cx,cy,ease((t-delay+.14)/.27))
  for reg,a,b in self.fade:
   cv.add(cv.multiply(o[reg],a,dtype=cv.CV_8U),b,o[reg])
  if self.inset is not None:
   card(o,766,1052,248,216);o[1068:1252,778:1002]=self.inset
  if spec=='script':
   card(o,65,1051,950,261)
   text(o,'Brahmi-derived traditions',540,1099,39,cream)
   ln(o,(540,1127),(540,1152),gold);ln(o,(235,1152),(845,1152),gold)
   for i,pair in enumerate([('Khmer','Cham'),('Mon','Later Burmese'),('Old Malay','Kawi')]):
    x=235+i*305;ln(o,(x,1152),(x,1174),gold)
    for b,val in enumerate(pair):text(o,val,x,1203+50*b,33,gold if not b else cream,'segoeuib',ink,0,285,alpha=ease((t-1-i*.62)/.52))
  s=self.s;title=s['title'];date=s['date'];note=s['note']
  if spec=='java' and sec>=110.23:date='9TH – 10TH CENTURIES';title='Prambanan';note='Hindu Mataram  ·  Shiva, Vishnu and Brahma'
  if spec=='water':
   date='12TH CENTURY  /  SURYAVARMAN II' if t<2.6 else 'c. 1200  /  JAYAVARMAN VII'
   if t>=2.6:title='Angkor Thom and Bayon'
  if spec=='wind':note='Southwest monsoon  ·  Summer' if u<.5 else 'Northeast monsoon  ·  Winter'
  if spec=='kulen' and t>4.9:note='The royal centre expanded around Angkor';date='9TH – 12TH CENTURIES'
  if spec=='islam' and t>1.9:note='Makassar followed in the early 1600s'
  if spec=='epics':date='REGIONAL VERSIONS  /  THROUGH THE 18TH CENTURY';note='Myanmar  ·  Laos  ·  Thailand  ·  Cambodia'
  if spec=='stage':note='Java  ·  Thailand  ·  Cambodia'
  if spec=='maj' and t<1.38:note='East Java  ·  The Brantas valley'
  if spec=='sources':note=['Pallava writing traditions  ·  4th–8th c.','Chola maritime links  ·  10th–11th c.','Pala Buddhist learning  ·  8th–12th c.'][0 if t<1.56 else 1 if t<3.2 else 2]
  text(o,date,540,96,32,gold,'segoeuib',ink,0,910)
  text(o,title,540,195,92 if spec=='open' else 73,cream,'georgiab',ink,2,944)
  for d in (-1,1):ln(o,(540+20*d,272),(540+340*d,272),gold,2)
  poly(o,[(530,272),(540,262),(550,272),(540,282)],gold)
  text(o,note,540,1435,40,cream,'georgiai',ink,1,938)
  key={0:'TRADE BY SEA',4:'MERCHANT ROUTES',7:'TRADE AND WIND',10:'TRADE BY SEA',12:'WRITING TRADITIONS',16:'INSCRIPTION SITE',19:'EARLY CENTRES',21:'SOURCE REGIONS',24:'MONASTIC LINKS',25:'CITY NETWORK',27:'ROYAL CORE',29:'REGIONAL CENTRES',30:'KHMER HEARTLAND',34:'URBAN PLAN',37:'REGIONAL CENTRES',40:'EPIC TRADITIONS',43:'INSCRIPTIONS',46:'MARITIME SPHERE',49:'MONASTIC GRANT',52:'TEMPLE SITES',54:'CORE AND CLAIMS',55:'RAID  /  COURSE UNCERTAIN',58:'SEA LANES',59:'DISCOVERY AREA',62:'WRITING AND TRADE',64:'MONASTIC LINKS',66:'ROYAL CENTRES',68:'PERFORMING ARTS',72:'COMMERCIAL LINKS',73:'RELIGIOUS CENTRES',74:'CULTURAL LINKS',75:'EPIC TRADITIONS',78:'MIGRATION',81:'LIVING TRADITIONS'}[self.c]
  ln(o,(86,1499),(994,1499),'596756',2)
  text(o,'MAP  %02d'%s['map'],165,1544,27,gold,'segoeuib')
  text(o,key,602,1544,28,'c5dacf','segoeuib',ink,0,590)
  if self.paths:
   col=colors[self.paths[0][1]]
   for i in range(5):circle(o,(281+11*i,1544),4,col)
  else:mark(o,(295,1544),'i' if self.c in (16,59) else 't' if self.c in (52,34) else 'c',t)
  compass(o,949,1544)
  ln(o,(86,1780),(994,1780),'476264',2);ln(o,(86,1780),(86+908*sec/178.5,1780),gold,4)
  return o
def render(i):
 cv.setNumThreads(1);s=S[i];shot=Shot(s);key=s['id']
 f=P('cache/'+key+'.mp4')
 proc=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16',str(f)],stdin=sp.PIPE)
 nxt=Shot(S[i+1]) if i+1<len(S) else None
 for j in range(shot.length):
  im=shot.frame(j)
  if nxt and j>=shot.length-11:
   k=j-shot.length+11;v=ease((k+1)/12)
   im=cv.addWeighted(im,1-v,nxt.frame(k-11),v,0)
  if not nxt and j>shot.length-17:im=cv.convertScaleAbs(im,alpha=ease((shot.length-j)/17))
  proc.stdin.write(memoryview(im))
 proc.stdin.close();assert proc.wait()==0;print('encoded',key,flush=True)
if __name__=='__main__':
 if 'proof' in sys.argv:
  for i,s in enumerate(S):
   z=Shot(s);im=z.frame(int(z.length*.73))
   cv.imwrite('cache/'+s['id']+'.jpg',cv.resize(im,(360,640),interpolation=cv.INTER_AREA))
   print(s['id'],flush=True)
 else:
  from concurrent.futures import ProcessPoolExecutor
  with ProcessPoolExecutor(3) as pool:list(pool.map(render,[int(n) for n in sys.argv[1:]] or range(len(S))))
