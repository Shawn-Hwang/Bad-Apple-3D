"""Optional inspection only, two independent cameras and clay ID colours.
Uses saved 3D geometry and skinning. Does not read any video or film frames."""
from pathlib import Path
import sys,os
sys.path.insert(0,os.path.abspath('src'))
from render import *
from inertia import track,ramp
from mathutils import Vector
from math import radians,sin,cos
dest=Path('.cache/lab')
dest.mkdir(exist_ok=True,parents=True)
swatches=[
    ('#677689','#e2e8ef'), # fabric
    ('#233043','#738197'), # hair
    ('#ab7f6c','#fff1d7'), # skin
    ('#976322','#ffd355'), # fruit
    ('#592e21','#e27c47'), # wood
    ('#703851','#e18698'), # ribbons
    ('#16212f','#52697d'), # hat
    ('#753c36','#d37164')] # lips
def rgb(s):return np.array(tuple(bytes.fromhex(s[1:])))
rampcol=np.zeros((256,256,3),'uint8')
for j,(shade,lit) in enumerate(swatches):
    for i in range(256):
        w=max(0,min(1,(i-45)/190))
        rampcol[j,i]=np.floor(rgb(shade)*(1-w)+rgb(lit)*w+.5)
rampcol[255,:]=(232,238,241)
def color(ob):
    n=ob.name
    if n.startswith("Neck") and ob.parent.name.startswith("Violin"):return 4
    if n.startswith("Bore"):return 6
    if n.startswith(('Soundbox','Chinrest','Peg','Scroll','Bowed stick','Tailpiece','Fingerboard','Bridge','Frog','Bow head','String')):return 4
    if n.startswith(('Bell','Piston','Finger pad','Valve','Tuning')):return 3
    if n.startswith(('Rolled','Fringed','Jacket','Sleeve','Loop','Brim','Star','Facet','Hammered','Pin')):return 5
    if n.startswith(('Velvet','Bodice','Belt','Dress','Boot','Case')):return 6
    if n.startswith(('Crown','Fringe','Temple','Bangs','Layered','Back •','Hair','Trailing','Nape','Accidental')):return 1
    if n.startswith(('Face','Neck','Nose','Ear','Thenar','Metacarpal','Elbow','Forearm','Upper arm','Deltoid','Hand','Index','Thumb','Gripping','Middle','Ring','Little','Palm','Carpus','Wrist','Digit','Heel','Knuckle','Thigh','Patella','Calf')):return 2
    return 0
def view(m,aim,span,angle,elev):
    u=radians(angle);v=radians(elev)
    delta=Vector((sin(u)*cos(v),-cos(u)*cos(v),sin(v)))*7
    matrix=(Matrix.Translation(aim+delta)@(-delta).to_track_quat('-Z','Y').to_matrix().to_4x4()).inverted()
    m.draw(matrix,span,0)
    tags=m.color.copy()
    m.draw(matrix,span,1)
    tags[m.depth < -1e5]=255
    im=Image.fromarray(rampcol[tags,m.color]).resize((m.w,m.h),Image.Resampling.LANCZOS)
    return im

demo='--sample' in sys.argv
shot=shots(['lunar'])[0]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('project/'+shot['file']),load_ui=False)
s=bpy.context.scene
# Solo inspection cameras. Keep only the requested actor and the
# complete instrument hierarchy in each view; no changes to the save.
def performer(name):
    cast=set(s.objects[name+' • Root'].children_recursive)
    for ob in s.objects:
        if ob.type=='MESH':ob.hide_render=ob not in cast
    model=Model(720,540,2)
    for i,ob in enumerate(model.obs):model.count[i,2]=color(ob)
    return model
brass=performer('Merlin')
violin=performer('Lunasa')
stage=s.objects['Prismriver • chamber of the moon']
horn=s.objects['Trumpet']
fiddle=s.objects['Violin']
tests=[3345,3357,3367,3379,3396,3422,3446,3478,3483,3487,3497,3505,3511,3524,3552,3576]
for d in range(6689,7153):
    f=(d+1)/2
    if demo and f not in tests:continue
    brass.clock(f)
    u,z,h=track(f,[(3345,-42,12,2.65),(3368,-30,9,2.518),(3397,14,7,1.668),
                   (3447,22,12,1.304),(3484,-37,16,1.312),(3523,2,7,1.244),(3576,31,13,1.429)])
    a,b,w=track(f,[(3345,34,13,2.64),(3368,19,8,2.512),(3397,-21,8,1.592),
                    (3447,6,18,1.41),(3478,26,13,1.384),(3499,-15,7,1.358),(3525,-29,22,1.399),(3576,19,16,1.58)])
    all_aim=stage.matrix_world@Vector((.035,.747,1.122))
    far=all_aim.lerp(stage.matrix_world@Vector((.054,.65,1.597)),ramp(f,3355,3401))
    target=far.lerp(horn.matrix_world@Vector((0,-.121,-.014)),.61*ramp(f,3371,3439))
    strings=stage.matrix_world@Vector((1.354,-.06,1.117+.412*ramp(f,3355,3398)))
    near=strings.lerp(fiddle.matrix_world@Vector((.075,0,.0)),.633*ramp(f,3370,3434))
    out=Image.new('RGB',(1440,540))
    out.paste(view(brass,target,h,u,z));out.paste(view(violin,near,w,a,b),(720,0))
    out.save(dest/f'{d:05d}.png',compress_level=1)
