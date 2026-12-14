"""A curled petal becomes the ferry in one continuous perspective shot.

The petal and the planked hull share a single closed mesh. The hinge of the
petal becomes the keel. A nested tumble opens into a one-way orbit, with the
crossing occurring high above the grove in its own black sky.
"""
import stage
from stage import *
from cast import actor,bow,flounce
from grove import angles,FAN_HEADING,YUY

LANE=(.499,-1.142,1.738)
UPPER_RIVER=52.


def t(f):
    return (f-1)/30


def lerp(a,b,x):
    return a+(b-a)*x


def smooth(x):
    x=min(1,max(0,x))
    return x*x*(3-2*x)


def boat_geometry(parent):
    """Loft a petal and a canopy ferry over the same material coordinates."""
    from scarlet import shell
    # Longitudinal stations. The prow curls up into an elevated stem.
    leaf=[[],[]]
    hull=[[],[]]
    for j in range(65):
        u=j/64
        p=u*2-1
        x=p*2.494
        # Reserve a broad transom, round the bilges, taper through the stem.
        w=.947-.404*p*p-.052*p**4-.403*max(p,0)**5
        rim=-.129+.371*p*p-.051*min(p,0)**4+.106*max(p,0)**5+.058*p
        floor=-.867+.152*p*p+.89*max(p,0)**4+.493*min(p,0)**6-.158*exp(-((p-.548)/.142)**2)-.078*exp(-((p+.39)/.16)**2)+.037*exp(-(p/.168)**2)
        top=[];base=[]
        face=[];back=[]
        for i in range(33):
            v=i/16-1
            r=abs(v)
            # Narrow bow, split heel and two lobes around the petal's sinus.
            lwidth=1.17*(max(.00003,sin(pi*(.21+.79*u)**1.06)))**.703
            a=x+.551*(1-u)**14*max(0,1-1.46*r)+.225*(1-u)**12*r**5
            b=lwidth*v+.069*sin(pi*u)
            c=.241*v*v+.29*(u-.69)**2+.098*sin(u*4.92)*v
            face.append((a,b,c+.03))
            back.append((a,b,c-.03))
            # Cockpit, rim, chines, flared prow and shallow longitudinal keel.
            rail=max(smooth((r-.882)/.105),smooth((abs(p)-.911)/.089))
            deck=lerp(-.141+.201*p**2+.04*p**6,rim,rail)
            deck+=.026*exp(-((r-.946)/.047)**2)
            chine=(.72*r*r+.28*r**8)
            bottom=lerp(floor,rim-.108,chine)-.037*exp(-(v/.09)**2)
            bow=max(p,0)**2.91
            hn=x-.019*bow*(1-smooth((r-.825)/.18))+.117*min(p,0)**4*(.44+.56*r*r)
            top.append((hn,w*v,deck))
            base.append((x-.732*bow*(1-r*r)+.371*min(p,0)**5*(1-r*r),w*v*.964,bottom))
        leaf[0].append(face);leaf[1].append(back)
        hull[0].append(top);hull[1].append(base)
    petal,faces=shell(*leaf)
    solid,_=shell(*hull)
    o=mesh('Petal • Ferry',parent,petal,faces)
    o.shape_key_add(name='01   Sakura')
    k=o.shape_key_add(name='02   Vessel')
    for point,co in zip(k.data,solid):point.co=co
    for f,q in [(2124,0),(2127,.08),(2131,.62),(2136,.966),(2141,1)]:
        k.value=q
        k.keyframe_insert('value',frame=f)
    o['material_correspondence']='The notch becomes the transom. The tip becomes the stem.'
    return o


def crossing(bank):
    """Create the complete voyage under the far-bank reference frame."""
    s=stage.scene
    coll=bpy.data.collections.new('05   River of souls')
    s.collection.children.link(coll)
    before=set(s.collection.objects)
    track=node('Current',bank)
    spin=node('Petal • spin',track)
    boat=node('Fold • heel',spin)
    boat_geometry(boat)
    # In the bud the ornaments and the passenger are folded inside the hull.
    stem=node('Stem • curl',boat,(2.297,0,.255))
    tube('Foam',stem,[(-.136,0,-.177),(-.011,0,-.014),(.104,0,.216),(.197,0,.342),(.224,0,.413),(.232,0,.44)],[.116,.118,.099,.091,.068,.009],n=18)
    for f,scl in [(2131,.001),(2136,.44),(2142,1)]:key(stem,t(f),s=scl)
    reveal=node('Passenger',boat,(.841,0,-.117))
    for f,scl in [(2132,.001),(2136,.16),(2141,.796)]:key(reveal,t(f),s=scl)
    edge=passenger(reveal,boat)
    blossom(track,spin,boat)
    navigation(track,spin,boat,edge)
    for item in list(s.collection.objects):
        if item not in before:
            coll.objects.link(item)
            s.collection.objects.unlink(item)


