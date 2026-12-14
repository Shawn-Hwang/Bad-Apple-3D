"""One horizontal pulse, one descending stroke. Author in the two adjoining
physical stages. All point constraints are baked in ordinary Blender channels.
"""
from stage import *
from inertia import track,ramp
from lunar_reisen import arc
from overlap import sample_pose

def sec(f):return (f-1.)/30

def sample(o,f):
    if o.animation_data is None:return o.location.copy()
    p=o.location.copy()
    for c in o.animation_data.action.fcurves:
        if c.data_path=='location':p[c.array_index]=c.evaluate(f)
    return p

def rootpose(a,f):
    waist=sample_pose(a.root,f).to_matrix()
    R=waist@sample_pose(a.body,f).to_matrix()
    return sample(a.root,f)+waist@sample(a.body,f),R

def ik(a,i,f,point,pole,orient,weight=1):
    from lunar import articulated
    origin,R=rootpose(a,f)
    chain=(a.arm[i],a.elbow[i],a.hand[i])
    prev=[sample_pose(o,f-.5) for o in chain]
    base=[sample_pose(o,f) for o in chain]
    for o,v in zip(chain,prev):o.rotation_euler=v
    inv=R.transposed()
    articulated(sec(f),*chain,inv@(point-origin),inv@Vector(pole),inv@orient)
    if weight<1:
        for o,q,v in zip(chain,base,prev):
            r=q.to_quaternion().slerp(o.rotation_euler.to_quaternion(),weight)
            o.rotation_euler=r.to_euler('XYZ',v)
            o.keyframe_insert('rotation_euler',frame=f)

