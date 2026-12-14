"""Decode and check the rendered frames. No access to the original video."""
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
from argparse import ArgumentParser
p=ArgumentParser()
p.add_argument('folders',nargs='*',default=['hd','lab'])
args=p.parse_args()

FOLDERS={
    'hd':((1440,1080),'L',[(2181,3480)]),
    'lab':((1440,540),'RGB',[(2233,2448),(2581,2736),(2755,2994),(3145,3396)])
}
for name in args.folders:
    size,mode,ranges=FOLDERS[name]
    folder=Path('.cache')/name
    missing=[]
    static=[]
    flashes=[]
    low=[]
    count=0
    for first,last in ranges:
        prev=None
        for n in range(first,last+1):
            path=folder/f'{n:05d}.png'
            if not path.is_file():
                missing.append(n)
                continue
            with Image.open(path) as im:
                im.load()
                assert im.size==size and im.mode==mode, (path,im.size,im.mode)
                thumb=im.resize((180,135 if name=='hd' else 68),Image.Resampling.BOX).convert('L')
                if name=='lab':
                    assert all(thumb.crop((x,0,x+90,68)).getextrema()[0]<200 for x in (0,90)), path
                stat=ImageStat.Stat(thumb)
                low.append((stat.stddev[0],n))
                if prev is not None:
                    delta=ImageStat.Stat(ImageChops.difference(thumb,prev)).mean[0]
                    flashes.append((delta,n))
                    if delta==0:static.append(n)
                count+=1
                prev=thumb
    assert not missing,missing
    assert min(low)[0]>0
    report=[f'{count} decoded PNGs  {size[0]} × {size[1]}   {mode}',str(ranges),
            'Lowest standard deviations (180px review):',
            ' '.join(f'd{n} {z:.2f}' for z,n in sorted(low)[:6]),
            'Largest adjacent differences, within each range:',
            ' '.join(f'd{n} {z:.2f}' for z,n in sorted(flashes,reverse=True)[:10]),
            f'Identical consecutive thumbnails: {len(static)}']
    print('\n'.join(report))
    (Path('review')/(name+'_check.txt')).write_text('\n'.join(report)+'\n')
