"""Temporal review of actual film exposures. Detect jumps, one-frame flashes and freezes.
No image data from this review ever enters the film or a Blender mesh."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageStat,ImageChops
from itertools import groupby
import sys,json,statistics
def ranges(frames):
    return [[seq[0],seq[-1]]for _,g in groupby(enumerate(frames),lambda x:x[1]-x[0]) for seq in [[v[1]for v in g]]]
def delta(a,b):return ImageStat.Stat(ImageChops.difference(a,b)).mean[0]
def analyze(left,right):
    path=Path('renders/master')
    prev=None;prior=None;data={};flash=[];drops=[]
    for d in range(left,right+1):
        file=path/f'{d:05d}.png'
        if not file.exists():raise FileNotFoundError(file)
        with Image.open(file) as src:
            assert src.size==(1440,1080) and src.mode=='L',(d,src.mode,src.size)
            current=src.resize((192,144),Image.Resampling.BOX)
        if prev is not None:
            n=round(delta(current,prev),4)
            data[d]=n
            if n==0 and 4<ImageStat.Stat(current).mean[0]<251:drops.append(d)
            if prior is not None and min(n,data[d-1])>1.4 and delta(current,prior)<.40*min(n,data[d-1]):flash.append(d-1)
        prior,prev=prev,current
    top=[]
    for d,n in data.items():
        if n<2.5:continue
        others=[data[k] for k in range(d-4,d+5) if k in data and k!=d]
        if not others:continue
        median=statistics.median(others)
        if n>2.4*median+1.5:top.append([d,n,round(median,3)])
    info=dict(first=left,last=right,spikes=top,isolated=flash,holds=ranges(drops),motion=data)
    Path(f'review/audit_{left:05d}.json').write_text(json.dumps(info))
    print(left,right,'spikes',len(top),top[:24],'flashes',flash,'holds',ranges(drops)[:12],flush=True)
    return info
if __name__=='__main__':analyze(*map(int,sys.argv[1:]))
