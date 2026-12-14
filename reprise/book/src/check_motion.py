"""Compare successive 60 Hz frames for both movement and one-sample reversals.
Run with Blender's Python + numpy and the package Pillow path. Does not change animation."""
import numpy as np,sys,json,subprocess
from pathlib import Path
sys.path.insert(0,'.tools/lib')
from PIL import Image,ImageDraw
lo,hi=map(int,sys.argv[1:3]);start=lo*2-1
ff=['.tools/ffmpeg','-v','error','-threads','3','-filter_threads','2','-framerate','60','-start_number',str(start),'-i','.cache/hd/%05d.png','-vf','scale=128:96:flags=area','-frames:v',str((hi-lo+1)*2),'-pix_fmt','gray','-f','rawvideo','-']
a=np.frombuffer(subprocess.check_output(ff),dtype=np.uint8).reshape(-1,96,128)
assert len(a)==(hi-lo+1)*2
d=lambda x,y:np.abs(x.astype(np.int16)-y).mean((1,2))/255
jump=d(a[1:],a[:-1])
reversal=(jump[1:]+jump[:-1]-d(a[2:],a[:-2]))/2
ticks=np.arange(len(a))*.5+lo
def peak(series,offset):
    out=[]
    for j in np.argsort(-series):
        f=ticks[j+offset]
        if all(abs(f-p[0])>4 for p in out):
            out.append((float(f),round(float(series[j]),5)))
        if len(out)>=45:break
    return out
report={'range':[lo,hi],'jump':peak(jump,1),'reversal':peak(reversal,1),'additional_poses_different_at_128x96':int((jump[::2]>.00002).sum())}
print('jumps',report['jump'][:10],'reversals',report['reversal'][:10])
name=f'review/motion_{lo}_{hi}'
Path(name+'.json').write_text(json.dumps(report,indent=2))
frames=[i[0] for i in report['reversal'][:12]]+[i[0] for i in report['jump'][:6]]
im=Image.new('RGB',(2*6*110,9*103),'#131921')
d=ImageDraw.Draw(im)
for j,f in enumerate(frames):
    ix=int(2*(f-lo));x=(j%2)*660;y=(j//2)*103
    for k in range(6):
        frame=Image.fromarray(a[min(max(ix-2+k,0),len(a)-1)]).resize((108,81))
        im.paste(frame,(x+k*109,y))
    d.text((x+216,y+81),'F%.1f'%f,fill='#ffdb73')
im.save(name+'.jpg',quality=94)
