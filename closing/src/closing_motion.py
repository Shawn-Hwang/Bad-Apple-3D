"""Acting beats authored in 30 Hz score frames, poses in metres and degrees.
Camera positions are independent of all anatomical controls. Bake in 3-D.
"""
from stage import *
from overlap import smooth
from lunar import articulated,knuckles
from autumn_seams import shape

def t(f):
    return (f-1)/30

def turn(o,*poses):
    for f,*angles in poses:key(o,t(f),r=(angles+[0,0])[:3])

def travel(o,*poses):
    for f,*p in poses:key(o,t(f),p=p)

def lens(*poses):
    from autumn import cam
    for f,*params in poses:cam(t(f),*params)

def sample(poses,f):
    """Shape-preserving cubic interpolation of timing charts. Components never overshoot."""
    if f<=poses[0][0]:return tuple(poses[0][1:])
    if f>=poses[-1][0]:return tuple(poses[-1][1:])
    i=next(i for i in range(len(poses)-1) if poses[i+1][0]>=f)
    a,b=poses[i:i+2]
    dt=b[0]-a[0]
    u=(f-a[0])/dt
    def slope(i,j):
        if i==0 or i==len(poses)-1:return 0
        a,b,c=poses[i-1:i+2]
        l=(b[j]-a[j])/(b[0]-a[0])
        r=(c[j]-b[j])/(c[0]-b[0])
        return 0 if l*r<=0 else 2*l*r/(l+r)
    return tuple(x+(y-x)*smooth(u)+u*(1-u)*dt*((1-u)*slope(i,j)-u*slope(i+1,j)) for j,(x,y) in enumerate(zip(a[1:],b[1:]),1))

def finger_basis(direction,palm_x):
    z=-Vector(direction).normalized()
    y=z.cross(Vector(palm_x)).normalized()
    x=y.cross(z)
    return Matrix((x,y,z)).transposed()

def wrist(a,i,f,pos,pole,direction,palm_x):
    B=finger_basis(direction,palm_x)
    articulated(t(f),a.arm[i],a.elbow[i],a.hand[i],Vector(pos),pole,B)