def point(a,knuckles):
    # The lower half brakes at camera front. The rib cage carries on to
    # screen left. In the performer's frame +x is her left, -x her right.
    weight=[(123.55,0,0,1),(123.861,.003,0,.993),(124.047,.022,0,.978),
          (124.207,.077,.002,.95),(124.307,.104,.003,.949),
          (124.446,.091,.002,.949),(124.744,.089,.002,.948),
          (124.85,.099,.002,.935),(125.08,.001,0,.987)]
    arc(a.body,weight,True);arc(a.skirt,weight,True)
    for i in (-1,1):
        arc(a.leg[i],[(t,.103*i+x,y,z) for t,x,y,z in weight],True)
        arc(a.leg[i],[(123.52,-3,0,0),(123.84,19*i-6,0,0),(124.03,-9*i-9,2,0),
            (124.207,-5-2*i,4-5*i,0),(124.315,-6-2*i,9.3-9.3*i,0),
            (124.733,-4-2*i,9.3-9.3*i,0),(124.91,-12-4*i,3.9-4.1*i,0)])
        arc(a.knee[i],[(123.47,4,0,0),(123.72,27,0,0),(124.1,8+4*i,0,0),
            (124.32,9-4*i,0,0),(124.74,9-4*i,0,0),(124.93,16+6*i,0,0)])
    a.skirt.scale=(.816,.821,1.043)
    arc(a.skirt,[(123.58,0,0,0),(123.87,1,4,27),(124.17,2,-8,32),(124.31,2,-5,10),
        (124.51,2,-3,-7),(124.73,2,0,1)])
    # A small anticipation beside the temple, the elbow lines up, then
    # the index straightens. The free forearm trails the turn at the hip.
    poses=[(123.31,-8,-11,0,4,0),(123.452,-10,-42,1,7,3),
         (123.55,-14,-67,2,11,6),(123.64,-19,-106,8,5,-2),
         (123.79,-16,-111,1,13,-4),(123.87,-37,-109,6,10,-8),
         (123.931,-52,-91,10,12,-5),(124.031,-62,-91,17,11,-7),
         (124.086,-81,-64,18,11,-1),(124.132,-65,-83,-8,9,3),
         (124.175,-63,-84,-23,4,0),(124.205,-75,-57,-27,7,-4),
         (124.25,-88,-12,-21,1,4),(124.297,-96,-3,-22,0,2),
         (124.72,-97,-1,-23,0,1),(124.831,-94,-11,-23,0,3),
         (124.889,-77,-52,-18,4,8),(125.03,-55,-101,3,17,13)]
    arc(a.arm[-1],[(t,x,s,z) for t,x,e,z,s,w in poses])
    arc(a.elbow[-1],[(t,e,0,0) for t,x,e,z,s,w in poses])
    arc(a.hand[-1],[(t,w,0,-6) for t,x,e,z,s,w in poses])
    for j,o in enumerate(a.finger[-1]):
        arc(o,[(123.36,(j-2.5)*4,-18,0),(123.56,-12 if j==0 else 0,-33 if not j else -66,0),
          (123.73,0,-31 if not j else -68,0),(124.117,(-21 if j==0 else 0),-22 if j==0 else (-19 if j==1 else -65),0),
          (124.26,-60 if not j else (j-2)*2,0 if j<2 else -71,0),(124.73,-58 if not j else 0,-3 if j<2 else -69,0)])
    knuckles(a,-1,[(123.36,.13),(123.54,.77),(123.73,.96),(124.041,(.06,.29,.93,.98,.91)),(124.157,(.0,.0,.93,.98,.91)),
              (124.71,(0,0,.86,.97,.93))])
    for ob in a.elbow[-1].children_recursive:
        if ob.type=='MESH':ob.active_material=mat(1)
    idle=[(123.35,7,-11,12),(123.6,19,-18,12),(123.78,29,-23,9),(123.93,8,-58,4),
          (124.117,13,-47,7),(124.278,9,-15,6),(124.434,7,-12,8),
          (124.731,5,-12,7),(124.962,17,-32,11)]
    arc(a.arm[1],[(t,x,-bias,0) for t,x,e,bias in idle])
    arc(a.elbow[1],[(t,e,0,0) for t,x,e,bias in idle])
    for k in range(2*3716,2*3727):
        f=k*.5
        origin,R=rootpose(a,f)
        offset,z,side,pitch,az=track(f,[(3716,.14,1.539,-.114,-126,-260),
              (3718,.224,1.658,-.147,-172,-254),(3720,.431,1.721,-.165,-178,-229),
              (3722,.392,1.77,-.122,-181,-205),(3724,-.017,1.822,-.14,-184,-134),
              (3725,-.184,1.817,-.191,-172,-91),(3726,-.315,1.779,-.22,-165,-87),
              (3727,-.433,1.734,-.144,-138,-87)])
        p=R@Vector((0,side,0))
        wrist=Vector((offset,p.y-.28,z))
        pole=R@Vector((-.93,-.28,-.63))
        ik(a,-1,f,wrist,pole,Euler(ang((pitch,0,az))).to_matrix(),
                 ramp(f,3716,3719)*(1-ramp(f,3725,3727)))
    for k in range(2*3727,2*3747):
        f=k*.5
        origin,R=rootpose(a,f)
        shoulder=origin+R@a.arm[-1].location
        rise=track(f,[(3727,.181),(3729,.104),(3731,.051),(3735,.048),
                       (3739,.041),(3743,-.01),(3744,-.018),(3745,.036),(3747,.197)])[0]
        length=track(f,[(3727,.41),(3729,.619),(3731,.626),(3744,.628),(3747,.414)])[0]
        wrist=Vector((shoulder.x-length,shoulder.y-.02,1.429+rise))
        basis=Euler(ang((-90-min(23,rise*51),0,-90))).to_matrix()
        ik(a,-1,f,wrist,(0,.192,-1),basis,ramp(f,3726.85,3729)*(1-ramp(f,3744,3747)))
    # Tailored hip panel beneath the jacket. Its broader side encloses
    # the advancing thigh, even in oblique views during the turn.
    lathe('Blazer • tailored lining',a.skirt,[(-.161,.315,.194),(-.127,.331,.201),
          (-.088,.333,.201),(-.053,.324,.196),(-.011,.307,.185),(.034,.288,.182),
          (.059,.267,.177),(.085,.229,.172),(.109,.21,.16)],1,n=40)
    for o in a.skirt.children:
        if o.name.startswith('Petticoat'):o.scale=(.838,.823,.941)
    hip_clearance(a,3698,3756,2)
    # The formerly free side of the hair is blown out of the arc of the hand.
    for f,sz in [(3707,1),(3717,.967),(3729,.944),(3744,.944),(3752,1)]:
        key(a.head,sec(f),s=sz,p=(0.,0.,.815-(1-sz)*.914))
        key(a.hair,sec(f),s=(sz,sz,1+(1-sz)*.77))


