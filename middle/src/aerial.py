"""The white airborne dancer. F is the original editorial clock, in thirtieths.
The stage faces the camera at yaw zero, with the character's right at -X.
All paths below are articulated separately in metres before camera projection.
"""
from stage import *
from inertia import track,ramp
from overlap import sample_pose

def sec(f):return (f-1)/30

def pose(a):
    a.head.scale=(.942,.974,.963)
    a.hair.scale=(.945,.96,.929)
    for side in (-1,1):
        for child in a.arm[side].children:
            if child.name.startswith(('Puffed silk','Sleeve cuff')):
                child.scale=(.86,.89,.982) if side<0 else (.931,.947,.988)
    clip=node('Silk • temple knot',a.head,(-.152,.112,.054))
    rod('Silk • pin',clip,(-.199,0,.051),(.004,0,-.013),.008,.012,1,n=9)
    ball('Silk • blossom',clip,(-.158,0,.041),.037,1,n=12)
    # The performer rises into the shot with both heels tucked. The pelvis
    # slows on the way up and opens to the audience ahead of the shoulders.
    for f,x,z,yaw in [
          (3746,-.172,.059,66),(3751,-.111,.381,58),(3755,-.051,.507,51),
          (3758,-.039,.497,46),(3761,-.03,.425,37),(3764,-.065,.264,17),
          (3767,-.077,.115,4),(3769,-.114,.101,0),(3771,-.126,.144,-2),
          (3774,-.154,.157,-2),(3778,-.075,-.081,2),(3781,.067,-.35,6),
          (3784,.195,-.576,10),(3791,.498,-.865,14),(3797,.891,-1.178,16),
          (3804,1.397,-1.695,17),(3811,1.811,-2.517,17)]:
        key(a.root,sec(f),p=(x,-1.86,z),r=(0,0,yaw))
    # Anticipation opens the ribcage. The forward fold starts just after
    # the hand, then releases as the whole figure falls through the slit.
    for f,p,b,y in [(3749,17,2,12),(3755,14,8,11),(3759,7,5,11),
            (3762,2,4,10),(3764,-6,1,4),(3766,-9,1,-1),(3767,-6,1,0),
            (3768,-1,2,-3),(3769,6,4,-2),(3770,15,5,3),
            (3771,27,11,5),(3772,39,13,8),(3773,48,14,10),
            (3775,53,16,14),(3778,47,16,11),(3781,45,7,10),
            (3785,39,6,7),(3792,34,8,5)]:
        key(a.body,sec(f),r=(p,b,y))
    for f,h in [(3751,.982),(3759,1.01),(3765,1.034),(3767,1.039),
            (3769,1.026),(3771,1.006),(3774,.982),(3785,1.016)]:
        key(a.body,sec(f),p=(0,0,h))
    # A yielding lower spine keeps the waist anchored as the shoulders
    # travel towards the audience. Blend downward over the ribcage.
    from lightdance import sample
    bodice=next(o for o in a.body.children if o.name.startswith('Bodice'))
    for v in bodice.data.vertices:
        taper=1-.064*(1-ramp(v.co.z,.0,.142))
        v.co.xy*=taper
    bodice.shape_key_add(name='Rest spine')
    for f in range(3746,3796,2):
        shape=bodice.shape_key_add(name='Flex at %d'%f,from_mix=False)
        inv=sample_pose(a.body,f).to_matrix().transposed()
        pivot=Vector((0,0,1))-sample(a.body,f)
        for pt in shape.data:
            v=pt.co
            pt.co=v.lerp(inv@(v+pivot),1-ramp(v.z,.077,.333))
        for fs,w in [(f-2,0),(f,1),(f+2,0)]:
            shape.value=w
            shape.keyframe_insert('value',frame=fs)
    for curve in bodice.data.shape_keys.animation_data.action.fcurves:
        for point in curve.keyframe_points:point.interpolation='LINEAR'
    for f,p,b,y in [(3751,10,-4,-21),(3759,2,-3,-13),(3763,-4,-2,-9),
            (3766,-9,2,-2),(3768,-7,3,0),(3770,-1,2,-1),
            (3772,6,-4,-8),(3775,12,-3,-6),(3778,11,1,-4),
            (3781,6,0,3),(3785,-5,-5,4),(3791,3,-1,8)]:
        key(a.head,sec(f),r=(p,b,y))
    for f,pitch,bank,yaw in [(3750,30,14,2),(3759,29,10,-7),(3764,17,4,3),
            (3767,12,1,0),(3769,6,-11,-5),(3772,18,-27,-12),
            (3775,20,-35,-17),(3778,24,-27,-16),(3783,22,-6,-9),(3791,17,3,4)]:
        key(a.hair,sec(f),r=(pitch,bank,yaw))
    # Two unequal leg arcs keep a trailing knee above the pointed foot.
    # The lower leg changes direction later than the flexing thigh.
    legs=[(3748,-36,71,35,-43,78,36),(3756,-35,82,36,-39,81,32),
          (3760,-31,75,28,-42,84,32),(3764,-13,38,29,-39,88,33),
          (3767,-4,14,31,-33,78,34),(3769,-12,29,31,-36,78,35),
          (3772,-38,85,32,-42,89,29),(3776,-42,89,27,-42,88,31),
          (3782,-41,88,32,-39,89,34),(3792,-38,84,30,-37,84,34)]
    for i in (-1,1):
        for f,*r in legs:
            u,e,v=r[:3] if i<0 else r[3:]
            opening=ramp(f,3757,3763)*(1-ramp(f,3768,3776))
            cant=2.2*opening
            bank=(-4.83+cant) if i<0 else .19-9.7*opening+7.1*ramp(f,3772,3778)*(1-ramp(f,3782,3789))
            key(a.leg[i],sec(f),r=(u,bank,0),s=(.949,.966,.955))
            key(a.knee[i],sec(f),r=(e,0,0))
            key(a.foot[i],sec(f),r=(v,-3.2*opening,11*i),s=(.81,.86,.961))
    for f,rad,h,pitch,bank in [(3750,1.19,.872,-12,14),(3758,1.136,.815,-15,10),
            (3762,1.09,.781,-11,8),(3765,1.031,.801,-6,5),
            (3768,1.009,.886,-5,-5),(3771,.937,.97,-4,-2),
            (3775,.903,1.017,2,7),(3779,.9,.956,3,13),
            (3785,.946,.889,-3,9),(3792,1.061,.9,-6,1)]:
        key(a.skirt,sec(f),s=(rad,rad,h),r=(pitch,bank,1.43*(f-3764)))


