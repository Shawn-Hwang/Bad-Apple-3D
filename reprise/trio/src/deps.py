"""Project-private dependencies, no system pip or modification to site-packages."""
from pathlib import Path
import sys,urllib.request as url,json,zipfile,hashlib,tarfile
td=Path('.tools');td.mkdir(exist_ok=True)
def get(name,version,tag='py3',target='lib'):
 meta=json.load(url.urlopen(f'https://pypi.org/pypi/{name}/{version}/json'))
 f=next(f for f in meta['urls'] if tag in f['filename'] and 'manylinux' in f['filename'] and 'x86_64' in f['filename'])
 p=td/f['filename']
 if not p.exists():url.urlretrieve(f['url'],p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==f['digests']['sha256']
 zipfile.ZipFile(p).extractall(td/target)
 print(p, flush=True)
def compiler():
 get('ziglang','0.13.0',target='compiler')
 (td/'compiler/ziglang/zig').chmod(0o755)
def imaging():
 get('Pillow','11.3.0','cp311-cp311')
def ffmpeg():
 get('imageio-ffmpeg','0.8.2',target='ffmpeg_pkg')
 bin=next((td/'ffmpeg_pkg/imageio_ffmpeg/binaries').glob('ffmpeg-*'));bin.chmod(0o755)
 if not (td/'ffmpeg').exists():(td/'ffmpeg').symlink_to(bin.relative_to(td))
def blender():
 filename='blender-4.5.17-linux-x64.tar.xz'
 path=td/filename
 if not path.exists():url.urlretrieve('https://download.blender.org/release/Blender4.5/'+filename,path)
 assert hashlib.sha256(path.read_bytes()).hexdigest()=='b7d09d1aa7c346fed1e56390e815dbf1589d47324734fbad9e2007fe75ca0b8d'
 with tarfile.open(path) as archive:archive.extractall(td,filter='data')
 if not (td/'blender').exists():(td/'blender').symlink_to('blender-4.5.17-linux-x64/blender')
if __name__=='__main__':
 for target in sys.argv[1:] or ['blender','ffmpeg','imaging','compiler']:
  dict(blender=blender,ffmpeg=ffmpeg,imaging=imaging,compiler=compiler)[target]()
