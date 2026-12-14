"""The soft pour, v8. 30 fps staging units are metres and degrees.
The trajectory, arm IK, links, braided grip and meniscus are baked into
the existing shot. No material, lens, frame remap or image data changes.
"""
from math import atan2,acos, sin, cos, radians, tau
from mathutils import Vector, Matrix


# The interpolation used in closing_motion, kept local to this module
# so that it can also run on a loaded .blend without the stage builder.
def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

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


# Aperture position X,Z and vessel pitch. A long, low-amplitude rocking
# hold precedes a single eased rotation onto the inverted balance point.
POUR = [
    (4964,-.170,1.849,136.7),
    (4969,-.182,1.909,143.0),
    (4973,-.180,1.927,147.0),
    (4975,-.179,1.926,148.2),
    (4977,-.179,1.929,149.0),
    (4980,-.180,1.918,149.9),
    (4982,-.180,1.916,150.6),
    (4986,-.182,1.903,152.2),
    (4989,-.185,1.907,153.7),
    (4992,-.190,1.904,156.0),
    (4995,-.201,1.904,161.3),
    (4999,-.222,1.894,171.4),
    (5002,-.225,1.892,175.6),
    (5006,-.225,1.905,177.0),
    (5011,-.221,1.920,176.0)]
# Wrist carries the weight. Small lifts begin slightly ahead of the
# spout and damp away as the liquid starts to collect at the rim.
GRIP = [
    (4962,-.454,1.838,10.75),
    (4965,-.480,1.904,9.0),
    (4969,-.503,1.999,7.6),
    (4973,-.503,2.062,3.0),
    (4975,-.502,2.065,2.6),
    (4976,-.502,2.068,2.4),
    (4979,-.502,2.061,2.5),
    (4982,-.501,2.067,1.2),
    (4985,-.500,2.062,1.1),
    (4989,-.497,2.074,-.8),
    (4992,-.494,2.081,-1.8),
    (4995,-.490,2.091,-1.7),
    (4998,-.482,2.091,-.2),
    (5002,-.466,2.099,2.0),
    (5006,-.455,2.113,2.9),
    (5012,-.465,2.147,1.6)]
# The impulse travels towards the free end, while the hand steadies.
# Tangents in the vertical plane from the cuff to the free end. The
# weight accumulates lower in the chain while the wrist turns upright.
SWING=[(4962,-5,-3,-2,-1,0),(4965,0,-4,-6,-7,-7),
       (4968,8,6,1,-6,-8),(4970,10,11,6,-1,-8),
       (4971,9,12,12,8,-4),(4973,3,10,20,26,24),
       (4975,-1,2,12,37,52),(4976,-1,0,6,33,54),
       (4978,.6,-.8,-1,4,20),(4980,1,.5,-1,-3,-2),
       (4983,1.7,2.4,1.5,-.4,-1.5),(4988,2.1,3.6,4,3.6,3),
       (4994,1.5,2,2.5,3,4),(4999,2.4,3.2,4,4.4,5),
       (5005,2.8,3.4,4,5,5),(5012,5,4,3,3,4)]

def link_angle(f,index):
    return sample(list(zip((0,4,8,12,17),sample(SWING,f))),index)[0]

def curves(ob,path):
    ad=ob.animation_data
    return [c for layer in ad.action.layers for strip in layer.strips
            for bag in strip.channelbags if bag.slot_handle==ad.action_slot.handle
            for c in bag.fcurves if c.data_path==path]

def write(ob,path,data,hold=None):
    # Edit individual channels in their assigned slot, including objects
    # with actions shared with their shape keys.
    axes=curves(ob,path)
    assert len(axes)==3, (ob.name,path)
    for c in axes:
        if hold is not None:
            # Lock the last tangent at contact so the earlier drink is unchanged.
            corner=next(k for k in c.keyframe_points if k.co.x==hold)
            corner.handle_left_type='FREE'
            corner.handle_right_type='FREE'
            corner.handle_right=corner.co+(corner.co-corner.handle_left)/(6*(corner.co.x-corner.handle_left.x))
        j=c.array_index
        done=set()
        for k in c.keyframe_points:
            f=k.co.x
            if f in data:
                k.co.y=data[f][j]
                done.add(f)
        for f in sorted(data.keys()-done):
            c.keyframe_points.insert(f,data[f][j],options={'FAST'})
        c.update()
    ob.update_tag(refresh={'OBJECT'})

def weight(f,start,end):
    return smooth((f-start)/(end-start))

