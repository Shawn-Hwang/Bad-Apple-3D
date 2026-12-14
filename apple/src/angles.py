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
    ('#912c29','#ff8060'), # fruit
    ('#513730','#b4885f'), # wood
    ('#5c475a','#d8938d'), # ribbons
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
    if n.startswith('Apple • flesh'):return 3
    if n.startswith(('Apple • stem','Birch','Binding','Shaft','Twine','Spur')):return 4
    if n.startswith(('Felt • ribbon','Taffeta','Gathered loop','Sash','Trailing cord','Ribbon','Temple ribbon','Obi','Grosgrain','Pin')):return 5
    if n.startswith(('Felt','Cuff • lip','Bodice','Belt','Dress')):return 6
    if n.startswith(('Side fall','Lappet','Crown','Fringe','Bangs','Layered','Back •','Hair •','Wind •','Trailing •','Tapered','Nape •')):return 1
    if n.startswith(('Neck','Profile','Ear','Thenar','Metacarpal','Elbow','Forearm','Upper arm','Deltoid','Hand','Index','Thumb','Gripping','Middle','Ring','Little','Palm','Carpus','Wrist','Digit')):return 2
    if n.startswith('Oral'):return 7
    if n.startswith('Stardust'):return 255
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
for chapter in ['offer','bite']:
    if '--only' in sys.argv and chapter!=sys.argv[sys.argv.index('--only')+1]:continue
    shot=shots([chapter])[0]
    m=load_shot(shot,2,720,540)
    for i,ob in enumerate(m.obs):m.count[i,2]=color(ob)
    def pos(name):return m.s.objects[name].matrix_world.translation.copy()
    tests=[212,229,294,335,357,358,361] if chapter=='offer' else [445,470,489,502,509,516,528]
    for d in range(shot['start']*2-1,shot['end']*2+1):
        f=(d+1)/2
        if demo and f not in tests:continue
        if "--pickup" in sys.argv and d < 707:continue
        m.clock(f)
        head=pos('Head');apple=pos('Apple • centre');lips=pos('Lip • upper contact')
        if chapter=='offer':
            u,z,h=track(f,[(211,21,7,1.842),(264,47,9,1.68),(299,57,5,1.56),(344,74,2,1.848),(366,103,3,2.06)])
            target=Vector((0,-.206,1.456))
            if f>346:target.z+=.29*ramp(f,346,364)
            a,b,w,g=track(f,[(211,-48,12,.69,.0),(225,-61,12,.685,.015),(242,-72,7,.663,.09),(279,-81,1,.556,.41),(294,-83,-2,.50,.43),(317,-74,0,.57,.4),(341,-49,6,.733,0),(357,-65,9,.749,0),(362,-71,16,.888,0)])
            near=apple.lerp(lips,g)
            near.z-=.024
            if f>357:near=near.lerp(pos('Wrist.L'),ramp(f,357,359.5))
        else:
            u,z,h=track(f,[(445,-34,5,2.64),(470,-58,3,2.96),(485,-67,2,2.1),(520,-73,4,1.92),(532,-59,7,2.36)])
            target=Vector((0,-.111,1.264))
            a,b,w,g=track(f,[(445,53,-12,.629,.02),(469,62,10,.723,.05),(482,71,13,.65,.205),(499,79,6,.50,.334),(510,84,1,.453,.355),(519,87,1,.455,.363),(532,69,9,.547,.331)])
            near=apple.lerp(lips,g)
        out=Image.new('RGB',(1440,540))
        out.paste(view(m,target,h,u,z));out.paste(view(m,near,w,a,b),(720,0))
        out.save(dest/f'{d:05d}.png',compress_level=1)
