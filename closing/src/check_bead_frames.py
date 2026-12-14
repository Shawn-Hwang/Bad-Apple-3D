"""Read-only rebuild test for the flask segment. Run after film.sh:
AA=2 PROBE=src/check_bead_frames.py ./study.sh full verify 1440
study.sh provides the fresh Blender scene and its rendering model.
"""
from PIL import Image, ImageStat, ImageChops
from check_lastdrop import check
check(model)
samples=(9601,9663,9711,9752,9811,9861,9907,9947,9948,9949,
         9950,9951,9952,9995,10057,10058,10059,10060,10061,10068,
         10076,10080,10094,10102,10108,10111,10115,10134,10165,10180)
errors=[]
for d in samples:
    f=(d+1)/2
    shutter=max([v for l,r,v in autumn.motion+finale.motion if l<=(f-1)/30<=r]+[0])
    draft=model.frame(f,0,shutter)
    with Image.open(Path('.cache/hd')/f'{d:05d}.png') as exact:
        delta=ImageStat.Stat(ImageChops.difference(draft,exact)).mean[0]
    errors.append(delta)
    print('SOURCE-TEST',d,'delta%.7f'%delta)
assert max(errors)<.01, 'Rebuild differs from the latest film.sh output'
