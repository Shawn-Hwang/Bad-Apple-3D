"""Read back every delivered MP4. Confirm clocks and column synchronization."""
from pathlib import Path
import sys,subprocess,json,hashlib,re
if sys.version_info[:2]==(3,11):sys.path.insert(0,'.tools/lib')
from PIL import Image, ImageChops, ImageStat
from compare import decode
ff=['.tools/ffmpeg','-v','error','-xerror','-threads','2','-filter_threads','2']
def size(file):
    # Count actually decoded pictures, including the last GOP.
    raw=subprocess.check_output(ff+['-i',file,'-map','0:v:0','-threads','2','-fps_mode','passthrough','-f','framecrc','-']).decode()
    frames=[l for l in raw.splitlines() if not l.startswith('#')]
    x,y=re.search(r'#dimensions 0: (\d+)x(\d+)',raw).groups()
    return dict(width=int(x),height=int(y),frames=len(frames),sha256=hashlib.sha256(Path(file).read_bytes()).hexdigest())
files=['output/Bad_Apple_3D.mp4','output/3D_Verification.mp4','output/V4_V5_Realtime.mp4']
def review():
    stats={}
    for f,dims in zip(files,[(1440,1080,13146),(1344,850,2160),(1568,440,13146)]):
        r=stats[f]=size(f)
        print(f,r,flush=True)
        assert (r['width'],r['height'],r['frames'])==dims
    # Both odd/even pictures around each cue. Reference columns are held in pairs.
    clock=[1,106,358,390,444,845,930,1130,1264,1364,1519,1911,1998,2144,2541,2995,3651,3680,3698,3732,3980,4421,4651,4903,4998,5418,5986,6285,6465,6506,6573]
    for j,movie in enumerate(['bad_apple_original.mp4','../v4/output/Bad_Apple_3D.mp4',files[0]]):
        ticks=[2*f for f in clock] if j==2 else [2*f-1 for f in clock]
        orig=decode(movie,ticks if j==2 else clock,128)
        fil="select='"+'+'.join(f'eq(n,{i-1})' for i in ticks)+f"',crop=512:384:{528*j}:56,scale=128:96:flags=area"
        pixels=subprocess.check_output(ff+['-i',files[2],'-vf',fil,'-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
        err=[round(ImageStat.Stat(ImageChops.difference(o,Image.frombytes('L',(128,96),pixels[k*12288:(k+1)*12288]))).mean[0],3) for k,o in enumerate(orig)]
        print('panel',j,len(err),max(err),flush=True)
        stats[files[2]].setdefault('panel_mae',{})[movie]=err
        assert max(err)<4.
    Path('review/movies_validation.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':review()
