"""Two independent 3D inspection cameras, from the actual .blend.

d is 60 Hz delivery time. The camera and isolation choices here have no
effect on the film. Actor controls and mesh shape keys are evaluated by
Blender; visibility and clay palettes apply in the inspection copy only.
"""
from pathlib import Path
import os,sys
sys.path.insert(0,os.path.abspath('src'))
from render import Model,Image,Matrix,np,bpy,shots
from closing_motion import sample
from overlap import smooth
from math import radians,sin,cos
from mathutils import Vector
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--sample',action='store_true')
parser.add_argument('--lo',type=int,default=8821)
parser.add_argument('--hi',type=int,default=12456)
parser.add_argument('--skip',action='store_true')
parser.add_argument('--out',type=Path,default=Path('.cache/lab'))
parser.add_argument('--master',type=Path)
parser.add_argument('--aa',type=int,default=2)
opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
opts.out.mkdir(exist_ok=True,parents=True)
swatches=[
 ('#677689','#e2e8ef'), # linen
 ('#233043','#738197'), # hair
 ('#ab7f6c','#fff1d7'), # skin
 ('#976322','#ffd355'), # metal or fruit
 ('#592e21','#e27c47'), # lacquer
 ('#703851','#e18698'), # silk ribbons
 ('#16212f','#52697d'), # felt
 ('#753c36','#d37164'), # lips
 ('#1b5869','#67bbbd'), # pleats
 ('#26486a','#66c9e9'), # liquid
 ('#2e2457','#9686c9'), # parasol
 ('#453a32','#9e8968')] # travel gear
def rgb(s):return np.array(tuple(bytes.fromhex(s[1:])))
rampcol=np.zeros((256,256,3),'uint8')
for j,(shade,lit) in enumerate(swatches):
    for i in range(256):
        w=max(0,min(1,(i-45)/190))
        rampcol[j,i]=np.floor(rgb(shade)*(1-w)+rgb(lit)*w+.5)
rampcol[255,:]=(232,238,241)
def color(ob):
    n=ob.name
    if n.startswith(('Apron','Fitted yoke','Silk waist','Doll cape')):return 8
    if n.startswith(('Flask','Bulb')):return 4
    if n.startswith(('Glazed','Braided','Lashing','Spiral • binding','Link')):return 3
    if n.startswith(('Handle','Crescent')):return 4
    if n.startswith(('Nectar','Meniscus')):return 9
    if n.startswith(('Philtrum','Sternum','Collar • left','Face','Nasal','Neck','Nose','Ear','Cheek • lips','Thenar','Metacarpal','Elbow',
                     'Forearm','Upper arm','Deltoid','Hand','Index','Thumb','Gripping','Middle',
                     'Ring','Little','Palm','Carpus','Wrist','Digit','Heel','Knuckle','Thigh','Patella','Calf')):return 2
    if n.startswith(('Windblown','Fitted yoke','Bell sleeve','Puffed','Sleeve','Linen','Cuff','Flared','Apron')):return 0
    if n.startswith(('Sash','Ribbon','Gathered','Wind knot','Temple ribbon','Hairband','Trailin','Side cord','Lace','Pom')):return 5
    if n.startswith(('Crown','Fringe','Temple','Bangs','Layered','Back •','Hair','Nape','Accidental','Combed',
                     'Wind layers','Wind lock','Flyaway','Waved','Cheek','Rolled knot','Rolled under','Forelock',
                     'Silkier','Gusset','Ear lock','Tucked','Bob','Framing','Cascad','Loose','Lock','Looped')):return 1
    if n.startswith(('Scalloped silk','Spoke','Wrapped silk','Closure')):return 10
    if n.startswith(('Rolled brim','Straw hat','Peach','Cap ring','Button','Chain','Lacquered')):return 3
    if n.startswith(('Spiral','Twist','Cover','Flourish','Gourd','HYOTAN','Hyotan','Stem','Handle','Coil','Lip band')):return 4
    if n.startswith(('Leeward hem','Felt','Hat point','Tokin','Raven','Wing','Feather','Velvet','Brim','Boater',
                     'Dress','Belt','Boot','Visor','Shadow')):return 6
    if n.startswith(('Bodice','Water','Tunic','Run','Pleat','Ruffled','Layer','Fitted sleeve','Strap')):return 8
    if n.startswith(('Pack','Travel','Canvas','Buckl','Case','Pocket','Satchel','Backpack','Ruck','Leather')):return 11
    return 0
