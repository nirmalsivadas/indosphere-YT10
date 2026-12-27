"""Update only draft assets. Supply the root of the existing Universal Video Production Pipeline."""
import sys,os,json,shutil
from pathlib import Path as P
root=P(__file__).resolve().parents[2];os.chdir(root)
sys.path[:0]=[str(P(sys.argv[1]).resolve()),str(root/'production/geo')]
import model,media
from scenes import *
m=model.load(root)
for s in S:
 key=s['id'];src=P('cache',key+'.mp4')
 if not src.exists():src=P(m['assets'][key]['file'])
 model.register(root,key,src,'PyQGIS and original motion','local','Original atlas with public-domain Natural Earth base','cleared')
for stem in ['Narration','Score','Effects']:
 model.register(root,'Audio'+stem,P('production/sound/'+stem+'.wav'),'Private production stem','local','User voice and existing original Sound assets from Tripartite Struggle','private')
m=model.load(root);m['order']=[s['id'] for s in S]
for s in S:
 key=s['id'];cap=' '.join(c['text'] for c in cues if s['start']<=round(30*c['start'])<s['end'])
 m['shots'][key]=dict(frames=s['end']-s['start'],asset=key,layers=[],caption=cap,board=s['title']+' | '+s['date']+' | '+s['note'],motion='still',transition='cut',trim=0,engine='local')
for role,stem,gain in [('voice','Narration',.83),('music','Score',1),('effect','Effects',1)]:
 m['audio'][role]=dict(role=role,asset='Audio'+stem,anchor=S[0]['id'],offset=0,trim=0,gain=gain)
m['publishing']['title']=m['topic']
m['editorial']=dict(hook='How did ideas cross a sea without a single empire?',structure='Trade, writing, mainland courts, island networks, the Philippines, faith and migration.',script=' '.join(c['text'] for c in cues),narration='AudioNarration')
if P('research/references.json').exists():m['sources']=model.read(P('research/references.json'))
model.save(root,m,'Step 1 atlas, original 30 fps shots and narrative stems')
q=media.qa(P('outputs/Indosphere_Map_Review.mp4'),m)
print(q,flush=True);model.write(P('reports/pipeline_qa.json'),q)
assert q['passed']
