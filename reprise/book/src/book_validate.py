"""Check decoded output, the two cuts, and minimum local distances to the prop.
Optional v5 frames are read only after rendering. No frame data feeds the animation."""
from pathlib import Path
import json
from PIL import Image, ImageStat, ImageChops
base=Path('../../v5/.cache/hd')
hd=Path('.cache/hd')
lab=Path('.cache/lab')
def source(d,path):
    with Image.open(path/f'{d:05d}.png') as im:return im.convert('L')
def delta(a,b):return round(ImageStat.Stat(ImageChops.difference(a,b)).mean[0],5)
data={}
for directory,first,last,w,h in [(hd,1711,2180,1440,1080),(lab,1745,2176,1440,540)]:
    vals=[];before=None
    assert len(list(directory.glob('*.png')))==last-first+1
    for d in range(first,last+1):
        im=source(d,directory)
        assert im.size==(w,h)
        if before is not None:vals.append((delta(im,before),d))
        before=im
    data[directory.name]={'count':last-first+1,'size':[w,h],'largest_mean_luma_deltas':sorted(vals,reverse=True)[:8]}
if base.is_dir():
    def new(d):return source(d,hd if 1711<=d<=2180 else base)
    for d in (1710,1711,1712,1713,2179,2180,2181,2182):
        data[str(d)]={'same_frame_against_v5':delta(source(d,base),new(d)),
               'change_v53':delta(new(d),new(d-1)), 'change_v5':delta(source(d,base),source(d-1,base))}
contact=json.loads(Path('review/approvedcontact.json').read_text())
data['grip_min_distance_mm']=min(v[0] for v in contact.values())
assert data['grip_min_distance_mm']>=0
Path('review/check.json').write_text(json.dumps(data,indent=2))
print(data)
