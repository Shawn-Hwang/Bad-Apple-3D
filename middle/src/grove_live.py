"""V6. All trajectories live in the metre and second stage.
Offsets for fabric and hair are relative to their structures' own rest poses.
"""
from stage import *
from inertia import track,ramp
from overlap import sample_pose

def sec(f):return (f-1)/30


def lantern():
    # A pulse compresses the luminous head onto the downbeat. Each successive
    # section of its tail has less weight, more curl and a longer delay.
    g=node('Phantom')
    lamp=ball('Lantern',g,(0,0,0),(.165,.158,.165),n=48)
    span=30*60/138
    for f,x,y,z in [
        (1754,1.15,.17,2.45),(1762,.77,.02,2.33),(1769,.468,-.12,2.28),
        (1772,.228,-.21,2.203),(1777,.052,-.166,2.36),(1784,-.134,-.035,2.64),
        (1789,-.123,.028,2.486),(1794,-.034,.061,2.622),(1800,.207,.03,2.30),
        (1806,.642,-.104,2.364),(1813,1.035,-.149,2.123),(1820,.922,-.124,2.236),
        (1826,.797,-.031,2.105),(1833,.626,.091,2.37),(1839,.476,.147,2.238),
        (1846,.424,.138,2.336),(1852,.467,.1,2.235),(1860,.579,.033,2.365),
        (1866,.613,-.013,2.273),(1872,.695,-.018,2.4),(1880,.997,-.132,2.294),
        (1884,1.001,.198,2.329),(1891,.219,.711,1.896),(1898,-.145,.711,1.929),
        (1906,-.496,.711,1.512),(1921,-.117,.711,1.934)]:
        key(g,sec(f),p=(x,y,z))
    for f in range(1762,1892,2):
        b=.03*cos(tau*(f-1773)/span)
        key(lamp,sec(f),s=(.165*(1+b),.156,.166*(1-b)))
    # Angles: azimuth into depth, descending pitch, bend at the free tip.
    # The gliding turn takes place in depth instead of flipping a 2D tail.
    flow=[(1758,167,23,-48,.995),(1768,185,36,-68,1.06),(1773,155,51,-105,1),
          (1777,33,33,-58,.91),(1782,-5,39,-9,1.22),(1791,8,27,6,1.31),
          (1798,24,37,-13,1.06),(1800,40,32,-11,.995),(1804,159,8,-57,.98),
          (1811,196,-16,-27,1.04),(1814,179,9,-48,1.01),(1820,166,5,-37,.95),
          (1825,161,-19,23,1.07),(1828,143,-18,4,.99),(1831,15,14,19,1.02),
          (1838,-7,32,-12,.95),(1845,-32,36,17,.91),(1854,-8,18,12,.99),
          (1864,18,32,-4,.99),(1881,-8,33,-21,1),(1892,-116,28,-6,.83),(1908,-76,21,23,.83)]
    n=18
    def volume(f):
        p=Vector((0,0,0))
        V=[]
        for k in range(36):
            u=k/35
            yaw,descent,curl,length=track(f-2.58*u,flow)
            phi=radians(yaw+8*sin(f*.18-u*6)*u)
            angle=radians(descent+curl*1.39*u**1.49+11.5*sin(7.8*u-.5*f+.8)*u**.91)
            uvec=Vector((-sin(phi),cos(phi),0))
            vvec=Vector((cos(phi)*sin(angle),sin(phi)*sin(angle),cos(angle)))
            aim=uvec.cross(vvec)
            if k:p+=aim*(.692*length/35)
            r=.141*(1-u)**3.23+.036*(sin(pi*(u**1.42))**.62)+.00045
            V.extend(tuple(p+r*(uvec*cos(tau*j/n)+vvec*sin(tau*j/n))) for j in range(n))
        return V
    w=bridge('Phantom • delayed curl',g,volume(1760),n,None)
    w.shape_key_add(name='Rest')
    for f in range(1760,1911,2):
        bend=w.shape_key_add(name='Wind at %d'%f,from_mix=False)
        for v,p in zip(bend.data,volume(f)):v.co=p
        for at,q in [(f-2,0),(f,1),(f+2,0)]:
            bend.value=q;bend.keyframe_insert('value',frame=at)
    for c in w.data.shape_keys.animation_data.action.fcurves:
        for k in c.keyframe_points:k.interpolation='LINEAR'
    return g


