"""Adapted from Vijayanagara voice.py. Seconds below refer to the untouched take."""
from pathlib import Path as P
import os,subprocess as sp,re,json,numpy as np,hashlib
from scipy.io import wavfile
os.chdir(P(__file__).resolve().parents[2])
sr=48000
src=next(P('assets').glob('ElevenLabs*.mp3')); txt=P('assets/indosphere.txt')
hashes=[]
for f in [src,txt]:
 h=hashlib.sha256(f.read_bytes()).hexdigest()
 assert h==hashlib.sha256((P('backups')/f.name).read_bytes()).hexdigest()
 hashes.append(f'{f.name}  \n`{h}`')
x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(src),'-ac','1','-ar',str(sr),'-f','s16le','-']),np.int16)
out=sp.run(['ffmpeg','-hide_banner','-i',str(src),'-af','aresample=48000,silencedetect=n=-42dB:d=0.13','-f','null','-'],capture_output=True,text=True).stderr
gaps=[(float(a),float(b)) for a,b in zip(re.findall(r'silence_start: ([\d.]+)',out),re.findall(r'silence_end: ([\d.]+)',out))]
words=re.sub(r'\[.*?\]','',txt.read_text(encoding='utf8')).split()
# Each entry specifies onset, first word and pitch-preserving factor where used.
marks="""0 The
1.55 How
4.49 Across 1.06
6.10 from
8.19 Indian 1.08
11.02 religions,
13.26 But
16.06 Local 1.095
18.62 ideas
21.20 From 1.075
23.33 merchants, 1.065
25.66 crossed
27.79 Sanskrit 1.075
31.07 Brahmi-derived
32.56 including
34.54 inspired 1.08
37.02 By
38.39 King
40.96 appeared
42.95 On 1.075
46.21 while 1.07
49.59 Pallava
51.19 Chola
52.84 and 1.055
56.16 Sri 1.055
59.79 In
60.75 the
63.35 under
64.72 Pagan 1.05
67.18 Mon
70.64 In
71.70 Jayavarman
73.78 marks
75.72 around
77.45 Under
79.26 Angkor
81.40 later 1.06
83.11 In
84.15 Champa’s
87.03 while 1.06
90.88 Indian
94.04 Thailand’s
95.49 and
97.33 Across 1.08
98.58 Sanskrit 1.055
100.42 in
102.87 From 1.065
104.29 Buddhist 1.055
106.05 key
108.46 Its
110.36 founded
112.16 with
114.78 In
117.96 Hindu
120.16 Majapahit
123.63 In
125.00 Rajendra
126.65 raided
128.41 The 1.085
130.91 The
133.19 written 1.09
135.08 with
137.57 links 1.08
140.10 though
143.00 Over 1.075
144.30 Hinduism 1.07
147.68 Sanskrit 1.065
150.53 temple 1.065
153.22 took 1.085
155.60 Javanese
157.37 to
158.46 and
159.97 Islam 1.08
163.54 Christianity 1.055
166.51 Yet 1.065
169.70 Buddhist
171.11 royal
172.50 languages
175.57 Nineteenth- 1.08
178.40 added
180.61 Burma
182.55 There
185.65 It
186.94 continually"""
m=[u.split() for u in marks.splitlines()];ix=[];starts=[];speeds={}
for j,r in enumerate(m):
 i=words.index(r[1],ix[-1]+1 if ix else 0);ix.append(i);starts.append(float(r[0]))
 if len(r)>2:speeds[float(r[0])]=float(r[2])
ix.append(len(words));starts.append(188.99)
cuts=[(a,b) for a,b in gaps if b-a>.185 and b<189 or any(abs(b-t)<.025 for t in speeds)]
parts=[];i=0;prev=0;sk=[]
for a,b in cuts+[(len(x)/sr,len(x)/sr)]:
 j=min(len(x),round((a+.055)*sr));new=min(len(x),round((b-.055)*sr)) if a<b else j
 k=next((v for t,v in speeds.items() if abs(prev-t)<.025),1)
 if k>1:sk.append(prev)
 y=x[i:j].copy()
 if k>1:
  y=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','-af',f'atempo={k}','-f','s16le','-'],input=y.tobytes()),np.int16).copy()
 parts.append((i,j,y,k,x[j:new].copy(),prev,a,b));prev=b;i=new
