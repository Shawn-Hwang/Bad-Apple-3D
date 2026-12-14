"""Prismriver, take 5.3. A standalone section of the moon chamber.
F is the 1-based frame number on the 30 fps authoring clock. All curves
live inside the Blender project, including wrist solves at 1/60 second.
"""
import stage
from stage import *
from lunar import (portrait,grip,knuckles,articulated,accompany,ground_shadow,
                   fxblur,form,relay,leaps,Set)
from finish_mesh import turn
from cast import flounce

def sec(f): return (f-1)/30
def pose(o,*rotations):
    for f,x,y,z in rotations:key(o,sec(f),r=(x,y,z))

def point(o,*translations):
    for f,x,y,z in translations:key(o,sec(f),p=(x,y,z))

def smooth(x):
    x=max(0,min(x,1));return x*x*(3-2*x)

def tracking():
    # The first impulse of the camera follows the entrance kick. The
    # second movement after the held beat discloses the keyboard and feet.
    # The previous full moon has filled the gate at the cut.
    # Stay over the standing musicians until the first percussion cue.
    relay.optical_mode(sec(3325),"PERSP")
    lens=[
        (3325,0,4.75,3.3,0,0,0,8.7),
        (3344,0,4.35,3.3,0,1,0,8.7),
        (3351,0,4.26,3.29,0,1,0,8.8),
        (3352,0,3.94,3.29,0,1,0,8.78),
        (3354,0,3.239,3.29,0,1,0,8.74),
        (3356,0,3.072,3.29,0,1,0,8.72),
        (3358,0,3.079,3.29,0,1,0,8.70),
        (3361,0,3.133,3.28,0,1,0,8.65),
        (3365,0,2.861,3.27,0,3,0,8.63),
        (3368,0,2.84,3.27,0,3,0,8.61),
        (3377,0,2.877,3.27,0,3,0,8.6),
        (3382,-.018,2.793,3.29,0,4,0,8.6),
        (3390,-.043,2.342,3.25,1,11,0,8.47),
        (3399,-.045,1.872,3.42,1,17,0,8.35),
        (3413,-.051,1.477,3.49,1,19,0,8.22),
        (3428,-.078,1.342,3.43,1,21,0,8.25),
        (3448,-.079,1.182,3.32,2,22,0,8.01),
        (3459,.088,1.169,3.08,3,21,0,7.35),
        (3465,.482,1.214,2.805,6,18,-1,6.15),
        (3471,1.11,1.341,2.042,8,9,1,4.55),
        (3477,1.839,1.388,1.37,6,4,1,4.35),
        (3484,1.762,1.309,1.21,1,2,0,4.15),
        (3490,1.687,1.328,1.239,-2,1,-1,4.04),
        (3498,1.374,1.433,1.318,-5,0,0,3.95),
        (3506,1.072,1.368,1.252,-6,2,0,4),
        (3514,.762,1.41,1.286,-5,3,1,4),
        (3521,.136,1.502,1.315,-3,2,1,4.1),
        (3528,-.165,1.515,1.313,-1,2,0,4.21),
        (3537,-.632,1.555,1.392,-3,3,0,4.35),
        (3548,-1.109,1.542,1.498,-4,5,0,4.32),
        (3558,-1.393,1.592,1.345,-2,5,0,4.13),
        (3565,-1.436,1.576,1.285,-1,4,0,3.97),
        (3572,-1.423,1.635,1.184,0,2,0,3.82),
        (3579,-1.802,1.627,1.067,1,1,0,3.6),
        (3586,-2.216,1.646,.832,0,0,0,3.37),
        (3590,-2.536,1.641,.816,0,0,0,3.37),
        (3594,-3.168,1.631,.881,0,0,0,3.4)]
    for f,*camera in lens:relay.band_view(sec(f),*camera)
    fxblur(*[(sec(f),b) for f,b in [(3325,1.65),(3351,.04),(3354,1.36),(3356,.06),(3361,.06),
        (3363,1.08),(3366,.13),(3462,.27),(3471,1.18),(3479,.14),(3487,.08),(3503,.13),
        (3517,1.12),(3523,.19),(3534,.96),(3543,.21),(3569,.15),(3577,.76),(3587,1.29),(3594,.32)]])
    relay.rack()

