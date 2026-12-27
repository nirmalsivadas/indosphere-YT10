"""Indosphere Step 2 compositor. All time ranges are 30 fps, half open."""
from prepare import *
import cv2 as cv,numpy as np,math
from functools import lru_cache
from collections import deque
cv.setNumThreads(5)
T=read(edit/'Indosphere_Edit.json');cuts=T['illustrations']
W,H=T['size']
def ease(t):
 x=max(0,min(1,t));return x*x*(3-2*x)
def ramp(f,r):return ease((f+.5-r[0])/(r[1]-r[0]))
def opacity(f,c):return ramp(f,c['fade_in'])-ramp(f,c['fade_out'])
def mix(a,b,t):return cv.addWeighted(a,1-t,b,t,0)
def schedule(f):return [(i,opacity(f,c)) for i,c in enumerate(cuts) if c['fade_in'][0]<=f<c['fade_out'][1]]
# Spatial units for matte paths are 1/5 of a screen pixel coordinate.
# Separate rigid planes, with a narrow feathered overlap on the boundary.
boat={1:[88,101,113,98,113,76,133,63,134,45,137,44,138,55,160,40,145,94,149,110,143,127,105,130],
10:[11,181,23,147,46,145,62,133,68,74,68,43,149,81,132,136,137,145,157,135,135,184,119,198,59,198,24,192]}
lamps={4:(174,252),5:(196,296),9:(163,277),11:(21,267),17:(116,49)}
water={20:(168,132,196,146),1:(98,135,149,173),2:(174,121,216,162),10:(64,203,110,225),14:(147,210,216,305)}
def layer(src,path):
 h,w=src.shape[:2];m=np.zeros((h,w),np.uint8)
 cv.fillPoly(m,[np.rint(np.array(path).reshape(-1,2)*[w/216,h/384]).astype('i')],255)
 x,y,b,d=cv.boundingRect(m);x0=max(0,x-45);y0=max(0,y-45);x1=min(w,x+b+45);y1=min(h,y+d+45)
 s=np.s_[y0:y1,x0:x1];m=m[s]
 rim=cv.subtract(cv.dilate(m,np.ones((5,5),np.uint8)),cv.erode(m,np.ones((27,27),np.uint8)))
 p=src[s].copy()
 # Clean only the narrow hidden edge of the background, retaining the original foreground.
 src[s]=cv.inpaint(src[s],rim,4,cv.INPAINT_TELEA)
 alpha=cv.GaussianBlur(m,(0,0),3.4).astype('f')/255
 return x0,y0,p,alpha
