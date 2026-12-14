"""Flexible hair, ribbons and silk. The controls are in the character's
own space. Each lock follows a swept spine with a length-preserving bend."""
from stage import *
from autumn_seams import shape
from overlap import smooth

def pour(a):
    # The hip turns first. Head and hair pass the vertical at different
    # instants, before the little rebounds at the ends of the locks.
    for t,p,r,y in [(161.34,0,0,0),(161.87,7,-2,3),(162.12,4,0,-1),
                    (162.49,-7,1,-4),(162.91,-3,-1,1),(163.46,-6,0,-1),
                    (164.16,-4,1,0),(164.93,-7,-1,1),(165.18,-4,0,0),
                    (165.5,0,0,0)]:
        key(a.body,t,r=(p,r,y))
    # 3D spine rotation, measured from gravity, at the root,
    # two lengths along the fall, and on the loose tips.
    poses=[
        (161.16,4,1,-6,-8),
        (161.64,0,-5,-17,-10),
        (161.831,5,11,4,-16),
        (162.029,10,28,39,32),
        (162.141,1,9,31,57),
        (162.266,-3,-8,-11,22),
        (162.43,-6,-17,-31,-19),
        (162.634,-1,-5,-24,-39),
        (162.8,6,12,15,-12),
        (162.949,4,6,19,25),
        (163.128,-2,-7,-2,18),
        (163.289,0,-5,-14,-17),
        (163.45,4,4,2,-8),
        (163.661,1,2,8,12),
        (163.991,0,-4,-3,-1),
        (164.29,1,1,0,-6),
        (164.72,0,-4,-7,1),
        (165.119,1,1,3,-5),
        (165.42,0,-6,-12,-6),
        (165.651,2,8,7,-5),
        (165.905,3,9,15,17),
        (166.31,1,-4,-3,6),
        (166.82,0,0,-3,-6),
        (167.38,2,4,6,1),
        (168.24,3,3,1,4)]
    # Cancel gross tilt of the skull. Centre of mass follows the head,
    # while individual locks move relative to it.
    from overlap import sample_pose
    for f in range(4831,5057,2):
        r=sample_pose(a.head,f).x+sample_pose(a.body,f).x
        key(a.hair,(f-1)/30,r=(-degrees(r),0,0))
    locks=[o for o in a.hair.children if o.name.startswith(('Layered','Back'))]
    for n,o in enumerate(locks):
        base=o.name.startswith('Back')
        az=(n-14)/13*1.74
        d=cos(n*4.157)
        part=0 if base else abs(sin(az))**6
        for v in o.data.vertices:
            x,y,z=v.co
            depth=smooth(-z/.48)
            # Separate the side locks around the shoulders. The inner
            # mantle rests against the back rather than cutting into it.
            split=smooth((-z-.01)/.183)
            v.co.x*=1+part*.59*split
            v.co.y+=split*(.023-.046*part-.53*(y-.112))+depth*(-.005+.011*d)
            v.co.z+=.035*d*depth
        for k,(t,*angles) in enumerate(poses):
            delay=0 if base else max(-1,min(1,round(d*1.1)))/30
            times=([(poses[k-1][0]+delay,0)] if k else [])+[(t+delay,1)]
            if k+1<len(poses):times.append((poses[k+1][0]+delay,0))
            bend=shape(o,'Nape • %04d'%frame(t),times)
            # Integrate unit tangents to maintain strand length even in
            # the sharpest recoil. A few fine outer strands whip farther.
            cum=[Vector((0,0,0))]
            reach=.81+.15*d+.22*part
            for j in range(64):
                u=min(2.999,(j+.5)/21)
                idx=int(u)
                ang=angles[idx]+(angles[idx+1]-angles[idx])*smooth(u-idx)
                if ang<0:ang*=.26+1.08*part
                q=radians(ang*reach)
                if 162.658<t<165.42:q*=.51
                cum.append(cum[-1]+Vector((.076*sin(2*az)*sin(q),sin(q),1-cos(q)))/64)
            for v in bend.data:
                u=max(0,min(63.999,-64*v.co.z))
                i=int(u)
                v.co+=cum[i].lerp(cum[i+1],u-i)
        # With the free hand braced on one hip, the loose hair falls
        # around the opposite shoulder. The underlayer clears the raised
        # elbow, with the loose outer points following later.
        drift=shape(o,'Over the far shoulder',[(161.31,0),(161.813,.34),
                    (162.05,0),(162.317,.59),(162.533,.985),(162.87,.641),
                    (163.236,.927),(163.743,.865),(164.54,.995),(165.269,.782),(165.804,0)])
        for v in drift.data:
            x,y,z=v.co
            u=smooth((-z-.039)/.352)
            slide=.214-.42*x+.046*sin(az*2.4)
            v.co.x+=u*slide
            v.co.y+=u*(.073-y*.861-.052*part)
            v.co.z+=u*.069
        for c in o.data.shape_keys.animation_data.action.fcurves:
            for p in c.keyframe_points:p.interpolation='LINEAR'
    for obj in a.head.children:
        if obj.name.startswith('Ribbon'):
            for t,degree in [(161,0),(161.89,-9),(162.14,19),(162.34,-6),(162.55,-17),
                             (162.87,10),(163.23,-4),(163.65,2),(164.32,0),
                             (165.27,0),(165.66,14),(165.97,-4),(166.44,2),(166.89,0)]:
                rest=obj.get('bow_rest')
                if not rest:
                    rest=tuple(map(degrees,obj.rotation_euler))
                    obj['bow_rest']=rest
                key(obj,t,r=(rest[0]+degree*.63,rest[1],rest[2]+degree*.21))
    # The drinking shoulder lifts slightly ahead of the forearm.
    for t,y in [(161.39,.00),(161.91,.038),(162.27,.01),(162.51,-.009),(162.78,.003),
                (163.01,0),(163.35,.013),(164.75,0),(165.19,0),(165.5,0)]:
        key(a.arm[1],t,p=(.20,0,.53+y))