def ray(a):
    # Emit exactly at the 3D fingertip. Continue in the direction of the
    # fingertip's world-space ray after release, independently of the recoil.
    scene=bpy.context.scene
    source=node('Index • point of light',a.finger[-1][1],(.011,0,-.094))
    # The departing pulse slips behind the second performer, preserving
    # its horizontal projection while leaving the whole body in front.
    yaw=-atan(.312)
    beam=node('Pulse • travelling head',r=(0,0,degrees(yaw)))
    rod('Light wave • horizontal',beam,(0,0,0),(-1,0,0),.019,.0187,1,n=18)
    ball('Light wave • source',beam,(0,0,0),(.009,.019,.019),1,n=16)
    node('Light wave • front',beam,(-1,0,0))
    for f,l in [(3741,.0001),(3742,.001),(3742.5,.04),(3743,.156),(3743.5,.312),(3744,.575)]:
        scene.frame_set(int(f),subframe=f%1)
        tip=source.matrix_world.translation.copy()
        beam.location=tip;beam.keyframe_insert('location',frame=f)
        beam.scale=(l/cos(yaw),1,1) if f>3741 else (.0001,)*3
        beam.keyframe_insert('scale',frame=f)
    for f,x,z,l,width in [(3745,tip.x-.067,1.438,.875,1),(3747,-.808,1.432,1.736,1),
            (3749,-.722,1.428,2.97,1),(3751,-.634,1.427,4.57,1),
            (3753,-.584,1.427,5.17,1),(3755,-.684,1.427,5.73,.408),
            (3757,-1.056,1.427,5.73,.0001)]:
        key(beam,sec(f),p=(x,tip.y,z),s=(l/cos(yaw),width,width))


