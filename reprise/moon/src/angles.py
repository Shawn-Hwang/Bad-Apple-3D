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
    if n.startswith(('Nape •','Crown','Airy fringe','Occipital','Kaguya •','Eirin •','Hime •')):return 1
    if n.startswith(('Silk •','Pleated crown','Fold •','Sleeve cuff','Belt')):return 5
    if n.startswith(('Face','Nose','Ear','Neck','Thenar','Metacarpal','Elbow','Forearm','Upper arm','Deltoid','Hand','Index','Thumb','Gripping','Middle','Ring','Little','Palm','Carpus','Wrist','Digit','Knuckle')):return 2
    if n.startswith(('Boot','Dress','Bodice','Harvest moon')):return 6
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
# Left camera follows the entire terrace from an oblique dolly.
# The second camera moves around the hair and into the rising hand.
demo='--sample' in sys.argv
shot=shots(['lunar'])[0]
m=load_shot(shot,2,720,540)
for i,ob in enumerate(m.obs):m.count[i,2]=color(ob)
def pos(name):return m.s.objects[name].matrix_world.translation.copy()
tests=[2965,2988,3009,3055,3113,3124,3138,3148,3158,3173,3200,3245,3266,3272,3275,3289,3300]
for d in range(5929,6601):
    f=(d+1)/2
    if demo and f not in tests:continue
    m.clock(f)
    e,k=pos('Eirin • Root'),pos('Kaguya • Root')
    u,z,h=track(f,[(2963,-62,6,3.931),(3052,-55,9,3.888),(3137,-63,8,4.037),
                   (3237,-55,5,3.902),(3300,-60,10,4.011)])
    target=e.lerp(k,.5)+Vector((0,0,1.026))
    a,b,w,dz=track(f,[
        (2965,57,24,1.992,.335),(2992,35,15,1.762,.317),(3048,46,10,1.882,.277),
        (3103,28,15,1.725,.302),(3121,39,16,1.72,.297),(3133,60,14,2.51,.41),
        (3146,69,6,3.15,.578),(3160,60,16,2.41,.45),(3182,52,14,2.4,.486),
        (3233,31,13,1.62,.28),(3259,41,14,1.223,.173),(3271,38,19,1.616,.199),
        (3285,24,24,1.337,.114),(3300,37,21,1.122,.031)])
    near=pos('Head').lerp(pos('Head.001'),ramp(f,3128,3165))
    near.z-=dz
    near=near.lerp(pos('Wrist.L.001'),.52*ramp(f,3271,3297))
    out=Image.new('RGB',(1440,540))
    out.paste(view(m,target,h,u,z));out.paste(view(m,near,w,a,b),(720,0))
    out.save(dest/f'{d:05d}.png',compress_level=1)
    if d%100==0:print(d,flush=True)
