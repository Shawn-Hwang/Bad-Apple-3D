"""Reimu. Frame numbers use the original 30 Hz staging clock."""
from performance import *
from cast import actor,flounce
from overlap import walk,follow_through
from overture import ribbon_sleeve,refine_ribbons
from reimu import tailor
motion=[(7,7.5,.62),(7.5,10.8,.36),(10.8,11.6,.64),(11.6,12.2,1.05)]
def wardrobe(a):
    for o in list(a.head.children):
        if o.name.startswith(('Wisp','Hair • silhouette')):clean(o)
    for knot in a.hat.children:
        knot.animation_data_clear()
        knot.scale=(1.075,1.03,.912)
        knot.location=(0,.175,.151)
        for o in knot.children:
            if o.name.startswith('Ribbon tail'):o.scale=(.966,.86,.78)
    for o in a.hair.children:
        if o.name.startswith(('Layered','Back','Tapered')):
            for v in o.data.vertices:
                x,y,z=v.co;w=ramp(-z,.025,.42)
                v.co.y+=w*(-.04+.009*cos(7*x+43*y))
                v.co.z-=w*(.029*sin(37*x+3*y)-.048)
    for j in range(6):
        x=(j-2.5)*.025;y=.222+.022*cos(j*1.28)
        tube('Wind • outer fall',a.hair,[(x*.73,.177,.097),(x,.235,-.044),(x,.231,-.173),(x,y,-.299),(x,y+.011,-.378),(x,y+.038,-.424-.055*sin(j*1.56))],[.028,.023,.018,.016,.009,.0003],None,12)
    for j in range(15):
        u=j/14
        theta=pi*(u-.5)
        x=.13*sin(theta);y=.155+.069*cos(theta)
        L=.342+.124*(.5+.5*sin(13.25*j+1.4))
        turn('Nape • long strand',a.hair,[(-L,.001,.001,x,y+.022),(-L+.11,.018,.017,x*1.1,y+.007),(-.17,.026,.026,x*1.15,y),(.02,.029,.027,x,y-.045)],None,12)
    turn('Nape • fall',a.hair,[(-.407,.028,.045,0,.212),(-.332,.128,.087,0,.153),(-.192,.174,.131,0,.129),(-.028,.18,.152,0,.115),(.064,.173,.159,0,.089),(.153,.15,.108,0,.081),(.184,.1,.077,0,.071)],None,48)
    for j in range(3):
        x=(j-1)*.061; y=.198+j*.016;d=.47-j*.073
        turn('Trailing • outer lock',a.hair,[(-d-.065,.0003,.0003,x,y+.078),(-d+.028,.028,.016,x,y+.016),(-d+.135,.042,.025,x,y),(-.083,.051,.032,x,.212),(.047,.047,.039,x,.159)],None,18)
    # Taper the lower fan into three tiers instead of a square cut.
    for o in a.hair.children:
        if o.type=='MESH':
            for v in o.data.vertices:
                w=ramp(-v.co.z,.05,.35)
                if o.name.startswith(('Layered','Back','Nape')):
                    v.co.y-=.013*w
                    v.co.z+=w*.029
    a.tabs=[]
    for o in a.head.children:
        if o.name.startswith('Temple ribbon'):
            side=1 if o.data.vertices[0].co.x>0 else -1
            o.animation_data_clear()
            for v in o.data.vertices:
                v.co.y+=.054-.017*ramp(-v.co.z,.12,.2);v.co.x*=1.08
            a.tabs.append((o,side))
    for side in (-1,1):
        for k in range(5):
            # Tapered hair below each side ornament, kept clear of the lips.
            x=side*(.150+.002*k)
            length=.283+.039*k
            lock=turn('Side fall',a.head,[(-length,.0003,.0006,x,-.086+.007*k),(-.247,.011,.012,x,-.094+.006*k),(-.16,.019,.021,x,-.081+.005*k),(-.069,.022,.025,x,-.081+.006*k),(.052,.025,.036,x,-.052)],None,12)
            a.tabs.append((lock,side))
    for side in (-1,1):
        for k in range(4):
            x=side*(.150+.002*k)
            lock=turn('Lappet • ruffling',a.head,[(-.191-.008*k,.001,.001,x,-.115-.005*sin(k*1.45)),(-.18,.008,.013,x,-.113),(-.176,.011,.015,x,-.109),(-.166,.012,.014,x,-.108),(-.148,.008,.01,x,-.088)],None,10)
            a.tabs.append((lock,side))
    for side in (-1,1):
        for k in range(4):
            x=side*(.136+.005*k)
            lock=turn('Side fall • flyaway',a.head,[(-.201-.005*k,.0003,.0003,x,-.1165-.004*sin(k*2.35)),(-.165-.008*k,.005,.007,x,-.112-.0004*k),(-.155,.009,.011,x,-.104),(-.124,.008,.016,x,-.094)],None,12)
            a.tabs.append((lock,side))
    for side in (-1,1):
        x=.142*side
        for j in range(3):
            lock=turn('Soft ruffle',a.head,[(-.216+.005*j,.0005,.0003,x,-.118+.003*j),(-.202,.006,.008,x,-.110+.004*j),(-.186,.009,.012,x,-.102+.004*j),(-.163,.014,.013,x,-.098+.003*j),(-.126,.015,.012,x,-.081+.004*j)],None,16)
            a.tabs.append((lock,side))
    for o in a.body.children:
        if o.name.startswith('Butterfly') and o.location.z>.3:o.scale*=.666
        if o.name.startswith('Butterfly') and o.location.z<.3:
            o.rotation_euler.x=.25
            for j in [-1,1]:
                tube('Obi • loop',a.body,[(.04*j,.12,.135),(.1*j,.24,.119),(.125*j,.31,.149),(.113*j,.323,.161),(.1*j,.291,.143),(.051*j,.13,.125)],[.026,.023,.017,.004,.017,.02])
            for i in (-1,1):
                turn('Sash • split tail',o,[(-.12,.004,.005,i*.186,.036),(-.085,.028,.04,i*.16,.03),(.08,.036,.035,i*.062,.014),(.16,.006,.005,i*.036,.012)],None,12)
    for o in a.body.children:
        if o.name.startswith('Obi'):
            o.scale.x=.7
            for v in o.data.vertices:v.co.y*=.943
        if o.name.startswith('Obi'):
            for v in o.data.vertices:v.co.z+=.046
        if o.name.startswith('Butterfly') and o.location.z>.3:o.scale*=1.35
    for ob in a.arm[1].children:
        if ob.name.startswith('Detached sleeve'):
            for v in ob.data.vertices:
                v.co.y*=.78
    for ob in a.body.children:
        if ob.name.startswith('Obi'):
            for v in ob.data.vertices:v.co.z+=.016
    # The lifted detached sleeve has a structured mouth and a long weighted bag.
    for o in list(a.elbow[1].children):
        if o.name.startswith(('Gravity','Detached silk')):clean(o)
    # Rounded seams cover the joint even at the tightest flexion.
    for i in (1,-1):
        ball('Silk • elbow gusset',a.elbow[i],(0,0,0),(.056,.057,.06),n=36)
    e=a.elbow[1]
    flounce('Cuff • lip',e,[(-.274,.061,.065),(-.256,.06,.069),(-.11,.065,.07),(.036,.06,.072)],None,16,.022,.003)
    a.fold=node('Silk • suspended',e,(0,0,-.24))
    rows=[(-.378,.082,.154,.033),(-.362,.105,.187,.033),(-.32,.115,.194,.036),(-.23,.109,.19,.035),(-.15,.102,.163,.032),(-.061,.083,.102,.011),(.027,.08,.082,.002),(.067,.061,.078,0)]
    cloth=flounce('Silk • deep bell',a.fold,rows,None,13,.034,.009)
    a.bell=cloth;cloth.shape_key_add(name='Gravity')
    a.fill=cloth.shape_key_add(name='Air load')
    for v in a.fill.data:
        d=ramp(-v.co.z,.005,.353)
        v.co.y+=.145*d**1.43+.031*d*sin(v.co.x*40)
        v.co.z+=.115*d*(v.co.y-.02)
