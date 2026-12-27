from pathlib import Path as P
import json,cv2 as cv,numpy as np,os,sys,hashlib,re,subprocess as sp
root=P(__file__).resolve().parents[2];os.chdir(root)
sys.path.insert(0,str(root/'production/geo'));from scenes import *
cap=cv.VideoCapture('outputs/Indosphere_Map_Review.mp4');assert cap.get(5)==30 and cap.get(7)==5355
sample={int(.45*s['start']+.55*s['end']):s['id'] for s in S}
j=0;prior=None;dupes=[];pics=[]
while True:
 ok,im=cap.read()
 if not ok:break
 z=cv.resize(im[320:1380],(170,170),interpolation=cv.INTER_NEAREST)
 if prior is not None and np.array_equal(z,prior):dupes.append(j)
 if j in sample:pics.append(cv.resize(im,(270,480),interpolation=cv.INTER_AREA))
 prior=z;j+=1
assert j==5355 and len(pics)==34
for i in range(3):
 a=pics[i*12:i*12+12]
 a+=[np.zeros_like(pics[0])]*(12-len(a));cv.imwrite('reports/review_%02d.jpg'%(i+1),np.vstack([np.hstack(a[k:k+4]) for k in (0,4,8)]))
c=' '.join(' '.join(re.sub(r'\[.*?\]','',P('assets/indosphere.txt').read_text('utf8')).split()).split())
ss=P('subtitles/English.srt').read_text('utf8').strip().split('\n\n')
assert ' '.join(' '.join(e.splitlines()[2:]) for e in ss)==c
assert len(ss)==84 and all(len(e.splitlines())<=4 for e in ss)
assert all(x['end']<y['start'] for x,y in zip(cues,cues[1:]))
assert all(hashlib.sha256(P(f['file']).read_bytes()).hexdigest()==f['sha256'] for f in json.loads(P('project.json').read_text('utf8'))['assets'].values())
print(j,'frames',len(pics),'shots',len(ss),'cues','identical adjacent map samples',dupes)
P('reports/verification.json').write_text(json.dumps(dict(frames=j,shot_checks=len(pics),matching_adjacent_samples=dupes,subtitle_cues=len(ss),transcript_match=True,registered_asset_hashes=True),indent=2))
