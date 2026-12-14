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
    ('#753c36','#d37164'), # trim
    ('#008073','#91ffe8'), # wake
    ('#a15813','#ffdd60'), # signal
    ('#1f6e80','#a9e2e7'), # iron blue
    ('#855654','#e9b188')] # lining
def rgb(s):return np.array(tuple(bytes.fromhex(s[1:])))
rampcol=np.zeros((256,256,3),'uint8')
for j,(shade,lit) in enumerate(swatches):
    for i in range(256):
        w=max(0,min(1,(i-45)/190))
        rampcol[j,i]=np.floor(rgb(shade)*(1-w)+rgb(lit)*w+.5)
rampcol[255,:]=(232,238,241)
def color(ob):
    n=ob.name
    if n.startswith(('Lantern','Phantom •','Silver','Crescent','Line of light','Finial')):return 8
    if n.startswith(('Light wave •','Leaf','Fan •','Jade •')):return 9
    if n.startswith(('Light arc','Orbit','Ring','Rib','Ribbon of light','Cap','Sash end')):return 10
    if n.startswith(('Petal • Ferry','Foam')):return 4
    if n.startswith(('Crown','Bob •','Layered','Front curl','Round nape','Back •','Bangs',
                     'Side ponytail','Nape •','Hair •','Back lock','Bell •','Kiss curl',
                     'Sailing fibre','Ribbon in wind','Plume •')):return 1
    if n.startswith(('Sash • knot','Gathered loop','Ribbon tail','Hairpin •','Peak','Spring',
               'Padded crown','Turning brim','Turned brim','Pleat','Braided cord','Airstream •')):return 5
    if n.startswith(('Face','Nose','Ear','Neck','Thenar','Metacarpal','Elbow','Forearm','Upper arm',
             'Deltoid','Hand','Index','Thumb','Gripping','Middle','Ring','Little','Palm','Carpus','Wrist',
             'Digit','Knuckle','Thigh','Calf','Patella')):return 2
    if n.startswith(('Boot','Dress','Bodice','Blazer','Kimono drape','Silk mantle','Balloon','Jacket')):return 6
    if n.startswith(('Flying hem','Belt','Pleated crown','Fold •','Sleeve cuff','Waist fold','Gust •')):return 7
    return 0

def view(m,aim,span,angle,elev,basis=None):
    u=radians(angle);v=radians(elev)
    delta=Vector((sin(u)*cos(v),-cos(u)*cos(v),sin(v)))*7
    orient=(-delta).to_track_quat('-Z','Y').to_matrix()
    if basis is not None:
        delta=basis@delta
        orient=basis@orient
    matrix=(Matrix.Translation(aim+delta)@orient.to_4x4()).inverted()
    m.draw(matrix,span,0)
    tags=m.color.copy()
    m.draw(matrix,span,1)
    tags[m.depth < -90*m.w*m.aa/span]=255
    return Image.fromarray(rampcol[tags,m.color]).resize((m.w,m.h),Image.Resampling.LANCZOS)

# The inspection rig isolates the relevant actor and props at their original
# world matrices. The second camera takes a different side of the action.
CASES={
 14:(3511,3684,1741,['Youmu • Root','Phantom','Ray']),
 15:(3937,4134,1917,['Yuyuko • Root','Pleated fan']),
 16:(4405,4608,2126,['Fold • heel']),
 17:(4705,4824,2356,['Eiki • Root']),
 18:(7393,7584,3594,['Reisen • Root','Wind • Root','Pulse • travelling head',
                   'Stroke • illuminated trace','Stroke • released light','Stroke • recoil']),
 20:(7975,8112,3962,['Attendant • Kanako'])
}
shots_by_start={x['start']:x for x in shots(['scarlet','lunar'])}
def inspection(which):
    _,_,start,roots=CASES[which]
    tag=shots_by_start[start]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('project/'+tag['file']),load_ui=False)
    s=bpy.context.scene
    include=set()
    for title in roots:
        r=s.objects[title]
        include.add(r)
        include.update(r.children_recursive)
    for o in s.objects:
        if o.type=='MESH' and o not in include:o.hide_render=True
    m=Model(720,540,2)
    for i,ob in enumerate(m.obs):m.count[i,2]=color(ob)
    return m

