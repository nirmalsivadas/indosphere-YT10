from pathlib import Path as P
import os,zipfile,sys,hashlib
root=P(__file__).resolve().parents[2];os.chdir(root)
dest=root.parent/'outputs'
def pack(name,items):
 p=dest/name
 with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
  for f in sorted(items):
   z.write(f,root.name+'/'+f.as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix in ['.mp4','.mp3','.png','.jpg','.qgz'] else zipfile.ZIP_DEFLATED)
  for d in ('cache','outputs','requests','packages'):
   z.writestr(root.name+'/'+d+'/','')
 with zipfile.ZipFile(p) as z:assert z.testzip() is None
 print(name,len(items),p.stat().st_size,hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),flush=True)
if 'clips' in sys.argv:
 pack('Indosphere_Timeline_Media.zip',[f for f in P('assets').glob('*') if f.is_file() and len(f.stem)==64])
else:
 pack('Indosphere_Atlas_Project.zip',[f for f in P('.').rglob('*') if f.is_file() and f.parts[0] not in ('cache','outputs','packages','requests') and '__pycache__' not in f.parts and not (f.parts[0]=='assets' and len(f.stem)==64) and not f.name.endswith(('~','.aux.xml','.tmp'))])