def tenshi(a):
    """Plant the hips facing away. Look right before the waist turns.
    One full pirouette plus the turn to the audience; the head spots first.
    """
    from autumn import pose,size,bend
    a.head.scale=(.819,.872,1.)
    for obj in a.head.children:
        if obj.name.startswith(('Brim','Leaves','Peach','Boater')):obj.scale.x*=1.19
    for side in (-1,1):
        a.arm[side].location.x=.181*side
        a.hand[side].scale=(1.19,1.13,1.09)
        for obj in a.arm[side].children:
            if obj.name.startswith(('Puffed','Sleeve')):obj.scale*=.90
    turn(a.root,(4420,0,0,176),(4440,0,0,176),(4454,0,0,167),
         (4471,0,0,163),(4475,0,0,141),(4479,0,0,87),(4484,0,0,3),
         (4488,0,0,-108),(4491,0,0,-188),(4494,0,0,-260),(4501,0,0,-362),
         (4506,0,0,-403),(4512,0,0,-435),(4517,0,0,-420),
         (4524,0,0,-358),(4534,0,0,-361),(4545,0,0,-363),
         (4548,0,0,-360),(4554,0,0,-364),(4564,0,0,-363))
    turn(a.body,(4420,0,3,0),(4442,0,3,0),(4454,-1,-1,-4),(4470,-1,-2,-6),
         (4476,4,0,-16),(4481,-4,3,-22),(4487,0,5,-3),(4495,-5,-3,-9),
         (4502,2,-3,-5),(4510,-1,1,7),(4519,1,0,14),(4524,0,0,4),
         (4535,-1,2,5),(4544,-3,4,3),(4548,-5,7,4),(4553,1,-1,3),
         (4559,0,-1,-3),(4564,0,3,-1))
    turn(a.head,(4420,5,0,0),(4440,3,0,-3),(4447,1,2,-52),(4454,1,4,-73),
         (4462,6,1,-59),(4472,4,2,-60),(4477,4,0,-5),(4480,1,-1,-40),
         (4485,-2,5,-31),(4489,-1,0,-16),(4493,-5,-6,-43),
         (4500,2,-8,-32),(4509,3,-1,-18),(4515,6,0,1),(4521,-2,-2,11),
         (4526,0,-3,-5),(4536,3,0,-4),(4543,2,6,0),(4547,-6,13,6),
         (4550,-15,-5,-19),(4555,-7,-10,-27),(4563,-1,-7,-9))
    turn(a.hair,(4420,2,1,0),(4443,4,0,16),(4453,25,4,19),(4463,4,3,0),
         (4475,13,-6,3),(4483,27,-17,6),(4488,22,-33,12),(4494,25,-19,11),
         (4501,18,-21,19),(4506,11,19,-5),(4512,1,1,-9),(4518,22,-12,-5),
         (4523,1,-4,-7),(4529,2,2,0),(4539,2,0,0),(4548,-6,-8,-9),
         (4553,3,-2,0),(4558,0,4,4),(4564,2,-1,0))
    turn(a.skirt,(4420,0,7),(4442,0,7),(4454,4,9),(4474,1,7),(4483,-9,17),
         (4488,-4,4),(4494,-12,-7),(4501,-4,-2),(4509,0,8),(4516,3,0),(4523,0))
    size(a.skirt,(147.17,.916,.929,.934),(149.17,1),
         (149.54,1.34,1.28,.88),(149.72,1.51,1.46,.72),(149.94,1.556,1.587,.841),
         (150.37,.97,.99,1.02),(150.61,1.14,1.09,.97),(150.94,1))
    for i in (-1,1):
        # Left arm away from the waist, right arm offers a small triangle.
        pose(a,i,(147.27,15,-37,3,19 if i<0 else 3),(148.98,17,-31,9,18 if i<0 else 4),
             (149.15,21,-38,8,15),(149.3,5,-38,12,18),(149.422,3,-14,5,84),
             (149.71,4,-7,0,91),(149.92,0,-14,7,55),
             (150.12,2,-13,4,38),(150.33,5,-23,3,12),(150.54,12,-41,2,8))
        turn(a.leg[i],(4420,-4*i,-7*i),(4472,-4*i,-7*i),(4488,-9*i,3*i),
             (4505,-6*i,0),(4522,-2*i,-3*i))
        turn(a.knee[i],(4421,4),(4475,9),(4492,3+3*i),(4505,3))
    turn(a.arm[-1],(4420,15,34,-6),(4419,15,34,-6),(4442,15,34,-6),(4454,12,28,23),(4470,12,28,23),(4471,12,28,23),(4477,-9,15,-1),(4480,-23,11,-6))
    turn(a.elbow[-1],(4419,-44,-84,7),(4420,-44,-84,7),(4442,-42,-83,7),(4454,-43,-98,11),(4470,-43,-98,11),(4472,-43,-98,11),(4476,-61,-28),(4479,-104,-4),(4483,-26))
    turn(a.hand[-1],(4420,8,16),(4474,6,21),(4482,4))
    turn(a.leg[-1],(4473,-5,6),(4481,-20,4),(4492,-13,7),(4501,-6,-2))
    turn(a.knee[-1],(4472,7),(4481,32),(4491,23),(4503,8))
    turn(a.foot[-1],(4472,0),(4491,9),(4506,-8))
    travel(a.root,(4420,0,0,0),(4470,0,0,0),(4476,.029,0,-.039),
           (4484,-.012,.006,.011),(4495,-.015,.013,.029),(4505,.014,0,-.033),
           (4516,0,0,0),(4528,.008,0,0),(4547,.006,0,.013),(4556,0,0,0))
    # The free hand rests just behind the belt, not alongside the skirt.
    for f,x,y,z in [(4516,.273,.058,-.083),(4522,.175,.116,.002),
                     (4529,.088,.187,.121),(4539,.093,.172,.129),
                     (4547,.139,.162,.116),(4554,.17,.153,.081),(4565,.148,.174,.089)]:
        wrist(a,1,f,(x,y,z),(-.29,.72,-1),(-1,.1,.1),(.2,1,.03))
    brush(a)
    # Close in on the *back* of the costume, then follow through the turn.
    lens((4422,.211,1.065,4.05),(4435,.211,1.065,4.025),(4441,.101,1.15,3.06),
         (4448,-.055,1.324,2.42),(4457,-.101,1.308,2.34),
         (4472,-.084,1.321,2.342),(4489,-.023,1.235,2.341),
         (4501,0,1.345,2.067),(4510,.029,1.465,1.781),
         (4518,.011,1.58,1.489),(4525,-.076,1.612,1.328),
         (4535,-.074,1.637,1.216),(4547,-.027,1.71,1.102),
         (4554,-.013,1.727,1.055),(4564,-.022,1.734,1.058))

