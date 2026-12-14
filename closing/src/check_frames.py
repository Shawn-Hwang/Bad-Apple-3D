"""Check completeness, PNG decoding and camera coverage of the closing reel.
Run from the closing folder with system Python and Pillow after film.sh
and angles.sh. This tool does not examine the reference or modify files.
"""
from pathlib import Path
from PIL import Image
from argparse import ArgumentParser
import json
p=ArgumentParser(description=__doc__)
p.add_argument('sets',nargs='*',default=('hd','lab'))
args=p.parse_args()
take=sum([json.loads(Path('project',n+'.json').read_text()) for n in ('autumn','finale')],[])
assert len(take)==17
assert (take[0]['start'],take[-1]['end'])==(4201,6573)
assert all(x['end']+1==y['start'] for x,y in zip(take,take[1:]))
assert all(Path('project',s['file']).is_file() for s in take)
bounds={
    'hd':[(8401,13146)],
    'lab':[(8821,9120),(9499,9624),(9861,10112),(10165,10302),
           (10441,10644),(11137,11308),(11309,11496),(12301,12456)]}
for name in args.sets:
    frames=[i for lo,hi in bounds[name] for i in range(lo,hi+1)]
    bad=[]
    for d in frames:
        path=Path('.cache',name,f'{d:05d}.png')
        try:
            with Image.open(path) as im:
                im.load()
                assert im.format=='PNG'
                assert im.size==(1440,1080 if name=='hd' else 540)
                assert im.mode==('L' if name=='hd' else 'RGB')
                if name=='lab':
                    for x in (0,720):
                        area=im.crop((x,0,x+720,540))
                        channel=area.getchannel('B')
                        if channel.getextrema()[0]>=219:bad.append((d,x,'camera coverage'))
        except (OSError,AssertionError) as err:bad.append((d,str(err)))
    print(name,len(frames),'checked,',len(bad),'warnings',bad[:20],flush=True)
    if bad:raise SystemExit(1)