def costume(a,i):
    # Stiff folded cap with a rolled edge; different ornaments are
    # recognisable from the rear and stay dimensional through each turn.
    cap=node('Prismriver • folded crown',a.head,(0,.008,.147),(3,4*i,0))
    turn('Velvet cap',cap,[(-.064,.185,.194),(-.014,.222,.218),(.016,.243,.241),
        (.042,.211,.201),(.137,.066,.071),(.168,.024,.023)],None,64)
    for j in range(8):
        q=tau*(j+.5)/8
        fold=node('Brim point',cap,(.196*cos(q),.199*sin(q),-.003),(0,27,degrees(q)))
        turn('Point',fold,[(-.025,.017,.042),(.016,.016,.042),(.061,.01,.012),(.068,.001,.002)],None,14)
    if i==1:
        cres=node('Moon ornament',cap,(0,0,.203),(0,-18,0))
        tube('Hammered crescent',cres,[(.008+.042*cos(q*.14),0,.048*sin(q*.14)) for q in range(-14,15)],
             [.001+.013*cos(pi*q/28) for q in range(-14,15)],n=14)
        ball('Loop',cap,(0,0,.154),.013)
    else:
        star=node('Shooting star' if i else 'Sunburst',cap,(0,0,.196),(0,14*i,75 if i else 0))
        if i:
            pose(star,(3352,0,13,6),(3361,0,13,6),(3366,0,20,89),(3558,0,20,89),(3570,0,15,137))
        rays=5 if i else 9
        ball('Pin',star,(0,0,0),.033)
        for j in range(rays):
            ray=node('Ray',star,(0,0,0),(0,360*j/rays,0))
            turn('Facet',ray,[(-.016,.028,.015),(.021,.029 if i else .021,.014),
                              (.091 if i else .078,.002,.001)],None,9)
        if i:
            tube('Star tail',star,[(.017,0,.011),(.07,0,.019),(.121,.002,.015),(.171,.002,.003)],
                 [(.017,.011),(.024,.016),(.035,.017),(.038,.019)],n=15)
    # Tapered bob under the hat, three additional curled side locks.
    a.head.scale=(.846,.866,.934)
    a.hair.scale=(.869,.702,.982)
    for s in [-1,1]:
        wing=node('Jacket epaulette',a.body,(s*.197,-.003,.547),(0,18*s,0))
        turn('Fringed cap',wing,[(-.067,.072,.087),(.006,.082,.109),(.029,.075,.11),
                                (.056,.039,.048),(.061,.008,.016)],None,24)
        for j in range(3):
            tube('Temple curl',a.hair,[(.157*s,-.036,.059),(.182*s,-.04+j*.035,-.013),
              (.188*s,-.041+j*.04,-.082),((.176+j*.006)*s,-.051+j*.04,-.143),
              ((.138+j*.014)*s,-.056+j*.04,-.186-.013*j)],
              [.019,.03,.025,.014,.0004])
    for part in a.hair.children:
        if part.name.startswith('Layered tress'):
            for vert in part.data.vertices:
                z=vert.co.z
                curl=smooth((-.034-z)/.154)
                vert.co.x*=1-.12*curl
                vert.co.y*=1-.11*curl
    # Take the bulk of the sleeve out of the arm's line at its upper end.
    for s in [-1,1]:
        for part in a.arm[s].children:
            if part.name.startswith(('Puffed silk','Sleeve cuff')):part.scale=(.713,.763,.907)
        turn('Rolled cuff',a.elbow[s],[(-.292,.039,.042),(-.28,.043,.045),
             (-.263,.036,.04),(-.238,.055,.056)],None,24)
    # Tailor the panels over the hips. The inner and outer skirts have
    # separate thicknesses but the same floating hem reference.
    for garment in a.skirt.children:
        if not garment.name.startswith(('Dress','Petticoat','Belt')):continue
        for v in garment.data.vertices:
            z=v.co.z
            fullness=smooth((.123-z)/.105)*smooth((z+.531)/.274)
            v.co.x*=1+.217*fullness
            v.co.y*=1+.285*fullness
    a.skirt.scale=(.939,.985,.995)
    turn('Jacket hem',a.body,[(.077,.193,.159),(.096,.18,.145),(.174,.144,.108),(.184,.142,.109)],None,36)

