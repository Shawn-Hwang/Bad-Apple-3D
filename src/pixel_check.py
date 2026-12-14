"""On a production workstation, measure the number and extent of round-trip differences."""
from PIL import Image,ImageChops,ImageStat
from pathlib import Path
import json
master=Path('renders/master')
department=Path('.cache/hd')
report=json.loads(Path('review/roundtrip.json').read_text())
records=[]
for shot in report['shots']:
    if not shot['max_mae']:continue
    for d in range(shot['first'],shot['last']+1):
        file=f'{d:05d}.png'
        a=master/file
        b=department/file
        if a.read_bytes()==b.read_bytes():continue
        with Image.open(a) as im, Image.open(b) as ref:
            diff=ImageChops.difference(im,ref)
            box=diff.getbbox()
            if not box:continue
            count=im.width*im.height-diff.histogram()[0]
            records.append(dict(frame=d,shot=shot['name'],box=box,count=count,peak=diff.getextrema()[1],mae=ImageStat.Stat(diff).mean[0]))
assert len(records)+report['exact']==report['images']
summary=dict(different=len(records),pixels=sum(r['count'] for r in records),max_pixels=max((r['count'] for r in records),default=0),total_frames=report['images'])
print(summary)
print(sorted(records,key=lambda r:-r['mae'])[:3])
print(sorted(set(r['shot']for r in records)))
Path('review/roundtrip_detail.json').write_text(json.dumps(dict(summary,records=records),indent=2))
