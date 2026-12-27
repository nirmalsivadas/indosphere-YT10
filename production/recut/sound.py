"""Step 2 mix. Run from anywhere. Original stems remain read-only."""
from pathlib import Path as P
import os, subprocess as sp, json, numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
from scipy.signal import butter,sosfilt,resample_poly
os.chdir(P(__file__).resolve().parents[2])
P('cache').mkdir(exist_ok=True)
P('outputs').mkdir(exist_ok=True)
s=P('production/sound')
rate,mix=wavfile.read(s/'Mix.wav')
r,n=wavfile.read(s/'Narration.wav')
assert rate==r==48000 and len(n)==len(mix)==8568000
reel=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(next(s.glob('*88s*.wav'))),'-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
bus=np.zeros(mix.shape,np.float32)
cues=[]
sources={'waves':(.12,3.5),'wood':(4.03,2.25),'wind':(8.22,3.5),'crowd':(36.38,3.34),'garden':(44.16,3.23),'bell':(55.71,2.67)}
def add(at,src,db,pan,speed):
 start,dur=sources[src]
 a=reel[round(start*rate):round((start+dur)*rate)]
 a=resample_poly(a,100,speed,axis=0)
 a=sosfilt(butter(2,[100,8100],fs=rate,btype='bandpass',output='sos'),a,axis=0)
 z=np.arange(len(a))/rate
 f=np.sin(np.minimum(1,z/(.02 if src=='bell' else .52))*np.pi/2)**2*np.sin(np.minimum(1,z[::-1]/.82)*np.pi/2)**2
 a*=min(10**(db/20)/np.sqrt(np.mean(a*a)),10**((db+13)/20)/abs(a).max(),32)
 i=round(at*rate)
 bus[i:i+len(a)]+=a*f[:,None]*[1-pan,1+pan]
 cues.append(dict(start=at,effect=src,target_dB=db,pan=pan,percent=speed))
for cue in [(14.39,'crowd',-39,-.14,87),(17.14,'wood',-40,.2,83),(20.87,'waves',-38,-.2,82),(23.67,'wind',-42,.09,96),(25.45,'garden',-41,-.07,91),(34.72,'crowd',-41,.18,90),(38.46,'waves',-43,.1,86),(39.7,'crowd',-40,-.18,104),(55.8,'bell',-43,.12,81),(56.61,'garden',-40,-.12,88),(66.13,'crowd',-40,.12,82),(71.65,'crowd',-41,-.14,94),(74.8,'garden',-40,.1,83),(98.1,'crowd',-38,-.12,90),(100.68,'garden',-40,.1,83),(107.03,'crowd',-42,-.15,93),(109.96,'garden',-40,.08,93),(112.3,'crowd',-40,-.18,84),(116.69,'waves',-37,.15,86),(118.48,'wind',-40,-.15,101),(144.45,'crowd',-40,-.1,83),(147.49,'garden',-42,.1,98),(155.28,'garden',-39,.12,78),(157.61,'bell',-45,.12,100)]:add(*cue)
for cue in [(9.4,'waves',-41,-.14,86),(30.1,'crowd',-43,.1,82),(46.35,'wood',-40,-.1,91),(50.3,'garden',-40,.06,93),(77.95,'garden',-39,.11,89),(79.25,'bell',-42,-.16,86),(94.6,'wind',-41,.1,90),(123.2,'waves',-42,-.08,95),(138.3,'garden',-41,-.16,90),(149.3,'crowd',-38,.13,88),(149.8,'wood',-38,-.13,89),(152.6,'waves',-39,.09,84),(164.35,'crowd',-40,.07,95)]:add(*cue)
env=np.clip((np.sqrt(np.mean((n.astype('f').reshape(-1,480)/32768)**2,axis=1))-.002)*48,0,1)
bus*=1-.28*np.repeat(gaussian_filter1d(maximum_filter1d(env,20),6),480)[:,None]
print('added peak',abs(bus).max(),'rms',20*np.log10(np.sqrt(np.mean(bus**2))))
r,score=wavfile.read(s/'Score.wav');assert r==48000 and len(score)==len(bus)
# Bring the existing score forward 2.3 dB, compensating for the original mix gain.
bus*=1.15
bus+=score.astype('f')*(1.05115664*(10**(2.3/20)-1)/32768)
wavfile.write('cache/room.wav',rate,bus)
P('production/recut/ambience.json').write_text(json.dumps(cues,indent=2))
sp.run(['ffmpeg','-y','-v','error','-i',str(s/'Mix.wav'),'-i','cache/room.wav','-filter_complex','[0:a][1:a]amix=inputs=2:normalize=0,volume=2.8dB,alimiter=limit=0.84:attack=5:release=80:level=0:latency=1,apad=whole_dur=178.5,atrim=end_sample=8568000','-c:a','pcm_s24le','outputs/Indosphere_Final_Mix.wav'],check=True)
