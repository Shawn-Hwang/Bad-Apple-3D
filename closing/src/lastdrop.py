"""Suika's last sip. All positions on the local physical set are in metres.
F is a 1-based 30 Hz authoring frame. The lip, knuckles and rim follow
different arcs. Only one moving fluid body survives the final handoff.
"""
from stage import *
from closing_motion import sample,t,turn,travel,lens
from overlap import smooth
from mathutils import Vector,Matrix
from autumn_seams import shape
from bead_axis import pitch
import stage

def weight(f,l,r):return smooth((f-l)/(r-l))

def headdress(a):
    # Head-local sockets. The near horn carries a helical binding, the
    # far horn a broad tie with two separate cloth points. Depth separates
    # the shafts naturally on the pitch back.
    for h in (o for o in a.head.children if o.name.startswith('Spiral horn')):
        i=1 if h.location.x>0 else -1
        root=node('Knotted silk • horn',h)
        for f,s in ([(4943,.00001),(4954,.31),(4968,1)] if i>0 else [(4921,.000001),(4937,.9),(4953,1)]):
            key(root,t(f),s=s)
        # A retaining cord follows the tapered shaft with three wide loops.
        if i>0:
            turn(h,(4918,0,0,52),(4934,0,1,51),(4950,0,4,51),
                 (4959,0,1,47),(4966,2,2,37),(4973,0,0,-6),
                 (4981,0,1,-6),(4994,0,2,-4),(5005,0,3,-3),(5016,0,6,0))
            travel(h,(4923,.129,.026,.129),(4953,.123,.02,.116),
                   (4975,.134,-.018,.118),(5001,.134,-.022,.115))
            d=Vector((.577,.04,.437)).normalized()
            v=d.cross(Vector((0,1,0))).normalized();w=d.cross(v)
            line=[];radii=[]
            for j in range(132):
                u=j/131
                ang=u*tau*3.42+1.14
                s=.041+.682*u
                radius=.065-.042*u+.002*sin(pi*u)
                p=d*s+Vector((0,.017*sin(pi*u),-.006*sin(pi*u)))
                line.append(p+radius*(v*cos(ang)+w*sin(ang)))
                radii.append(.011-.0053*u)
            tube('Spiral • binding',root,line,radii,n=10)
            for j in (.25,.465):
                p=d*j
                ball('Lacquered bead',root,p,(.012,.021,.014),n=18)
        else:
            turn(h,(4918,0,0,-52),(4934,0,-1,-51),(4950,0,-4,-51),
                 (4959,0,-1,-48),(4966,2,-1,-41),(4973,1,3,-19),
                 (4981,2,4,-18),(4994,1,5,-23),(5005,1,8,-26),
                 (5016,2,8,-26))
            travel(h,(4923,-.129,.026,.129),(4953,-.135,.024,.123),
                   (4975,-.121,.034,.068),(5001,-.13,.026,.072))
            for j in range(2):
                k=j*2-1
                paths=[(-.399,.04,.313),(-.447,.04,.320),
                       (-.494,.061+.029*k,.358),(-.574,.09+.048*k,.405),
                       (-.649-.023*k,.115+.051*k,.433-.021*k)]
                obj=tube('Ribbon • fork',root,paths,[.015,.044,.034-.008*k,.019-.008*k,.0008],n=14)
                unfurl=shape(obj,'Turned tie',[(t(4933),1),(t(4967),1),(t(4974),0)])
                for m,v in enumerate(unfurl.data):
                    u=(m//14)/4
                    v.co.y+=u*(.022-.022*k)
                    v.co.z-=u*(.102+.013*k)
                    v.co.x+=u*.059
            turn(root,(4956,0),(4968,6),(4973,-5),(4980,6),(4994,-3),(5003,4),(5015,-2))
        for f,s in [(4929,1.),(4951,.992),(4968,.965),(4976,.812 if i>0 else .845)]:
            key(h,t(f),s=s)

def antlers(a):
    # The horn sockets travel with the temples. Pose the two tapered
    # shafts as a pair around them. Each ornament inherits its shaft's
    # moving 3-D basis. A rolling lift opens the fork after the recoil.
    sc=stage.scene
    for h in (o for o in a.head.children if o.name.startswith('Spiral horn')):
        i=1 if h.location.x>0 else -1
        d=Vector((i*.577,.04,.437))
        axis=[]
        sc.frame_set(4916)
        standby=h.rotation_euler.copy()
        for f in range(4916,5017):
            sc.frame_set(f)
            k=weight(f,4916,4938)
            A=a.head.matrix_world.to_3x3().normalized()
            arm=A@h.rotation_euler.to_matrix()
            dx,dz=sample([
                (4916,.535,.268),(4934,.485,.308),(4954,.478,.289),
                (4963,.451,.251),(4968,.35 if i>0 else .436,.253 if i>0 else .221),
                (4974,.269 if i>0 else .295,.235 if i>0 else .124),
                (4983,.253 if i>0 else .303,.227 if i>0 else .125),(4993,.262 if i>0 else .304,.214 if i>0 else .12),
                (4998,.258 if i>0 else .287,.167 if i>0 else .088),
                (5006,.229 if i>0 else .317,.119 if i>0 else .113),
                (5016,.221 if i>0 else .31,.119 if i>0 else .144)],f)
            if f<4973:
                dx-=(.08 if i<0 else -.014)*weight(f,4916,4930)*(1-weight(f,4964,4973))
            dy=-i*sqrt(max(.0001,(d.length*h.scale.x)**2-dx*dx-dz*dz))
            U=Vector((dx,dy,dz))
            M=(arm@d).rotation_difference(U).to_matrix()@arm
            rest=h.rotation_euler.to_quaternion()
            q=rest.slerp((A.inverted()@M).to_quaternion(),k).to_euler('XYZ',standby)
            axis.append((f,q))
            standby=q
        for f,q in axis:key(h,t(f),r=tuple(map(degrees,q)))

def grip(a):
    # A closed fist tightens around the strap on the downbeats.
    from gesture import hand_details
    pads=hand_details(a,1)
    for f,c in [(4931,0),(4955,.22),(4965,.72),(4972,.45),(4978,.87),
                (4982,.53),(4988,1),(4994,.44),(4999,.93),(5006,.37),(5016,.24)]:
        for j,o in enumerate(a.finger[1]):
            flex=(36+12*c if not j else (57+j+7*c))
            key(o,t(f),r=((-19 if not j else (j-2)*1.75),flex,(-15 if not j else 0)))
            pads[j].value=(.38 if not j else .63)+.215*c
            pads[j].keyframe_insert('value',frame=f)
    # The far arm drops away from the waist before the last shake.
    travel(a.arm[-1],(4937,-.2,.088,.53),(4951,-.202,.084,.519),
           (4968,-.205,.074,.526),(4986,-.21,-.078,.533),(5009,-.213,-.074,.544))
    turn(a.arm[-1],(4931,14,3,0),(4943,12,3,0),(4956,15,3,0),(4968,12,2,0),(4972,5,0,1),(4977,-22,2,5),
         (4981,-27,0,7),(4985,-13,1,6),(4990,9,1,1),
         (4997,-7,3,1),(5004,-4,-3,-3),(5011,-9,-2,1))
    turn(a.elbow[-1],(4933,-11,1),(4954,-8,2),(4968,-10,1),(4974,-7,4),(4982,-8,-7),
         (4989,-5,-1),(4996,-7,5),(5004,-10,2))
    turn(a.hand[-1],(4969,0),(4975,8),(4983,4),(4989,-12),(4997,6),(5008,-4))

# Hold the head against a small, delayed recoil. The mouth remains below
# the vessel but never follows the falling pearl into the macro shot.
MOUTH=[(4954,-.103,1.732),(4958,-.141,1.747),(4963,-.168,1.777),
       (4967,-.187,1.818),(4971,-.196,1.838),(4975,-.199,1.836),
       (4981,-.195,1.823),(4987,-.194,1.827),(4992,-.195,1.827),
       (4998,-.207,1.819),(5006,-.216,1.824),(5012,-.219,1.829),
       (5019,-.227,1.841),(5028,-.232,1.846),(5037,-.229,1.837),
       (5042,-.209,1.780),(5046,-.206,1.753),(5054,-.206,1.734)]
# f, aperture x,z, pitch, wrist socket x,z, hand pitch, chain swing.
# Repeated short anticipations end in a longer weighted turn of the wrist.
FLASK=[
 (4954,-.103,1.734,125, -.376,1.646,7,0),
 (4957,-.133,1.769,129, -.405,1.682,9,-3),
 (4961,-.158,1.818,133, -.441,1.774,11,-8),
 (4965,-.174,1.859,138, -.471,1.859,9,-5),
 (4969,-.188,1.915,143, -.482,1.935,8,9),
 (4972,-.194,1.944,146, -.479,1.992,4,16),
 (4974,-.197,1.937,148, -.474,1.989,3,15),
 (4976,-.197,1.946,150, -.468,1.998,2,9),
 (4979,-.196,1.923,150, -.469,1.976,3,1),
 (4982,-.193,1.932,153, -.456,1.993,0,-5),
 (4986,-.198,1.904,155, -.462,1.968,1,-1),
 (4989,-.198,1.917,155, -.452,1.991,-3,4),
 (4992,-.202,1.912,156, -.451,1.994,-4,5),
 (4995,-.205,1.926,159, -.448,2.012,-4,1),
 (4998,-.226,1.904,173, -.459,1.977,-1,-3),
 (5001,-.227,1.908,176, -.461,1.997,2,-2),
 (5005,-.222,1.921,177, -.457,2.015,3,3),
 (5010,-.220,1.929,176, -.454,2.042,2,5),
 (5021,-.218,1.936,176, -.445,2.062,0,4),
 (5028,-.216,1.940,176, -.428,2.069,-1,1),
 (5036,-.215,1.942,176, -.412,2.083,1,-1),
 (5047,-.214,1.94,176, -.397,2.096,0,0),
 (5054,-.215,1.931,176, -.404,2.092,0,0)]
def solve(a,g,axis,lip,spout):
    sc=stage.scene
    # Author one continuous pass only after recording the hand's initial
    # transform. This preserves the preceding drinking contact.
    # Pivot the vessel on its physical mouth before pulling it away.
    from autumn_motion import hand_shift
    # Anticipation starts with her hand, before the vessel leaves the lips.
    pre=[(4927,0,0),(4934,-.019,.051),(4949,-.057,.106),(4954,-.036,.103)]
    targets=[]
    for f in range(4927,4955):
        sc.frame_set(f)
        x,z=sample(pre,f)
        targets.append((t(f),Vector((x,0,z))))
    # Keep the spout pinned as the wrist begins to uncurl.
    lead=[]
    for f in range(4894,4955):
        sc.frame_set(f)
        p=spout.matrix_world.translation.copy()
        M=Matrix.Translation(p)@g.matrix_world.to_quaternion().to_matrix().to_4x4()
        M=M@Matrix.Rotation(.284*weight(f,4894,4954),4,'Y')@Matrix.Translation((0,0,-.454))
        lead.append((f,M))
    hand_shift(a,1,targets)
    for j,(f,M) in enumerate(lead):
        sc.frame_set(f)
        lead[j]=(f,axis.matrix_world.inverted()@M)
    sc.frame_set(4894)
    prev=g.rotation_euler.copy()
    for f,M in lead:
        prev=M.to_quaternion().to_euler('XYZ',prev)
        key(g,t(f),p=M.translation,r=tuple(map(degrees,prev)))
    sc.frame_set(4954)
    seat=a.hand[1].matrix_world.inverted()@axis.matrix_world
    root0=axis.matrix_world.copy()
    vessel0=g.matrix_world.copy()
    original=[o.rotation_euler.copy() for o in (a.arm[1],a.elbow[1],a.hand[1])]
    # Counterbalance the wrist. The breastbone lifts while the
    # pelvis remains over the feet. The gaze is kept in space.
    pose=[]
    for f in range(4954,5055):
        sc.frame_set(f)
        extra=sample([(4954,0),(4966,5),(4973,9),(4980,8),(4989,11),(5006,13),(5035,14)],f)[0]
        pose.append((f,degrees(a.body.rotation_euler.x)-extra,degrees(a.head.rotation_euler.x)+extra))
    for f,b,h in pose:
        turn(a.body,(f,b));turn(a.head,(f,h))
    keys=[]
    for f in range(4954,5055):
        sc.frame_set(f)
        x,z=sample(MOUTH,f)
        q=a.root.location+weight(f,4954,4966)*(Vector((x,0,z))-lip.matrix_world.translation)
        keys.append((f,q))
    for f,p in keys:key(a.root,t(f),p=p)
    travel(a.arm[1],(4954,.2,0,.53),(4965,.182,-.072,.564),(4973,.16,-.095,.572),
          (4983,.154,-.098,.568),(5003,.163,-.097,.579),(5021,.172,-.1,.619),
          (5034,.16,-.117,.659),(5045,.157,-.136,.651))
    # A rounded clavicle supports the arm as she reaches overhead.
    cloth=ball('Tunic • far gusset',a.body,(-.15,.035,.514),(.082,.094,.071),n=24)
    for f,y,z in [(4954,.037,.514),(4969,.035,.516),(4977,-.013,.522),(4987,-.038,.528),(5004,-.027,.534)]:
        key(cloth,t(f),p=(-.15,y,z))
    for f,w in [(4954,1),(4969,.98),(4977,.81),(4992,.79)]:
        key(cloth,t(f),s=(.082*w,.091*w,.069*w))
    cap=ball('Tunic • near gusset',a.body,(.124,-.055,.536),(.083,.072,.066),n=28)
    for f,z in [(4991,.54),(5013,.554),(5024,.577),(5035,.587)]:
        key(cap,t(f),p=(.129,-.067,z),s=(.083,.078,.066+z-.54))
    ball('Neck • occipital',a.body,(0,.006,.684),(.081,.087,.125),n=32)
    # Solve in torso space. The elbow travels below and slightly outside
    # the bending plane, and closes against the body on the deceleration.
    from lunar import articulated
    chain=next(o for o in axis.children if o.name.startswith('Chain'))
    baked=[]
    for f in range(4954,5055):
        sc.frame_set(f)
        x,z,p,xx,zz,r,lean=sample(FLASK,f)
        # Raise the wrist and carry it through the narrow part of the flask.
        xx-=sample([(4954,0),(4963,.006),(4975,.032),(4991,.026),(5007,-.002),
                    (5024,.067),(5031,.073),(5053,.092)],f)[0]
        zz+=sample([(4954,0),(4961,.041),(4976,.051),(4996,.102),(5006,.098),
                    (5024,.112),(5031,.129),(5046,.136),(5053,.08)],f)[0]
        b=Matrix.Translation((xx,-.118,zz))@Matrix.Rotation(radians(r),4,'Y')
        target=root0.lerp(b,weight(f,4954,4959))
        local=a.body.matrix_world.inverted() @ target @ seat.inverted()
        start=a.arm[1].location.copy()
        lean_plane=weight(f,4955,4965)
        pole=Vector((.26+.56*weight(f,4990,5012),-.29+.71*lean_plane-.79*weight(f,4998,5025),-.59))
        desired=Matrix.Translation((x,0,z))@Matrix.Rotation(radians(p),4,'Y')@Matrix.Translation((0,0,-.454))
        baked.append((f,start,local,pole,vessel0.lerp(desired,weight(f,4954,4957)),lean))
    sc.frame_set(4954)
    for f,start,local,pole,desired,lean in baked:
        if f==4954:continue
        a.arm[1].location=start
        articulated(t(f),a.arm[1],a.elbow[1],a.hand[1],local.translation,pole,local.to_3x3())
        # At the beginning change bend plane smoothly.
        k=weight(f,4954,4962)
        if k<1:
            for o,r0 in zip((a.arm[1],a.elbow[1],a.hand[1]),original):
                q=o.rotation_euler.to_quaternion()
                o.rotation_euler=r0.to_quaternion().slerp(q,k).to_euler('XYZ',r0)
                o.keyframe_insert(data_path='rotation_euler',frame=f)
    prev=g.rotation_euler.copy()
    for f,start,local,pole,desired,lean in baked[1:]:
        sc.frame_set(f)
        transform=axis.matrix_world.inverted()@desired
        q=transform.to_quaternion().to_euler('XYZ',prev)
        key(g,t(f),p=transform.translation,r=tuple(map(degrees,q)))
        prev=q
        # Counter-rotate the chain so gravity acts in world space.
        C=axis.matrix_world.to_3x3().inverted()@Matrix.Rotation(radians(1.12*lean + sample([(4954,0),(4961,1),(4966,7),(4971,6),(4976,6),(4980,21),(4984,8),(4992,-5),(5004,2),(5017,0)],f)[0]),3,'Y')
        key(chain,t(f),r=tuple(map(degrees,C.to_euler('XYZ'))))
    sc.frame_set(4954)

def aperture(a,g,drop,rim):
    # The only fluid body, 14 closed rings. Its crown forms on the low
    # wall and stretches into a neck. A film on the glass retracts after
    # pinch-off. No extra particles or repeated beads.
    n=next(o for o in drop.children if o.name.startswith('Nectar'))
    n.data.shape_keys.animation_data_clear()
    neck=n.data.shape_keys.key_blocks['Neck']
    sphere=n.data.shape_keys.key_blocks['Round']
    sphere.value=0
    for j,k in enumerate(neck.data):
        z,r=[(-.002,.008),(.001,.006),(.004,.0045),(.007,.003),
             (.009,.0025),(.012,.0038),(.016,.006),(.021,.008),
             (.026,.0096),(.031,.0092),(.035,.0079),(.038,.0053),(.0397,.0028),(.040,.00004)][j//32]
        ang=j%32*tau/32
        k.co=(r*cos(ang),r*sin(ang),z)
    # Pull in below the wet contact. The drop is never a rigid ellipse.
    pinch=n.shape_key_add(name='Surface tension • pinch',from_mix=False)
    for j,k in enumerate(pinch.data):
        z,r=[(-.003,.003),(.001,.0024),(.004,.0018),(.008,.00093),
             (.011,.0013),(.014,.003),(.017,.0057),(.021,.0084),
             (.026,.0108),(.030,.0105),(.034,.009),(.037,.0072),(.039,.0044),(.040,.0002)][j//32]
        ang=j%32*tau/32
        k.co=(r*cos(ang),r*sin(ang),z)
    # A second tension state closes the tip into a true apex as soon
    # as surface tension tears the neck, avoiding a flat clipped stump.
    tip=n.shape_key_add(name='Recoil • freed crown',from_mix=False)
    for j,k in enumerate(tip.data):
        z,r=[(.002,.00001),(.003,.00093),(.005,.0016),(.007,.0021),
             (.010,.0031),(.013,.0044),(.017,.0066),(.021,.0088),
             (.026,.0106),(.030,.0105),(.034,.009),(.037,.0072),(.039,.0044),(.040,.0002)][j//32]
        ang=j%32*tau/32
        k.co=(r*cos(ang),r*sin(ang),z)
    for f,w in [(5028,0),(5030,0),(5031,.87),(5032,.59),(5033,.28),(5034,0)]:
        tip.value=w;tip.keyframe_insert('value',frame=f)
    pulse=n.shape_key_add(name='Capillary wave • sag',from_mix=False)
    pulse.relative_key=sphere
    for j,k in enumerate(pulse.data):
        v=sphere.data[j].co
        u=(v.z-.026)/.0195
        k.co=(v.x*(1+.266*u)+.0018*(u*u-.23),v.y*(1+.266*u),v.z-.0019*u*u)
    for f,w in [(5032,0),(5035,.62),(5037,.25),(5040,.68),(5043,.11),(5046,.53),
                (5049,.77),(5052,.36),(5055,.09),(5058,0)]:
        pulse.value=w;pulse.keyframe_insert('value',frame=f)
    for f,w,q in [(4993,0,0),(5023,0,0),(5028,.47,0),(5030,1,0),(5031,0,.13),
                   (5032,0,.41),(5033,0,.72),(5034,0,1),(5045,0,1)]:
        for k,v in ((pinch,w),(sphere,q)):
            k.value=v;k.keyframe_insert('value',frame=f)
    film=lathe('Meniscus • wetted rim',g,
       [(-.017,.0027,.0038,.0055,0),(-.011,.0049,.0046,.0052,0),
        (-.007,.0058,.0051,.0045,0),(-.004,.0061,.0055,.0028,0),
        (-.001,.0061,.0055,.0011,0),(.001,.0041,.0043,.0004,0),
        (.0024,.0031,.0032,0,0),(.0033,.0015,.0015,0,0),(.0036,.0001,.0001,0,0)],n=28)
    for f in range(4989,5037):
        wall=.0175-.0063*weight(f,4996,5026)
        key(film,t(f),p=(wall,-.002,.4535-.007*(1-weight(f,4991,4999))))
    for f,w in [(4989,.001),(4995,.287),(5001,.619),(5017,.745),
                (5028,1),(5030,.82),(5032,.55),(5034,.12),(5036,.00001)]:
        key(film,t(f),s=w)
    drop.parent=a.root
    drop.animation_data_clear()
    # Width and height are independent physical controls. At detachment
    # the neck shrinks, then the belly overtakes the pinched crown.
    flow=[(4985,.00001,.00001,0),(4991,.00001,.00001,0),
          (4996,.172,.069,0),(4999,.251,.169,0),(5005,.306,.194,0),
          (5016,.336,.177,0),(5021,.357,.199,0),(5025,.411,.247,0),
          (5028,.445,.304,0),(5030,.469,.417,0),
          (5031,.477,.361,.0052),(5032,.478,.311,.0092),(5034,.461,.261,.0135),
          (5037,.456,.266,.023),(5040,.46,.279,.0365),(5045,.475,.315,.0584),
          (5047,.496,.325,.072),(5050,.813,.469,.098),(5052,1.229,.695,.116)]
    start=None
    for f in range(4985,5053):
        stage.scene.frame_set(f)
        rx,rz,down=sample(flow,f)
        # Offset across the actual tilted rim. After release, integrate
        # down in the world frame. The wrist is free to keep moving.
        wall=.0175-.0063*weight(f,4996,5026)
        anchor=g.matrix_world@Vector((wall,-.002,.4535-.007*(1-weight(f,4991,4999))))
        if f==5030:start=anchor.copy()
        if f>=5031:
            anchor=start.copy()
            anchor.x-=.0015*weight(f,5031,5044)
        p=anchor+Vector((0,0,.0003-down))
        q=a.root.matrix_world.inverted()@p
        angle=pitch(f)
        turn_drop=Matrix.Rotation(radians(angle),3,'Y')
        offset=Vector((0,0,-.026*rz))
        q+=a.root.matrix_world.to_3x3().inverted()@(offset-turn_drop@offset)
        R=a.root.matrix_world.to_3x3().inverted()@turn_drop@Matrix.Rotation(pi,3,'X')
        key(drop,t(f),p=q,r=tuple(map(degrees,R.to_euler())),s=(rx,rx,rz))

def camera():
    lens((4954,-.097,1.664,1.381,5),(4961,-.151,1.691,1.367,3),
         (4969,-.202,1.719,1.335,1),(4972,-.216,1.725,1.317),
         (4980,-.222,1.726,1.294),(4992,-.224,1.745,1.221),
         (4998,-.232,1.761,1.138),(5004,-.236,1.786,.951),
         (5010,-.234,1.816,.827),(5015,-.233,1.841,.694),
         (5021,-.234,1.862,.518),(5025,-.230,1.873,.423),
         (5030,-.230,1.875,.309),(5033,-.229,1.876,.257),
         (5036,-.228,1.881,.208),(5039,-.228,1.883,.155),
         (5042,-.228,1.885,.103),(5045,-.228,1.876,.069),
         (5047,-.228,1.862,.062),(5049,-.2285,1.844,.078),(5050,-.2285,1.833,.092),
         (5052,-.228,1.811,.127))

def author(a,g,drop,axis,mouth,rim):
    from autumn_stage import gourd_cord
    # Keep a continuous underlayer behind the side locks.
    locks=node('Nape • hanging centre',a.hair)
    tube('Layered • infill',locks,[(0,.051,.085),(0,.061,-.155),(0,.06,-.485),(0,.067,-.799),
        (0,.058,-.982)],[(.08,.087),(.108,.122),(.128,.139),(.105,.124),(.036,.072)],n=26)
    for f,s in [(4931,.001),(4950,.83),(4970,1)]:key(locks,t(f),s=s)
    # Unequal tapered fringes lift with her forehead, kept short at the bridge.
    fringe=node('Damp fringe',a.head)
    for j in range(17):
        d=sin(j*2.44)
        x=.125*(j-8)/8
        u=abs(x)/.125
        y=-.201+.046*u*u+.005*d
        z=-.024+.017*d+.013*u
        line=[(x*.41,-.092,.179),(x*.72,y+.030,.124),
              (x*.92,y,.064),(x,y-.004,.021+.013*d),(x+.006*d,y-.012-.01*d,z)]
        tube('Bangs • fine',fringe,line,[.004,.023,.018,.008,.0003],n=9)
    for f,w in [(4920,.00001),(4935,.92),(4954,.98),(4966,1)]:key(fringe,t(f),s=w)
    turn(fringe,(4954,0),(4966,2),(4982,-2),(4995,1),(5012,-2),(5030,3),(5038,1))
    # A fine hooked tip, separate from the upper lip in profile.
    from finish_mesh import inbetweens
    tip=lathe('Nasal • alar curve',a.head,inbetweens(
        [(-.087,.010,.009,0,-.164),(-.081,.014,.013,0,-.167),(-.075,.015,.018,0,-.175),
         (-.071,.015,.023,0,-.177),(-.067,.013,.024,0,-.178),(-.063,.014,.022,0,-.178),
         (-.057,.016,.018,0,-.174),(-.045,.013,.014,0,-.166),(-.028,.005,.004,0,-.16)],4),n=36)
    # Tip is revealed by the upward turn only.
    for f,k in [(4946,.00001),(4968,.71),(4982,1.)]:key(tip,t(f),s=k)
    # Round the cheek beyond the corners of the mouth. Retain the same
    # profile at the lips while easing the fold over the cheek planes.
    face=next(o for o in a.head.children if o.name.startswith('Cheek'))
    cheek=[(-.175,.012,.116,-.094),(-.165,.055,.135,-.053),(-.148,.092,.144,.003),
           (-.109,.132,.15,.083),(-.075,.152,.155,.129),(-.035,.16,.162,.149),
           (.008,.164,.171,.169),(.092,.157,.166,.166)]
    for key_block in face.data.shape_keys.key_blocks:
        for j in range(0,len(key_block.data),64):
            z=face.data.vertices[j+48].co.z
            r,front,back=sample(cheek,z)
            for idx in range(64):
                pt=key_block.data[j+idx]
                k=tau*idx/64
                u=weight(abs(r*cos(k)),.014,.042)*(1-weight(z,-.035,.014))
                y=.5*(back-front+sin(k)*(back+front))
                lift=weight(y,-.102,.1)*.038*(1-weight(z,-.158,-.031))
                target=Vector((r*cos(k),y,z+lift))
                pt.co=pt.co.lerp(target,u)
    # Tuck the tie ridge into the same two silk loops at the nape.
    for o in a.head.children:
        if o.name.split('.')[0]!='Ribbon':continue
        for v in o.data.vertices:
            x,y,z=v.co
            v.co.y*=.86+.14*z
            v.co.z+=.29*y-.081*x*x
            v.co.x*=.76+.21*y
    headdress(a)
    grip(a)
    solve(a,g,axis,mouth,rim)
    antlers(a)
    # The two lobes follow the tie at the back of her head.
    for r in (o for o in a.head.children if o.name.split('.')[0]=='Ribbon'):
        i=1 if r.location.x>0 else -1
        travel(r,(4915,i*.136,.195,.073),(4947,i*.142,.228,.069),
                (4967,i*.149,.231,.052),(4974,i*.146,.222,.101),(4989,i*.149,.247,.108),
                (5005,i*.154,.256,.117),(5018,i*.149,.262,.125))
        turn(r,(4915,35,24*i,-14*i),(4947,29,14*i,-16*i),
             (4967,43,26*i,-9*i),(4976,64,15*i,-14*i),(4992,53,19*i,-12*i),
             (5002,61,21*i,-17*i))
        for f,sz in [(4915,1.),(4947,1.09),(4972,1.11),(4999,1.16)]:key(r,t(f),s=(.13*sz,.093*sz,.119*sz))
    # A shaped overdress and separate rear tresses open up under the lean.
    overdress=node('Tunic • gathering',a.body)
    lathe('Tunic • gathering',overdress,[
        (.029,.164,.129,0,-.004),(.076,.169,.144,0,-.024),(.151,.17,.143,0,-.019),
        (.235,.161,.157,0,-.042),(.32,.157,.155,0,-.052),(.393,.16,.15,0,-.043),
        (.445,.168,.156,0,-.038),(.508,.194,.142,0,-.023),(.547,.17,.121,0,-.015),
        (.605,.086,.089,0,-.005)],n=36)
    for f,k in [(4902,.00001),(4935,1.03),(4969,1),(4999,1.07)]:key(overdress,t(f),s=k)
    from overlap import sample_pose
    poses=[]
    for f in range(4913,5045,2):
        bias=sample([(4913,0),(4935,-7),(4954,-10),(4962,-7),(4978,1),(4989,-8),(5004,-3),(5031,-8)],f)[0]
        q=sample_pose(a.hair,f)
        poses.append((f,degrees(q.x)+bias))
    turn(a.hair,*poses)
    # Keep the front of the boot planted as the hips move against the pull.
    from autumn_motion import limb
    for i in (-1,1):
        old=[]
        for f in range(4925,5045,2):
            stage.scene.frame_set(f)
            p=a.foot[i].matrix_world.translation.copy()
            target=Vector((-.097-.074*i,p.y,.103))
            target.z+=.023*weight(f,4958,4974)*(1-weight(f,4974,4997))*(i<0)
            old.append((t(f),(target-p)*weight(f,4925,4948)))
        limb((a.leg[i],a.knee[i],a.foot[i]),old,(.47,.44),(0,-1,0))
    # A suspended lock above the nearer temple.
    flick=node('Forelock • lift',a.head)
    tube('Bangs • hook',flick,[(.126,.069,.121),(.153,.055,.164),(.159,.074,.195),
          (.162,.066,.21),(.166,.052,.213),(.166,.039,.201)],
         [.022,.019,.013,.009,.007,.001],n=11)
    for f,s in [(4913,.0001),(4935,1.28),(4968,1.21),(4980,.4)]:key(flick,t(f),s=s)
    # The leather knot covers the tied ends. The two narrow tabs trail the wrist.
    knot=node('Cinch • knot',axis)
    ball('Lashing • stopper',knot,(0,0,.056),(.046,.047,.027),n=22)
    for i in (-1,1):
        tube('Lashing • tab',knot,[(0,0,.061),(-.046,.012*i,.053),
             (-.078,.018*i,.03),(-.082,.016*i,.017),(-.071,.025*i,.008)],
             [.017,.019,.013,.009,.001],n=11)
        tube('Lashing • ribbon',knot,[(.005,0,.022),(.053*i,.013,-.022),
             (.055*i,.018,-.051),(.073*i,.024,-.083)],[.015,.024,.013,.0009],n=13)
    for f,k in [(4925,.00001),(4949,.87),(4967,1.)]:key(knot,t(f),s=k)
    gourd_cord(axis,g)
    aperture(a,g,drop,rim)
    camera()
    stage.scene['single_last_drop']=True