def blossom(track,spin,boat):
    # frame, 3D drift, half-length, axial roll, cup tilt
    for f,x,y,z,size,w,tilt in [
        (1951,.536,1.7,1.813,.01,-150,-13),
        (1991,.492,1.41,1.724,.018,-243,24),
        (2023,.64,.713,1.748,.022,-418,101),
        (2036,.615,.32,1.756,.02,-557,143),
        (2049,.667,.14,1.736,.023,-719,40),
        (2067,.626,-.11,1.721,.026,-815,-43),
        (2075,.655,-.2,1.701,.029,-866,-114),
        (2082,.628,-.3,1.727,.031,-1002,-200),
        (2087,.577,-.411,1.756,.031,-1016,-304),
        (2097,.468,-.585,1.753,.033,-1023,-422),
        (2103,.412,-.721,1.741,.037,-1038,-476),
        (2106,.429,-.796,1.76,.034,-1043,-511),
        (2109,.451,-.849,1.772,.039,-1013,-451),
        (2113,.489,-.918,1.763,.051,-1018,-414),
        (2117,.512,-.989,1.742,.049,-1022,-448),
        (2120,.505,-1.036,1.74,.051,-1030,-399),
        (2122,.499,-1.08,1.734,.053,-1054,-368),
        (2125,*LANE,.0556,-1080,-360)]:
        key(track,t(f),p=(x,y,z),s=size/2.494)
        key(spin,t(f),r=(0,w+1080,0))
        key(boat,t(f),r=(tilt+270,0,0))


def navigation(track,spin,boat,edge):
    # Camera, rise and object scale are sampled on the same timebase during
    # the rapid change in scale, so the hull stays on its mark between keys.
    camera=stage.camera; pivot=stage.pivot
    base=Vector(YUY)
    heading=Matrix.Rotation(radians(FAN_HEADING),3,'Z')
    def pose(f,aim,d,fh,yaw,up,roll,offset=0,linear=False):
        u=t(f)
        key(pivot,u,p=base+heading@Vector(aim),r=(up,0,FAN_HEADING+yaw),linear=linear)
        key(camera,u,p=(offset,-d,0),r=(90,-roll,0),linear=linear)
        camera.data.lens=27*d/fh
        keys(camera.data,'lens',u,linear)
    # Small swelling petal near her shoulder, then a life-sized vessel.
    for f in range(2126,2145):
        q=(f-2125)/19
        u=smooth(q)
        scale=lerp(.0556/2.494,1,u)
        d=scale*lerp(2.168/(.0556/2.494),34,u)
        altitude=lerp(LANE[2],UPPER_RIVER,u)
        ht=12.65-4.95*(1-(1-q)**1.49)
        key(track,t(f),p=(LANE[0],LANE[1],altitude),s=scale,linear=True)
        # Aim is still travelling from Yuyuko's plane to the petal.
        # Compute the field at the moving aim plane, not at a fixed depth.
        boom=d-LANE[1]*(1-u)
        pose(f,(u*LANE[0],u*LANE[1],altitude-.112*scale*u),boom,scale*ht*boom/d,0,0,0,.504*(1-u),True)
    # The carrier opens from a tilted leaf to a level boat. The camera takes
    # over the turn before the full figure becomes visible.
    for f,angle,heel in [(2128,-26,-90),(2134,-81,-91),(2138,-114,-98),(2144,-149,-122),(2149,-172,-161),(2153,-180,-180)]:
        key(spin,t(f),r=(0,angle,0))
        key(boat,t(f),r=(heel,0,0))
    # frame, lateral and vertical aim in vessel space, FoV height, orbital
    # azimuth on the river, elevation of the line of sight, horizon roll.
    for f,x,z,h,yaw,up,roll in [
        (2146,0,-.137,7.48,0,10,3),
        (2149,0,-.097,7.01,0,30,6),
        (2153,0,-.083,6.79,2,43,0),
        (2158,0,.057,6.51,19,34,-5),
        (2163,0,.114,6.28,43,23,-8),
        (2169,0,.252,5.763,75,16,-3),
        (2173,0,.312,5.21,90,13,-1),
        (2179,.035,.297,5.23,115,6,-11),
        (2186,.101,.323,5.179,131,5,-7),
        (2192,.122,.276,4.79,143,5,-6),
        (2199,.216,.236,4.13,155,5,-4),
        (2205,.391,-.078,3.207,164,3,-4),
        (2212,.633,-.116,2.29,169,2,-4),
        (2221,.752,-.217,1.732,175,1,-2),
        (2231,.802,-.164,1.46,178,1,-3),
        (2240,.815,.214,1.484,180,0,-2),
        (2253,.808,.873,1.437,180,0,0),
        (2263,.806,1.043,1.383,180,0,0),
        (2278,.788,1.051,1.385,180,0,0),
        (2295,.743,1.06,1.355,180,0,0),
        (2304,.697,1.117,1.273,180,0,0),
        (2312,.595,1.151,1.115,180,0,0),
        (2318,.399,1.193,.937,180,0,0),
        (2324,.239,1.175,.737,180,0,-3)]:
        pose(f,(LANE[0]-x,LANE[1],UPPER_RIVER+z),34*min(1,(h/2.25)**.78),h,yaw,up,roll)
    # Match the field division in the next shot by approaching a facet along
    # its true tangent. Use only the physical edge, even at the last frame.
    a,b=edge
    center=(a+b)*.5
    roll=degrees(atan2(b.x-a.x,a.z-b.z))
    # A Bezier on world-space camera position alone decelerates, then
    # races the horizon when the field of view contracts. Sample one
    # joint curve for scale, tangent and normal offset along the last edge.
    from inertia import track as edge_timing
    end=[(2335,.411,.296,roll*.82),(2341,.284,.358,roll*.91),
         (2344,.218,.413,roll*.939),(2347,.152,.466,roll*.973),
         (2349,.081,.489,roll*.994),(2351,.036,.499,roll*.999),
         (2352,.023,.5,roll),(2355,.020,.5,roll)]
    for f,h,frac,angle in [
            (2330,.518,.284,roll*.68),(2335,.411,.296,roll*.82),(2341,.284,.358,roll*.91),
            *((f,*edge_timing(f,end)) for f in range(2342,2352)),
            *((f,edge_height(f),.5,roll) for f in range(2352,2356))]:
        d=13.2*(h/.518)**.72
        offset=(.5-frac)*h*4/3
        k=center+Vector((cos(radians(angle)),0,sin(radians(angle))))*offset
        pose(f,(LANE[0]-k.x,LANE[1],UPPER_RIVER+k.z),d,h,180,0,angle)
    for f,b,g in [(2126,.56,.044),(2140,.91,.055),(2153,.52,.037),(2188,.32,.044),(2213,.37,.024),(2252,.11,.016),(2313,.16,.027),(2348,0,0)]:fx(t(f),b,g)


