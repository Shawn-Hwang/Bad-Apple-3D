"""Evaluate the two-hand section directly from a 30 Hz shot, on the 60 Hz grid."""
import os,sys,json
from pathlib import Path
sys.path[:0]=[os.path.abspath('src')]
from render import Model,bpy
a,b=map(int,sys.argv[sys.argv.index('--')+1:])
assert 12532<=a<=b<=12635
s=bpy.context.scene
assert s.render.fps==30 and s.get('interlace8')
assert any(o.get('opposition') for o in s.objects)
shutters=json.loads(Path('project/shutter.json').read_text())['closing/finale']
model=Model(1440,1080,2)
for d in range(a,b+1):
    sh=max([v for l,r,v in shutters if l<=(d-1)/60<=r]+[0.])
    file=Path('renders/master')/f'{d:05d}.png'
    assert not file.is_symlink()
    im=model.frame((d+1)/2,0,sh,True)
    im.save(file,compress_level=1)
    print(d,flush=True)