def brush(a):
    """The right wrist first folds inwards across the bodice. The index
    catches the lock by the temple. The hand uncoils before the lock flies.
    Values refer to the moving upper torso, never to the screen.
    """
    i=-1
    chart=[
        # F, wrist xyz, elbow pole xyz, finger direction, palm normal
        (4519,-.305,-.11,-.042, -.43,.52,-1,  -.18,-.5,-1,       1,0,0),
        (4523,-.253,-.165,-.023,-.22,.13,-1,  .12,-.34,-1,       1,0,0),
        (4528,-.143,-.195,.033, -.13,.15,-1,  .82,-.15,-.53,      .34,.62,.5),
        (4533,-.075,-.204,.145, -.95,.056,-1, 1,-.03,.29,        .14,.98,.38),
        (4539,-.071,-.225,.293, -1.48,.28,-1,  1,.03,.49,         -.22,.98,.29),
        (4543,-.129,-.258,.426, -1.42,.22,-.84,.84,.14,.57,       -.32,.98,.17),
        (4545,-.211,-.257,.569, -.88,.11,-.51,.36,.49,.96,       .41,.83,-.5),
        (4547,-.324,-.185,.725,  -.97,-.08,-.80,.90,.63,.13,       .64,-.11,-.62),
        (4548,-.386,-.151,.759, -.90,-.035,-.49,.91,.46,.25,        .57,-.15,-.82),
        (4549,-.455,-.132,.749, -.90,-.045,-.41,.81,.38,.80,       .86,-.12,-.63),
        (4550,-.554,-.112,.695, -.81,.12,-.42,.14,.18,.95,       1,-.25,.03),
        (4551,-.58,-.105,.71, -.32,.43,-1,-.23,.13,.94,       1,-.22,.34),
        (4554,-.58,-.078,.703, -.19,.53,-1,  -.44,.06,.83,       1,-.1,.56),
        (4558,-.616,-.055,.677, -.04,.45,-1,  -.66,.11,.78,       1,-.13,.68),
        (4565,-.653,-.063,.618, -.08,.41,-1,  -.65,.12,.71,       1,-.18,.67)]
    for n in range(4519,4566):
        x=sample(chart,n)
        wrist(a,i,n,x[:3],x[3:6],x[6:9],x[9:])
    bend=[(4422,22,19,14,14,18),(4519,14,21,19,23,26),
          (4535,18,21,26,32,38),(4546,20,5,13,15,22),
          (4548,57,14,29,39,49),(4550,19,20,30,42,45),
          (4554,5,14,21,23,32),(4564,8,18,29,31,36)]
    for n,*angles in bend:
        for j,o in enumerate(a.finger[i]):
            key(o,t(n),r=((-40 if j==0 else (j-2)*4),-angles[j],0))
    knuckles(a,i,[(t(f),v) for f,v in [(4419,.34),(4536,.25),(4546,.11),(4548,.45),
             (4551,.77),(4555,.71),(4563,.65)]])
    brushed_lock(a)

