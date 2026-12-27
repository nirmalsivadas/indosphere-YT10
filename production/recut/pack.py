from prepare import *
import csv
records=read(edit/'Indosphere_Edit.json')['illustrations']
def stamp(f):return f'{f//1800:02}:{f//30%60:02}:{f%30:02}'
if not (edit/'Recut_Cues.csv').exists() or 'cues' in sys.argv:
 with (edit/'Recut_Cues.csv').open('w',encoding='utf-8-sig',newline='') as out:
  w=csv.writer(out)
  w.writerow(['Art','Subject','Map','In MM:SS:FF','Out MM:SS:FF','In frame','Out frame','Fade in begins','Fade in ends','Fade out begins','Fade out ends','Moving locator','File'])
  for a in records:w.writerow([a['id'],a['scene'],a['main_map'],stamp(a['start']),stamp(a['end']),a['start'],a['end'],*a['fade_in'],*a['fade_out'],a['locator'],a['file']])
if 'cues' in sys.argv:sys.exit(0)
assert read('reports/Recut_checksums.json')[str(P('outputs/Indosphere_Final.mp4'))]==sha(P('outputs/Indosphere_Final.mp4'))
files=[f for f in P('.').rglob('*') if f.is_file() and f.parts[0] not in ('cache','outputs','packages','requests') and '__pycache__' not in f.parts and not (f.parts[0]=='assets' and len(f.stem)==64) and not f.name.endswith(('~','.aux.xml','.tmp'))]
files.extend(P('outputs')/s for s in ['Indosphere_Final_Mix.wav','Indosphere_Contact_Sheet.jpg','Indosphere_Shorts.jpg','Indosphere_Thumbnail.png'])
p=P('outputs/Indosphere_Recut_Project.zip')
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for f in sorted(files):
  z.write(f,root.name+'/'+f.as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix in ['.mp4','.mp3','.png','.jpg','.qgz'] else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 print(len(z.namelist()),p.stat().st_size,sha(p))
