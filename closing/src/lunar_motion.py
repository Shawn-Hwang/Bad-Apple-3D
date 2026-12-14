"""Music, contact and body motion for the nine-part lunar take.
All targets are authored in model coordinates. No images or sound analysis.
"""
from stage import *
from mathutils import Vector, Matrix

PERIOD=60/138.
OFFSET=.026

def phase(t):
    return (t-OFFSET)*pi/PERIOD

def sway(a,start,stop,amount=1,delay=0):
    """Parented weight transfer with the soles locked. The hips lead
    the clavicles, the hat and neck counterbalance the moving shoulder.
    """
    old=a.body.parent
    pelvis=node('Balance • waist',old,(0,0,1))
    a.body.parent=pelvis
    a.body.location.z=0
    # Ease in over the first downbeat to keep the setup pose usable.
    n=1+round((stop-start)*4/PERIOD)
    for j in range(n+1):
        t=start+(stop-start)*j/n
        p=phase(t-delay)
        fade=min(1.,j*.25,(n-j)*.25)
        mass=amount*(.84+.16*cos(p*.238))*fade
        key(pelvis,t,p=(.012*mass*sin(p),.006*mass*cos(p-.77),1.+mass*(.009*cos(2*p+.1)-.005)),
             r=(1.19*mass*sin(p-.8),2.23*mass*sin(p-.52),2.17*mass*sin(p+.39)))
    return pelvis

def counterweight(a,start,stop,amount=1,delay=0):
    """The same motion at the costume's lower pivot. The joint offset is
    invariant: the rotating apron cannot slip away from the belt."""
    parent=node('Bias • skirt',a.skirt.parent,(0,0,1))
    a.skirt.parent=parent
    a.skirt.location.z=0
    n=1+round((stop-start)*4/PERIOD)
    for j in range(n+1):
        t=start+(stop-start)*j/n
        p=phase(t-delay-.086)
        mass=amount*min(1.,j*.25,(n-j)*.25)
        key(parent,t,r=(1.7*mass*sin(p),-2.6*mass*sin(p+.3),3.8*mass*sin(p-.24)))
    return parent

def tablet_grip():
    """A positive Y shaft through the space between curled fingers and
    palm. The thumb braces the broad face just above the little finger."""
    return Vector((-.036,.098,-.082)),Matrix.Rotation(-pi/2,3,'X')

def reverse_hand(a,solve):
    """Preserve the hand-drawn tablet path in 3D. Solve the wrist in the
    new grasping basis, not on the centreline of the tablet itself."""
    scene=bpy.context.scene
    side=1
    centre,basis=tablet_grip()
    palm=Matrix.Translation(centre)@basis.to_4x4()
    old=Matrix.Translation((0,0,-.12))@Matrix.Rotation(pi,4,'X')
    transform=old@palm.inverted()
    points=[]
    for f in range(frame(78.5),frame(84.98)+1):
        scene.frame_set(f)
        inv=a.body.matrix_world.inverted()
        target=inv@a.hand[1].matrix_world@transform
        elbow=(inv@a.elbow[1].matrix_world).translation-a.arm[1].location
        points.append(((f-1)/30,target,elbow))
    for t,m,pole in points:
        solve(t,a.arm[1],a.elbow[1],a.hand[1],m.translation,pole,m.to_3x3())
    for t,x in [(78.5,58),(80.8,66),(81.5,61),(82.79,68),(83.12,61),(84.48,62),(84.88,54)]:
        for j,phalanx in enumerate(a.finger[1]):
            key(phalanx,t,r=((-57,56,15) if not j else (4-1.5*j,x+1.6*j,0)))