def arm_ik(wrist,shoulder,pole):
    # Fixed upper arm and radius, shoulder/elbow hinge in torso space.
    v=wrist.translation-shoulder
    d=v.length
    assert .0301<d<.63,d
    v.normalize()
    p=(pole-v*pole.dot(v)).normalized()
    a,b=.33,.30
    alpha=acos((a*a+d*d-b*b)/(2*a*d))
    z=-(v*cos(alpha)+p*sin(alpha))
    y=p*cos(alpha)-v*sin(alpha)
    top=Matrix((y.cross(z),y,z)).transposed()
    middle=Matrix.Rotation(-acos((d*d-a*a-b*b)/(2*a*b)),3,'X')
    return top,middle,(top@middle).transposed()@wrist.to_3x3()

def cord(braid,flask,f):
    # Same five tubular sections as autumn_stage.gourd_cord, with
    # attachment points evaluated from the revised relative motion.
    key=braid.data.shape_keys.key_blocks['Weave • %04d'%f]
    raised=max(0,min(1,(f-4960)/36))
    end=flask.matrix_local@Vector((0,0,.152+.089*raised))
    taut=min(1,end.length/.242)
    pts=[Vector((0,-.005,-.025)),Vector((0,.005,.049)),
         Vector((.007,0,.135-.029*raised))*taut+end*(.21*(1-taut)),
         .57*end+Vector((.017,.008,.078-.026*raised)),end]
    tension=weight(f,4964,4974)*weight(f,5010,4999)
    pts[2]=pts[2].lerp(.23*end+Vector((.024,0,.027)),tension)
    pts[3]=pts[3].lerp(.64*end+Vector((.015,0,.004)),tension)
    for k,c in enumerate(pts):
        tangent=(pts[min(k+1,4)]-pts[max(0,k-1)]).normalized()
        v=tangent.cross(Vector((-.05,1,.066))).normalized()
        u=tangent.cross(v).normalized()
        for j in range(12):
            a=tau*j/12
            key.data[12*k+j].co=c+(.021-.0012*k)*(cos(a)*u+sin(a)*v)

