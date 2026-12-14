"""Crystal mobile, bonnet and two upturned palms.
Locations are local mannequin coordinates. Each mobile has three pivots:
a fixed scapular bearing, the folded shoulder, then the pendant chain."""
from stage import *
from scarlet import turns
from overlap import smooth
from finish_mesh import turn
from maid_dance import interpolate,ft
from gesture import hand_details
from couture import bob,bonnet

# The bright curve has eleven cross-sections in both of its shapes.
# Its centre on the last bar is also the binding socket of the flying gleam.
SPAR=[(0,.001),(.106,-.022),(.167,-.007),(.219,.034),
    (.298,.116),(.397,.204),(.474,.152),(.566,.125),
    (.662,.102),(.773,.089),(.905,.086)]
SOCKET=(SPAR[-1][0]-.392,SPAR[-1][0]*.052,SPAR[-1][1])

def crown_height(u):
    for (x,z),(X,Z) in zip(SPAR,SPAR[1:]):
        if u<=X:return z+(Z-z)*(u-x)/(X-x)
    return SPAR[-1][1]

def chandelier(a):
    for side in (-1,1):
        A=(side*.101,.081,.37)
        B=(side*.117,.089,-.018)
        C=(side*.126,.012,.103)
        # A socket sits inside the bodice below the shoulder. A two-part
        # lever rises around the sleeve. Neither pivot is attached to the neck.
        socket=node('Scapula • bearing',a.body,A)
        ball('Socket • rose',socket,(0,0,0),(.034,.043,.033),n=24)
        tube('Socket • root',socket,[(0,0,0),(.063*side,.065,-.027),B],
             [.027,.025,.023],n=20)
        joint=node('Scapula • lifting elbow',socket,B)
        ball('Socket • elbow',joint,(0,0,0),(.028,.028,.029),n=18)
        rod('Socket • link',joint,(0,0,0),C,.023,.021,n=16)
        wing=node('Mobile',joint,C)
        ball('Socket • stop',wing,(0,0,0),(.025,.023,.023),n=18)
        arc=tube('Arc',wing,[(u*side,u*.052,v) for u,v in SPAR],
            [.021,.019,.02,.019,.019,.021,.02,.019,.017,.013,.0006])
        if side==1:lead=arc
        # Compensate the flying panel for the motion of its two proximal
        # joints. A smaller counter-swing of the wrist flexes its silhouette.
        schedule=[ # frame, socket elevation, elbow lift, absolute tilt, flap, sweep
           (1502,0,0,0,0,0),(1514,-3,1,-1,0,1),
           (1532,0,0,5,-1,3),(1545,1,2,4,-2,1),
           (1554,-2,-2,5,-4,6),(1568,-2,0,6,-4,9),
           (1576,0,0,4,-3,4),(1580,2,1,-7,-9,-2),
           (1584,7,4,-7,-18,9),(1588,8,3,-10,-4,8),
           (1593,6,1,-11,12,16),(1599,4,-1,-10,18,11),
           (1606,5,0,-9,5,7),(1618,4,3,-9,2,11),
           (1634,5,0,-8,4,10),(1650,6,-1,-7,-2,13),
           (1665,7,0,-6,0,14),(1678,9,4,-5,-3,10),
           (1684,23,5,-9,1,10),(1687,31,4,-10,2,11),
           (1699,34,5,-13,2,15),(1711,37,5,-14,1,9),
           (1726,38,4,-14,-4,11),(1740,41,1,-13,-4,14)]
        for f,base,elev,tilt,x,z in schedule:
            if f>=1532:
                tilt+=side*1.56*sin((f-1517)*.2)
                x+=side*1.45*cos((f-1540)*.241)
            if f==1580:tilt-=side*9
            if f==1584:tilt-=side*22
            # A flatter fold beneath the rear shoulder, then the raised
            # elbow becomes visible as the figure faces the lens.
            b=(.966-.73*smooth((f-1574)/11)+.55*smooth((f-1590)/17))*smooth((1686-f)/11)
            base+=51*b
            elev-=91*b
            if 1593<=f<=1678:
                c=smooth((f-1590)/12)
                tilt+=1-3*c;z+=14+7*c
            if f>=1684:z+=20
            key(socket,ft(f),r=(0,-base*side,0))
            key(joint,ft(f),r=(0,-elev*side,0))
            key(wing,ft(f),r=(x,(base+elev-tilt)*side,side*z))
        # Inner to outer. The free jewel is separate from the tiny ring
        # above it. A staggered lateral swing follows an acceleration of
        # the wing, then damps out during the hold.
        for j,u in enumerate((.019,.135,.252,.358,.491,.628,.766)):
            gem=node('Prism hinge',wing,(side*u,.052*u,crown_height(u)))
            if side==1:
                # The spring starts as the gleam bends into the arc. During
                # this crossing the point on the emerging spar still moves.
                for f,w in [(1505+(6-j)*.92,.0001),(1506.7+(6-j)*.91,.305),(1509+(6-j)*.89,1)]:
                    key(gem,ft(f),s=(w**.39,w**.39,w))
                for frame,amount in [(1503,.087),(1506,.46),(1509,.85),(1513,1)]:
                    v=crown_height(u)
                    x=u-.021*(1-amount)
                    y=.052*x
                    if j>=4:
                        key(gem,ft(frame),p=(x,y,.086+(v-.086)*amount))
            ball('Clasp • glass',gem,(0,0,-.019),(.021,.021,.021),n=12)
            length=(.249,.272,.256,.245,.257,.262,.259)[j]
            h=length/.26
            lathe('Facets',gem,[(-length,.00065,.00062),(-.237*h,.007,.006),
                (-.091*h,.046,.044),(-.082*h,.046,.044),(-.04*h,.029,.026),(-.027*h,.016,.014),
                (-.016*h,.012,.012)],n=7)
            for f,tx,ty in [(1505,0,1),(1518,-2,-1),(1535,3,0),
               (1550,3,-1),(1568,2,-5),(1578,11,-9),(1582,16,-25),
               (1585,25,-43),(1589,44,33),(1591,49,45),(1594,29,22),
               (1597,16,-7),(1600,8,-17),(1604,7,6),(1608,4,10),
               (1615,-9,-6),(1621,-15,-8),(1631,3,-1),(1644,6,-4),
               (1656,-4,-7),(1675,2,-5),(1684,-5,-17),(1692,6,-12),
               (1701,0,0),(1711,-4,-11),(1725,2,-13)]:
                lag=round(.27*j)
                q=ty*(.77+.08*j)+3.1*cos(.172*f+j*.81)-j*.67
                if 1591<=f<=1604:
                    # Let the turn displace the stones briefly. The inner
                    # hinges then reverse first, and settle past plumb
                    # as the inner pendants return under the spar.
                    phase={1591:.5,1594:.94,1597:1,1600:.85,1604:.25}[f]
                    q+=(7*side+(3,-7,-11,-4,-5,-5,-4)[j])*phase
                    if f==1604 and j<3:q+=9
                    if f in (1597,1600) and side==1:
                        q-=(9,7,4,13,11,8,7)[j]
                key(gem,ft(f+lag),r=(tx+4*sin(j+f*.148),side*q,j*4))
    return lead