def airborne_fold(a,f,fore,bag,air):
    # Simulate the swing of the free corner independently of the heavier
    # return seam. Locations in metres from the suspension ring on the arm.
    # Circumferential coordinates remain attached to the same pleats.
    corners=[(354,-.164,-.32,.14,-.348),(356,-.129,-.35,.173,-.352),
        (357,-.068,-.367,.198,-.34),(358,-.237,-.282,.187,-.367),
        (359,-.375,-.166,.032,-.375),(360,-.477,.068,-.145,-.418),
        (361,-.421,.167,-.241,-.373),(362,-.287,.197,-.347,-.307),
        (363,-.19,.164,-.277,-.286),(364,-.095,.148,-.217,-.309),
        (366,.055,.17,-.252,-.204),(369,.256,-.155,-.11,-.351)]
    if f<353.5:return
    y0,z0,y1,z1=track(f,corners)
    amount=ramp(f,353.5,357.7)
    ob=a.bell
    key=ob.shape_key_add(name='Flutter • %.1f'%f,from_mix=False)
    ref=ob.data.shape_keys.key_blocks[0]
    flutter=rx(bag).transposed()
    sleeve_to_world=fore@Vector((0,0,1))
    for j,(v,pt) in enumerate(zip(key.data,ref.data)):
        level=j//104
        d=[1,.943,.814,.635,.43,.234,.046,0][level]
        u=tau*(j%104)/104
        across=.5+.5*sin(u)*[.865,.993,1,1,1,1,1,1][level]
        p=pt.co
        # Two moving edges with an independently delayed concave fold.
        A=Vector((.014,y0,z0))
        B=Vector((-.011,y1,z1))
        tension=4*across*(1-across)
        b=A.lerp(B,across)
        b.y+=tension*.014
        b.z+=tension*(-.062+.098*ramp(f,358,361))
        sag=ramp(f,357.5,361.5)
        v0=sleeve_to_world*(-.042+.248*across)
        ax=v0.lerp(b,d)
        ax.z+=4*d*(1-d)*(-.074*sag+.048*(1-sag)*(1-across))
        ax.y+=4*d*(1-d)*sag*(.029-.094*across)
        ax.x+=p.x*(.95+.19*sag)
        ax.z+=.008*sin(13*u)*d
        q=flutter@ax;q.x/=.93;q.y/=(.736+.494*air);q.z/=.98
        v.co=q
    if hasattr(a,'last_fold'):
        setval(a.last_fold,f,0);setval(key,f-.5,0)
    setval(key,f,amount)
    setval(a.fill,f,(1-amount)*air)
    a.last_fold=key