def passenger(reveal,boat):
    from scarlet import close,handpose,shell
    from overlap import follow_through
    a=actor('Komachi',hair=.393,skirt=.777)
    a.skirt.scale=(1.125,1.116,1.011)
    for part in a.hair.children:
        part.scale.x*=1.033
        part.scale.z*=.91
    for j in range(15):
        u=(j-7)/7
        tube('Ribbon in wind',a.hair,[(u*.15,.102,.034),(u*.165,.185,.053),(u*.178,.244,.009),(u*.19,.272,-.105),(u*.172,.3,-.143+.042*sin(j)),(u*.198,.343,-.194+.043*cos(7*j))],[.05,.046,.036,.026,.019,.001])
    for o in a.skirt.children:
        if o.name.startswith(('Dress','Petticoat')):
            for v in o.data.vertices:
                fall=max(0,-v.co.z/.69)
                v.co.y+=.186*fall**2+.095*fall**3*cos(6*v.co.y)+.028*sin(v.co.x*45)*fall**5
                v.co.z+=.023*fall*fall*sin(48*atan2(v.co.x,v.co.y))
    a.root.parent=reveal
    angles(a.root,(71,0,0,104),(73,0,0,101),(74,0,0,92),(75.7,0,0,104),(76.58,0,0,99))
    angles(a.body,(71,-1,1,0),(73.18,-3,3,0),(74.1,-1,2,0),(75.78,-3,0,-8),(76.4,0,4,-6),(77.48,2,2,-4))
    angles(a.head,(72.3,12,0,-18),(73.48,6,-2,-6),(74.93,12,-6,-11),(75.74,9,0,1),(76.32,-6,0,-13),(76.81,-11,0,0),(77.38,-2,0,0))
    angles(a.hair,(71,19,11,-9),(73,10,-8,0),(74.2,24,2,2),(75.2,4,-2,0),(76.37,17,-8,0),(76.72,29,6,0),(77.03,23,-4,0),(77.8,14,1,0))
    angles(a.skirt,(71.5,12,5,0),(72.8,21,-8,0),(73.31,9,-1,0),(74.04,9,1,-4),(74.44,1,4,-9),(74.88,11,6,-12),(75.59,9,5,-13),(76.51,24,-4,0),(77.46,12,0,9))
    handpose(a,1,71,-42,97,5,12,8,13)
    handpose(a,-1,71,26,77)
    close(a,-1,71,.84)
    # A calligraphic sweep of light, with a quivering taper.
    moon=node('Silver arc',reveal)
    rod('Line of light',moon,(-.05,0,0),(2.31,0,0),.019,.031)
    tube('Finial',moon,[(-.076,0,0),(.01,0,0),(.174,0,0),(.232,0,0)],[.018,.049,.054,.021])
    verts,faces,center,roll=moon_edge()
    ribbon=mesh('Crescent',moon,verts,faces)
    ribbon.rotation_euler.x=0
    ribbon.rotation_euler.y=radians(-17)
    for f,w,phi in [(2131,15,0),(2155,16,-5),(2176,19,-4),(2186,19,12),(2201,17,8),(2228,17,3),(2254,18,0),(2276,16,0),(2295,13,0),(2311,12,0),(2342,11,0),(2355,11,0)]:
        from inertia import track as spline
        offset=spline(f,[(2131,-.373),(2176,-.376),(2186,-.557),(2201,-.553),
                  (2228,-.467),(2254,-.451),(2276,-.484),(2295,-.437),
                  (2311,-.441),(2342,-.205)])[0]
        key(moon,t(f),p=(-.985,offset,1.909),r=(0,w,phi))
    key(moon,t(2321),p=(-.985,-.446,1.909))
    # Keep palm and finger placement attached to the moving silver streak.
    wrist=a.hand[-1]
    for finger in a.finger[-1][1:]:
        finger.scale=(1.41,1.32,1.28)
        finger.location.z-=.024
        finger.location.y*=1.19
    wrist.rotation_mode='QUATERNION'
    for f in range(2139,2356,2):
        bpy.context.scene.frame_set(f)
        local=a.body.matrix_world.inverted()@moon.matrix_world
        d=local@Vector((1.603,.016,-.088))-a.arm[-1].location
        az=atan2(d.x,-d.y)
        u=atan2(hypot(d.x,d.y),-d.z)
        k=acos(max(-.99,min(.997,(d.length_squared-.33**2-.30**2)/(.198))))
        u-=atan2(.30*sin(k),.33+.30*cos(k))
        handpose(a,-1,t(f),degrees(u),degrees(k),0,0,0,degrees(az))
        elbow=Euler((-u,0,az)).to_matrix()@Matrix.Rotation(-k,3,'X')
        orientation=local.to_3x3().normalized()@Matrix(((0,1,0),(1,0,0),(0,0,-1)))
        wrist.rotation_quaternion=(elbow.inverted()@orientation).to_quaternion()
        wrist.keyframe_insert('rotation_quaternion',frame=f)
    close(a,-1,71,.814)
    follow_through(a,71.25,78.4,.72)
    from grove_live import breeze
    breeze(a)
    base=Vector((.841,0,-.117))
    contact=Matrix.Rotation(radians(-6),3,'Y')
    # The material points at the centre of the facet stay on the lens axis.
    span=Vector((sin(radians(roll)),0,-cos(radians(roll))))*.015
    return [base+.796*(Vector((-.985,-.205,1.909))+contact@p) for p in (center-span,center+span)]