def attire(a):
    bob(a,'Prism')
    a.head.location.z=.824
    a.head.scale=(.928,.983,.986)
    for obj in a.head.children:
        if obj.name.startswith('Face'):
            for v in obj.data.vertices:
                if v.co.z<-.158:
                    w=smooth((-v.co.z-.158)/.029)
                    v.co.x*=1-.23*w
                    v.co.z-=.005*w

    bonnet(a,True)
    # Let the fine strands on each cheek hang past the underside of the chin.
    for i in (-1,1):
        for j in range(9):
            x=i*(.112+.006*j)
            y=-.097+j*.0096
            tip=-.228+.022*cos(2.34*j)+.0041*j
            lathe('Layered tress • jaw',a.hair,[(tip,.0004,.0003,x,-.033+y),
              (-.175,.007,.006,x+i*.007,y-.026),(-.122,.013,.012,x+i*.011,y-.009),
              (-.066,.021,.019,x+i*.019,y),(.049,.025,.031,x,y+.005)],n=10)

    h=a.hat
    for cap in h.children:
        if not cap.name.startswith('Soft cap'):continue
        for v in cap.data.vertices:
            u=smooth((v.co.z-.13)/.116)
            v.co.z+=u*(.003*cos(v.co.x*39-1)+.0015*sin(v.co.y*24))
            v.co.x+=u*.042*v.co.x+.022*u
    for cap in h.children:
        if cap.name.startswith('Mob cap • gathered brim'):
            for v in cap.data.vertices:
                q=smooth((-v.co.x-.133)/.136)
                v.co.z-=.025*q
                v.co.x-=.009*q
    # A left folded seam interrupts the continuous gathered brim.
    tube('Mob cap • folded peak',h,[(-.146,-.031,.066),(-.195,-.038,.037),
         (-.232,-.041,.017),(-.256,-.062,-.002),(-.278,-.085,-.014)],
         [(.045,.078),(.052,.071),(.027,.05),(.013,.027),(.002,.008)],n=19)
    tube('Mob cap • curled corner',h,[(-.222,-.07,.034),(-.232,-.097,.035),
         (-.254,-.121,.034)],[.018,.022,.003],n=15)
    tube('Mob cap • sea foam',h,[(-.035,-.14,.046),(-.047,-.201,.024),
        (-.05,-.237,.014),(-.052,-.269,.008),(-.051,-.292,-.008)],
        [(.024,.063),(.022,.061),(.017,.04),(.013,.023),(.0005,.003)],n=16)
    # One curved knot, two longer locks, then a fan of shorter hair.
    turn('Loop • crest',a.head,[(.021,.023,.036,.275,.084),(.033,.063,.057,.266,.072),
         (.047,.079,.082,.265,.06),(.078,.081,.083,.257,.048),(.13,.075,.076,.249,.046),
         (.178,.052,.062,.232,.042),(.202,.026,.041,.224,.041),(.209,.004,.014,.218,.041)],None,48)
    tail=node('Bow • pendulum',a.head,(.296,.061,.074))
    for o in a.head.children:
        if o.name.startswith('Loop •'):
            for v in o.data.vertices:
                v.co.x+=.028
                v.co.z+=.005

    rng=random.Random(25)
    for j in range(28):
        q=tau*j/28
        x0=.047*cos(q);y0=.05*sin(q)
        dz=rng.uniform(-.071,.026)
        rows=[]
        for t,dx,w,m in [(0,0,.024,.39),(.05,.026,.029,.61),
            (.15,.05,.029,.76),(.219,.053,.023,.83),(.262,.051,.017,.80),
            (.299,.042,.012,.705),(.334,.034,.0004,.54)]:
            rows.append((-t+dz*(t/.353)**3,w,w,dx+x0*m,y0*m))
        lathe('Silk lock',tail,rows[::-1],n=12)
    for j in range(10):
        i=1 if j%2 else -1
        v=rng.uniform(.036,.074)
        x=i*v
        d=rng.uniform(-.05,.031)
        z=rng.uniform(-.366,-.266)
        tube('Silk lock • outer flick',tail,[(.008+x*.69,d*.5,-.013),
            (.027+x*.74,d,-.10),(.05+x*.94,d,-.21),
            (.04+x,d,z+.035),(.025+x+i*rng.uniform(-.01,.031),d+.01,z)],
            [.012,.018,.011,.0067,.00016],n=10)
    # Uncurl the fine tips at the nape as the shoulders turn.
    for j,lock in enumerate(a.hair.children):
        if not lock.name.startswith(('Layered tress • nape','Layered tress • temple')):continue
        lock.shape_key_add(name='At rest')
        wind=lock.shape_key_add(name='Lift')
        for v in wind.data:
            w=smooth((-.062-v.co.z)/.134)
            v.co.x+=v.co.x*(.211+.147*sin(2.2*j))*w
            v.co.y+=w*(.043+.034*cos(1.79*j))
            v.co.z+=.026*w
        for f,z in [(1542,0),(1551,.65),(1562,.47),(1572,.397),(1585,1),(1594,.17),(1609,0)]:
            wind.value=z;wind.keyframe_insert('value',frame=f)
    # The ponytail sweeps around the outside of the cap, first toward
    # the back and then forward as the shoulders complete the half turn.
    turns(tail,(51.2,1,0,0),(51.49,3,3,-1),(51.74,21,-2,4),
        (51.92,56,3,4),(52.35,58,5,3),(52.53,51,1,1),
        (52.68,12,-4,-7),(52.77,-32,-8,0),(52.87,-43,4,0),
        (53.14,-9,7,0),(53.43,7,-1,7),(54,0,4,0),
        (55.32,2,0,0),(56.16,0,-8,4),(56.78,8,2,0))
    # Two triangular cap sleeves over the slim arm. Their cut leaves
    # the neck and high collar visible against the background.
    turn('Mantle',a.body,[(.362,.18,.135),(.394,.201,.141),(.431,.202,.147),
          (.475,.19,.137),(.511,.17,.126),(.545,.137,.104),(.575,.107,.094),
          (.589,.083,.071),(.606,.054,.057)],None,48)
    for obj in list(a.body.children):
        if obj.name.startswith('Butterfly') and obj.location.y>0:
            from couture import remove
            remove(obj);continue
        if obj.name.startswith('Bodice'):
            for v in obj.data.vertices:
                v.co.x*=1.039-.277*smooth((v.co.z-.394)/.134)
        if obj.name.startswith('Collar'):
            for v in obj.data.vertices:v.co.xy*=.726
        if obj.name.startswith('Neck'):
            for v in obj.data.vertices:v.co.xy*=.93
    for i in (-1,1):
        a.arm[i].location.x=i*.166
        a.arm[i].location.z=.479
        for joint in (a.arm[i],a.elbow[i]):
            for ob in joint.children:
                if ob.type=='MESH':
                    ob.scale.x*=.857;ob.scale.y*=.91
                    if ob.name.startswith('Deltoid'):ob.scale*=.79

        for ob in a.leg[i].children:
            if ob.name.startswith('Thigh'):
                for v in ob.data.vertices:v.co.xy*=.865
        turn('Sleeve • gathered silk',a.arm[i],[
           (-.086,.061,.066),(-.067,.063,.071),(-.041,.063,.07),
           (-.003,.046,.064),(.032,.042,.057,-i*.021,0),(.049,.033,.042,-i*.035,0),
           (.061,.011,.022,-i*.06,0)],None,23)
        for j in (0,1):
            d=-.086-.036*j
            turn('Sleeve • flutter',a.arm[i],[
                 (d,.07,.078,.007*i,0),(d+.021,.062,.067,.003*i,0),
                 (d+.041,.053,.063,.003*i,0),(d+.054,.048,.054)],None,30)
        a.hand[i].scale=(1.219,1.231,1.128)
    for o in a.skirt.children:
        if o.type=='MESH':o.scale.x=.923