def stance(a):
    from lunar import articulated
    # Place the turning figure on a slightly higher bank than the distant one.
    # The front heel pivots first, then the weight transfers to the fixed foot.
    for f,x,y,z,s in [(1741,0,0,0,1),(1756,-.217,0,.108,.952),(1761,-.238,0,.116,.945),(1775,-.108,.01,.087,.922),
                       (1787,-.097,.002,.023,.916),(1794,-.055,-.016,.046,.91),
                       (1802,-.089,-.018,.175,.881),(1810,-.095,0,.212,.88),
                       (1817,-.081,0,.186,.88),(1826,-.037,-.012,.193,.88),
                       (1833,-.022,-.005,.171,.88),(1841,-.022,-.014,.197,.88),
                       (1848,-.018,-.006,.191,.88),(1854,.009,0,.196,.88),
                       (1874,.042,.01,.17,.892),(1893,.0,.0,.064,.957),(1918,.0,0,.064,.957)]:
        key(a.root,sec(f),p=(x,y,z),s=(s*(1-.036*ramp(f,1750,1776)),s,s))
    a.skirt.scale=(1.017,1.025,.934)
    # The two ankle trajectories are in fixed world coordinates, independent
    # from the hip's azimuth. Both bend through the same leg solver.
    feet={1:[(1741,-.19,-.235,.0,-94),(1773,-.321,-.119,.0,-125),(1787,-.381,-.119,.0,-131),
             (1799,-.368,-.084,.0,-143),(1802,-.352,-.064,.064,-156),(1807,-.269,-.035,0,-164),
             (1844,-.269,-.035,0,-177),(1853,-.203,.024,0,-191),(1870,-.199,.032,.0,-190),
             (1882,-.055,.16,.0,-245),(1888,.012,.18,.08,-286),(1895,.184,.054,0,-318)],
          -1:[(1741,.14,.119,.0,-102),(1773,.096,.169,0,-143),(1787,.083,.125,0,-148),
              (1793,.106,.108,.045,-169),(1799,.158,.072,0,-183),(1810,.145,.024,0,-194),
              (1818,.145,.024,.019,-203),(1822,.148,-.017,0,-208),(1849,.148,-.017,0,-222),
              (1861,.169,-.072,0,-228),(1876,.169,-.072,0,-239),(1886,.065,-.162,0,-277),
              (1895,-.164,-.044,0,-324)]}
    for i in feet:
        a.leg[i].animation_data_clear()
    def value(f,path):
        v=Vector((0,0,0))
        for c in a.root.animation_data.action.fcurves:
            if c.data_path==path:v[c.array_index]=c.evaluate(f)
        return v
    for f in range(1741,1907):
        pelvis=value(f,'location')
        R=sample_pose(a.root,f).to_matrix().transposed()
        S=Matrix.Diagonal(value(f,'scale')).inverted()
        floor=track(f,[(1741,.0),(1771,.091),(1787,.035),(1799,.181),(1810,.212),
                       (1848,.212),(1875,.19),(1893,.078)])[0]
        for i,marks in feet.items():
            x,y,h,yaw=track(f,marks)
            ankle=S@R@(Vector((x,y,floor+.078+h))-pelvis)
            foot=R@Matrix.Rotation(radians(yaw),3,'Z')@Matrix.Rotation(2.5*h,3,'X')
            articulated(sec(f),a.leg[i],a.knee[i],a.foot[i],ankle,(.116*i,-1,0),foot,True)