def ramp(f,l,r):return smooth((f-l)/(r-l))
def pick(root,prefix):
    return next(o for o in root.children_recursive if o.name.startswith(prefix))
def bag(*roots):
    return set().union(*({o,*o.children_recursive} for o in roots))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(opts.master or Path('project')/shots(['autumn'])[0]['file']),load_ui=False)
sc=bpy.context.scene
obj=sc.objects
actors={n:obj[n+' • Root'] for n in ('Tenshi','Aya','Suika','Alice','Shanghai • Nitori','Yuuka','Elly','Marisa','Reimu') if obj.get(n+' • Root')}
def inspect(items):
    for o in sc.objects:
        if o.type=='MESH':o.hide_render=o not in items
    m=Model(720,540,opts.aa)
    for j,o in enumerate(m.obs):m.count[j,2]=color(o)
    return m

def view(m,basis,aim,width,yaw,pitch):
    """Camera orbit measured in the local 3-D set. Normalize only its
    framing, so the doll, the pouring stage and the full-height actors
    share the same viewing scale in the proof."""
    B=basis.matrix_world if hasattr(basis,'matrix_world') else basis
    centre=B.inverted()@Vector(aim)
    a=radians(yaw);e=radians(pitch)
    arm=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*8
    M=B@Matrix.Translation(centre+arm)@(-arm).to_track_quat('-Z','Y').to_matrix().to_4x4()
    camera=M.inverted()
    m.draw(camera,width,0)
    tags=m.color.copy()
    m.draw(camera,width,1)
    tags[m.depth<-198*m.w*m.aa/width]=255
    pic=Image.fromarray(rampcol[tags,m.color])
    if m.aa>1:pic=pic.resize((m.w,m.h),Image.Resampling.LANCZOS)
    return pic

def at(o,x=0,y=0,z=0):return o.matrix_world@Vector((x,y,z))
def mix(a,b,w):return a.lerp(b,w)
def base(r):
    return Matrix.Translation(at(r))@Matrix.Scale(r.matrix_world.to_scale().x,4)
def garden_hold(f):
    return sample([(5587,0),(5611,0),(5615,36),(5618,51),(5624,63),(5630,76),(5637,90)],f)[0]