def brushed_lock(a):
    # Cubic B-spline-like tresses. The root remains fixed on the temple;
    # intermediate guides travel first; delayed tips leave the open fingers.
    path=[
      (4544,(-.19,-.127,-.175),(-.184,-.155,-.43),(-.176,-.133,-.691)),
      (4547,(-.216,-.104,-.137),(-.211,-.162,-.39),(-.161,-.166,-.678)),
      (4548,(-.337,-.087,-.066),(-.312,-.146,-.321),(-.176,-.186,-.659)),
      (4549,(-.527,-.145,.024),(-.457,-.165,-.186),(-.165,-.184,-.542)),
      (4550,(-.476,-.138,.008),(-.501,-.211,-.251),(-.134,-.197,-.513)),
      (4551,(-.407,-.081,-.079),(-.583,-.181,-.183),(-.232,-.221,-.434)),
      (4553,(-.392,-.032,-.153),(-.618,-.133,-.203),(-.927,-.19,-.218)),
      (4555,(-.256,.021,-.159),(-.49,-.053,-.292),(-.81,-.132,-.367)),
      (4558,(-.154,.041,-.238),(-.186,-.04,-.452),(-.307,-.057,-.608)),
      (4562,(-.171,.047,-.201),(-.147,-.048,-.447),(-.124,-.095,-.647)),
      (4566,(-.173,.057,-.213),(-.197,-.034,-.414),(-.183,-.07,-.669))]
    bundle=node('Tenshi • swept temple strands',a.head)
    # The lock rests beside the ear, beneath the brim; it joins the
    # back hair as she spins. It moves over the shoulder at the end.
    turn(bundle,(4422,26),(4476,29),(4491,51,-11),(4500,46,11),(4517,28),
         (4524,23),(4537,12),(4544,0))
    for j in range(6):
        def guide(k):
            n,B,C,D=path[k]
            A=Vector((-.175,-.074,.062))
            B,C,D=map(Vector,(B,C,D))
            p=[]
            for i in range(23):
                u=i/22;v=1-u
                point=v**3*A+3*u*v*v*B+3*u*u*v*C+u**3*D
                point+=Vector((.007*(j-2)+.016*u*u*sin(5*u+j),.015*cos(j*2.11)+.015*u*sin(j*3),.023*u**3*sin(j*2)))
                p.append(point)
            return p
        radii=[(.024+.002*cos(j))*(.99-.985*(i/22)**5.54) for i in range(23)]
        ob=tube('Combed wisp',bundle,guide(0),radii,n=10)
        for k in range(1,len(path)):
            tmp=tube('Transfer',bundle,guide(k),radii,n=10)
            n=path[k][0];delay=0
            sk=shape(ob,'Hand arc %02d'%k,[(t(path[m][0]+delay),float(k==m)) for m in range(k-1,min(k+2,len(path)))])
            for src,dst in zip(tmp.data.vertices,sk.data):dst.co=src.co
            me=tmp.data;bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.meshes.remove(me)