def rhythm(a,i,x,y,yaw):
    # Ankles solve against fixed stage-space targets. The knee compresses
    # before the hat recovers, while the skirt follows the hip across.
    R=Matrix.Rotation(radians(yaw),3,'Z')
    for f in range(3348,3597,2):
        t=sec(f)
        beat=(f-3353.9-.33*i)*pi/(30*60/138)
        air=smooth((f-3360)/9)
        down=.5+.5*cos(2*beat-.37+.22*sin(beat))
        slide=sin(beat*.5-.75)
        # The brass player takes 2 beats per side; the bow player leans
        # through the stroke with a small delay after the concerted attack.
        sway=(.066 if i else .083)*slide+.021*sin(beat-.42)
        if i==1:sway=.127*sin((f-3361)*pi/26-.41)+.021*sin(beat)
        if i==0:
            sway=.12*cos((f-3366)*pi/26-.25)+.014*sin(beat)
            sway+=.097*smooth((f-3543)/8)*smooth((3565-f)/8)
        dz=-.032-(.128 if i<0 else .052 if i else .041)*down*air
        unroll=1-smooth((f-3352.7)/3.3)
        dz-=.065*unroll
        step=Vector((air*sway,air*(.032*sin(beat+.73)+.018*slide),dz))
        if i<0 and f>=3556:
            step.x*=1-smooth((f-3556)/9)
            step.z+=.025*smooth((f-3561)/7)
        key(a.root,t,p=Vector((x,y,0))+R@step,r=(0,0,yaw))
        for s in (-1,1):
            foot=Vector((s*(.138 if i else .154),s*.062,.096))-step
            articulated(t,a.leg[s],a.knee[s],a.foot[s],foot,(s*.205,-1,0),Matrix.Rotation(radians(13*s),3,'Z'),True)
        # Drape the costume around the two solved femurs instead of
        # swinging the garment through them at the high knee poses.
        axis=sum((a.leg[s].rotation_euler.to_matrix()@Vector((0,0,-1))
                  for s in (-1,1)),Vector()).normalized()
        hang=degrees(asin(axis.y))
        side=degrees(atan2(-axis.x,-axis.z))
        key(a.skirt,t,r=(.79*hang+2*sin(beat*.5+.55),.87*side+3.1*sin(beat*.5-1.42),3*cos(beat*.5)))
        key(a.hair,t,r=(3.7*sin(2*beat-.62)+unroll*19,5*sin(beat-.89),7*cos(beat+.51)))

