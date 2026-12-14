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
    if n.startswith(('Pome •','Apple • flesh')):return 3
    if n.startswith(('Apple • stem','Birch','Binding','Shaft','Twine','Spur')):return 4
    if n.startswith(('Wind • Bow','Wind • Stock','Apron •','Loop •','Felt • ribbon','Taffeta','Gathered loop','Sash','Trailing cord','Ribbon','Temple ribbon','Obi','Grosgrain','Pin')):return 5
    if n.startswith(('Felt','Cuff • lip','Bodice','Belt','Dress')):return 6
    if n.startswith(('Side fall','Lappet','Crown','Fringe','Bangs','Layered','Back •','Hair •','Wind •','Trailing •','Tapered','Nape •')):return 1
    if n.startswith(('Dorsal','Neck','Profile','Ear','Thenar','Metacarpal','Elbow','Forearm','Upper arm','Deltoid','Hand','Index','Thumb','Gripping','Middle','Ring','Little','Palm','Carpus','Wrist','Digit')):return 2
    if n.startswith('Oral'):return 7
    if n.startswith('Stardust'):return 255
    return 0
def view(m,aim,span,angle,elev):
    u=radians(angle);v=radians(elev)
    delta=Vector((sin(u)*cos(v),-cos(u)*cos(v),sin(v)))*7
    matrix=(Matrix.Translation(aim+delta)@(-delta).to_track_quat('-Z','Y').to_matrix().to_4x4()).inverted()
    matrix=matrix@root.matrix_world.inverted()
    m.draw(matrix,span,0)
    tags=m.color.copy()
    m.draw(matrix,span,1)
    tags[m.depth < -1e5]=255
    im=Image.fromarray(rampcol[tags,m.color]).resize((m.w,m.h),Image.Resampling.LANCZOS)
    return im
demo='--sample' in sys.argv
shot=shots(['overture'])[1]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('project/'+shot['file']),load_ui=False)
sc=bpy.context.scene
root=sc.objects['Marisa • Root']
visible=set(root.children_recursive)|{sc.objects['Pome • continuous skirt lining']}
for ob in sc.objects:
    if ob.type=='MESH' and ob not in visible:ob.hide_render=True
m=Model(720,540,2)
for i,ob in enumerate(m.obs):m.count[i,2]=color(ob)
for d in range(1063,1599):
    f=(d+1)/2
    if "--finish" in sys.argv and d<1475:continue
    if demo and f not in (532,545,562,585,625,649,665,690,720,748,757,762,767,771,775,781,789,791,794,798):continue
    m.clock(f)
    # A follows the world rig, B follows specific points on the rig.
    u,z,h=track(f,[(532,55,16,4.03),(565,88,12,4.04),(628,117,7,4.1),(673,178,15,4.06),(712,242,19,4.06),(759,290,10,4.18)])
    target=Vector((0,.014,1.235))
    a,b,w,y,x=track(f,[(532,-72,7,1.49,-.277,1.754),(559,-105,7,1.74,.059,1.523),(592,-127,13,1.62,.25,1.414),(627,-100,2,1.43,.437,1.31),(654,-75,7,1.55,.189,1.39),(678,-63,18,1.58,-.49,1.178),(706,-98,19,1.39,-1.075,.923),(729,-120,16,1.52,-.883,.942),(759,-125,11,1.87,-.49,1.22)])
    focus=Vector((0,y,x))
    if f>748:
        local=root.matrix_world.inverted()
        fruit=local@sc.objects['Pome • continuous skirt lining'].matrix_world@Vector((0,0,1.15))
        hand=local@sc.objects['Wrist.R.001'].matrix_world.translation
        point=hand.lerp(fruit,.326)
        g=ramp(f,749,773);g2=ramp(f,753,772)
        target=target.lerp(point+Vector((0,.12,0)),g)
        h+=(1.11-h)*g
        z+=19*g;u+=32*g
        a+=194*g2;b+=3.3*g2
        w+=(.586-w)*g2
        w+=.45*ramp(f,791,800)
        focus=focus.lerp(point,g2)
    out=Image.new('RGB',(1440,540))
    out.paste(view(m,target,h,u,z));out.paste(view(m,focus,w,a,b),(720,0))
    out.save(dest/f'{d:05d}.png',compress_level=1)