def handfan(a,g):
    # Two musical pulses per cycle. The thumb and the far rim have different
    # travel. Rotate around the rivet, locked to the hand in three dimensions.
    start=1975
    period=30*60*2/138
    # Shoulder target and palm direction are solved together. The outer
    # sleeve is allowed to follow while the hinge remains inside the grip.
    from lunar import articulated
    def curve_value(ob,prop,f):
        v=getattr(ob,prop).copy()
        for c in ob.animation_data.action.fcurves:
            if c.data_path==prop:v[c.array_index]=c.evaluate(f)
        return v
    side=-1
    chain=[a.arm[side],a.elbow[side],a.hand[side]]
    original=[[sample_pose(o,f) for o in chain] for f in range(start,2117)]
    for f in range(start,2117):
        phase=tau*(f-1992.1)/(period*.5)
        hand=ramp(f,1975,1984)
        take=ramp(f,2090,2097)
        turn=ramp(f,2010,2028)
        throw=hand*(.5+.5*cos(phase))**1.17
        amber=15*hand+36*throw+64*take
        bank=-6+turn*21+4*sin(phase-.92)*hand-31*take
        key(g,sec(f),s=1+.091*hand,r=(amber,bank,4*hand*sin(phase+.4)))
        R=sample_pose(a.root,f).to_matrix()
        top=R@sample_pose(a.body,f).to_matrix()
        waist=R@curve_value(a.body,'location',f)
        # Wrist turns from the forearm, with thumb roll on the return.
        rotation=Euler(ang((amber*.57,bank*.6-13,9-6*cos(phase-.6)))).to_matrix()
        grip=Vector((.471-.115*turn+.43*waist.x+.009*cos(phase),
                    .152-.338*turn,.921+.031*turn-.025*throw+.013*cos(phase+.564)-take*.107))
        wrist=grip-rotation@Vector((.014,0,-.067))
        goal=top.transposed()@(wrist-waist)
        pole=top.transposed()@Vector((-.3,-.19-.21*turn,-1))
        for o in chain:o.rotation_euler=sample_pose(o,f-1)
        articulated(sec(f),*chain,goal,pole,top.transposed()@rotation)
        first=original[f-start]
        for j,o in enumerate(chain):
            prev=sample_pose(o,f-1)
            q=first[j].to_quaternion().slerp(o.rotation_euler.to_quaternion(),hand)
            o.rotation_euler=q.to_euler('XYZ',prev)
            o.keyframe_insert('rotation_euler',frame=f)
    # The nape moves last on the return. A shallow bell swings in a second plane.
    drape=node('Hair • pendulum',a.hair)
    for o in list(a.hair.children):
        if o.name.startswith(('Nape •','Back •','Layered tress')):o.parent=drape
    for i in (-1,1):
        for j in range(6):
            x=(.146+.006*j)*i
            y=.007-.013*j
            extension=.244+.032*sin(j*2.18+.5*i)+.019*i
            tube('Hair • temple point',drape,[(x,y,.024),(1.08*x,y-.006,-.066),
                 (1.103*x,y,-.129),(1.164*x,y+.005,-.79*extension),
                 (1.189*x,y-.01,-.94*extension),(1.284*x,y-.037,-extension)],
                 [.031,.034,.031,.028,.019,.00023],n=14)
    # A pair of heavier silk curls sits low in the back of the cap.
    tail=node('Back lock • hinge',drape,(0,.141,.054))
    for i in (-1,1):
        for j in range(6):
            x=(.052+j*.009)*i
            y=.003*j
            h=.427+.012*sin(1.7*j)+.012*i
            tube('Back lock • roll',tail,[(x,y,0),(x,y+.019,-.128),
                 (.89*x,y+.018,-.211),(.81*x,y+.027,-.277),
                 (.79*x,y+.049,-h+.063),(.793*x,y+.066,-h+.04),
                 (.787*x,y+.088,-h+.026),(.766*x,y+.092,-h+.006),
                 (.695*x,y+.073,-h-.017)],
                 [.033,.03,.028,.023,.019,.019,.018,.016,.00045],n=12)
    # Broad collar, padded shoulder and the soft fold on the outer sleeve.
    fl=__import__('cast').flounce
    fl('Folded high collar',a.body,[(.515,.208,.171),(.551,.224,.18),(.59,.189,.156),(.61,.133,.129)],None,13,.021,.005)
    fl('Silk mantle',a.body,[(.273,.234,.18),(.383,.248,.192),
            (.47,.286,.223),(.511,.287,.211),(.537,.252,.19),(.591,.096,.088)],None,12,.024,.005)
    for i in (-1,1):
        fl('Costume • shoulder fold',a.arm[i],[(-.37,.117,.134),(-.306,.123,.146),
            (-.124,.112,.137),(-.083,.12,.147),(-.062,.118,.142),(-.009,.117,.134),
            (.036,.085,.102),(.049,.059,.062)],None,12,.034,.009)
    # Keep the roots tucked under the padded hat even at maximum lean.
    a.hat.scale=(1.024,1.03,1.)
    for o in a.head.children_recursive:
        if o.type!='MESH' or not o.name.startswith(('Back • volume','Layered tress','Bangs',
              'Front curl','Bell • contour','Kiss curl','Hair • temple point','Back lock • roll')):continue
        extra=.047 if o.parent.name.startswith('Nape') else .054 if o.parent==tail else 0
        for pt in o.data.vertices:
            z=pt.co.z+extra
            u=ramp(z,-.092,.023)
            pt.co.x*=1-.231*u
            pt.co.y*=1-.273*u
    for f in range(1876,2117):
        swing=tau*(f-1931.1)/(period*2)
        face=ramp(f,2004,2035)
        bias=ramp(f,1893,1911)*(1-.55*ramp(f,2090,2105))
        key(tail,sec(f),r=(10.4+16.3*sin(swing-.87)+5.7*cos(2*swing-2.6),
                  6.1*cos(swing-.4),2.7*cos(2*swing)))
        key(drape,sec(f),r=(bias*(1+face*(13.1*sin(swing-.2))+7.7*cos(2*swing-1.44)),
                  bias*((1-face)*10.46*sin(swing+.38)+3.9*sin(swing*4-.4)),3.34*sin(2*swing+1.2)))


