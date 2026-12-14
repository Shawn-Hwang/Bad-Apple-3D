"""A right-handed parasol toss. Once the shaft points downstage, only the
camera carries it across the picture. Maintain the two neighbouring sets
in one world frame, including the second actor's receiving hands.
"""
from stage import *
from closing_motion import sample,t,lens,turn,travel,wrist,finger_basis
from autumn_seams import Set,shape
from autumn_motion import evaluate,pose_track
from overlap import smooth
from lunar import knuckles

def garden_pose(a,p):
    from autumn import pose,curl
    import stage
    # Body faces +X. The actor's right shoulder is the near one in the
    # first view. Sideways reach in her own -X points down the camera ray.
    a.head.scale=(.914,.897,.972)
    for o in a.arm[-1].children:
        if o.name.startswith(('Puffed','Sleeve')):o.scale*=.81
    from finish_mesh import turn as turned
    # Close-fitting riding sleeve. Its overlap covers the elbow hinge
    # even with the elbow compressed during the pass above her head.
    for i in (-1,1):
        turned('Linen • bicep',a.arm[i],[(-.349,.052,.054),(-.303,.059,.059),(-.208,.063,.066),(-.148,.068,.068),(-.073,.068,.073)],1,26)
        turned('Linen • forearm',a.elbow[i],[(-.313,.037,.043),(-.277,.043,.048),(-.212,.054,.059),(-.099,.058,.062),(-.009,.056,.059),(.016,.053,.054)],1,26)
    for o in a.body.children:
        if o.name.startswith(('Bodice','Collar')):o.scale.y*=1.13
    # The skirt bellows as one; the back panels lift a little later.
    for o in a.skirt.children:
        if o.name.startswith(('Dress','Petticoat')):
            for v in o.data.vertices:
                k=max(0,-v.co.z)
                v.co.y*=1+.46*k
                v.co.z-=.072*k*k
    for o in a.hair.children:
        for v in getattr(o.data,'vertices',[]):
            bottom=min(1.,max(0.,-v.co.z/.175))**1.75
            v.co.y-=.084*bottom
            v.co.x*=1.-.163*bottom
    turn(a.skirt,(5588,29,5),(5605,32,2),(5612,36,0),(5625,24))
    turn(a.body,(5579,6),(5586,3),(5594,2,-4,3),(5602,-3,2,-3),
         (5608,-3,4,-2),(5611,1,0,0),(5648,1,0,0),(5660,-1,0,9))
    turn(a.head,(5578,24,1,-1),(5587,16,-2,0),(5595,11,0,-13),
         (5600,1,2,-36),(5607,0,-2,-62),(5611,6,1,-88),
         (5648,6,1,-88),(5660,7,0,-66))
    turn(a.hair,(5585,-1),(5592,14),(5603,2,-7),(5610,0,10),(5618,6,-3),
         (5624,2,4),(5632,3,1),(5643,4,2))
    # The free hand leaves the runner and settles a little behind the hip.
    pose(a,1,(186.31,-17,-26,-1,4),(186.51,-4,-15,13,5),
        (186.72,19,-18,2,8),(186.91,51,-54,5,27),(187.0,53,-65,8,35),
        (188.24,53,-65,8,35),(188.74,27,-35,1,9))
    # right wrist xyz, elbow pole, hand axis and palm normal in chest space
    path=[
       (5589,-.202,-.282,.019, -.13,.063,-1, 0,-.85,-.49, 1,0,0),
       (5591,-.23,-.344,.084, -.33,.0,-1, -.01,-.73,-.66, 1,.01,.03),
       (5593,-.29,-.461,.32, -.71,-.37,-.32, -.12,-.83,-.5, 1,.03,.11),
       (5595,-.36,-.495,.518, -.61,-.23,.37, -.21,-.63,-.68, 1,-.15,.18),
       (5597,-.424,-.462,.636, -.64,-.24,.54, -.29,-.77,-.33, 1,-.1,.31),
       (5600,-.51,-.397,.753, -.56,-.36,.16, -.52,-.76,.29, .83,-.35,.39),
       (5603,-.55,-.303,.876, -.62,-.41,-.13, -.67,-.46,.62, .49,-.23,.74),
       (5606,-.501,-.144,1.037, -.58,-.23,-.26, -.49,-.24,.83, .72,-.38,.49),
       (5608,-.478,-.106,1.083, -.5,-.23,-.26, -.416,-.21,.89, .76,-.33,.5),
       (5609,-.589,-.054,1.003, -.38,-.3,-.25, -.64,-.132,.77, .67,-.49,.42),
       (5610,-.746,-.046,.814, -.17,-.16,-.32, -.866,-.1,.45, .46,-.67,.63),
       (5611,-.826,-.029,.545, -.03,-.13,-.27, -1,0,.006, .03,-.88,.47),
       (5612,-.828,-.027,.538, -.03,-.13,-.27, -1,0,.005, .03,-.88,.47)]
    for f in [*range(5589,5613),5648]:
        v=sample(path,f)
        wrist(a,-1,f,v[:3],v[3:6],v[6:9],v[9:])
    # At the end she lets go after the reaching hands arrive.
    for f,xyz in [(5652,(-.825,-.028,.532)),(5658,(-.787,-.047,.401)),(5669,(-.642,-.069,.208))]:
        wrist(a,-1,f,xyz,(0,-.11,-.4),(-1,0,-.08),(.04,-.96,.31))
    # Signed axis in the actor's local coordinates. The wooden crook
    # stays in the grip. Spin about the shaft continues as the tip dips.
    staff=[
       (5589,0,-.911,-.411,1,0,0),
       (5591,-.09,-.71,-.689,1,-.11,-.06),
       (5593,-.254,-.238,-.935,.93,-.16,-.09),
       (5595,-.41,.091,-.907,.89,-.35,-.16),
       (5597,-.82,.323,-.461,.83,-.51,-.15),
       (5599,-.98,-.147,.047,.21,-.681,.037),
       (5602,-.964,-.196,.114,.15,-.7,.13),
       (5605,-.954,-.167,.195,-.32,-.71,-.09),
       (5608,-.986,-.106,.156,-.48,-.76,-.21),
       (5609,-.967,-.079,.245,-.49,-.827,-.36),
       (5610,-.989,-.036,.164,-.32,-.941,-.11),
       (5611,-1,-.004,.01,-.01,-1,-.04),
       (5612,-1,0,.004,0,-1,0)]
    axes=[]
    for f in [*range(5589,5613),5648,5652]:
        evaluate(t(f))
        v=sample(staff,f)
        z=Vector(v[:3]).normalized()
        y=z.cross(Vector(v[3:])).normalized()
        x=y.cross(z).normalized()
        M=Matrix((x,y,z)).transposed().to_4x4()
        # Relate the shaft to the actual wrist, never to the camera.
        R=p.parent.matrix_world.to_3x3().inverted()@a.body.matrix_world.to_3x3()@M.to_3x3()
        axes.append((t(f),R.to_4x4()))
    evaluate(t(5588))
    pose_track(p,axes,loc=False)
    # Hook opening faces the ground after the turn. Its sides remain
    # distinct when looking parallel to the extended forearm.
    hook=next(o for o in p.children if o.name.startswith('Handle'))
    turn(hook,(5586,0,0,221),(5593,0,0,253),(5598,0,0,313),(5602,0,0,268),
         (5608,0,0,195),(5611,0,0,270),(5648,0,0,270))
    for f,k in [(5580,.845),(5608,.93),(5619,.973),(5645,.954),(5651,.943)]:key(hook,t(f),s=k)
    knuckles(a,-1,[(t(5461),.77),(t(5598),.81),(t(5642),.72),(t(5657),.12)])
    knuckles(a,1,[(t(5461),.77),(t(5572),.67),(t(5588),.12),(t(5603),.23)])
    # Entrance, orbit and a dolly along the forearm. d is measured in the
    # garden set. h is the vertical span of the real orthographic camera.
    lens((5576,0,1.303,2.41),(5585,-.022,1.326,2.415),(5591,-.05,1.345,2.425),
         (5597,-.099,1.373,2.441),(5606,-.211,1.398,2.455),(5610,-.253,1.397,2.419))
    orbit=[(5611,.572,1.393,2.383,6),(5613,.564,1.379,2.301,24),
           (5615,.562,1.36,2.167,36),(5618,.557,1.36,1.964,51),
           (5621,.556,1.384,1.735,56),(5624,.568,1.425,1.591,63),
           (5627,.578,1.489,1.477,69),(5630,.633,1.538,1.397,76),
           (5633,.749,1.557,1.333,84),(5637,.927,1.563,1.205,90),
           (5640,1.099,1.566,1.078,90),(5643,1.393,1.575,.894,90),
           (5646,1.748,1.577,.725,90),(5649,2.19,1.606,.613,90),
           (5652,2.647,1.621,.556,90),(5655,2.702,1.622,.533,90)]
    for f in range(5611,5656):
        u,z,h,yaw=sample(orbit,f)
        d=(.5-u)*h*4/3
        Set.record(t(f),cos(radians(yaw))*d,z,h,yaw,0,0,sin(radians(yaw))*d)