def sweeping(a,broom,bristles):
    """Keep bristles against the floor, the same brush rigid in the hands
    below the grip and flexing in the wind at its tips. The invisible floor
    is z=0 in ankle coordinates. Solve before baking either wrist."""
    states=[
        (127.5, .029,-.455, 12,-24,0),
        (127.86,.023,-.456,4,-21,0),
        (128.14,-.054,-.468,-11,-6,0),
        (128.27,-.04,-.474,-9,-4,0),
        (128.41,.004,-.452,-2,-17,0),
        (128.597,.055,-.376,17,-27,0),
        (128.776,.074,-.329,29,-27,0),
        (128.888,.072,-.335,27,-27,0),
        (129.026,.047,-.388,16,-26,0),
        (129.26,.011,-.439,-6,-11,0),
        (129.52,-.033,-.469,-11,2,1),
        (130.07,-.027,-.471,-9,0,3),
        (130.37,-.017,-.476,-6,-3,3),
        (130.82,.016,-.464,-2,1,8),
        (131.18,.024,-.489,-4,-3,9),
        (131.62,.031,-.479,-5,-3,4)]
    for t,x,y,r,s,u in states:
        key(broom,t,p=(x,y,.376),r=(r,s,u))
    for t,rx,ry in [(127.5,0,0),(128.09,4,2),(128.219,2,-1),
            (128.467,-3,2),(128.761,-8,6),(128.884,-4,6),(129.033,6,-3),
            (129.317,2,-1),(129.64,0,0),(130.89,1,0),(131.32,0,0)]:
        key(bristles,t,r=(rx,ry,0))
    # Use the actual tip locations of the irregular fibres. Compute all
    # raw transforms first; no accumulated drift from solving frame n-1.
    tips=[p.matrix_basis@v.co for p in bristles.children if p.type=='MESH' and p.name.startswith('Bristle')
          for v in p.data.vertices[5:]]
    scene=bpy.context.scene
    path=[]
    for k in range(2*frame(127.5),2*frame(131.62)+1):
        f=k*.5
        scene.frame_set(k//2,subframe=.5*(k%2))
        inv=a.root.matrix_world.inverted()
        basis=inv@a.body.matrix_world
        tr=inv@bristles.matrix_world
        z=min((tr@pt).z for pt in tips)
        p=broom.location.copy()
        p.z-=z/basis[2][2]
        path.append(((f-1)/30,p))
    for t,p in path:
        broom.location=p
        broom.keyframe_insert(data_path="location",frame=1+t*30)
    key(broom,131.796,p=(.011,-.177,.332))
    key(broom,131.993,p=(.008,-.036,.266))

def brush_pose(side,t):
    # Slight sliding motion on the bamboo handle during the recovery.
    dip=exp(-((t-128.81)/.27)**2)
    z=.228+.068*dip if side>0 else -.135+.099*dip
    return ((.04*side,.088,z),(0,-1,0),(1,0,0))

def touch(leaf,actor):
    """Land the petiole in the open palm before it lifts into the bow.
    The anchoring space travels with the metacarpals, never the screen."""
    anchor=node('Palm • catch',actor.hand[1],(-.035,0,-.105))
    spring=leaf.constraints.new('COPY_LOCATION')
    spring.target=anchor
    for t,k in [(131.128,0),(131.216,.156),(131.3,.94),(131.366,1),(131.567,1)]:
        spring.influence=k
        spring.keyframe_insert('influence',frame=frame(t))

def instep(a,t0,t1,lift,delay,ik):
    """Transfer the centre of mass through both legs. Rotate each shoe
    about its actual front edge, by different amounts on the two feet.
    Place the ankle so that the toe stays on the floor, then solve the
    knee underneath the new position of the pelvis. Standing passages only.
    """
    support=node('Instep • heel rise',a.root)
    for o in list(a.root.children):
        if o!=support:o.parent=support
    toes={}
    for i in (-1,1):
        boot=next(o for o in a.foot[i].children if o.name.startswith('Boot'))
        toes[i]=min((v.co.copy() for v in boot.data.vertices),key=lambda p:p.z+.01*p.y)
    first,last=frame(t0),frame(t1)
    for f in range(first,last+1,1):
        t=(f-1)/30
        beat=phase(t-delay)
        fade=max(0,min(1,(f-first)/10,(last-f)/10))
        fade=fade*fade*(3-2*fade)
        # Opposite shoulders travel horizontally once every two beats.
        rise=.5+.5*cos(2*beat+.21*sin(beat-.34))
        shift=lift*fade*sin(beat-.35)
        step=Vector((.71*shift,-.22*lift*fade*rise,lift*fade*(1.24*rise-.82)))
        key(support,t,p=step)
        for i in (-1,1):
            toe=toes[i]
            weight=.5+.5*i*sin(beat-.63)
            angle=lift*fade*(.772+.385*weight)*rise**1.25/abs(toe.y)
            shoe=Matrix.Rotation(angle,3,'X')
            ankle=Vector((i*.103,0,.09))+toe-shoe@toe-step
            ik(t,a.leg[i],a.knee[i],a.foot[i],ankle,(.048*i,-1,0),shoe,True)
        
def plait(a):
    """A three-strand braid in two linked lengths under Eirin's cap."""
    root=node('Gathered braid',a.hair,(0,.177,-.068))
    tie=node('Braid • second weight',root,(0,.106,-.364))
    for k,stem in enumerate([root,tie]):
        for j in range(3):
            pts=[];radii=[]
            for n in range(70):
                u=n/69
                t=(k+u)*.5
                theta=2*pi*(4*t+j/3)
                spread=.062*(1.13-.61*t)
                # A figure of eight viewed from the top, staggered by 1/3.
                pts.append((spread*sin(theta),.59*spread*sin(theta*2)+
                    (.106*u*(2-u) if not k else .025*u*u),-.364*u))
                radii.append(.061-.028*t+.002*cos(3*theta))
            tube('Braid • strand',stem,pts,radii,n=15)
    bow=node('Plait • end',tie,(0,.025,-.352))
    lathe('Lace',bow,[(-.047,.064,.054),(-.043,.057,.05),(.006,.06,.054),(.018,.067,.058)])
    for j in range(-3,4):
        tube('Tuft',bow,[(0,0,-.011),(.007*j,.013,-.08),
            (.019*j,.014,-.129),(.025*j,.038,-.177-.016*sin(3*j))],
            [.019,.027,.021,.0009],n=14)
    for t,x,y,z in [(98.97,3,1,0),(99.25,12,4,3),(99.51,20,-8,2),
            (99.754,-3,4,0),(99.956,13,2,0),(100.308,1,-5,-2),(100.59,5,4,-1),
            (100.98,-3,3,0),(101.27,1,-4,3),(101.58,8,0,0),(102.02,3,5,-5),
            (102.34,9,-1,-3),(103.22,1,4,0),(103.649,9,17,24),
            (103.883,11,31,48),(104.108,19,-8,8),(104.318,8,-23,4),
            (104.53,-7,3,2)]:
        key(root,t,r=(x,y,z))
        key(tie,t+.103,r=(.46*x,.68*y-1,.43*z))
        key(bow,t+.163,r=(.63*x-3,-.82*y,.911*z))