def rounded_bob(a):
    # Several rows share a compact mass, with the tips curving back under
    # the jaw. The old attendant hair withdraws as Hina crosses her mark.
    from finish_mesh import turn
    cap=node('Kanako • short bob',a.head,(0,.004,.019))
    turn('Round nape',cap,[(-.266,.091,.092,0,.081),(-.219,.154,.124,0,.091),(-.179,.169,.133,0,.1),
         (-.117,.211,.172,0,.081),(-.048,.228,.187,0,.063),(.014,.216,.181,0,.049),
         (.073,.206,.171,0,.039),(.135,.174,.158,0,.027),(.172,.139,.127,0,.013),
         (.187,.068,.064,0,.023),(.191,.01,.009,0,.014)],0,48)
    groups=[node('Bob • '+s,cap) for s in ('lower layer','tips','upper layer')]
    for f,s in [(3948,.001),(3955,.053),(3959,.628),(3962,.987),(3976,1)]:
        key(cap,sec(f),s=(.872*s,.773*s,.831*s))
    r=random.Random(8711)
    for j in range(44):
        u=j/43*2-1
        phi=u*2.436
        edge=abs(u)
        # Shorter at the temples, with a few irregular tapered teeth.
        height=.304+.019*cos(u*2.7)+.024*sin(10*u)+r.uniform(-.026,.027)
        if j%4==2:height+=.023
        gust=r.uniform(-.017,.031)
        bend=r.uniform(-.179,.178)
        rows=[]
        for t,rad,wd in [(0,.094,.041),(.246,.165,.045),(.427,.18,.044),
                (.637,.206,.04),(.727,.216,.038),(.814,.218,.034),
                (.911,.211,.024),(.97,.204,.012),(1,.195,.00041)]:
            angle=phi+bend*t**1.88
            x=(rad+t**3*gust)*sin(angle)
            y=.019+.086*t+(.934*rad+.76*t**4*gust)*cos(angle)-.052*t**8
            z=.137-height*t
            rows.append((z,wd,wd*.932,x,y))
        turn('Bob • curved section',groups[j%3],rows[::-1],0,12)
        if j%2:
            x,y,z=rows[-3][3],rows[-3][4],rows[-3][0]
            outward=sin(phi)
            tube('Bob • needle',groups[1],[(x*.936,y*.936,z+.055),(x*.989,y,z),
                 (x+outward*.007,y+.006,z-.026),(x+outward*.008,y+.011,z-.048)],
                [.016,.017,.012,.00023],0,n=9)
    for side in (-1,1):
        for j in range(6):
            x=side*(.133+.009*j)
            y=-.17+.013*j
            z=-.137+.025*sin(2.32*j)
            tube('Bob • temple',groups[1],[(.77*x,y,.08),(.987*x,y-.008,.012),(x,y-.037,-.064),
                (x*1.014,y-.042,-.079),(x*1.05,y-.047,-.089),(x*1.04,y-.067,z)],
                [.031,.04,.036,.031,.016,.00027],0,n=14)
    for j in range(19):
        u=(j-9)/9
        phi=1.391*u
        x=.196*sin(phi);y=.131+.155*cos(phi)
        z=-.138-.023*sin(6.41*j)-r.uniform(.0,.048)
        tube('Bob • split tip',groups[1],[(x*.83,y-.059,-.037),(x*.923,y-.024,-.078),
           (x,y,-.105),(x*1.019,y+.018,z*.84),(x*1.051,y+.024,z-.012)],
           [.022,.023,.021,.013,.00026],0,n=11)
    # The short hair settles over the raised collar. The back row is
    # longer near the nape and ends in irregular, separated points.
    for j in range(15):
        u=(j-7)/7
        x=.141*u
        y=.17-.06*u*u
        h=.257-.029*u*u+.011*cos(3.77*j)
        tube('Bob • nape curl',groups[1],[(x*.761,y-.028,-.057),
            (x*.961,y+.043,-.134),(x*1.02,y+.037,-.169),
            (x*1.041,y+.026,-.196),(x*1.057,y+.016,-h+.019),
            (x*1.038,y+.007,-h)],[.044,.042,.036,.034,.023,.00021],0,n=13)
    for j in range(12):
        u=(j-5.5)/5.5
        x=.136*u
        y=.252-.057*u*u
        h=.209+.034*cos(2.21*j)
        flick=.037+.037*sin(5.24*j)
        tube('Bob • outward tip',groups[2],[(x*.71,y-.068,-.081),
            (x*.983,y-.007,-.124),(x,y+.023,-.141),
            (x*1.06,y+flick*.78,-h+.023),(x*1.13,y+flick,-h)],
            [.033,.036,.032,.021,.00012],0,n=13)
    # A low cluster, seen edge-on as a folded, round bud over the fringe.
    pos=node('Hairline • flower',cap,(-.073,-.222,.156),(-7,11,0))
    ball('Hairpin • bud',pos,(0,0,0),(.047,.041,.038),0,n=20)
    for j in range(5):
        petal=node('Sprig',pos,r=(72*j,0,4))
        ball('Hairpin • petal',petal,(-.018,0,.031),(.024,.024,.027),0,n=18)
    for j,g in enumerate(groups):
        for f,rx,ry in [(3959,-4,4),(3977,1,-3),(4002,0,1),(4021,-3,0),
                (4036,3,1),(4060,1,-2),(4077,7,-2),(4088,4,2),(4099,-5,2),
                (4112,-4,-1),(4139,-5,1),(4154,2,2),(4161,9,-4),(4176,1,-1),(4180,-1,1)]:
            key(g,sec(f+j-1),r=(rx*(1.09-.16*j),ry*.73,rx*.39))