def dance(a):
    # Bearing is from the forward axis. The wrist travels inward as the
    # fingers turn upward. Contact between palm and digits stays local.
    keys=[ # f, upper elev/bear, forearm elev/bear, hand elev/bear, roll, curl, thumb lift
      (1510,3,67,9,37,13,44,53,.23,12),
      (1577,4,62,17,9,19,17,41,.25,13),
      (1582,6,31,23,4,26,11,47,.25,14),
      (1590,8,16,24,8,23,26,43,.21,14),
      (1596,7,19,16,14,15,24,40,.14,13),
      (1599,16,26,38,34,36,51,27,.35,20),
      (1601,25,22,61,38,89,62,23,.56,30),
      (1604,25,17,73,31,115,64,20,.84,34),
      (1606,24,18,72,32,112,69,15,.68,31),
      (1609,26,12,68,41,83,78,22,.208,31),
      (1612,25,18,68,45,75,87,21,.176,25),
      (1619,24,19,69,44,75,86,21,.204,25),
      (1637,27,17,68,44,76,85,22,.203,27),
      (1651,24,18,65,45,76,84,21,.201,24),
      (1663,25,17,65,46,76,85,21,.2,25),
      (1678,24,18,67,46,77,82,22,.21,26),
      (1683,18,24,64,62,88,82,32,.366,25),
      (1686,16,28,62,74,94,73,48,.631,26),
      (1691,16,27,62,75,93,74,46,.602,27),
      (1704,17,27,63,75,92,76,49,.622,27),
      (1719,20,25,67,73,93,79,48,.653,24)]
    for i in (-1,1):
        curls=hand_details(a,i)
        thumb=a.finger[i][0]
        thumb.location.x=-.019*i
        pad=next(o for o in thumb.children if o.name.startswith('Digit'))
        rest=pad.data.shape_keys.reference_key
        # Thumb opposition bends its last joint back toward the palm.
        for pt,src in zip(curls[0].data,rest.data):
            p=src.co.copy()
            k=Vector((0,0,-.034))
            if p.z<k.z:
                p=Matrix.Rotation(-i*radians(57),3,'Y')@(p-k)+k
            pt.co=p
        # The release phase changes the centre of curvature. Roll around
        # the thumb pad, then recurl the other fingers further along their
        # length. Relative keys leave the two earlier beats untouched.
        curl=pad.shape_key_add(name='Offering • opposed thumb',from_mix=False)
        curl.relative_key=curls[0]
        for pt,src in zip(curl.data,rest.data):
            p=src.co.copy()
            k=Vector((0,0,-.042))
            for dz,r in ((-.007,17),(0,37),(.007,17)):
                center=k+Vector((0,0,dz))
                if src.co.z<center.z:p=Matrix.Rotation(-i*radians(r),3,'Y')@(p-center)+center
            pt.co=p
        hooks=[]
        for j in range(1,5):
            skin=next(o for o in a.finger[i][j].children if o.name.startswith('Digit'))
            base=skin.data.shape_keys.reference_key
            arc=skin.shape_key_add(name='Offering • middle knuckle',from_mix=False)
            arc.relative_key=curls[j]
            hooks.append(arc)
            reach=max(-v.co.z for v in base.data)
            for pt,src in zip(arc.data,base.data):
                p=src.co.copy()
                for u,angle in ((.775,28),(.54,65)):
                    center=Vector((0,0,-u*reach))
                    if p.z<center.z:p=Matrix.Rotation(i*radians(angle),3,'Y')@(p-center)+center
                pt.co=p
        side=i==1
        def frame_of(B,f):
            u=1 if side else 0
            return f+u*24*smooth((f-1589)/7)*smooth((1651-f)/32)
        events=[]
        for f,*values in keys:
            events.append((frame_of(i,f),*values))
        if side:events.insert(4,(1611,7,19,16,14,15,24,40,.14,13))
        def orient(elevation,bearing,roll=0):
            q=radians(elevation);az=radians(bearing)
            d=Vector((i*sin(q)*sin(az),-sin(q)*cos(az),-cos(q))).normalized()
            u=Vector((0,0,1))
            x=(-i*(u-d.dot(u)*d)).normalized()
            z=-d
            return Matrix((x,z.cross(x).normalized(),z)).transposed()@Matrix.Rotation(radians(i*roll),3,'Z')
        for f in range(1510,1720):
            e1,y1,e2,y2,e3,y3,r,g,h=interpolate(events,f)
            reach=smooth((f-(1606 if i<0 else 1630))/5)*smooth((1684-f)/8)
            e2+=2.8*reach
            y2+=2.1*reach
            accent=smooth((f-1680)/7)
            h+=28*accent
            if side:
                sweep=smooth((f-1574)/6)*smooth((1587-f)/4)
                e1+=9*sweep
                e2+=35*sweep
                e3+=16*sweep
                y2+=7*sweep
                g+=.21*sweep
            # Carry the palms apart from the shoulders before the last
            # roll. Keep the forearm inclined and the hand nearly level.
            y1+=38*accent
            e1+=10*accent
            e2-=4.5*accent
            e3+=1*accent
            y3+=6*accent
            y2+=7*accent
            r-=6*accent

            # Spread the cap sleeve from the clavicle. Elbow flexion and
            # forearm roll no longer rotate the puff around the upper arm.
            y1-=11*smooth((f-1599)/6)
            y1-=11*smooth((f-1688)/24)
            u=Vector((0,0,-1))
            m1=u.rotation_difference(orient(e1,y1)@u).to_matrix()
            m2=orient(e2,y2,2)
            m3=orient(e3,y3,-r)
            for ob,m in [(a.arm[i],m1),(a.elbow[i],m1.transposed()@m2),(a.hand[i],m2.transposed()@m3)]:
                ob.rotation_euler=m.to_euler('XYZ',ob.rotation_euler)
                ob.keyframe_insert('rotation_euler',frame=f)
            if f%2 and f not in (1599,1601,1603,1605,1609,1623,1625,1627,1629,1633,1683,1685):continue
            for j,(digit,pad) in enumerate(zip(a.finger[i],curls)):
                pad.value=min(1,.741+.16*g+.03*accent if not j else g*(.72+.17*j+(0,.42,.162,.19,.13)[j]*accent))
                pad.keyframe_insert('value',frame=f)
                if j:
                    if f>=1678:
                        arc=hooks[j-1]
                        arc.value=pad.value*accent
                        arc.keyframe_insert('value',frame=f)
                    flex=(20+3*j)*g+(2.5-j)*2.6+accent*(0,-8,-9,-12,-8)[j]
                    if j==4 and f>=1678:
                        key(digit,ft(f),p=(0,.034+.002*accent,-.088))
                    key(digit,ft(f),r=((j-2.43)*(2.2+4*g-1.5*accent),i*flex,0))
                else:
                    if f>=1678:
                        curl.value=pad.value*accent
                        curl.keyframe_insert('value',frame=f)
                    key(digit,ft(f),r=(-31+g*5+9*accent,i*h,0))