def apply(s):
    if s.get('calmer_flask_v8'):return
    assert s.render.fps==30 and s.get('single_last_drop')
    before=(s.frame_current,s.frame_subframe)
    actor=s.objects['Suika • Root']
    stage=actor.parent
    g=s.objects['Hyotan']
    axis=g.parent
    chain=next(o for o in axis.children if o.name.startswith('Chain'))
    braid=next(o for o in axis.children if o.name.startswith('Braided loop'))
    palm=next(o for o in actor.children_recursive if o.name.startswith('Wrist.L'))
    elbow=palm.parent
    arm=elbow.parent
    rotation='rotation_euler'
    # The inherited shoulder key at 4966 snapped back to the bind
    # position in one frame. Interpolate it along the clavicle arc.
    beats=sorted(list(range(4962,5012))+[i+.5 for i in range(4972,5003)])
    initial={}
    for f in beats:
        s.frame_set(int(f),subframe=f%1)
        rel=stage.matrix_world.inverted()
        initial[f]=tuple(rel@ob.matrix_world for ob in (axis,g,chain))
    write(arm,'location',{4966:(.178,-.078,.566)})
    s.frame_set(4961)
    seat=(palm.matrix_world.inverted()@axis.matrix_world).inverted()
    turns={ob:{} for ob in (arm,elbow,palm,g,chain)}
    translations={}
    for f in beats:
        s.frame_set(int(f),subframe=f%1)
        rel=stage.matrix_world.inverted()
        x,z,angle=sample(GRIP,f)
        x+=.012*weight(f,4966,4977)*weight(f,5010,4996)
        grip=Matrix.Translation((x,-.118,z))@Matrix.Rotation(radians(angle),4,'Y')
        k=weight(f,4962,4969)*weight(f,5012,5004)
        grip=initial[f][0].lerp(grip,k)
        wrist=(rel@arm.parent.matrix_world).inverted()@grip@seat
        pole=Vector((.26+.56*weight(f,4990,5012),-.29+.71*weight(f,4955,4965)-.79*weight(f,4998,5025),-.59))
        pole.y-=.234*weight(f,4965,4977)*weight(f,5012,4996)
        for ob,m in zip((arm,elbow,palm),arm_ik(wrist,arm.location,pole)):
            turns[ob][f]=m.to_euler('XYZ',ob.rotation_euler)
        x,z,pitch=sample(POUR,f)
        bottle=Matrix.Translation((x,0,z))@Matrix.Rotation(radians(pitch),4,'Y')@Matrix.Translation((0,0,-.454))
        k=weight(f,4965,4972)*weight(f,5012,5003)
        bottle=grip.inverted()@initial[f][1].lerp(bottle,k)
        turns[g][f]=bottle.to_quaternion().to_euler('XYZ',g.rotation_euler)
        translations[f]=bottle.translation
        lean=sample(SWING,f)[0]
        k=weight(f,4962,4969)*weight(f,5012,5003)
        hang=initial[f][2].lerp(Matrix.Rotation(radians(lean),4,'Y'),k)
        turns[chain][f]=(grip.inverted()@hang).to_quaternion().to_euler('XYZ',chain.rotation_euler)
    # Delay the flex through the 18 joints. Preserve the incoming
    # tangent on each link to leave the earlier drinking pose intact.
    link=chain
    for i in range(18):
        link=next(o for o in link.children if o.name.startswith('Flexible link'))
        data={}
        axes=sorted(curves(link,rotation),key=lambda c:c.array_index)
        start=round(4965.4+.69*i)
        for c in axes:
            k=next(k for k in c.keyframe_points if k.co.x==start)
            k.handle_left_type='FREE'
            k.handle_right_type='FREE'
            k.handle_right=k.co+(k.co-k.handle_left)/(3*(k.co.x-k.handle_left.x))
        for f in range(start+1,5013):
            k=weight(f,start,start+3)*weight(f,5012,5002)
            bend=link_angle(f,i+1)-link_angle(f,i)
            data[f]=tuple(c.evaluate(f)*(1-k)+k*radians(bend*mult) for c,mult in zip(axes,(.09,1,0)))
        write(link,rotation,data)
    for ob,keys in turns.items():write(ob,rotation,keys)
    write(g,'location',translations)
    # Ease out from the lower lip before lifting past the nose. First
    # carry the vessel outwards, then bring the spout over her face.
    release=[(4953,-.095,1.7358,0.,123.5),(4954,-.1035,1.7345,0.,122.9),
             (4955,-.119,1.736,.021,123.8),(4956,-.132,1.749,.057,126.0),
             (4958,-.153,1.776,.056,129.5),(4960,-.165,1.802,.031,132.0),
             (4962,-.174,1.829,.011,134.2),(4965,-.179,1.860,0.,138.0),
             (4968,-.184,1.897,0.,141.8)]
    arc,tilt={},{}
    for step in range(9909,9936):
        f=step*.5
        s.frame_set(int(f),subframe=f%1)
        h=stage.matrix_world.inverted()@axis.matrix_world
        m=h@g.matrix_local
        point=m@Vector((0,0,.454))
        x,z,lift,pitch=sample(release,f)
        k=weight(f,4968,4964)
        dz=m.to_3x3()@Vector((0,0,1))
        offset=Matrix.Rotation(k*(radians(pitch)-atan2(dz.x,dz.z)),4,'Y')
        goal=point+k*Vector((x-point.x,lift,z-point.z))
        vessel=h.inverted()@Matrix.Translation(goal)@offset@Matrix.Translation(-point)@m
        arc[f]=vessel.translation
        tilt[f]=vessel.to_quaternion().to_euler('XYZ',g.rotation_euler)
    write(g,'location',arc,hold=4954)
    write(g,rotation,tilt,hold=4954)
    for f in range(4956,5012,2):
        s.frame_set(f)
        cord(braid,g,f)
    # The leather tabs follow the tightening strap during the hold.
    knot=next(o for o in axis.children if o.name.startswith('Cinch'))
    stopper=next(o for o in knot.children if o.name.startswith('Lashing • stopper'))
    offset=stopper.location.copy()
    size=stopper.scale.copy()
    for f,tension in ((4959,0.),(4973,1.),(4985,.94),(5003,1.),(5011,0.)):
        knot.rotation_euler.y=radians(-12.5*tension)
        knot.keyframe_insert(data_path=rotation,frame=f)
        stopper.location=offset+Vector((.027,0,-.022))*tension
        stopper.scale=Vector((size.x*(1+.63*tension),size.y,size.z*(1+.55*tension)))
        stopper.keyframe_insert(data_path='location',frame=f)
        stopper.keyframe_insert(data_path='scale',frame=f)
    # One hanging bead only. Re-seat its crown every 1/60 s. The
    # pinch-off, free flight and macro camera in v7 stay untouched.
    wet=next(o for o in g.children if o.name.startswith('Meniscus'))
    nectar=s.objects['Nectar']
    tear=next(o for o in actor.children if o.name.startswith('Tear'))
    anchor={}
    local={}
    for df in range(9972,10033):
        f=df/2
        s.frame_set(int(f),subframe=f%1)
        q=wet.matrix_world.translation.copy()
        q.z+=.0003*actor.matrix_world.to_scale().x
        anchor[f]=nectar.parent.matrix_world.inverted()@q
        if not f%1:local[f]=actor.matrix_world.inverted()@q
    write(nectar,'location',anchor)
    write(tear,'location',local)
    s['calmer_flask_v8']='Reduced wrist pulses • eased overturn • single bead'
    s.frame_set(before[0],subframe=before[1])