def inspector(label):
    if label=='turn':
        a=actors['Tenshi'];m=inspect(bag(a));h=pick(a,'Head');hand=pick(a,'Wrist.R')
        def shot(f):
            # A fixed outside angle shows the feet through the turn. A low
            # opposing lens follows the cheek and the throwing hand.
            # The figure is scaled to 1/100000 in its pocket while the
            # fan is closing. Undo that staging scale for inspection.
            if f<4418:
                a.scale=(1.,1.,1.)
                bpy.context.view_layer.update()
            B=base(a)
            u,z,w=sample([(4411,24,11,3.19),(4452,32,8,2.637),(4484,26,12,3.17),
                     (4516,19,10,2.68),(4546,21,10,1.625),(4561,18,13,1.615)],f)
            k=ramp(f,4504,4544)
            L=at(a,0,0,1.109+.203*ramp(f,4411,4452)*(1-ramp(f,4452,4481))+.414*k)
            u2,z2,w2=sample([(4411,106,3,1.608),(4453,104,-3,1.199),(4476,69,1,1.556),
                    (4501,-24,4,1.734),(4531,-36,2,1.387),(4548,-48,8,1.083),(4561,-55,7,1.139)],f)
            R=mix(at(h,0,0,-.092),at(hand,0,0,-.057),.17*ramp(f,4531,4547))
            return view(m,B,L,w,u,z),view(m,B,R,w2,u2,z2)
        return m,shot
    if label=='release':
        a=actors['Aya'];free=obj['Quill • living spiral'];R=obj['III • Raven']
        seat=next(o for o in obj if o.name.startswith('Spiral horn') and len(o.constraints))
        m=inspect(bag(a,seat))
        palm=pick(a,'Wrist.L')
        def shot(f):
            q=at(free,.037,0,0)
            grip=at(palm,0,0,-.09)
            z=1.496+.12*ramp(f,4750,4785)+.837*ramp(f,4791,4811)
            w=1.912+1.189*ramp(f,4787,4809)
            L=at(R,-.229,0,z)
            w2=sample([(4750,1.128),(4776,.783),(4788,.562),(4795,.798),(4810,.733)],f)[0]
            C=mix(grip,q,.438+.562*ramp(f,4790,4797))
            return view(m,R,L,w,-34+23*ramp(f,4757,4811),14),view(m,R,C,w2,21-13*ramp(f,4753,4811),-9)
        return m,shot
    if label=='pour':
        a=actors['Suika'];m=inspect(bag(a,obj['Nectar']))
        rim=obj['Pour line • lip'];lip=obj['Landing point • lower lip']
        n=obj['Nectar']
        def shot(f):
            # The left camera includes the footwork and the entire flask.
            # Both sight-lines track the *same* droplet as it leaves the set.
            # Its centre passes the hanging lip before the proof zoom.
            mid=mix(at(rim),at(lip),.46)
            q=at(n,0,0,.026)
            # The full-size girl travels offstage below the macro framing.
            # Keep the two cameras relative to the scale of the main stage.
            widen=max(0,(n.matrix_world.to_scale().x/a.matrix_world.to_scale().x-.492))
            aim=mix(at(a,0,-.141,1.242+.072*ramp(f,4947,4971)),mid,ramp(f,5025,5040))
            L=mix(aim,q,ramp(f,5032,5043))
            w=sample([(4931,3.579),(4957,3.65),(4972,3.889),(5024,3.948),
                        (5031,3.548),(5038,1.156),(5042,.486),(5047,.112),(5049,.081),(5056,.071)],f)[0]
            w+=widen*.068
            w2=sample([(4931,1.527),(4953,1.417),(4983,1.385),(4997,1.001),
                       (5009,.502),(5019,.243),(5025,.126),(5031,.067),
                       (5038,.046),(5045,.052),(5055,.067)],f)[0]
            R=mix(mid,at(rim),ramp(f,5002,5026))
            R=mix(R,q,ramp(f,5022,5037))
            return view(m,a,L,w,52+34*ramp(f,4931,5044),6),view(m,a,R,w2+widen*.035,-54-24*ramp(f,4936,5040),-8)
        return m,shot
    if label=='doll':
        a=actors['Alice'];b=actors['Shanghai • Nitori'];m=inspect(bag(a,b,obj['Nectar']))
        for j,o in enumerate(m.obs):
            if o.name.startswith('Nectar'):m.count[j,2]=6
        def shot(f):
            L=at(a,0,-.161,1.457)
            R=mix(at(b,0,0,1.445),at(a,0,-.117,1.682),.34)
            k=ramp(f,5083,5152)
            return view(m,a,L,2.318-.301*k,34+73*k,13),view(m,a,R,1.324-.076*k,-73-36*k,3)
        return m,shot
    if label=='run':
        a=actors['Shanghai • Nitori'];S=obj['VI • Flight']
        m=inspect(bag(a)|set(o for o in obj if o.name.startswith('Soft ground')))
        def shot(f):
            L=at(a,0,0,1.018)
            R=at(a,0,.021,1.086)
            return view(m,S,L,3.457,-24+36*ramp(f,5228,5317),11),view(m,a,R,3.244,-134+78*ramp(f,5221,5323),8)
        return m,shot
    if label=='parasol':
        a=actors['Yuuka'];S=obj['VII • Garden'];m=inspect(bag(a))
        p=obj['Parasol hinge']
        def shot(f):
            k=ramp(f,5608,5629)
            ctr=at(a,0,0,1.244)
            tip=at(p,0,0,.581)
            L=mix(ctr,tip,.234)
            R=mix(at(a,0,0,1.499),tip,.38)
            # Both cameras are fixed in the garden, never parented to a wrist.
            return view(m,S,L,3.809,garden_hold(f),9),view(m,S,R,3.136,-31-29*k,28+11*k)
        return m,shot
    if label=='arc':
        a=actors['Elly'];S=obj['VIII • Harvest'];p=obj['Long arc']
        m=inspect(bag(a,p,obj['Fold']))
        h=pick(a,'Head')
        def shot(f):
            cg=mix(at(a,0,0,1.234),at(p,-.284,0,-.332),.36)
            hands=mix(at(pick(a,'Wrist.R')),at(pick(a,'Wrist.L')),.5)
            u,w=sample([(5655,2.194,1.028),(5683,2.371,1.187),(5698,2.967,1.375),(5715,3.847,1.636),(5748,3.642,1.499)],f)
            k=ramp(f,5681,5711)
            L=mix(hands,cg,.31+.69*k)
            R=mix(hands,at(h,0,0,-.065),.858*ramp(f,5675,5730))
            return view(m,S,L,u,27-23*k,14),view(m,S,R,w,-22-16*k,3+6*k)
        return m,shot
    if label=='duet':
        a=actors['Marisa'];b=actors['Reimu']
        M=inspect(bag(a));R=inspect(bag(b))
        # Actor bases differ by 180 degrees. The view rotates with each
        # stage's local up, keeping both profiles upright at the same time.
        pole=obj['Inverted axis'];frame=obj['XI • Ink']
        def shot(f):
            k=ramp(f,6157,6228)
            L=at(a,0,0,1.702-.207*k)
            U=at(b,0,0,1.514)
            return view(M,pole,L,2.324,-27+46*k,8),view(R,frame,U,2.168,35-68*k,11)
        return M,shot
    raise ValueError(label)