def smile(a):
    root=node('Smile',a.head,(.001,-.177,-.119))
    def lip(t):
        return .014*t*t-.011-.004*t
    def point(t,y,z):
        return (.058*t,.015*t*t+y,lip(t)+z)
    # The enamel line is a solid crescent following the jaw, with an
    # inset groove and one pointed canine interrupting the line.
    groups=[]
    for j in range(81):
        t=j/40.-1
        w=max(.00004,(1-t*t)**.808*.00721)
        for k in range(14):
            theta=tau*k/14.
            groups.append(point(t,.0021*cos(theta),w*sin(theta)))
    bridge('Enamel • smile',root,groups,14,0)
    for j,(left,right) in enumerate([(-.914,-.77),(-.77,-.678),(-.678,.906)]):
        pts=[];radii=[]
        for k in range(27):
            t=left+(right-left)*k/26
            cusp=-.00538*(k/26 if j==0 else 1-k/26 if j==1 else 0)
            pts.append(point(t,-.00262,cusp+.00045))
            radii.append(.00131*(1-t*t)**.24)
        tube('Enamel • inner seam',root,pts,radii,c=1,n=11)
    tube('Enamel • canine',root,[point(-.817,-.00286,.005),
         point(-.774,-.00288,-.0033),point(-.768,-.00288,-.0092)],
         [.0032,.00208,.00014],c=0,n=12)
    for f,w in [(1666,.00001),(1668,.001),(1670,.726),(1671,.799),(1675,.884),(1686,.91),(1692,1),(1718,1.01)]:
        key(root,ft(f),s=w)