def wave(o,label,field,drive,a=2144,b=2338):
    """Two quadrature displacement fields implement a travelling wave in
    material space. Every exposed shape has zero displacement at its root."""
    if not o.data.shape_keys:o.shape_key_add(name='Pinned rest')
    for j in range(2):
        k=o.shape_key_add(name=label+(' • cosine' if j else ' • sine'),from_mix=False)
        k.slider_min=-1.3;k.slider_max=1.3
        for v in k.data:
            delta,phase=field(v.co)
            v.co+=Vector(delta)*sin(phase+pi*.5*j)
        for f in range(a,b+1,2):
            amount,phase=drive(f)
            k.value=amount*cos(phase-pi*.5*j)
            k.keyframe_insert('value',frame=f)


def breeze(a):
    from cast import flounce
    # Wind is over the bow. Successive gusts bend the long fibres first
    # and billow the underlayer independently, with no operator on the lens.
    def air(f):
        return track(f,[(2144,.36),(2170,.61),(2196,.48),(2213,.78),
             (2221,.972),(2228,.56),(2237,.94),(2245,.44),(2255,.94),
             (2277,.62),(2287,.21),(2303,1),(2314,.84),(2326,.52),(2338,.6)])[0]
    for i in (-1,1):
        for o in a.elbow[i].children:
            if o.name.startswith('Forearm'):o.scale=(1.175,1.136,1)
    # Layered upper skirt. The outer textile is darted at the side and
    # lifted over the pleated layer. The far edge need not move in phase.
    flounce('Gust • overskirt',a.skirt,[(-.483,.358,.392),(-.467,.352,.38),
          (-.272,.319,.312),(-.168,.263,.258),(.037,.202,.181)],None,23,.037,.012)
    for o in list(a.skirt.children):
        if not o.name.startswith(('Gust','Dress','Petticoat')):continue
        outer=o.name.startswith('Gust')
        inner=o.name.startswith('Petticoat')
        length=.574 if outer else .788
        if inner:o.scale=(.864,.867,1.)
        elif not outer:o.scale=(.943,.922,.984)
        # The camera sees the canopy and front fold bulge out of the straight
        # baseline. The crease near the belt is always on the same material mark.
        for pt in o.data.vertices:
            p=pt.co
            q=max(0,min(1,-p.z/length))
            if outer:
                p.y+=.105*q*q
                p.z+=.061*q*q*cos(4*atan2(p.y,p.x)+.33)
            p.y+=.056*q*sin(q*pi)-.043*q*q
            p.z+=.039*q**3*max(0,p.y)
        if o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks:
                for j,pt in enumerate(k.data):
                    if k==o.data.shape_keys.key_blocks[0]:continue
                    pt.co+=o.data.vertices[j].co-o.data.shape_keys.key_blocks[0].data[j].co
            for pt,v in zip(o.data.shape_keys.key_blocks[0].data,o.data.vertices):pt.co=v.co
        def cloth(p):
            q=max(0,min(1,-p.z/length))
            theta=atan2(p.y-.144*q,p.x)
            q2=q*q
            return ((.046*q2*cos(theta),q2*(.056+.021*sin(theta)),.058*q**2.3*(.64+.36*sin(theta))),
                    -3.36*q+1.25*cos(theta)+.33*sin(3*theta)+(.91 if outer else -.21 if inner else 0))
        def gust(f):return .48+.675*air(f),.242*(f-2221)+.51*sin(.108*f)
        wave(o,'River wind',cloth,gust)
        def ripple(p):
            q=max(0,min(1,-p.z/length))
            theta=atan2(p.y-.144*q,p.x)
            return ((.019*q**3,.037*q**2.2,.038*q**3),-5.4*q+4*theta+(.58 if outer else -.23 if inner else 0))
        wave(o,'Pleat flutter',ripple,lambda f:(.91*air(f),.431*(f-2221)))
    # The outer and inner hems carry unequal pleat counts: bind their
    # angular coordinates, then stitch the scalloped trim to the lower edge.
    garment=lambda name:next(o for o in a.skirt.children if o.name.startswith(name))
    dress=garment('Dress')
    dart(garment('Gust'),dress)
    lining_edge(dress,garment('Petticoat'))
    # Individual finer fibres sweep out past the hair mass. A persistent
    # blown-back rest curve plus two frequencies avoids a rigid hinge.
    rng=random.Random(7119)
    for j in range(21):
        i=(j-10)/10
        spread=.159*i
        y=.344+.047*rng.uniform(-1,1)
        z=-.157-.054*rng.uniform(-1,1)
        tube('Sailing fibre',a.hair,[(spread*.69,.024,.112),(spread,.144,.084),
             (spread,.211,.019),(spread*1.16,.28,-.039),(spread*1.07,.316,-.082),
             (spread*.977,.307,z*.854),(spread*.97,y,z)],
             [.022,.033,.028,.016,.013,.008,.00032],n=10)
    for j,o in enumerate([o for o in a.head.children_recursive if o.type=='MESH' and
            o.name.startswith(('Ribbon in wind','Side ponytail','Layered tress','Sailing fibre'))]):
        tied=o.name.startswith('Side ponytail')
        small=o.name.startswith('Layered')
        if tied:
            for v in o.data.vertices:
                q=min(1,max(0,-v.co.z/.38))
                v.co.z*=.691
                v.co.y+=.117*q**2
        omega=rng.uniform(.286,.514)
        phase=j*2.399963
        def material(p):
            if tied:return min(1,max(0,-p.z/.238))
            return min(1,max(0,(p.y-.101)/.27,(.052-p.z)/.265))
        def fibre(p):
            q=material(p)
            return ((.021*q*q,.046*q*q,.038*q**1.74),-3.17*q+.23*sin(phase)+.14*p.x)
        def gust(f):return .48+.43*air(f),.264*(f-2238)+.36*cos(.165*f)
        wave(o,'Long gust',fibre,gust)
        def tip(p):
            q=material(p)
            return ((.014*q**3,.024*q**3,.028*q**3),-5.43*q+phase)
        wave(o,'Fine slip',tip,lambda f:(.921*air(f),omega*f))
        # Longer-term pressure grows toward the turn of her head.
        anchor=o.shape_key_add(name='Wind • release',from_mix=False)
        for pt in anchor.data:
            q=material(pt.co)
            pt.co.y+=(.061 if tied else .035)*q**1.84
            pt.co.z+=(.077 if tied else .037)*q**2
        for f in range(2144,2339,3):
            anchor.value=air(f)
            anchor.keyframe_insert('value',frame=f)


