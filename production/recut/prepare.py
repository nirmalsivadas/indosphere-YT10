"""Check Step 1 inputs. Find originals by checksum, never by filename alone."""
from pathlib import Path as P
import os,sys,zipfile,hashlib,json,re,zlib,subprocess as sp
from PIL import Image
from io import BytesIO
root=P(__file__).resolve().parents[2]
os.chdir(root)
edit=P('production/recut')
for d in ['cache','outputs','reports','assets/images/chatgpt_generated']: P(d).mkdir(parents=True,exist_ok=True)
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def read(p):return json.loads(P(p).read_text(encoding='utf-8-sig'))
def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
maps=read('production/timeline.json')
assets=read('project.json')['assets']
def verify():
 assert len(maps)==34 and maps[0]['start']==0 and maps[-1]['end']==5355
 for k,v in assets.items():assert sha(P(v['file']))==v['sha256'],k
 count=0
 for m in maps:
  v=probe(assets[m['id']]['file'])['streams'][0]
  assert (v['width'],v['height'],v['avg_frame_rate'])==(1080,1920,'30/1')
  assert m['start']==count
  count+=int(v['nb_frames'])
  assert count==m['end']
 srt=P('subtitles/English.srt').read_text('utf-8-sig')
 ass=P('subtitles/English.ass').read_text('utf-8-sig')
 sub=re.findall(r'(\d\d:\d\d:\d\d,\d+)\s+-->\s+(\d\d:\d\d:\d\d,\d+)\s*\n(.*?)(?:\n\n|\Z)',srt.strip(),re.S)
 lines=[s.split(',',9) for s in ass.splitlines() if s.startswith('Dialogue:')]
 def sec(t):
  a,b,c=t.replace(',','.').split(':');return 3600*int(a)+60*int(b)+float(c)
 assert len(sub)==len(lines)==84,(len(sub),len(lines))
 prev=0;diff=0
 for (a,b,s),l in zip(sub,lines):
  assert prev<=sec(a)<sec(b)<=178.50
  prev=sec(b)
  assert s.split()==l[9].replace(r'\N',' ').split(),(s,l)
  diff=max(diff,abs(sec(a)-sec(l[1])),abs(sec(b)-sec(l[2])))
 assert diff<.011,diff
 print('Asset hashes',len(assets),'shots',len(maps),'frames',count,'subtitles',len(lines),'max ASS-SRT difference',round(diff,4),'last end',prev,flush=True)
 return diff
def import_pngs(paths):
 t=read(edit/'Indosphere_Edit.json')['illustrations']
 wanted={int(c['crc32'],16):c for c in t}
 sizes={c['bytes'] for c in t}
 def accept(data):
  crc=zlib.crc32(data)
  if crc not in wanted:return
  rec=wanted[crc];p=P(rec['file'])
  assert len(data)==rec['bytes']
  with Image.open(BytesIO(data)) as im:
   assert im.format=='PNG' and list(im.size)==rec["pixels"] and im.mode=='RGB'
   im.load()
  if p.exists():assert p.read_bytes()==data
  else:
   with p.open('xb') as out:out.write(data)
  print('Matched',p,flush=True);del wanted[crc]
 for d in [P('assets/images/chatgpt_generated'),P('cache/incoming')]+[P(s) for s in paths]:
  if not wanted:break
  for f in ([d] if d.is_file() else d.rglob('*')):
   if not f.is_file():continue
   if f.suffix.lower()=='.png' and f.stat().st_size in sizes:accept(f.read_bytes())
   if f.suffix.lower()=='.zip' and zipfile.is_zipfile(f):
    with zipfile.ZipFile(f) as z:
     for entry in z.infolist():
      if entry.file_size in sizes and entry.filename.lower().endswith('.png'):accept(z.read(entry))
 if wanted:raise SystemExit('Original PNGs still required: '+', '.join(c['scene'] for c in wanted.values()))
 assert len(t)==20
 return t
if __name__=='__main__':
 verify()
 import_pngs(sys.argv[1:])