def trumpet(a):
    # The rotating instrument stays on the lower lip. Head aim, spine
    # motion and a final wrist accent at the cup are separate channels.
    horn=node('Trumpet',a.head,(0,-.16,-.114))
    bell=node('Bell throat',horn,r=(90,0,0))
    turn('Bell',bell,[(0,.022,.022),(.021,.018,.018),(.042,.01,.01),(.083,.013,.013),
             (.351,.015,.015),(.418,.021,.021),(.465,.033,.033),(.51,.055,.055),
             (.543,.091,.091),(.556,.113,.113),(.561,.115,.115),
             (.56,.106,.106),(.545,.087,.087),(.515,.052,.052),(.468,.031,.031),(.411,.016,.016)],None,48)
    tube('Bell bead',bell,[(.11*cos(pi*j/36),.11*sin(pi*j/36),.555) for j in range(73)],.005)
    tube('Tuning slide',horn,[(0,-.345,0),(0,-.391,-.011),(0,-.407,-.032),(0,-.411,-.054),
            (0,-.398,-.078),(0,-.381,-.089),(0,-.358,-.095),(0,-.127,-.095),
            (0,-.097,-.092),(0,-.077,-.079),(0,-.068,-.057),(0,-.083,-.039),
            (0,-.105,-.034),(0,-.213,-.034)],.0103,n=16)
    buttons=[]
    for j in range(3):
        y=-.204-j*.038
        rod('Piston chamber',horn,(0,y,.047),(0,y,-.119),.015,n=18)
        button=node('Piston %d'%(j+1),horn,(0,y,.055))
        rod('Valve stem',button,(0,0,-.026),(0,0,.01),.008)
        rod('Finger pad',button,(0,0,.006),(0,0,.016),.016)
        buttons.append(button)
    # Frame, pitch of bell (up positive), azimuth, lean, lateral bend,
    # torso yaw. Musically sustained highs alternate with dipped returns.
    brass=[
        (3349,-49,0,9,0,0),(3353,-51,0,9,0,0),(3357,-38,0,2,0,0),
        (3361,-44,0,2,0,1),(3363,-27,8,4,3,12),(3365,2,39,-5,4,31),
        (3368,6,47,-7,4,34),(3372,1,46,-3,3,34),
        (3379,-20,53,7,5,40),(3384,-23,45,9,4,36),
        (3388,-28,8,11,-2,2),(3391,-1,-31,3,-6,-22),
        (3395,20,-61,-11,-6,-44),(3398,16,-67,-9,-4,-51),
        (3402,3,-67,-2,0,-51),(3407,-17,-62,4,-4,-45),
        (3411,-23,-43,9,-5,-30),(3414,-29,-5,8,-2,-4),
        (3417,0,39,1,6,32),(3420,14,64,-9,7,47),
        (3423,12,67,-10,6,49),(3428,-2,66,-3,3,50),
        (3433,-18,58,7,4,40),(3437,-20,51,10,6,35),
        (3441,-26,4,8,-1,2),(3445,18,-55,-8,-7,-42),
        (3448,21,-70,-11,-5,-53),(3452,7,-72,-4,-3,-52),
        (3458,-21,-68,7,-3,-50),(3463,-25,-45,10,-6,-33),
        (3466,-28,-10,6,-3,-4),(3470,11,49,-7,7,35),
        (3474,17,64,-10,4,47),(3482,-9,60,4,4,40),
        (3493,-20,10,9,0,0),(3499,13,-49,-8,-4,-38),
        (3504,16,-67,-12,-4,-52),(3513,-12,-69,5,-3,-52),
        (3517,-24,-22,10,-5,-26),(3519,-22,-1,9,-3,-3),
        (3521,19,46,-6,6,27),(3524,23,71,-12,4,52),
        (3527,20,74,-9,3,58),(3530,6,70,-5,2,51),
        (3535,-16,66,6,5,48),(3539,-22,53,10,5,36),
        (3545,-18,3,6,4,7),(3550,26,-30,-12,-4,-12),
        (3553,27,-32,-12,-5,-19),(3562,-16,-38,7,-4,-14),
        (3569,-16,12,8,2,8),(3577,16,64,-4,5,41)]
    for f,elevation,yaw,lean,bend,spine in brass:
        t=sec(f)
        key(a.body,t,r=(lean,bend,spine))
        tilt=36 if f<=3353 else 3 if f<=3361 else -elevation*.65
        world=Euler(ang((tilt,2.9*sin((f-3360)/4),yaw))).to_matrix()
        head=a.body.rotation_euler.to_matrix().transposed()@world
        key(a.head,t,r=tuple(map(degrees,head.to_euler())))
        key(horn,t,r=(-elevation-tilt,0,0))
    # The player's right palm sits along the pistons, left palm steadies
    # the cluster from beneath. Valve travel and fingers share a pattern.
    for i in [-1,1]:
        def grasp(t):
            return ((-.071,-.237,-.026),(.077,-.06,1),(1,0,0)) if i<0 else (
                    (.058,-.249,-.067),(-.21,.02,1),(1,0,0))
        accompany(a,i,horn,sec(3348),sec(3579),grasp,(i*.66,.15,-1))
    for n in range(64):
        t=sec(3364)+n*60/138/4
        for j,o in enumerate(buttons):
            u=(n*(j+2)+j*4)%9<4
            key(o,t,p=(0,-.204-j*.038,.055-.012*u))
        for i in [-1,1]:
            for j,digit in enumerate(a.finger[i]):
                press=(n*(j+1)+(j-1)*4)%9<4
                if i<0:
                    key(digit,t,r=((-22,0,9,18,2)[j],-1*(73+press*7 if j else 25),0))
                else:key(digit,t,r=(4*(j-2.3),61+press*7 if j else 25,0))

