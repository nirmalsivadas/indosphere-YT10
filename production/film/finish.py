"""Assemble mapped film independently of subtitle and audio stems."""
from pathlib import Path as P
import os,sys,json,subprocess as sp,hashlib,wave
root=P(__file__).resolve().parents[2];os.chdir(root)
sys.path.insert(0,str(root/'production/geo'));from scenes import *
def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
files=[]
m=json.loads(P('project.json').read_text('utf8'))
for s in S:
 key=s['id'];f=P('cache',key+'.mp4')
 if not f.exists():f=P(m['assets'][key]['file'])
 v=probe(f)['streams'][0];assert int(v['nb_frames'])==s['end']-s['start'] and v['r_frame_rate']=='30/1',(key,v['nb_frames'])
 files.append("file '../"+f.as_posix()+"'")
with wave.open('production/sound/Mix.wav') as a:assert a.getnframes()/a.getframerate()==5355/30<180
assert S[-1]['end']==5355
P('cache/cut.ffconcat').write_text('ffconcat version 1.0\n'+'\n'.join(files)+'\n')
out='outputs/Indosphere_Map_Review.mp4'
sp.run(['ffmpeg','-v','error','-xerror','-y','-f','concat','-safe','0','-i','cache/cut.ffconcat','-i','production/sound/Mix.wav','-map','0:v','-map','1:a','-vf','settb=1/30,setpts=N,setsar=1,ass=subtitles/English.ass','-af','volume=2.8dB,alimiter=limit=0.84:attack=5:release=80:level=0:latency=1,apad=whole_dur=178.5,atrim=end_sample=8568000','-c:v','libx264','-threads','9','-pix_fmt','yuv420p','-preset','veryfast','-crf','19','-r','30','-c:a','aac','-b:a','224k','-ar','48000','-metadata','title=The Indosphere | How India Shaped Southeast Asia','-movflags','+faststart',out],check=True)
info=probe(out);v,a=info['streams']
print(v['nb_frames'],v['avg_frame_rate'],info['format']['duration'],a['duration'],flush=True)
assert int(v['nb_frames'])==5355 and v['avg_frame_rate']=='30/1'
assert all(abs(float(z['duration'])-178.5)<.003 for z in [a,v,info['format']])
P('reports/probe.json').write_text(json.dumps(info,indent=2))
