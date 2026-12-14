"""Draft an isolated 3-D set without serializing the editorial handles.
Example: ./study.sh sky look 512 4418:4476:3 4512:4567:2
Native (30 Hz) source frame numbers, inclusive ranges. No reference video input.
"""
from pathlib import Path
import os,sys,random
sys.path[:0]=[os.path.abspath('src'),os.path.abspath('.tools/lib')]
import stage,autumn,render,bpy,finale
from autumn_seams import Set
area,out,w,*args=sys.argv[sys.argv.index('--')+1:]
w=int(w)
assert w%4==0
dest=Path('.cache')/out;dest.mkdir(exist_ok=True)
stage.seq='autumn'
stage.fast_run=os.getenv('FAST_RUN')=='1'
random.seed(150)
def anchor():
    stage.shot(140,219,'Study',0)
    stage.camera.location.y=-104;stage.camera.data.clip_end=340
if area in ('start','second','full'):
    r=autumn.first_take()
    if area!='start':autumn.second_take(*r)
if area in ('start','second'):
    stage.bg(154.967,0);stage.bg(155,1)
if area in ('end','full'):
    if area=='end':anchor()
    stage.with_mirror=True
    autumn.export_take=lambda *x:None
    autumn.third_take()
if area in ('sky','ink','bottle','doll','run','garden','arc'):
    anchor()
    if area=='sky':
        with Set('II • Turntable',1) as s:autumn.heaven()
    if area=='ink':
        with Set('III • Raven',0) as s:
            q,_,_=autumn.journalist()
            # Dry-run the pen profile before the horn socket is available.
            r=[(-.143,.0012),(-.135,.003),(-.124,.005),(-.107,.011),
               (-.082,.012),(-.03,.012),(.053,.011),(.105,.011),
               (.147,.011),(.164,.012),(.195,.008),(.219,.0004)]
            stage.tube('Nib proxy',q,[(x,0,0) for x,_ in r],[w for _,w in r],n=16)
    if area=='bottle':
        with Set('IV • Over the shoulder',0) as s:autumn.drink()
    if area in ('run','doll'):
        with Set('V • The strings',0) as s:alice,doll,strings,carrier=autumn.marionette()
        if area=='run':
            s.camera();s.park(out_at=174.5)
            with Set('VI • Flight',0,.382,(-.379,0,1.608),(-1.743,0,.145)) as s:autumn.dive(doll,strings)
    if area=='garden':
        with Set('VII • Garden',1) as s:autumn.garden()
    if area=='arc':
        with Set('VIII • Harvest',1) as s:autumn.harvest()
    s.camera()
    stage.bg(140,1-s.ink)
elif area=='disk':
    import json
    item=json.load(open('project/autumn.json'))[0]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('project/'+item['file']),load_ui=False)
model=render.Model(w,w*3//4,int(os.getenv('AA','1')))
if os.getenv('PROBE'):exec(open(os.environ['PROBE']).read())
for arg in args:
    spec=list(map(int,arg.split(':')))
    if len(spec)==1:spec+=[spec[0]]
    if len(spec)==2:spec+=[1]
    for f in range(spec[0],spec[1]+1,spec[2]):
        shutter=max([v for l,r,v in autumn.motion+finale.motion if l<=(f-1)/30<=r]+[0])
        model.frame(f,0,shutter).save(dest/f'{f:04d}.png',compress_level=1)
print(area,out,len(model.obs),'meshes')