def build():
    sc=shot(7,12.2,'Reimu • Unspoken',1)
    invert(0,1)
    a=actor('Reimu')
    refine_ribbons(a)
    old=[ribbon_sleeve(a,i,i==1) for i in [-1,1]]
    travel,cords=walk(a,None,old[1])
    for o in [a.hat,a.hair,a.head,a.arm[1],a.arm[-1]]:o.animation_data_clear()
    tailor(a);wardrobe(a);face(a);sculpt_hand(a,1)
    for o in a.body.children:
        if o.name.startswith('Trailing cord'):o.animation_data_clear()
    # The sensor moves from the front round the near shoulder. After the
    # hesitation it catches up to the head, then rises past the fingers.
    lens=[(209,286,106,1.041,0,.72),(211,290,107,1.034,.27,.82),(214,303,111,1.026,14,.97),(217,326,112,1.019,44,1.24),(220,348,111,1.018,71,1.21),(225,355,118,1.012,88,.58),(232,348,128,1.025,90,.33),(242,338,136,1.009,90,.31),(251,333,136,.958,90,.31),(262,338,134,.885,90,.31),(278,351,126,.792,90,.33),(292,351,123,.755,90,.30),(303,348,125,.75,90,.33),(311,342,128,.75,90,.35),(319,336,132,.752,90,.4),(329,323,126,.767,89,.63),(337,308,136,.796,84,1.1),(342,325,151,.816,80,1.53),(346,364,157,.817,80,1.82),(350,427,133,.807,83,2.5),(354,502,119,.79,88,2.19),(357,546,132,.721,90,2.5),(359,574,158,.734,90,3.04),(361,597,259,.75,90,3.18),(362,611,335,.754,90,3.26),(363,628,435,.766,90,3.4),(365,665,689,.776,90,1.5),(368,693,814,.774,90,.85)]
    # Fruit centre relative to the upper lip; hand rotation, stem, axial turn.
    gesture=[(209,.27,-.766,-.734,49,27,-5),(212,.258,-.692,-.719,46,25,-5),(216,.22,-.536,-.68,31,21,0),(220,.188,-.439,-.624,20,19,2),(224,.16,-.37,-.378,11,14,5),(229,.144,-.355,-.29,7,9,7),(234,.143,-.344,-.268,7,8,5),(243,.136,-.321,-.234,9,11,8),(249,.126,-.29,-.213,10,10,10),(258,.112,-.239,-.168,12,9,13),(269,.089,-.175,-.133,18,9,17),(278,.064,-.131,-.105,22,7,22),(286,.044,-.104,-.089,24,8,24),(293,.029,-.09,-.074,25,9,24),(299,.026,-.09,-.074,25,8,25),(304,.03,-.093,-.076,25,8,25),(310,.046,-.105,-.085,24,7,22),(316,.068,-.12,-.101,23,7,22),(324,.105,-.154,-.123,21,10,20),(329,.128,-.19,-.18,17,9,19),(333,.146,-.244,-.314,11,16,15),(339,.161,-.358,-.53,5,14,13),(346,.174,-.335,-.673,17,19,9),(350,.167,-.374,-.708,23,18,0),(353,.168,-.449,-.628,28,20,-6),(355,.174,-.534,-.54,31,17,-7),(356,.175,-.602,-.426,20,12,-8),(357,.173,-.647,-.198,10,8,-8),(358,.171,-.677,.089,4,7,-12),(359,.171,-.64,.335,-12,2,-15),(360,.17,-.516,.438,-48,-7,-20),(362,.173,-.394,.535,-67,-15,-24),(366,.17,-.295,.46,-89,-23,-26),(368,.17,-.296,.41,-88,-24,-29)]
    # Vertical and angular offsets. Slow breath, anticipatory lips, recoil,
    # delayed lock of hair, downstroke and extension are independent curves.
    body=[(209,.93,1,2,1,0,-8),(212,.93,1,3,2,0,-9),(218,.938,2,10,4,.3,-11),(226,.954,3,12,0,0,-15),(236,.947,3,15,1,0,-12),(248,.953,2,15,1,0,-14),(260,.946,2.4,13.5,.5,0,-14),(274,.956,2.6,12,1,0,-12),(284,.95,2.9,10.8,.5,0,-11),(294,.954,3.2,10,0,0,-11),(303,.951,3.4,10.5,.4,0,-9),(312,.949,4.1,12,.6,0,-11),(321,.954,4.5,15,-3,0,-13),(331,.945,6,19,-7,0,-9),(341,.926,9,27,-6,0,-16),(346,.922,10,29,-2,0,-22),(350,.924,9,17,0,0,-24),(354,.94,5,4,0,0,-14),(358,.966,-6,-16,2,0,7),(361,.968,-9,-23,2,0,14),(367,.954,-5,-17,0,0,8)]
    opening=[(211,0,.04),(243,0,.1),(265,.034,.18),(277,.09,.32),(284,.214,.29),(290,.43,.15),(294,.504,.075),(299,.413,.12),(303,.196,.54),(308,.018,.83),(313,0,.51),(324,.013,.16),(336,.0,.31),(344,0,.45),(354,.119,.2),(361,.26,.06),(367,.1,.1)]
    obi=[o for o in a.body.children if o.name.startswith("Obi")]
    release=None
    for n in range(418,738):
        f=1+n/2
        u,v,h,yaw,blur=track(f,lens)
        z,lean,pitch,turnhead,roll,tress=track(f,body)
        lean+=7.8*ramp(f,219,282)*(1-ramp(f,315,355))
        w=tau*(f-215)/52.17
        base=Vector((0,0,z));sp=rx(lean)
        act(a.root,f,(0,0,z-1));act(a.body,f,rot=(lean,0,0))
        head=base+sp@Vector((0,0,.819))
        R=rz(turnhead)@rx(pitch)
        trans(a.head,f,(0,0,.819),sp.transposed()@R,(.861+.139*ramp(f,211,226),1,1))
        focus(f,head,(u,v),h,yaw,blur)
        jaw,press=track(f,opening);expression(a,f,jaw*.687,press)
        entry=ramp(f,211,222)
        act(a.hat,f,rot=(1+entry*(17+3.1*sin(w-.86)+pitch*.35),1+entry*(1.6*sin(w)-1),-4.9*sin(1.31*w)*entry),scale=(.849+.012*entry,.85+.16*entry,.914-.075*entry))
        for knot in a.hat.children:
            act(knot,f,(0,.165,.168-.023*entry),(-3, -2,0), (1.075,1.43-.27*entry,.916))
        act(a.hair,f,rot=(tress-1.8,3*sin(w),2.8*sin(w*.9)),scale=(.837,.99,.795))
        swing,=track(f,[(209,-3),(223,1),(234,-5),(258,-4),(282,-6),(300,-1),(314,-6),(329,-14),(337,-13),(343,-22),(347,-28),(351,-21),(356,2),(361,14),(367,10)])
        for ob,side in a.tabs:act(ob,f,rot=(swing+side*2-4,-3*side,0),scale=(1,.91,1+.152*ramp(f,313,340)))
        for side,k in cords:setval(k,f,.41*(1-ramp(f,210,224))+.035)
        act(a.arm[-1],f,(-.172,0,.521),rot=(-3+entry*(12+4*sin(w+.8))+15*ramp(f,342,361),-.25+6.25*entry,0));act(a.elbow[-1],f,rot=(-15-6*sin(w-.12),0,0))
        for ob in obi:act(ob,f,scale=(.52+.31*entry,.73+.27*entry,1))
        act(old[0],f,rot=(7,-3,0))
        x,y,dz,phi,tilt,twist=track(f,gesture)
        lift=ramp(f,224,284)*(1-ramp(f,308,339))
        tilt+=13.5*lift
        phi+=-32*lift+9*ramp(f,216,226)*(1-lift)
        target=head+R@Vector((0,-.172-.008*press+.019*jaw*.39,-.096+.005*jaw*.39))+Vector((x,y+.011*lift,dz-.014*lift))
        if f>=352:
            # Tightening the arc by moving through the shoulder socket.
            reachup,=track(f,[(352,0),(355,.049),(356,.055),(357,.074),(358,.069),(360,.001)])
            target.z+=reachup
        shift=ramp(f,350,357)
        # Scapular protraction at full extension.
        act(a.arm[1],f,(.17+.002*(1-ramp(f,211,219)),-.086*shift-.015*lift,.52+.048*shift))
        if f>357:
            sweeping,thumb=track(f,[(356,-21,21),(357,0,10),(357.5,9,7),(358,20,-13),(358.5,31,-35),(359,41,-58),(360,54,-80),(361,62,-93),(362,69,-102),(364,71,-99),(368,63,-95)])
            phi=thumb
            target=base+sp@a.arm[1].location+rx(-sweeping)@Vector((.006,-.6296,0))+rx(phi)@a.centre.location
        centre,fore,elbow,stretch=pose_fruit(a,1,f,base,sp,target,phi,tilt,twist,ramp(f,357.00,358.73),.106,-.88)
        if f<219:
            # Exit pose of the v5.1 walk. Blend in joint space, keeping both
            # segment lengths and the apple attachment invariant.
            t=ramp(f,210.8,219)
            upper=Euler(ang((5,-16,0))).to_quaternion().slerp(a.arm[1].rotation_quaternion,t).to_matrix()
            lower=rx(-26).to_quaternion().slerp(a.elbow[1].rotation_quaternion,t).to_matrix()
            fore=sp@upper@lower
            elbow=base+sp@(a.arm[1].location+upper@Vector((0,0,-.33)))
            trans(a.arm[1],f,None,upper)
            trans(a.elbow[1],f,None,lower)
            trans(a.hand[1],f,None,fore.transposed()@rx(phi))
            centre=elbow+fore@Vector((0,0,-.3))+rx(phi)@a.centre.location
            trans(a.fruit,f,centre)
        if f==357:release=centre.copy()
        if f>357:
            t=(f-357)/30
            trans(a.fruit,f,release+Vector((-.07*t,.58*t,9.94*t-4.905*t*t)),rx(8-615*t)@rz(-10+115*t))
        # Hang independently from the wrist then lift the weighted hem.
        bag,air=track(f,[(209,0,0),(222,-7,.04),(231,11,.08),(245,3,0),(274,-6,.03),(301,-4,.02),(325,-8,.01),(339,-2,.04),(349,-17,.11),(355,13,.47),(357,30,.8),(359,13,1),(361,-22,.95),(363,-43,.82),(368,-26,.23)])
        trans(a.fold,f,None,fore.transposed()@rx(bag),(.93,.736+.494*air,.98));setval(a.fill,f,air)
        airborne_fold(a,f,fore,bag,air)
        if f in (220,230,258,290,306,336,350,355,356,357,357.5,358,359,360):
            print('Reach',f,round(stretch,4),tuple(round(q,3) for q in centre),flush=True)
    follow_through(a,7,12.2,.57)