def moon_edge():
    """Shared geometry of the crescent and the incoming lunar partition.
    The centre of its grazing facet and in-plane roll specify the match.
    """
    from scarlet import shell
    la,lb=[],[]
    profile=[(0,.092,.105),(.14,.055,.118),(.325,.004,.125),(.525,-.022,.125),(.775,-.009,.119),(.975,.033,.106),(1.162,.117,.089),(1.337,.086,.054),(1.475,.103,.041),(1.585,.166,.022),(1.656,.284,.002)]
    for k,(z0,x0,w0) in enumerate(profile):
        for j in range(8 if k<len(profile)-1 else 1):
            u=j/8
            def cat(axis):
                a0,b,c,d=[profile[max(0,min(len(profile)-1,k+l))][axis] for l in (-1,0,1,2)]
                return .5*((2*b)+(-a0+c)*u+(2*a0-5*b+4*c-d)*u*u+(-a0+3*b-3*c+d)*u**3)
            x,z,r=cat(1),-cat(0),cat(2)
            la.append([(x-b*r,-.029*(1-b*b*.88),z) for b in (-1,-.5,0,.5,1)])
            lb.append([(x-b*r,.029*(1-b*b*.88),z) for b in (-1,-.5,0,.5,1)])
    a,b=[Vector(la[k][-1]) for k in (25,26)]
    center=(a+b)*.5
    roll=degrees(atan2(b.x-a.x,a.z-b.z))
    return (*shell(la,lb),center,roll)


def edge_height(f):
    return {2352:.023,2353:.022,2354:.021,2355:.020}.get(f,.020)


def edge_pose(f):
    """Pose under an orthographic camera looking along Y, unit gate height."""
    _,_,center,roll=moon_edge()
    scale=.796/edge_height(f)
    return (Matrix.Rotation(radians(roll),3,'Y')@(-center*scale),(0,roll,0),scale)