def tail(a,c):
    # A radial brush of pointed locks trailing the pelvis. Its arc passes
    # through the depth axis as the knees descend, then rises into the gap
    # between the lower two leaves. The ends have their own slower arc.
    hinge=node('Wind • plume hinge',a.root,(0,.124,1.052))
    tip=node('Wind • plume tip',hinge,(.451,0,.047))
    tube('Plume • root',hinge,[(0,0,0),(.086,0,.008),(.24,0,.026),
             (.385,0,.041),(.474,0,.052),(.55,0,.069)],
             [.043,.069,.081,.092,.099,.057],c,n=24)
    tube('Plume • fan',tip,[(-.101,0,-.006),(0,0,0),(.124,0,.001),
             (.273,0,.012),(.411,0,.009),(.556,0,-.003),(.653,0,-.038)],
             [.055,.096,.119,.14,.126,.068,.002],c,n=23)
    for j in range(27):
        angle=j*2.399963
        y,z=cos(angle),sin(angle)
        L=.642+.082*sin(j*4.33)+.048*cos(j*2.44)
        points=[];radii=[]
        for k in range(13):
            t=k/12
            fan=.03+.082*sin(t*pi*.841)+.018*cos(j*4.19)*t+.052*t**4
            points.append((t*L,y*fan+.02*sin(t*pi*1.72+j)*t,
                      z*fan+.029*sin(t*pi)-.069*t*t))
            radii.append(.001+.038*(1-t)+.024*sin(pi*t)**1.08)
        tube('Plume • tuft',tip,points,radii,c,n=9)
    for f,az,el,bend,turn in [
          (3748,72,8,-6,-14),(3756,72,9,-3,-16),(3761,74,11,4,-13),
          (3764,76,9,3,-8),(3767,78,7,-1,2),(3769,83,13,-6,-4),
          (3772,89,17,-6,-10),(3776,92,22,3,-4),(3779,99,28,8,1),
          (3782,105,39,8,8),(3785,113,54,-3,9),(3789,131,61,-8,13),
          (3795,142,58,-4,8),(3802,147,52,6,3),(3811,134,51,9,-6)]:
        yaw=degrees(sample_pose(a.root,f).z)
        key(hinge,sec(f),r=(.51*(f-3770),-el,az-yaw))
        key(tip,sec(f),r=(1.3*(f-3770),bend,turn))