def fansilk(g):
    # One closed sheet of pleated silk bridges all slats. Rotations of the
    # two edge ribs also dictate the aperture of this continuous surface.
    from scarlet import shell
    rib=max(g.children,key=lambda x:sample_pose(x,1981).y)
    def textile(angle):
        layers=[[],[]]
        for si,sign in enumerate((-1,1)):
            for radius in (.105,.212,.321,.411,.478):
                ring=[]
                for j in range(45):
                    u=j/22-1
                    a=u*max(.023,angle)
                    l=radius*(1.003-.009*(j%2))
                    y=radius*(.015*(1-2*(j%2)))+sign*.003
                    ring.append((l*sin(a),y,l*cos(a)))
                layers[si].append(ring)
        return shell(*layers)
    silk=mesh('Fan • continuous pleats',g,*textile(0))
    silk.shape_key_add(name='Folded')
    for j in range(1,9):
        k=silk.shape_key_add(name='Pleats • %d°'%(j*8),from_mix=False)
        for v,co in zip(k.data,textile(radians(j*8))[0]):v.co=co
        for f in range(1960,2093):
            t=min(8,max(0,degrees(sample_pose(rib,f).y)/8))
            k.value=max(0,1-abs(j-t))
            k.keyframe_insert('value',frame=f)
    for fc in silk.data.shape_keys.animation_data.action.fcurves:
        for p in fc.keyframe_points:p.interpolation='LINEAR'