goal=round(178.5*sr);cut=sum(len(y)+len(g) for _,_,y,_,g,*_ in parts)-goal
weights=[max(0,len(g)-sr*(.20 if any(abs(b-t)<.03 for t in [1.55,4.49,13.26,16.06,37.02,70.64,123.63,128.41,182.55,185.65]) else .092)) for _,_,_,_,g,_,a,b in parts]
print(len(x)/sr,cut/sr,sum(weights)/sr,len(sk),len(speeds))
assert 0<cut<=sum(weights) and len(sk)==len(speeds)
ds=np.diff(np.rint(np.cumsum([0]+weights)*cut/sum(weights)).astype(int))
f=[];st=[];ot=[];n=0;report=[];sil=[];ed=[]
for (i,j,y,k,g,prev,a,b),d in zip(parts,ds):
 st.extend([i/sr,j/sr]);ot.extend([n/sr,(n+len(y))/sr])
 ed.append([i,j,n,n+len(y),k,int(d)])
 if k>1:
  ids=[z for z,t in enumerate(starts[:-1]) if prev-.03<=t<a]
  phrase=' '.join(words[ix[min(ids)]:ix[max(ids)+1]])
  phrase={42.95:'On the mainland,',147.68:'Sanskrit words, scripts,',150.53:'temple architecture,'}.get(round(prev,2),phrase)
  report.append(f'| {i/sr:.3f}–{j/sr:.3f} | {n/sr:.3f}–{(n+len(y))/sr:.3f} | {k:.3f}× | {phrase} |')
 if d>0:
  mid=(len(g)-d)//2
  assert abs(g.astype(int)).max()<=270
  sil.append(f'| {a:.3f}–{b:.3f} | {d/sr:.4f} | {b-a-d/sr:.4f} |')
  g=np.r_[g[:mid],g[mid+d:]]
  g[mid-170:mid+170]=(g[mid-170:mid+170]*np.abs(np.linspace(-1,1,340))).astype('i2')
 if len(g):
  y[-130:]=(y[-130:]*np.linspace(1,0,130)).astype('i2');g[:130]=(g[:130]*np.linspace(0,1,130)).astype('i2')
 f.extend([y,g]);n+=len(y)+len(g)
assert n==goal
wavfile.write('production/sound/Narration.wav',sr,np.concatenate(f))
P('production/sound/edits.json').write_text(json.dumps(ed))
def stamp(t,srt=False):
 u=1000 if srt else 100;v=round(t*u);return (f'00:{v//(60*u):02}:{v//u%60:02},{v%u:03}' if srt else f'0:{v//(60*u):02}:{v//u%60:02}.{v%u:02}')
cues=[];ass=P('subtitles/style.txt').read_text();srt=''
for z,(i,j) in enumerate(zip(ix,ix[1:])):
 a,b=np.interp(starts[z:z+2],st,ot);a=max(0,a-.044);b-=.067
 w=words[i:j];lines=[' '.join(w)]
 if len(lines[0])>29:
  lines=min([[' '.join(w[:h]),' '.join(w[h:])] for h in range(1,len(w))],key=lambda l:max(map(len,l))+(6 if l[0].split()[-1] in ['of','a','the','and','with','at','in'] else 0))
 if z==78:lines=['Nineteenth- and','twentieth-century Indian migrants']
 print(z,round(a,2),round(b-a,2),' / '.join(lines))
 cues.append(dict(start=round(a,4),end=round(b,4),text=' '.join(w),lines=lines,original=starts[z]))
 srt+=f'{z+1}\n{stamp(a,True)} --> {stamp(b,True)}\n'+'\n'.join(lines)+'\n\n'
 ass+=f'Dialogue: 0,{stamp(a)},{stamp(b)},Voice,,0,0,0,,'+'\\N'.join(lines)+'\n'
assert ' '.join(c['text'] for c in cues)==' '.join(words)
for path,data in [('subtitles/English.srt',srt),('subtitles/English.ass',ass),('production/cues.json',json.dumps(cues,ensure_ascii=False,indent=2))]:P(path).write_text(data,'utf8')
P('reports/AUDIO_TIMING_REPORT.md').write_text(f"""# Narration timing

The source decodes to {len(x)/sr:.6f} s. The edit runs {goal/sr:.6f} s at 48 kHz. Total saving {(len(x)-goal)/sr:.6f} s, including {cut/sr:.6f} s from pauses and {(len(x)-goal-cut)/sr:.6f} s from tempo changes.

## SHA-256 of originals and matching backups

"""+'\n\n'.join(hashes)+f"""

## Selective FFmpeg atempo edits

All other audio runs at 1×. The table includes short handles. Exact sample indices are in production/sound/edits.json, with source in/out, output in/out, factor and subsequent silence reduction in samples. Cuts stay in detected quiet intervals below −42 dB. The first and last 55 ms of each pause protect speech. Short fades smooth joins. The closing breath remains.

| Source seconds | Edited seconds | Tempo | Passage |
|---|---|---|---|
"""+'\n'.join(report)+"""

## Pauses

| Original interval | Removed seconds | Retained seconds |
|---|---|---|
"""+'\n'.join(sil)+f"""

## Verification

The complete spoken take was compared by ear with the text. Direction tags are performance instructions. All {len(words)} whitespace-delimited spoken transcript tokens are retained in order, checked by reassembling {len(cues)} cues. Every speech span contributes to the output once. Only low-level pause samples are removed outside the tempo algorithm. Times are aligned by ear to waveform landmarks and mapped through the sample edit list.
""",'utf8')