def flight(a,c):
    """The performer springs from a compressed knee. A single arm continues
    above the head, arcs down and leaves a sloping strip of light behind."""
    from cast import flounce
    from overlap import follow_through
    import aerial
    aerial.pose(a)
    aerial.arms(a)
    # Folded sleeve and the free forearm counter the lead hand. A short
    # fan of fabric continues to move after the shoulder has decelerated.
    flounce('Silk • lead cuff',a.elbow[-1],[(-.299,.059,.064),(-.26,.067,.071),
         (-.113,.076,.069),(-.056,.073,.079),(.034,.063,.059)],c,10,.03,.004)
    flowing=flounce('Silk • wind sleeve',a.elbow[1],[(-.352,.079,.079,.009),
         (-.327,.099,.11,.019),(-.244,.113,.11,.036),(-.147,.104,.11,.031),
         (-.037,.087,.094,.012),(.036,.071,.07),(.063,.048,.041)],c,12,.038,.008)
    for f,q in [(3748,1),(3760,1.093),(3764,1.117),(3768,1.208),
          (3770,1.25),(3772,1.235),(3777,1.198),(3784,1.136),(3791,1.087)]:
        key(flowing,sec(f),s=(q,.73*q+.32,.806+.151*q))
    aerial.tail(a,c)
    # One broad swept hair ornament rather than a second sweeping arm.
    streamer=node('Airstream • knot',a.head,(.086,.037,.108))
    rows=[]
    for j in range(37):
        t=j/36
        rows.append((.079*sin(t*3.28),.912*t+.12*sin(pi*t),-.078*t-1.129*t**1.48))
    tube('Airstream • silk',streamer,rows,[.013+.045*sin(pi*j/36)**.8 for j in range(37)],c,n=18)
    aerial.breeze(a,streamer)
    # The waist binding overlaps the raised front edge of the skirt.
    belt=next(o for o in a.skirt.children if o.name.startswith('Belt'))
    # Keep the belt seated at the pelvis. The lower hem can catch air
    # without rolling the top edge into the forward fold of the torso.
    belt.parent=a.root
    belt.location=(0,0,1)
    underskirt=next(o for o in a.skirt.children if o.name.startswith('Dress •'))
    for v in underskirt.data.vertices:
        factor=ramp(v.co.z,.015,.105)
        v.co.z-=.031*factor
        v.co.xy*=1-.19*factor
    for v in belt.data.vertices:
        p=v.co
        room=1-ramp(p.z,.045,.121)
        p.z-=.05*room
        p.x*=1.037+.057*room
        p.y*=1.073+.046*room
    follow_through(a,124.91,126.31,.619)
    # The skirt opens like a bell at the leap. Air caught between the two
    # hems rounds the upper folds on the descent without closing the lower
    # opening around the dancer's calves.
    cloth=next(o for o in a.skirt.children if o.name.startswith('Balloon'))
    cloth.shape_key_add(name='Tailored')
    catch=cloth.shape_key_add(name='Captured air',from_mix=False)
    for pt in catch.data:
        p=pt.co
        h=-p.z
        # An ellipsoid at full pressure, tapering into the waistband.
        radius=.49*sqrt(max(.16,1-((h-.331)/.347)**2))+.055*ramp(h,.485,.602)
        nominal=track(h,[(-.028,.165),(.084,.237),(.157,.271),(.228,.302),
                     (.326,.352),(.401,.395),(.489,.421),(.555,.434),(.612,.429)])[0]
        p.xy*=1+(radius-nominal)*ramp(h,-.036,.106)/max(.06,p.xy.length)
        p.z-=.009*ramp(h,.521,.613)

    for f,q in [(3749,.856),(3757,.959),(3762,.72),(3765,.181),
                (3767,.514),(3768,.968),(3769,.979),(3771,1.),(3777,.906),(3784,.994)]:
        catch.value=q
        catch.keyframe_insert('value',frame=f)
    hip_clearance(a,3747,3795,2)
    # The film sees an open travelling stroke until the physical sheets
    # part behind it. Use the solved palm, including its arm-length limit.
    mark=node('Stroke • palm centre',a.hand[-1],(0,0,-.072))
    light=node('Stroke • illuminated trace')
    rod('Light wave • diagonal',light,(0,0,0),(0,0,-1),.021,.019,c,n=22)
    follow=node('Stroke • released light')
    rod('Light wave • afterflight',follow,(0,0,0),(0,0,-1),.019,.024,c,n=22)
    def beam(obj,f,from_,to_,radius):
        d=(to_-from_) if radius>.0001 else Vector((0,0,-.00001))
        obj.location=from_
        if d.length>.0001:
            obj.rotation_euler=Vector((0,0,-1)).rotation_difference(d).to_euler('XYZ',obj.rotation_euler)
        obj.scale=(radius,radius,max(.00001,d.length))
        for attr in ('location','rotation_euler','scale'):obj.keyframe_insert(attr,frame=f)
    sc=bpy.context.scene
    for k in range(3765*2,3778*2+1):
        f=k/2
        sc.frame_set(int(f),subframe=f%1)
        touch=mark.matrix_world.translation.copy()
        # Tilt slightly toward the audience in depth to leave room
        # for the head as the shoulder comes through under the arc.
        upper=Vector((-.227*(3.15-1.306),touch.y-(3.15-touch.z)*.372*ramp(f,3769,3771.5),3.15))
        # The upper segment never loses the palm. The lower segment
        # takes off from that same palm when it crosses the horizontal
        # band of light, independently of the soft release of the shoulder.
        width=(1.05+.817*ramp(f,3768,3770.8))*(1-ramp(f,3773.2,3777.8))
        width=max(.00003,width)
        beam(light,f,touch.lerp(upper,ramp(f,3767,3768)),touch,width)
        end=Vector((.227*1.76,touch.y+(touch.z+.454)*.372*ramp(f,3769,3771.5),-.454))
        release=ramp(f,3770.59,3771.29)
        beam(follow,f,touch,touch.lerp(end,release),max(.00003,width*release))
    # A second, narrower ray carries the release past the lower edge of
    # the skirt while the four fields open along the principal direction.
    echo=node('Stroke • recoil')
    rod('Light wave • echo',echo,(0,0,0),(.448,0,-1.43),.019,.016,1,n=16)
    for f,x,z,q,w in [(3770,.071,1.01,.01,.001),(3771,.116,.824,.36,.49),
          (3772,.138,.792,.67,.918),(3774,.135,.785,.83,1),(3776,.192,.69,.87,1),
          (3779,.223,.571,.82,.706),(3784,.248,.407,.27,.002)]:
        key(echo,sec(f),p=(x,-1.841,z),s=(w,w,q))



