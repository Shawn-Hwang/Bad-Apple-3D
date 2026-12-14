"""Normal-speed decode and a frame-by-frame check for discontinuities at the edits."""
import subprocess as sp,sys,statistics,json
from pathlib import Path
sys.path.insert(0,'.tools/lib')
from PIL import Image,ImageStat,ImageChops,ImageDraw
W,H=256,192
dest=Path('review')
def decode(f,realtime=False):
    p=sp.Popen(['.tools/ffmpeg','-threads','2','-filter_threads','1','-v','error','-xerror']+(['-re'] if realtime else [])+['-i','output/'+f+'.mp4','-an','-vf','scale=256:192:flags=area','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE)
    while True:
        b=p.stdout.read(W*H)
        if not b:break
        yield Image.frombytes('L',(W,H),b)
    assert p.wait()==0
stills=(421,436,448,464,533,563,587,616,651,685,708,712,713,714,715,718,721,724,732,733,887,888,889,911,923,936,947,961,987,1000,1009,1013,1018,1025,1049,1062)
sheet=Image.new('RGB',(6*W,6*(H+22)),'#101b28');dr=ImageDraw.Draw(sheet)
motion=[];prev=None;diffs=[]
def delta(p,q):return ImageStat.Stat(ImageChops.difference(p,q)).mean[0]
a=iter(decode('Reimu_v5_2'));b=iter(decode('Marisa_v5_2'))
for d,img in enumerate(decode('Apple_v5_2',True),421):
    if d<733:diffs.append(delta(img,next(a)))
    if d>=889:diffs.append(delta(img,next(b)))
    if prev is not None:motion.append((d,round(delta(prev,img),3)))
    prev=img
    if d in stills:
        i=stills.index(d)
        x=W*(i%6);y=(H+22)*(i//6)
        sheet.paste(img,(x,y));dr.text((x+5,y+H+4),f'F{d}    {(d+1)/60:.3f} s',fill='#8ce2d3')
assert d==1062 and len(diffs)==486 and next(a,None)==None and next(b,None)==None
assert max(diffs)<1.5
sheet.save(dest/'Screening.jpg',quality=95)
print('Cuts',[(fr,x) for fr,x in motion if fr in (732,733,734,888,889,890)],'max segment diff',max(diffs))
print('Peak change outside polarity switch',sorted([(x,j) for j,x in motion if j!=889],reverse=True)[:10])
(dest/'motion.json').write_text(json.dumps(dict(frame_to_frame=motion,max_difference_vs_individual_clips=max(diffs))))