def strings(a):
    # X runs from chinrest to scroll. The bow slides along +Y in the
    # instrument's frame. Rolling the bow around its contact point selects
    # the string; the frog remains a child of the bow, never of the wrist.
    v=node('Violin',a.body,(.079,-.173,.613))
    base=node('Violin • belly',v,r=(0,90,0))
    turn('Soundbox',base,[(-.145,.011,.043),(-.139,.028,.084),(-.111,.034,.101),(-.078,.038,.108),
           (-.042,.039,.1),(-.015,.039,.087),(-.006,.038,.064),(.045,.038,.063),
           (.057,.037,.089),(.089,.036,.098),(.127,.033,.089),(.16,.031,.063),
           (.18,.026,.036),(.19,.021,.021)],None,36)
    ball('Chinrest',v,(-.088,.037,.045),(.073,.054,.018),n=22)
    rod('Neck',v,(.124,0,0),(.604,0,.022),.034,.022)
    rod('Fingerboard',v,(.067,0,.047),(.6,0,.041),.023,.016)
    ball('Scroll',v,(.635,0,.021),(.04,.035,.037),n=26)
    box('Tailpiece',v,(-.096,0,.049),(.045,.026,.009))
    box('Bridge',v,(.018,0,.054),(.006,.041,.024))
    for k in range(4):
        y=(k-1.5)*.009
        tube('String',v,[(-.128,y,.049),(.018,y,.078),(.582,y*.8,.053)],.0013,n=8)
        side=(-1)**k
        p=.508+k*.026
        rod('Peg',v,(p,-.021*side,.022),(p,.052*side,.024),.008)
        ball('Peg finial',v,(p,.052*side,.024),(.014,.012,.019))
    frame=node('Contact on G–E',v,(.018,0,.078))
    bow=node('Bow',frame)
    tube('Bowed stick',bow,[(-.048,0,.035),(.007,0,.031),(.15,0,.028),
         (.403,0,.023),(.715,0,.026),(.94,0,.035)],[.011,.01,.008,.0069,.0068,.008],n=16)
    rod('Horsehair',bow,(.004,0,0),(.94,0,0),.0048)
    rod('Bow head',bow,(.936,0,.033),(.948,0,0),.012)
    box('Frog',bow,(.016,0,.016),(.034,.014,.016))
    # The player's right elbow opens along the stroke, independently of
    # the rise of the scroll and the inclination of the instrument.
    # f, forward lean, body roll, spine yaw, violin roll, rise, yaw, bow tilt
    phrases=[
      (3349,7,0,11,0,-41,-65,-56),(3353,7,0,11,0,-41,-65,-56),
      (3357,1,0,12,0,-44,-65,-64),(3361,2,0,12,0,-45,-65,-64),
      (3363,2,4,24,5,-18,-52,26),(3365,-4,-4,40,14,11,-66,29),
      (3368,-5,-5,40,14,9,-65,28),(3375,-2,1,39,15,2,-62,28),
      (3383,4,5,37,12,-2,-57,28),(3390,7,4,34,12,-7,-57,23),
      (3397,4,6,29,12,-6,-53,22),(3400,-1,4,-11,5,1,-51,14),
      (3403,-6,-6,-28,1,6,-54,5),(3408,-4,-4,-24,3,7,-49,8),
      (3414,5,4,-27,-3,7,-49,9),(3422,-3,-3,-25,0,12,-48,3),
      (3426,-6,-7,14,8,8,-44,16),(3429,0,-3,39,17,4,-61,29),
      (3435,6,3,43,16,-2,-62,28),(3442,4,6,37,17,-7,-58,27),
      (3448,2,7,32,13,-7,-56,23),(3452,-2,1,-8,4,9,-53,6),
      (3455,-3,-4,-22,1,12,-51,8),(3463,-1,-3,-22,4,5,-53,5),
      (3471,2,1,-24,1,4,-51,4),(3475,-4,3,-25,4,2,-54,12),
      (3478,-7,1,-21,10,8,-49,20),(3482,-7,-5,4,8,6,-42,17),
      (3484,-4,-5,7,7,7,-41,14),(3487,0,-3,10,-4,9,-43,4),
      (3490,2,-1,17,-2,7,-46,4),(3493,4,4,21,4,0,-45,9),
      (3497,5,6,23,8,-4,-46,13),(3500,7,8,21,10,-4,-47,13),
      (3503,4,5,-9,5,3,-46,4),(3505,-1,4,-30,4,8,-53,7),
      (3509,-4,4,-43,3,17,-59,18),(3512,-6,2,-41,3,16,-58,17),
      (3517,4,1,-29,3,7,-52,8),(3526,4,5,-26,2,3,-51,4),
      (3532,0,1,-7,5,6,-45,12),(3537,-4,-5,18,7,5,-46,13),
      (3544,3,4,26,11,-7,-46,14),(3550,5,4,19,9,-4,-47,13),
      (3556,-3,-1,-7,6,9,-49,7),(3563,-5,2,-27,2,12,-51,6),
      (3570,1,2,-21,6,7,-53,5),(3578,4,5,18,9,-6,-49,12)]
    for f,lean,bend,yaw,roll,rise,splay,tilt in phrases:
        t=sec(f)
        key(a.body,t,r=(lean,bend,yaw))
        key(v,t,r=(roll,-rise,splay))
        key(frame,t,r=(0,-tilt,90))
    pose(a.head,(3349,47,-3,1),(3353,47,-3,1),(3356,-3,-3,4),(3361,1,1,4),(3366,9,5,20),
         (3380,6,7,17),(3393,13,4,8),(3405,6,7,10),(3418,4,5,6),(3436,10,7,20),
         (3447,14,6,14),(3457,6,6,9),(3476,11,7,11),(3483,9,5,27),(3488,6,6,16),
         (3498,12,6,29),(3505,11,5,12),(3510,7,5,7),(3519,12,6,10),
         (3530,8,3,15),(3545,13,8,23),(3559,5,4,7),(3571,11,4,19),(3579,9,4,18))
    strokes=[(3350,.062),(3361,.062),(3365,.222),(3370,.195),
        (3375,.258),(3382,.33),(3387,.574),(3393,.462),(3397,.538),
        (3401,.438),(3404,.493),(3409,.277),(3413,.532),(3419,.35),
        (3422,.49),(3427,.218),(3431,.29),(3436,.251),(3441,.354),
        (3445,.348),(3449,.292),(3453,.438),(3458,.334),(3465,.53),
        (3471,.523),(3475,.435),(3478,.542),(3482,.385),(3484,.358),
        (3487,.524),(3490,.322),(3494,.266),(3498,.236),(3500,.28),
        (3503,.513),(3505,.485),(3509,.451),(3513,.345),(3517,.548),
        (3521,.538),(3525,.411),(3529,.461),(3534,.315),(3538,.494),
        (3545,.253),(3551,.404),(3557,.271),(3563,.519),(3570,.391),(3576,.453),(3580,.243)]
    for n,(f,s) in enumerate(strokes):
        t=sec(f)
        key(bow,t,p=(-s,0,0))
        grip(a,-1,t,74+6*sin(n),2)
        for j,digit in enumerate(a.finger[1]):
            key(digit,t,r=(3*(j-2),66+16*cos(j*1.7+n*3),0))
    accompany(a,-1,bow,sec(3348),sec(3579),lambda t:((-.033,-.022,-.018),(1,.31,.67),(.17,0,-1)),(-1.09,.069,-1.41))
    accompany(a,1,v,sec(3348),sec(3579),lambda t:((.455+.012*sin(7*t),-.05,-.062),(.115,.11,1),(.08,-1,.1)),(.79,.21,-.361))

