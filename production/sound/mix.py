# Adapted from the Vijayanagara mix and the Tripartite Sound reel cue list.
import numpy as np,subprocess as sp,os,json
from scipy.io import wavfile
from scipy import signal,ndimage
from pathlib import Path as P
os.chdir(P(__file__).resolve().parent)
sr,v=wavfile.read('Narration.wav');N=len(v);v=v.astype('f')/32768
def read(pattern):return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(next(P('.').glob(pattern))),'-ar',str(sr),'-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
def rms(z):return np.sqrt(np.mean(z*z,dtype='d'))
def db(z):return round(float(20*np.log10(max(1.e-8,rms(z)))),3)
fx=np.zeros((N,2),'f');music=fx.copy();reel=read('*88s*.wav');score=read('*177*.wav')
log=[]
def place(bus,z,t,level,attack,release,pan,name):
 i=round(sr*t);z=z[:N-i].copy();z-=z.mean(0);z*=min(24,10**(level/20)/(rms(z)+1e-9),10**((level+13)/20)/max(.0001,np.max(abs(z))))
 a,b=[min(len(z)//2,round(u*sr)) for u in (attack,release)]
 z[:a]*=np.sin(np.linspace(0,1.5708,a))[:,None]**2;z[-b:]*=np.cos(np.linspace(0,1.5708,b))[:,None]**2
 bus[i:i+len(z)]+=z*np.array([1-pan,1+pan]);log.append(dict(at=t,sound=name,duration=round(len(z)/sr,3),target=level))
for t,e,off,dbv,n in [(0,25.95,0,-31,'Crossing'),(24.9,46.2,37,-33,'Inscriptions'),(45.2,66.2,17,-33,'Monks'),(64.9,78.1,75,-30,'Angkor'),(76.9,91.8,41,-33,'Epic'),(90.3,107.9,109,-31,'Straits'),(106.6,116,81,-32,'Java'),(115.35,120.85,142,-29,'Fleet'),(119.94,134.5,25,-34,'Laguna'),(133.3,150.5,53,-33,'Stage'),(149.3,165,97,-33,'New ports'),(164,178.5,162.55,-31,'Memory')]:
 place(music,score[round(off*sr):round((off+e-t)*sr)],t,dbv,.6 if t else .08,.63 if e<178 else 1.48,0,n)
def sample(t,s,d,level,n,rate=1,pan=0,a=.035,b=.19):
 k=np.arange(0,d*sr*rate,rate)+round(s*sr)
 place(fx,reel[np.minimum(len(reel)-1,k.astype(int))],t,level,a,b,pan,n)
for t in [0,3.2,7.4,14.7,18,21.4,52,96,99,102.5,115.7,121,128.6,150,164.3,171,174.5]:sample(t,.08,3.65,-39,'Waves',.91,-.06,.43,.6)
for t in [2.2,15.2,19.7,23,96.6,100,115.8,117.9,129.4,151,165]:sample(t,4,2.38,-37,'Timber and oars',.94,.18)
for t in [7.4,11,15.4,21,39.6,56,117,172]:sample(t,8.18,3.64,-41,'Wind',.94,.1,.27,.59)
for t in [8,18.8,42,62.3,97,112,128.5,146,150,166]:sample(t,36.34,3.47,-42,'Market courtyard',1,.1,.28,.45)
for t in [25.3,34.15,49,52,58.65,65.58,72.15,78.5,85.1,103.1,107.37,110.46,123,134.5,145.5,156,159.4,173.6]:sample(t,55.71,2.67,-40,'Temple chime',.9 if t<90 else 1.18,-.11,.01,.8)
for t in [52,55.5,59,66,73,103,108,134,158.8]:sample(t,44.1,3.38,-44,'Quiet temple grounds',.8,.1,.48,.53)
for s in json.loads(P('../timeline.json').read_text('utf8'))[1:]:
 t=s['start']/30; sample(t-.39,10.25,.91,-41,'Map transition',1.24,.02)
 if s['zones']:sample(t,80.53,.55,-39,'Atlas turn',1.02)
for t in [115.78,116.8,117.85,118.35,118.92,119.44]:sample(t,52.01,1.14,-34,'Fleet impact',.57,.08,.006,.55)
env=np.clip((np.sqrt(np.mean(v.reshape(-1,480)**2,axis=1))-.002)*48,0,1)
duck=np.repeat(ndimage.gaussian_filter1d(ndimage.maximum_filter1d(env,20),6),480).astype('f')
music*=1-.36*duck[:,None];fx*=1-.21*duck[:,None]
lead=v*min(.80/max(abs(v)),.106/rms(v));mix=lead[:,None]+music+fx
gain=min(1.25,.856/abs(mix).max());mix*=gain
for n,z in [('Score',music),('Effects',fx),('Mix',mix)]:wavfile.write(n+'.wav',sr,np.int16(np.clip(z,-1,1)*32767))
stats=dict(voiceRms=db(lead),scoreRms=db(music),effectsRms=db(fx),masterRms=db(mix),gain=float(gain),peak=float(abs(mix).max()))
print(stats)
P('mix.json').write_text(json.dumps(dict(levels=stats,cues=sorted(log,key=lambda d:d['at'])),indent=2))