def quill(a,seat,writing):
    """A rolled writing grip, a thumb stop and a single index flick.
    The nib-centred pose changes to free rotation around the mass centre
    a fraction after the last contact. The horn continues this same axis.
    """
    import stage
    from autumn_motion import pose_track
    i=1
    # Wrist track: the elbow bends ahead of the nib, then the hand cocks
    # back before snapping forward. Lift and extension do not coincide.
    chart=[
      (4752,.200,-.248,.459,-33, .03,1.),
      (4758,.200,-.283,.476,-22, .06,.82),
      (4767,.192,-.316,.519,-9, .08,.21),
      (4776,.182,-.317,.580,-3, .09,.03),
      (4781,.172,-.303,.566,17, .12,-.05),
      (4785,.169,-.312,.543,31, .18,-.13),
      (4788,.170,-.311,.519,32, .17,-.16),
      (4789,.171,-.313,.543,24, .14,-.13),
      (4790,.179,-.318,.594,12, .13,-.08),
      (4791,.193,-.331,.656,-10, .09,.03),
      (4792,.201,-.346,.677,-27, .06,.12),
      (4794,.209,-.385,.696,-45, .04,.17),
      (4797,.211,-.406,.697,-52, .03,.29),
      (4801,.207,-.423,.659,-52, .02,.32),
      (4807,.212,-.393,.448,-67, .04,.47),
      (4815,.210,-.354,.194,-90, .02,.68),
      (4823,.201,-.257,.134,-88, .00,.92)]
    # The clavicle rolls into the toss. Rotate the hand target back to the
    # local chest coordinates so the pen keeps its own uninterrupted arc.
    from autumn_stage import portrait
    portrait(a)
    turn(a.hair,(4752,-3),(4769,6),(4783,-11),(4793,-11),(4800,2))
    a.hand[i].scale=(1.18,1.13,1.053)
    chest=[(4750,0,0.,0.),(4756,-4,-.008,.003),(4764,-12,-.021,.029),
           (4774,-22,-.033,.057),(4781,-29,-.043,.092),
           (4788,-30,-.054,.112),(4791,-29,-.051,.092),
           (4794,-26,-.046,.053),(4798,-23,-.044,.03),
           (4804,-11,-.031,.014),(4815,0,0.,0.)]
    for f,yaw,slide,reach in chest:
        turn(a.body,(f,0,0,yaw))
        key(a.arm[i],t(f),p=(.2,slide,.53+yaw*.0032))
    tilt=[(4750,-4),(4761,-7),(4775,-3),(4784,18),(4788,24),
          (4791,24),(4795,8),(4803,-23),(4817,-9)]
    for f in range(4750,4819):
        turn(a.head,(f,sample(tilt,f)[0],0,-sample(chest,f)[0]))
    for f in range(chart[0][0],chart[-1][0]+1):
        x,y,z,b,reach,twist=sample(chart,f)
        b=radians(b)
        yaw,slide,advance=sample(chest,f)
        a.arm[i].location=(.2,slide,.53+yaw*.0032)
        B=Matrix.Rotation(-radians(yaw),3,'Z')
        wrist(a,i,f,B@Vector((x,y-advance,z)),B@Vector((.37,-.53+.34*smooth((f-4777)/9),-1)),
              B@Vector((reach,sin(b),cos(b))),B@Vector((1,twist,0)))
    # Thumb stays opposed until the pen is just clearing the index.
    # Remaining fingers stay folded. Avoid a uniform five-finger fan.
    grips=[
       # finger splay X, then individual flexion angles, then distal curls
       (4746, (-29,-7,0,1,4),(12,48,60,65,68),(.32,.67,.73,.83,.9)),
       (4766, (13,-4,0,2,4),(29,53,59,62,65),(.73,.84,.88,.94,.96)),
       (4786, (11,-3,1,1,3),(33,56,59,61,68),(.81,.94,.94,.94,.98)),
       (4788, (8,-1,2,3,4),(31,48,61,63,66),(.71,.81,.95,.96,.96)),
       (4789, (-8,8,3,4,6),(19,38,63,65,68),(.39,.31,.94,.96,.96)),
       (4790, (-37,13,1,2,4),(12,4,66,66,68),(.19,.08,.95,.96,.96)),
       (4791, (-46,4,2,4,4),(8,0,64,66,68),(.17,.0,.96,.96,.96)),
       (4793, (-62,3,0,3,5),(4,1,60,62,65),(.13,.02,.97,.97,.97)),
       (4798, (-56,1,0,4,7),(9,1,55,59,63),(.14,.0,.92,.95,.96)),
       (4808, (-33,-3,1,4,5),(9,17,35,37,40),(.1,.17,.35,.34,.43))]
    for f,bend,curl,_ in grips:
        for j,o in enumerate(a.finger[i]):
            key(o,t(f),r=(bend[j],curl[j],0))
    knuckles(a,i,[(t(4654),(.32,.58,.71,.83,.92))]+[(t(f),k) for f,_,_,k in grips],phase=0)
    for bone in (a.finger[i][1],a.finger[i][0]):bone.scale=(.913,.94,1)
    # Store the grip locus in the palm; hand and pointer are evaluated
    # before the pose goes to the free quill.
    throw=[(4752,-.007,-.011,-.083,1),(4759,-.024,.004,-.089,9),
           (4770,-.031,.017,-.091,16),(4776,-.034,.021,-.111,27),
           (4780,-.032,.022,-.114,52),(4784,-.033,.026,-.11,69),
           (4788,-.033,.023,-.121,71),(4789,-.03,.03,-.119,62),
           (4790,-.022,.043,-.141,49),(4791,-.015,.052,-.203,33)]
    poses=[]
    for f in range(4752,4792):
        stage.scene.frame_set(f)
        x,y,z,b=sample(throw,f)
        palm=a.hand[i].matrix_world
        B=Matrix.Rotation(radians(b),4,'Y')
        m=Matrix.Translation(palm@Vector((x,y,z)))@B
        poses.append((t(f),palm.inverted()@m))
    seat.parent=a.hand[i]
    # Retain the original writing seat while it follows the page.
    early=[]
    for f in sorted(set([frame(q[0]) for q in writing]+[frame(q) for q in (155.68,157.45,158.12,158.31) if frame(q)<4752])):
        stage.scene.frame_set(f)
        X=seat.matrix_basis.copy();X.translation=Vector((0,-.01,-.08))
        early.append((t(f),X))
    seat.animation_data_clear()
    pose_track(seat,early+poses)
    launch=[]
    for f in sorted(set([frame(t0) for t0,_ in early]+list(range(4752,4792)))):
        stage.scene.frame_set(f)
        launch.append((t(f),seat.matrix_world.copy()))
    free=node('Quill • living spiral')
    pose_track(free,launch)
    origin=launch[-1][1]@Vector((.037,0,0))
    local=node('Free spin')
    key(local,t(4791),p=origin,r=(0,0,0))
    shift=node('Quill centre',local,p=-origin)
    free.parent=shift
    # Ballistic ascent. The lens briefly loses the rising nib above the
    # image; the quill comes back pointed down before the arc reaches apex.
    flight=[(4791,origin.x,origin.z,33),(4792,-.6,1.952,22),
            (4794,-.695,2.154,1),(4798,-.840,2.493,-42),
            (4802,-.719,2.798,-91),(4806,-.512,3.214,-153),(4808,-.404,3.309,-198),
            (4810,-.33,3.365,-231),(4812,-.3,3.385,-267),
            (4816,-.267,3.329,-344),(4819,-.272,3.179,-409),
            (4822,-.279,2.958,-452),(4824,-.283,2.794,-493),
            (4826,-.277,2.619,-507),(4829,-.263,2.327,-507),
            (4832,-.252,1.979,-507)]
    for f,x,z,angle in flight:key(local,t(f),p=(x,origin.y,z),r=(0,angle-33,0))
    for f,value in [(4819,1),(4826,.967),(4832,.934)]:key(free,t(f),s=value)
    lens((4762,-.258,1.565,1.163),(4770,-.305,1.576,1.052),
         (4776,-.347,1.594,.919),(4781,-.376,1.628,.736),
         (4786,-.426,1.633,.623),(4789,-.447,1.663,.546),
         (4791,-.471,1.744,.504),(4793,-.478,1.853,.521),
         (4796,-.568,1.965,.521),(4799,-.573,2.038,.503),
         (4801,-.422,2.377,.529),(4803,-.405,2.714,.568),(4804,-.395,2.864,.571),
         (4806,-.385,3.116,.56),(4810,-.39,3.405,.544),
         (4813,-.329,3.47,.472),(4816,-.346,3.413,.433),
         (4819,-.37,3.271,.36),(4823,-.378,2.933,.299),
         (4826,-.35,2.76,.278),(4832,-.352,2.204,.227))
    return free,local