def keys_player(a,x,y,yaw):
    R=Matrix.Rotation(radians(yaw),3,'Z')
    k=node('Suspended clavier',None,Vector((x,y,1.061))+R@Vector((0,-.55,0)),(0,0,yaw+32))
    box('Case',k,(0,0,0),(.868,.183,.059))
    for s in (-1,1):
        ball('Rounded end',k,(.855*s,0,.004),(.088,.187,.07),n=24)
    for j in range(43):
        note=node('Key pivot',k,((j-21)*.04,-.153,.067))
        box('Natural',note,(0,.154,0),(.019,.154,.011))
        if j%7 not in (2,6):box('Accidental',k,((j-20.5)*.04,-.049,.095),(.011,.108,.018))
        if 12<j<31:
            for n in range(30):
                u=sec(3373)+n*60/138/2
                if abs(j-21)==round(5.3+2.05*sin(6*u+.6*(j>21))):
                    pose(note,(frame(u)-2,0,0,0),(frame(u),-2,0,0),(frame(u)+3,0,0,0))
    pose(a.body,(3349,11,0,62),(3353,11,0,62),(3357,0,2,66),(3361,0,2,66),(3366,-5,-4,7),
          (3373,8,4,1),(3383,9,2,5),(3391,10,-4,4),(3399,6,7,-3),(3409,11,3,9),
          (3419,-1,-3,2),(3429,11,-5,-8),(3443,8,2,5),(3453,4,-4,-3),(3462,11,3,5),
          (3533,7,3,8),(3543,4,0,1),(3550,-2,-5,3),(3558,9,5,2),(3563,7,2,-11),
          (3569,-2,1,-59),(3575,2,-2,-56),(3584,6,0,-48))
    pose(a.head,(3349,46,3,2),(3353,46,3,2),(3356,-5,-2,5),(3361,1,1,3),(3366,4,7,-7))
    for n in range(14):
        f=round(3371+n*30*60/138)
        pose(a.head,(f,9+5*cos(n*2.1),5*sin(n),-4*cos(n)))
    pose(a.head,(3544,10,5,-5),(3551,12,3,-3),(3558,8,3,4),(3564,11,5,-3),
        (3570,2,-2,-41),(3576,4,-3,-35),(3586,1,1,-21))
    for s in [-1,1]:
        def play(t):
            f=30*t+1
            launch=smooth((f-3361)/4)
            up=launch*(1-smooth((f-3368)/6))
            return ((s*(.158+.032*sin(6*t+.6*(s>0))),.193*(1-launch)+.161-.107*up,
                     .156+.014*sin(t*30+s)+.379*up),
                    (s*.11,-1,-.283+.31*up),(.14,-.32*s,s))
        accompany(a,s,k,sec(3361),sec(3562),play,(s*.53,.2,-1))
        for n in range(76 if s==1 else 78):
            t=sec(3362)+n*.091
            if t>sec(3562):break
            for j,f in enumerate(a.finger[s]):key(f,t,r=((j-2)*6,s*(24+17*sin(15*t+s+j*2.2)),0))
    # Rear hand releases the keys and settles on the far side of the
    # waist before the near wrist opens. The gestures do not cross.
    for f,p in [(3564,(-.159,-.31,.231)),(3567,(-.192,-.218,.157)),
                (3571,(-.127,-.177,.156)),(3578,(-.112,-.201,.165))]:
        articulated(sec(f),a.arm[-1],a.elbow[-1],a.hand[-1],Vector(p),
                    (-.31,.04,-1),Euler(ang((-26,-2,5))).to_matrix())
    for f,p,direction,amount in [
        (3564,(.248,-.441,.431),211,24),
        (3567,(.228,-.441,.493),142,45),
        (3570,(.198,-.395,.619),71,68),
        (3572,(.244,-.408,.665),61,59),
        (3574,(.269,-.451,.665),134,26),
        (3577,(.28,-.478,.671),161,13),
        (3582,(.321,-.472,.632),175,5),
        (3591,(.346,-.455,.635),173,7)]:
        t=sec(f);angle=radians(direction)
        U=Vector((-.58,.815,0)).normalized()
        V=Vector((0,0,1))
        z=-(U*cos(angle)+V*sin(angle))
        y=z.cross(V*cos(angle)-U*sin(angle)).normalized()
        articulated(t,a.arm[1],a.elbow[1],a.hand[1],Vector(p),(.71,-.801,-.911),Matrix((y.cross(z),y,z)).transposed())
        grip(a,1,t,amount,3)
        key(a.finger[1][0],t,r=(-33,54,0))
    return k