def breeze(a,streamer):
    # Stabilize the accessory against the head's changing pitch, then
    # carry its free end into the depth of the shot.
    from lightdance import rootpose
    airflow=[(3748,-2,-84,1.142,1.22),(3753,1,-83,1.186,1.25),
           (3759,8,-79,1.099,1.263),(3762,13,-75,.914,.932),
           (3764,23,-72,.315,.312),(3766,17,-67,.153,.155),
           (3769,9,-62,.119,.102),(3774,13,-57,.11,.121),
           (3781,16,-52,.11,.131),(3791,23,-47,.14,.147)]
    for f in range(3748,3793):
        pitch,yaw,along,drop=track(f,airflow)
        R=rootpose(a,f)[1]@sample_pose(a.head,f).to_matrix()
        wind=Euler(ang((pitch,0,yaw))).to_matrix()
        streamer.rotation_euler=(R.transposed()@wind).to_euler('XYZ',streamer.rotation_euler)
        streamer.keyframe_insert('rotation_euler',frame=f)
        key(streamer,sec(f),s=(.95*along,along,drop))


def palm_basis(u,bank=0):
    # -Z follows the extended fingers. Transport the knuckle axis across the
    # motion, avoiding a wrist flip at either the raised or the lowered pose.
    z=-u.normalized()
    guide=Vector((1,0,.227))
    y=z.cross(guide).normalized()
    x=y.cross(z)
    return Matrix((x,y,z)).transposed()@Matrix.Rotation(radians(bank),3,'Z')


def arms(a):
    from lightdance import ik,rootpose
    from lunar import grip
    # Right arm: sagittal phase, reach, lateral inclination, palm roll.
    # The near-vertical hold spans the rhythmic pickup. The front-facing
    # sweep traverses the most distance between 3769 and 3771.
    lift=[(3748,72,.465,.73,-27),(3754,58,.474,.72,-13),
          (3759,52,.509,.68,-9),(3761,46,.537,.574,-1),
          (3763,37,.568,.305,9),(3764,26,.584,.108,13),
          (3765,13,.618,.065,14),(3766,4,.625,-.034,11),
          (3767,6,.627,-.043,4),(3768,23,.629,-.071,0),
          (3769,58,.629,0,0),(3770,95,.627,0,-3),
          (3771,126,.626,.128,-9),(3772,143,.607,.205,-11),
          (3774,155,.586,.327,-13),(3777,148,.543,.419,-14),
          (3782,133,.484,.441,-11),(3792,119,.395,.473,2)]
    # The other sleeve follows a lower, open crescent and then floats up
    # on the reversal. Positions are relative to the moving shoulder.
    counter=[(3748,.582,.539,-.582,.903,-.049,.283),
          (3756,.658,.534,-.545,.921,-.053,.243),
          (3760,.431,.573,-.681,.861,-.245,.258),
          (3763,.171,.56,-.853,.573,-.488,.321),
          (3765,.108,.419,-.881,.682,-.544,-.309),
          (3767,.293,.519,-.68,.826,-.316,-.556),
          (3769,.562,.547,-.455,.736,-.252,-.566),
          (3770,.654,.659,-.253,.716,.161,-.439),
          (3771,.644,.718,.207,.718,.422,-.237),
          (3772,.581,.697,.481,.76,.602,.054),
          (3774,.412,.641,.711,.809,.691,.137),
          (3780,.348,.658,.648,.678,.747,.025),
          (3792,.113,.817,.322,.319,.872,.139)]
    for i in (-1,1):
        for f,g in [(3750,36),(3758,42),(3763,29),(3766,14),(3769,8),(3772,4),(3777,21),(3787,33)]:
            grip(a,i,sec(f),g,3)
        for k in range(3748*2,3792*2+1):
            f=k/2
            origin,R=rootpose(a,f)
            shoulder=origin+R@a.arm[i].location
            if i<0:
                angle,length,hx,roll=track(f,lift)
                theta=radians(angle)
                # At release the centre of the 3D hand and the upper end
                # of the light are collinear with the angled leaf seam.
                align=ramp(f,3765.6,3767.5)*(1-ramp(f,3772.8,3775.3))
                full=length+.072
                q=hx
                for iteration in range(5):
                    vz=cos(theta)*sqrt(max(.01,1-q*q))
                    z=shoulder.z+full*vz
                    target=(-.227*(z-1.306)-shoulder.x)/full
                    q=hx+(max(-.74,min(.74,target))-hx)*align
                mag=sqrt(1-q*q)
                u=Vector((q,-sin(theta)*mag,cos(theta)*mag))
                wrist=shoulder+length*u
                pole=(-1,-.45+.943*ramp(f,3761,3767),-.252)
                orient=palm_basis(u,roll)
            else:
                arcs=track(f,counter)
                upper=Vector(arcs[:3]).normalized()
                lower=Vector(arcs[3:]).normalized()
                wrist=shoulder+.33*upper+.30*lower
                pole=upper
                # The forearm leads the open hand. Its last two joints
                # relax just after the change of direction.
                orient=palm_basis(lower+Vector((.0,-.1,-.22)),-18)
            ik(a,i,f,wrist,pole,orient)