def over(frame,plane,M,dx,dy):
 x,y,p,a=plane;h,w=a.shape;z=M[0,0]
 X=x*z+M[0,2]+dx;Y=y*z+M[1,2]+dy
 x0,y0=max(0,int(X)),max(0,int(Y));x1,y1=min(W,int(X+z*w)),min(H,int(Y+z*h))
 A=np.array([[z,0,X-x0],[0,z,Y-y0]],'f')
 r=frame[y0:y1,x0:x1];sz=(x1-x0,y1-y0)
 q=cv.warpAffine(p,A,sz,flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 m=cv.warpAffine(a,A,sz,borderMode=cv.BORDER_REPLICATE)
 cv.blendLinear(q,r,m,1.-m,dst=r)
@lru_cache(maxsize=2)
def load(i):
 c=cuts[i];n=c['id'];src=cv.imread(c['file'])
 assert list(src.shape[:2][::-1])==c["pixels"]
 fg=layer(src,c['matte']+[216,384,0,384])
 ship=layer(src,boat[n]) if n in boat else None
 rng=np.random.default_rng(1700+n)
 return src,fg,ship,rng.random((32,5))
yy=np.arange(590,dtype='f')/590
grad=np.clip((yy-.04)*1.62,0,1);grad=grad**2*(3-2*grad)
shade=np.repeat((.86*grad)[:,None],W,1)
ink=np.full((590,W,3),(36,40,11),np.uint8)
grid=np.arange(-130,131,dtype='f')/65
bloom=np.exp(-.5*(grid[:,None]**2+grid[None,:]**2))
def art(i,f):
 c=cuts[i];n=c['id'];base,fg,ship,dust=load(i)
 start=c['fade_in'][0];end=c['fade_out'][1]
 t=(f-start)/(end-start);sec=(f-start)/30;u=.57*t+.43*ease(t);v=u-.5
 z=(c['zoom'][0]*(1-u)+c['zoom'][1]*u)*H/base.shape[0]
 X=(W-base.shape[1]*z)*.5+v*c['travel'][0];Y=(H-base.shape[0]*z)*.5+v*c['travel'][1]
 M=np.array([[z,0,X],[0,z,Y]],'f')
 im=cv.warpAffine(base,M,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
 if ship:over(im,ship,M,7*v,1.45*math.sin(sec*2.2))
 over(im,fg,M,c['depth'][0]*v,c['depth'][1]*v)
 def point(x,y):return int(X+x*z*base.shape[1]/216),int(Y+y*z*base.shape[0]/384)
 if n in lamps:
  x,y=point(*lamps[n]);x0=max(0,x-130);x1=min(W,x+131);y0=max(0,y-130);y1=min(H,y+131)
  m=bloom[y0-y+130:y1-y+130,x0-x+130:x1-x+130]*(.68+.18*math.sin(sec*7)+.12*math.sin(sec*13))
  r=im[y0:y1,x0:x1];cv.add(r,np.uint8(m[:,:,None]*[2,15,29]),dst=r)
 if n in water:
  x,y,b,d=water[n]
  for j,(a,h,s,p,k) in enumerate(dust):
   x0,y0=point(x+(b-x)*a+math.sin(sec*1.8+s*7)*1.7,y+(d-y)*h)
   length=int(5+12*k);opacity=.16*(.5+.5*math.sin(4*sec+p*6))
   if 1<x0<W-length and 1<y0<H-2:
    r=im[y0:y0+2,x0:x0+length];cv.addWeighted(r,1-opacity,np.full_like(r,(179,223,251)),opacity,0,dst=r)
 else:
  for a,h,s,p,k in dust:
   x0=int(a*W+sec*(8+k*8));y0=int(h*1450-sec*(5+8*s))
   if 4<x0<W-4 and 4<y0<1450:
    r=im[y0-4:y0+4,x0-4:x0+4];b=r.copy()
    cv.circle(b,(4,4),1+int(1.4*k),(149,211,251),-1,cv.LINE_AA)
    r[:]=mix(r,b,.085+.08*math.sin(sec*1.8+6.28*p))
 cv.blendLinear(ink,im[-590:],shade,1-shade,dst=im[-590:])
 return im
from cartography import political
def political_base(f,base):
 # Under each full-width artwork, finish the switch to the next map before it emerges.
 active=T['political_maps']
 for j,(name,l,r) in enumerate(active):
  if l-18<=f<r+18:
   pl=political(name,ease((f-l+18)/(r-l+36)))
   if j+1<len(active) and active[j+1][1]==r and f>=r-18:
    pl=mix(pl,political(active[j+1][0],ease((f-r+18)/(active[j+1][2]-r+36))),ramp(f,[r-18,r+18]))
    return pl
   if name=='Java':return mix(base,pl,ramp(f,[l-16,l+16])*(1-ramp(f,[r-16,r+16])))
   if name in ('Pala','Khmer') and f>=r-18:return mix(pl,base,ramp(f,[r-18,r+18]))
   return pl
 return base
def compose(f,source):
 base=political_base(f,source)
 # Finish the existing geographic view under the incoming art.
 # Keep the next locator on its own clock, avoiding a brief third shot.
 global carry
 for start,fade,stop in [(3661,3695,3729),(4655,4711,4711)]:
  if f==start:carry=source.copy()
  if start<=f<stop:
   M=cv.getRotationMatrix2D((540,960),0,1+.014*ease((f-start)/(stop-start)))
   held=cv.warpAffine(carry,M,(W,H),flags=cv.INTER_CUBIC)
   base=held if f<fade else mix(held,base,ramp(f,[fade,stop]))
 base[1750:]=source[1750:]
 sched=schedule(f)
 if not sched:return base
 i,a=sched[0];out=art(i,f)
 if len(sched)==2:
  j,b=sched[1];assert abs(a+b-1)<.0001
  out=mix(out,art(j,f),b);a=1
 # Keep one stable locator across a group. Fade it away before changing scale.
 strength=sum(weight for k,weight in sched if cuts[k]['locator'])/a
 if strength>0:
  x,y,w,h=38,1211,342,288;top=355
  if 4150<f<4640:x=706
  if 2850<f<3640:x=578;w=466;h=321;y=1182
  if 4650<f<4870:w=385;h=229;y=1261;top=436
  if 2850<f<3640:top=379

  if 1630<f<1800:x=702
  if 1930<f<2430:strength*=ramp(f,[1980,2010])
  if 413<f<487:strength*=ramp(f,[448,477])
  if 1930<f<2430:strength*=1-ramp(f,[2292,2325])
  if 413<f<890:strength*=1-ramp(f,[810,850])
  if 990<f<1380:strength*=1-ramp(f,[1301,1336])
  if 2850<f<3650:strength*=1-ramp(f,[3595,3623])
  z=cv.resize((base if 3350<f<3520 else source)[top:top+round(1080*h/w)],(w,h),interpolation=cv.INTER_AREA)
  panel=cv.copyMakeBorder(z,6,6,6,6,cv.BORDER_CONSTANT,value=(33,42,10))
  cv.rectangle(panel,(3,3),(w+8,h+8),(134,192,220),2)
  area=out[y-6:y+h+6,x-6:x+w+6];area[:]=mix(area,panel,strength)
 out[1760:]=source[1760:]
 for k in range(36):out[1724+k]=mix(out[1724+k],source[1724+k],ease(k/36))
 return out if a==1 else mix(base,out,a)
def mapframes():
 # Original clips already contain 11 baked transition frames. Use clean handles
 # from the last unaffected frame, never double expose the baked transition.
 tail=[]
 width=T['map_dissolve_frames']//2
 for k,s in enumerate(maps):
  path=assets[s['id']]['file'] if k!=21 else 'production/recut/Expedition.mp4'
  cap=cv.VideoCapture(path);assert cap.isOpened(),path
  first=[]
  for _ in range(width):
   ok,fr=cap.read();assert ok;first.append(fr)
  if tail:
   for j,fr in enumerate(tail):yield mix(fr,first[0],ease((j+.5)/(2*width)))
   for j,fr in enumerate(first):yield mix(tail[-1],fr,ease((j+width+.5)/(2*width)))
  else:yield from first
  tail=[]
  for idx in range(width,s['end']-s['start']):
   ok,fr=cap.read();assert ok
   if idx>=s['end']-s['start']-width:
    if k not in [21,33] and idx>=s['end']-s['start']-11:fr=tail[-1]
    tail.append(fr)
   else:yield fr
  cap.release()
 yield from tail
if __name__=='__main__':
 verify();import_pngs([])
 assert probe(T['audio'])['streams'][0]['duration_ts']==8568000
 dest='outputs/Indosphere_Final.mp4'
 cmd=['ffmpeg','-y','-v','error','-xerror','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-framerate','30','-i','-','-i',T['audio'],'-vf','setsar=1,ass='+T['subtitles']+',scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','8','-preset','veryfast','-crf','17','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=The Indosphere | How India Shaped Southeast Asia','cache/master.mp4']
 with sp.Popen(cmd,stdin=sp.PIPE) as proc:
  for f,im in enumerate(mapframes()):
   if f%150==0:print('frame',f,flush=True)
   proc.stdin.write(compose(f,im))
  proc.stdin.close();assert proc.wait()==0 and f==5354
 P('cache/master.mp4').replace(dest)
 print('Complete',dest,flush=True)