def exposure_sweep(pivot,beam):
    """A fan of discrete light sections. Angular extent follows the preceding
    gesture near its onset, returning to zero as the hand comes to rest."""
    from scarlet import bind
    g=node('Afterglow')
    bind(g,pivot)
    # Use the same orientation as the exposed prop, including any secondary
    # tracking constraints. Offset the trail in depth to keep the hand legible.
    orient=g.constraints.new('COPY_ROTATION');orient.target=beam
    # Frame, angular memory in degrees and length relative to the original arc.
    poses=[(1829,.01,.0001),(1830,3,.689),(1831,9,.716),(1832,17,.729),
           (1833,35,.733),(1834,71,.748),(1835,99,.756),
           (1836,107,.738),(1837,108,.761),(1838,102,.774),
           (1839,102,.772),(1840,98,.771),(1841,92,.774),
           (1842,79,.751),(1843,44,.742),(1844,12,.659),
           (1845,.001,.0001)]
    count=19
    for j in range(count):
        # Each mesh is a narrow closed sector. Feather the far edge by
        # segment opacity and vary the mean azimuth every half frame.
        vs=[]
        for x in (-.093,-1.584):
            for y,z in ((-.002,-1),(.002,-1),(.002,1),(-.002,1)):
                vs.append((x,y,z*(-x)))
        c=.483*(1-(j+.25)/count)**.807
        w=bridge('Afterglow • exposure',g,vs,4,c)
        for f,extent,length in poses:
            step=extent/count
            width=max(.000001,length*tan(radians(.524*step)))
            key(w,sec(f),p=(0,.146-.002*j,0),r=(0,-step*(j+.49),0),s=(length,1,width))


def dart(g,s):
    """Pin the interlayer attachment row just beneath the overskirt.
    Interpolate each attachment point by angle: 21 lining pleats have to
    follow 23 larger outer pleats. Other rows have their own oscillators."""
    shell=g.data.shape_keys.key_blocks
    lining=s.data.shape_keys.key_blocks
    unscale=Matrix.Diagonal(s.scale).inverted()
    for i in range(168):
        # Project each attachment onto the two adjacent outer hem vertices.
        x=i*184/168
        j=int(x)
        for k in lining:
            ref=shell.get(k.name,shell[0])
            v=ref.data[j].co.lerp(ref.data[(j+1)%184].co,x-j)
            v.x*=.842
            v.y=.829*v.y+.012
            v.z-=.054
            k.data[336+i].co=unscale@v
        s.data.vertices[336+i].co=lining[0].data[336+i].co

def lining_edge(s,p):
    """Sew the scalloped trim to the hem. Equal topology in the two edge
    loops makes each pleat carry its own trim through both wind harmonics."""
    from math import tau,sin,cos
    n=168
    dress=s.data.shape_keys
    mat=p.data.materials[0]
    mesh=bpy.data.meshes.new('Petticoat • stitched hem')
    def layer(ref):
        out=[]
        for r in range(3):
            for i in range(n):
                a=tau*i/n
                v=ref.data[i].co.copy()
                rad=.0035*r*sin(21*a+.77)
                v.x+=rad*cos(a)
                v.y+=rad*sin(a)
                v.z-=r*(.015+.0055*cos(21*a)+.0038*sin(9*a+1.12))
                out.append(tuple(v))
        return out
    faces=[(n*r+i,n*r+(i+1)%n,n*(r+1)+(i+1)%n,n*(r+1)+i)
        for r in range(2) for i in range(n)]
    mesh.from_pydata(layer(dress.key_blocks[0]),[],faces)
    mesh.materials.append(mat)
    mesh.update()
    p.data=mesh
    p.scale=s.scale.copy()
    for ref in dress.key_blocks:
        k=p.shape_key_add(name=ref.name,from_mix=False)
        k.slider_min=ref.slider_min
        k.slider_max=ref.slider_max
        for pt,v in zip(k.data,layer(ref)):pt.co=v
    mesh.shape_keys.animation_data_create()
    animation=mesh.shape_keys.animation_data
    animation.action=dress.animation_data.action.copy()
    # Blender 4.5 keeps one named action slot per animated Key datablock.
    # A duplicate has no active slot until the new owner is bound explicitly.
    if hasattr(animation,'action_slot') and animation.action.slots:
        animation.action_slot=animation.action.slots[0]