def stage_band():
    for i,x,y,yaw in [(-1,-1.28,-.084,-71),(0,.038,.752,0),(1,1.364,.086,-12)]:
        a=portrait(['Merlin','Lunasa','Lyrica'][i],.396 if i<0 else .352,.491,'puff')
        costume(a,i)
        rhythm(a,i,x,y,yaw)
        casters=[a.root]
        if i==0:trumpet(a)
        elif i>0:strings(a)
        else:casters.append(keys_player(a,x,y,yaw))
        for side in (-1,1):
            if i==0:
                phrases=[(111+n*.108,tuple(.276+.12*cos(n*2.41+j) for j in range(5))) for n in range(73)]
            elif i>0:
                phrases=[(111+n*.115,tuple(.341+.18*cos(j*1.7+n*1.8) for j in range(5))) for n in range(60)]
            else:
                phrases=[(111+n*.125,tuple(.212+.146*sin(1.42*n+j*2.1) for j in range(5))) for n in range(61)]
                phrases.extend([(118.88,.36),(119.06,.56),(119.19,.37),(119.36,.063),(119.6,.03)])
            knuckles(a,side,phrases)
        ground_shadow(casters,.81,.318,5*i)

def build():
    scene=shot(sec(3325),sec(3594),'Prismriver',1)
    tracking()
    with relay.theatre() as band:
        stage_band()
    band.park(out_at=120.81)
    with Set('Relay',0) as ears:
        chen=portrait('Chen',.344,.344,'puff',0)
        leaps.rebound(chen,0,10.08)
        leaps.cat(chen,0)
    ears.park(in_at=119.24,out_at=125.2)
    scene['long_take_start']=3325;scene['long_take_end']=3593
    scene['long_take_notes']='V5.3 • Prismriver isolated stage with Chen hand-off. Camera and limb rigs in metres.'
    for f,title in [(3354,'Kick • entrance'),(3365,'Raise instruments'),(3395,'Bell high L'),
                    (3420,'Bell high R'),(3448,'Bell high L'),(3478,'Full stroke'),
                    (3487,'Return bow'),(3497,'Low scroll'),(3505,'Change string'),
                    (3524,'Brass solo'),(3563,'Lift wrist'),(3577,'Open palm')]:
        scene.timeline_markers.new(title,frame=f)
    stage.finish()