def relay(garden,harvest):
    """The arc receives the *same* folded mesh in the garden's final
    orientation. Move only its receiving set and lens back to home space
    after the transfer. Their relative pose is invariant under this move.
    """
    old=[(frame(q[0]),*q[1:]) for q in harvest.moves]
    f0=5646;f1=5698
    target=garden.basis@Vector((0,-1.558,1.619))
    source=Vector((.523,0,.849))
    moves=[]
    for f in range(f0,f1+1):
        w=1-smooth((f-5661)/(f1-5661))
        yaw=90*w
        R=Matrix.Rotation(radians(yaw),3,'Z')
        p=source.lerp(target,w)-R@source
        key(harvest.o,t(f),p=p,r=(0,0,yaw))
        if f<old[0][0]:continue
        x,z,h,bearing,pitch,bank,depth=sample(old,f)
        c=R@Vector((x,depth,z))+p
        moves.append((t(f),c.x,c.z,h,bearing+yaw,pitch,bank,c.y))
    harvest.moves=moves+[q for q in harvest.moves if frame(q[0])>f1]


def receiving_hands(a):
    from finish_mesh import turn as turned
    # The open fingers gather around the silk in two groups. The two
    # palms have different twist, contact times and degrees of closure.
    for i in (-1,1):
        turned('Flared gauntlet',a.elbow[i],[(-.298,.052,.056),(-.29,.059,.061),(-.213,.05,.051),(-.105,.051,.053),(-.027,.043,.051)],1,28)
        a.hand[i].scale=(1.13,1.15,1.14)
        knuckles(a,i,[(t(5648),.38),(t(5658),.52 if i==-1 else .24),(t(5665),.23),
                      (t(5673),.064),(t(5679),.78),(t(5697),.85),(t(5709),.71),(t(5723),.83)])
        for f,opening,bend in [(5651,43,19),(5657,47,12),(5661,49,10),(5666,38,13),(5672,40,3),(5678,17,33)]:
            key(a.finger[i][0],t(f),r=(-opening,i*bend,8*i))
