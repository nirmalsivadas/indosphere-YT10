"""Restore and check the larger files in this Git checkout with Python 3."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parent
MOVIE = 'outputs/Indosphere_Final.mp4'

def check(path, spec):
    if not path.is_file() or path.stat().st_size != spec['size']:
        return False
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest() == spec['sha256']

def local(name):
    path = (ROOT / name).resolve()
    if ROOT not in path.parents:
        raise ValueError(name)
    return path

def restore(name, spec):
    target = local(name)
    if target.exists():
        if check(target, spec):
            return
        raise FileExistsError(f"Move the modified file aside before restoring {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        temp = Path(folder) / 'assembled'
        with temp.open('xb') as f:
            for part in spec['parts']:
                f.write(local(part).read_bytes())
        if not check(temp, spec):
            raise ValueError(f"Checksum failure for {name}")
        temp.replace(target)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video-only', action='store_true', help='Restore just the final MP4')
    opts = parser.parse_args()
    files = json.loads((ROOT / 'media-parts.json').read_text(encoding='utf8'))
    for name in ([MOVIE] if opts.video_only else files):
        restore(name, files[name])
        print('Verified', name)