def pour_control(a,g,drop,axis):
    """Sculpt a parted lip and clear the fringe before the tilt back."""
    # Open the jaw just enough to distinguish the lower lip from the chin.
    face=next(o for o in a.head.children if o.name.startswith('Cheek'))
    lips=shape(face,'A sip • parted lips',[(t(f),k) for f,k in
         [(4955,0),(4970,.61),(4984,.49),(5001,.88),(5014,.73),(5026,1),(5045,1)]])
    # Open a small rounded lower lip, with a soft notch into the upper.
    # Both edges stay on the densely sectioned cheek volume.
    open_profile=[(-.176,.117),(-.158,.14),(-.141,.153),
      (-.137,.16),(-.133,.165),(-.129,.167),(-.124,.166),
      (-.118,.16),(-.115,.159),(-.11,.161),(-.102,.165),
      (-.093,.164),(-.085,.162),(-.08,.165),(-.07,.166)]
    for start in range(0,len(lips.data),64):
        z=face.data.vertices[start+48].co.z
        y=face.data.vertices[start+48].co.y
        if z<-.171 or z>-.07:continue
        d=(-sample(open_profile,z)[0]-y)*smooth((z+.171)/.023)*smooth((-.07-z)/.013)
        for index in range(start,start+64):
            v=lips.data[index]
            w=smooth((-v.co.y-.056)/.076)*smooth((.126-abs(v.co.x))/.077)
            v.co.y+=w*d
            v.co.z-=w*.003*smooth((-v.co.z-.11)/.017)
    # Delicate fillet joining the underside of the nose to the upper lip.
    profile=[(-.108,.001,.001,0,-.151),(-.098,.011,.009,0,-.155),(-.091,.016,.014,0,-.157),
             (-.084,.017,.018,0,-.16),(-.079,.017,.022,0,-.162),(-.073,.016,.019,0,-.168),
             (-.067,.015,.013,0,-.172),(-.062,.014,.007,0,-.169)]
    from finish_mesh import turn as turned
    turned('Philtrum',a.head,profile,None,40)
    # Keep the fringe clear of the upturned nose as the head tilts back.
    for j,o in enumerate(a.head.children):
        if not o.name.startswith('Bangs'):continue
        sweep=shape(o,'Brow • clear the bridge',[(t(f),k) for f,k in
              [(4950,0),(4970,.22),(4983,.32),(5003,.38),(5020,.4)]])
        for pt in sweep.data:
            x,y,z=pt.co
            k=smooth((.14-z)/.153)*smooth((-y-.04)/.089)
            pt.co.y+=k*(.034+.006*sin(j))
            pt.co.z+=k*(.047+.009*cos(j*1.575))
    mouth=node('Landing point • lower lip',a.head,(0,-.163,-.118))
    rim=node('Pour line • lip',g,(0,0,.454))
    from lastdrop import author
    author(a,g,drop,axis,mouth,rim)