def hip_clearance(a,first,last,step=3):
    """Envelope the moving thighs with fabric in the local frame of the skirt.
    Each pleat travels outward only by the missing clearance. A rounded
    shoulder in the falloff spreads the change over neighbouring folds."""
    from numpy import clip,maximum
    import numpy as np
    def pose(obj,path,f):
        v=getattr(obj,path).copy()
        if obj.animation_data:
            for c in obj.animation_data.action.fcurves:
                if c.data_path==path:v[c.array_index]=c.evaluate(f)
        return np.asarray(v)
    def basis(obj,f):
        return np.asarray(sample_pose(obj,f).to_matrix())@np.diag(pose(obj,'scale',f))
    timeline=list(range(first,last+1,step))
    if timeline[-1]!=last:timeline.append(last)
    for o in a.skirt.children:
        if o.type!='MESH' or not o.name.startswith(('Dress','Petticoat','Balloon')):continue
        if not o.data.shape_keys:o.shape_key_add(name='Tailored')
        rest=np.empty(len(o.data.vertices)*3,dtype='f')
        o.data.vertices.foreach_get('co',rest)
        src=rest.reshape(-1,3)
        air=None
        if o.name.startswith('Balloon'):
            keys=o.data.shape_keys
            puff=keys.key_blocks['Captured air']
            inflated=rest.copy()
            puff.data.foreach_get('co',inflated)
            air=inflated.reshape(-1,3)-src
            envelope=keys.animation_data.action.fcurves.find(puff.path_from_id('value'))
        for idx,f in enumerate(timeline):
            pivot=pose(a.skirt,'location',f)
            cloak=basis(a.skirt,f)
            extra=air*envelope.evaluate(f) if air is not None else 0
            p=(src+extra)@cloak.T+pivot
            x=p[:,0]-pivot[0]
            y=p[:,1]-pivot[1]
            radius=np.hypot(x,y)
            nx=x/np.maximum(radius,.001)
            ny=y/np.maximum(radius,.001)
            clearance=radius.copy()
            for side in (-1,1):
                leg=a.leg[side]
                hip=pose(leg,'location',f)
                axis=-basis(leg,f)[:,2]
                t=(p[:,2]-hip[2])/min(-.18,axis[2])
                floor=clip(t,.0,.457)
                centre=hip[None,:]+axis[None,:]*floor[:,None]
                rx=centre[:,0]-pivot[0]; ry=centre[:,1]-pivot[1]
                # Circumscribed cross section of the thigh; the fabric
                # clears the full cross section through the bend.
                margin=(.117-.035*floor)*(1+.34*(1+axis[2]))
                lift=clip(1-(maximum(0,t-.46)+maximum(0,-t-.015))/.096,0,1)
                tangent=nx*ry-ny*rx
                shoulder=nx*rx+ny*ry
                if o.name.startswith('Balloon'):
                    # The dancer folds the leg toward the camera. A horizontal
                    # cut through that tilted thigh is an elongated ellipse.
                    # Its projected support is computed after eliminating
                    # the vertical limb coordinate in the local basis.
                    B=basis(leg,f)
                    M=B[:2,:2]-np.outer(B[:2,2],B[2,:2])/B[2,2]
                    ex=(nx*M[0,0]+ny*M[1,0])*(.125-.034*floor)
                    ey=(nx*M[0,1]+ny*M[1,1])*(.146-.039*floor)
                    margin=np.hypot(ex,ey)
                    lift=clip(1-(maximum(0,t-.488)+maximum(0,-t-.111))/.116,0,1)
                r=shoulder+margin-(tangent*tangent)/maximum(.07,2.1*margin)
                clearance=maximum(clearance,r*lift)
            d=clearance-radius
            spread=maximum(d,.72*(np.roll(d,1)+np.roll(d,-1))*.5)
            if air is not None:
                # Pressure from the bent knee travels along both grain
                # directions. Smooth only outward, preserving clearance.
                tension=spread.reshape((-1,17*8))
                height=-src[:,2].reshape(tension.shape).mean(axis=1)
                # Smooth across non-uniformly spaced rings in metres.
                # The upper edge under the sash has its own fit.
                gate=clip((height-.027)/.132,0,1)
                gate=gate**2*(3-2*gate)
                distance=height[:,None]-height[None,:]
                kernel=np.exp(-.5*(distance/.097)**2)
                signal=np.maximum.reduce([np.roll(tension,k,axis=1)
                                           for k in (-3,-2,-1,0,1,2,3)])
                broad=np.max(kernel[:,:,None]*signal[None,:,:]*gate[None,:,None],axis=1)
                broad=1.106*(np.roll(broad,-2,axis=1)+2*broad+np.roll(broad,2,axis=1))*.25
                spread=maximum(tension,broad*gate[:,None]).ravel()
            p[:,0]+=spread*nx;p[:,1]+=spread*ny
            old=np.asarray((p-pivot)@np.linalg.inv(cloak).T-extra,dtype='f',order='C')
            if d.max()<.0005:continue
            cover=o.shape_key_add(name='Ease at %d'%f,from_mix=False)
            cover.data.foreach_set('co',old.ravel())
            for at in timeline[max(0,idx-1):idx+2]:
                cover.value=1. if at==f else 0.
                cover.keyframe_insert('value',frame=at)
        if o.data.shape_keys.animation_data:
            for fc in o.data.shape_keys.animation_data.action.fcurves:
                if fc.data_path.startswith('key_blocks["Ease at'):
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