segments=[('turn',8821,9120),('release',9499,9624),('pour',9861,10112),
          ('doll',10165,10302),('run',10441,10644),('parasol',11137,11308),
          ('arc',11309,11496),('duet',12301,12456)]
samples=[4411,4425,4451,4487,4527,4547,4551,4556,4560,
         4750,4774,4788,4791,4793,4797,4804,4812,4931,4944,4954,4961,4968,4973,4980,4990,4998,5007,5018,5023,5028,5030,5031,5033,5038,5044,5049,5052,5056,
         5083,5099,5113,5130,5151,5221,5229,5236,5254,5266,5282,5300,5322,
         5569,5588,5597,5606,5612,5623,5633,5654,5655,5663,5671,5690,5703,5718,5748,
         6151,6168,6187,6201,6217,6228]
for label,l,r in segments:
    idx=[d for d in range(max(l,opts.lo),min(r,opts.hi)+1)
         if (not opts.sample or (d+1)/2 in samples) and (not opts.skip or not (opts.out/f'{d:05d}.png').is_file())]
    if not idx:continue
    print(label,len(idx),flush=True)
    model,shot=inspector(label)
    for d in idx:
        f=(d+1)/2;model.clock(f)
        a,b=shot(f)
        out=Image.new('RGB',(1440,540))
        out.paste(a);out.paste(b,(720,0))
        out.save(opts.out/f'{d:05d}.png',compress_level=1)