def whirling_silk(a):
    # Keep the waist close to the body. Fling and settle the folds of
    # the two hems separately, with a small phase lag for the underskirt.
    for o in a.skirt.children:
        if not o.name.startswith(('Dress','Petticoat')):continue
        delay=.047 if o.name.startswith('Petticoat') else 0
        spread=shape(o,'Flared hem',[(149.12,0),(149.411+delay,.317),(149.65+delay,1),
                       (149.889+delay,.837),(150.231+delay,.181),(150.35+delay,0)])
        for pt in spread.data:
            x,y,z=pt.co
            reach=smooth((-z+.02)/.658)
            th=atan2(y,x)
            r=1+.146*reach+.084*reach*cos(4*th)
            pt.co=(x*r,y*r,z*(1-.338*reach)+.065*reach*(sin(5*th)+.69*cos(3*th+.31)))
        for direction in [-1,1]:
            p=shape(o,'Bias wave',[(t+delay,max(0,direction*w)) for t,w in
                    [(149.13,0),(149.47,.72),(149.643,-.94),(149.814,.93),(149.96,-.57),
                     (150.167,.59),(150.38,-.32),(150.75,.14),(150.924,0)]])
            for v in p.data:
                x,y,z=v.co
                v.co.z+=direction*.094*smooth(-z/.712)*cos(3*atan2(y,x))
    # Flyaways and the low nape are pulled outward by the rotation.
    for j,o in enumerate(a.hair.children):
        if not o.name.startswith(('Layered','Back')):continue
        launch=shape(o,'Spin • tip lag',[(148.99,0),(149.305,.19),(149.579,1),(149.98,.89),
                                          (150.239,.34),(150.44,.08),(150.72,0)])
        for v in launch.data:
            u=smooth(-v.co.z/.714)
            v.co.z+=u*(.188+.043*sin(j*7.1))
            v.co.y+=u*(.304+.051*sin(j*2.91))
            v.co.x+=u*(.081*cos(j*3.68))

def running_silk(a):
    """The legs are a pair of swept capsules in skirt space. Project
    a soft clearance around each leg and feather it into nearby pleats.
    The shin and knee positions are sampled after final heel placement."""
    from autumn_motion import evaluate
    for f in range(5227,5398,3):
        t=(f-1)/30
        evaluate(t)
        inv=a.skirt.matrix_world.inverted_safe()
        legs=[]
        for i in [-1,1]:
            h,k,e=[(inv@o.matrix_world).translation for o in [a.leg[i],a.knee[i],a.foot[i]]]
            legs.append([(h,k),(k,e)])
        for o in a.skirt.children:
            if not o.name.startswith(('Dress','Petticoat')):continue
            rise=shape(o,'Knee • %04d'%f,[(t-.1,0),(t,1),(t+.1,0)])
            for v in rise.data:
                x,y,z=v.co
                if z>-.045:continue
                # Two cuffs alternating through the same angular sector
                # lift a continuous wave, rather than two separate bumps.
                r=hypot(x,y)
                ru=r
                for links in legs:
                    for p,q in links:
                        if abs(p.z-q.z)<.001:continue
                        t1=min(1,max(0,(z-p.z)/(q.z-p.z)))
                        l=p.lerp(q,t1)
                        dh=abs(z-l.z)
                        if dh>.23:continue
                        angle=atan2(l.x*y-l.y*x,l.x*x+l.y*y)
                        d=hypot(l.x,l.y)
                        envelope=exp(-1.9*angle*angle-27*dh*dh)
                        ru=max(ru,(d+.121)*envelope+.11*r*(1-envelope))
                u=smooth(-z/.384)
                amount=min(.319,ru-r)*u
                v.co.xy*=1+amount/r
                gait=(t-175.78)*tau/.506
                w=sin(gait+.32*(z+.67)+3*atan2(x,y))
                v.co.z+=.32*amount+u*w*(.018+.045*exp(-((t-176.232)/.483)**2))
    for ob in a.skirt.children:
        if ob.type=='MESH' and ob.data.shape_keys:
            for fc in ob.data.shape_keys.animation_data.action.fcurves:
                if 'Knee' in fc.data_path:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