def perspectives(m,which,f):
    def obj(name):return m.s.objects[name]
    def pos(name):return obj(name).matrix_world.translation.copy()
    def up(z):return Vector((0,0,z))
    left,right,*_=CASES[which]
    progress=ramp(f,(left+1)/2,(right+1)/2)
    if which==14:
        body=pos('Youmu • Root')
        aim=body+Vector((-.122,0,1.167))
        near=pos('Head').lerp(pos('Phantom'),.533)
        return (aim,3.751,43-77*progress,13),(near,2.17,106+51*progress,15)
    if which==15:
        focus=pos('Head.001').lerp(pos('Pleated fan'),.607)
        close=pos('Head.001')-up(.061)
        return (focus,2.548,-86-19*progress,14),(close,1.19,127-62*progress,10+9*progress)
    if which==16:
        hull=pos('Fold • heel')+up(.369)
        person=pos('Komachi • Root')
        close=person.lerp(pos('Head.002'),.612)
        return (hull,6.139,26+58*progress,19+8*progress),(close,2.31,202+63*progress,12)
    if which==17:
        center=pos('Eiki • Root')+up(1.054)
        return (center,3.22,-43+53*progress,11),(pos('Head')-up(.088),1.427,66+48*progress,7)
    if which==18:
        to_wind=ramp(f,3744.4,3754.4)
        anchor=pos('Reisen • Root').lerp(pos('Wind • Root'),to_wind)
        big=ramp(f,3736,3747)*(1-ramp(f,3751,3759))
        point=pos('Index • point of light').lerp(pos('Stroke • palm centre'),to_wind)
        face=pos('Head.003').lerp(pos('Head.004'),to_wind)
        delta=track(f,[(3697,.2),(3717,.24),(3726,.369),(3733,.442),(3744,.471),
                         (3750,.558),(3756,.221),(3766,.367),(3772,.427),(3786,.25)])
        close=face.lerp(point,delta[0])
        near=track(f,[(3697,2.082,-49,9),(3715,1.916,-82,14),
             (3730,1.904,-129,19),(3742,1.85,-124,12),
             (3749,3.673,-75,9),(3756,2.817,-59,11),(3766,2.463,-66,10),
             (3774,2.631,-82,12),(3793,2.437,-93,9)])
        left=anchor+Vector((-.228+.266*to_wind,0,1.219-.185*to_wind))
        return (left,3.996+2.064*big,25-67*progress+34*ramp(f,3746,3764)+24*ramp(f,3773,3792),12),(close,*near)
    if which==20:
        a=obj('Attendant • Kanako')
        frame=obj('Courtyard').matrix_world.to_3x3().normalized()
        s=a.matrix_world.to_scale().x
        tip=a.matrix_world.translation+frame@up(s)
        close=pos('Head.005')-frame@up(.057*s)
        return (tip,s*3.17,-44+39*progress,13,frame),(close,1.013*s,15+125*progress,11,frame)

def sample(which,lo,hi):
    if which==18:
        return [3699,3714,3722,3727,3735,3744,3749,3753,3757,3761,3763,3765,3766,3767,3768,3769,3770,3771,3772,3773,3775,3787]
    return [(lo+k*(hi-lo)//4+1)/2 for k in range(5)]

def main():
    p=argparse.ArgumentParser()
    p.add_argument('units',nargs='*',type=int,default=list(CASES))
    p.add_argument('--sample',action='store_true')
    p.add_argument('--skip',action='store_true')
    p.add_argument('--lo',type=int,default=0)
    p.add_argument('--hi',type=int,default=20000)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    target=Path('.cache/labpreview') if a.sample else dest
    target.mkdir(exist_ok=True,parents=True)
    for which in a.units:
        lo,hi,*_=CASES[which]
        tests=sample(which,lo,hi)
        frames=[d for d in range(max(a.lo,lo),min(a.hi,hi)+1) if not a.sample or (d+1)/2 in tests]
        if not frames:continue
        m=inspection(which)
        for d in frames:
            path=target/f'{d:05d}.png'
            if a.skip and path.exists():continue
            f=(d+1)/2
            m.clock(f)
            poses=perspectives(m,which,f)
            out=Image.new('RGB',(1440,540))
            for j,params in enumerate(poses):out.paste(view(m,*params),(j*720,0))
            out.save(path,compress_level=1)
            if d%100==0:print(d,flush=True)
        print(which,len(frames),flush=True)
if __name__=='__main__':main()
