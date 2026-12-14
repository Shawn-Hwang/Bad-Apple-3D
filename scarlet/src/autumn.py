"""From the opening eye at 140 s to the ribbon at 203.5 s.

All distances in metres. Time is in absolute score seconds. Articulated
characters share the cast module. Fabrics are modelled in local coordinates
with explicit pleating, radial ribs and deformable wind controls.
"""
from stage import *
from cast import actor
import stage
from autumn_stage import convey, quill_to_horn, portrait, contour_to_plumes, backpack, atlas, gourd_cord
from autumn_seams import (eyelid, iris, Set, export_take, nectar_skirt, carry_doll, butterfly, shape,
                           weave_spindle, rebound_to_reimu)
from overlap import follow_through
cam=Set.record
from autumn_motion import evaluate, hand_shift, keep_contact, plant, pose_track

D=(-1,1)
motion=[
    (141.91,142.28,.65),(145.04,145.39,.51),(146.36,146.64,.85),(147.17,147.47,.86),
    (149.34,150.21,.62),(151.32,151.94,.75),(152.12,152.68,.93),(153.04,153.52,.95),(153.91,154.44,.9),
    (154.79,155.35,.5),(155.48,156.04,.59),(159.41,160.90,.86),(161.58,162.04,.68),(162.04,163.22,.43),(165.22,165.76,.75),
    (167.71,168.1,.55),(173.43,174.89,.57),(176.01,176.57,.64),(178.52,179.25,.71),(180.12,180.56,.86),
    (181.66,182.31,.6),(185.32,185.9,.7),(186.48,187.27,.77),(188.42,188.96,.57),(203.26,203.5,.7)
]

def camera(*keys):
    for k in keys: cam(*k)

def bend(o,*keys):
    for t,*ang in keys:
        key(o,t,r=tuple(ang+[0]*(3-len(ang))))

def move(o,*keys):
    for t,*xyz in keys: key(o,t,p=xyz)

def size(o,*keys):
    for t,*xyz in keys:key(o,t,s=xyz if len(xyz)>1 else xyz[0])

def focus(*keys):
    for k in keys: fx(*k)

def curl(a,i,t,d,spread=0):
    for j,f in enumerate(a.finger[i]):
        key(f,t,r=((j-2)*spread,i*d*(.55 if j==0 else 1),0))

def pose(a,i,*keys):
    # sagittal extension, elbow angle, wrist angle, upper arm abduction
    for k in keys:
        t,u,e,w,y,z,twist=(list(k)+[0]*6)[:7]
        key(a.arm[i],t,r=(u,-i*y,z))
        key(a.elbow[i],t,r=(e,0,0))
        key(a.hand[i],t,r=(w,0,twist))

def arm(a,i,*keys):
    # 2-link analytic IK in the character's sagittal plane, Euler result
    # keyed on the actual upper-arm, forearm and wrist controls
    for k in keys:
        t,f,z,pitch,roll=(list(k)+[0]*2)[:5]
        dz=1.53-z
        e=acos(min(1,max(-1,(dz**2+f**2-.33**2-.30**2)/(.66*.30))))
        u=-atan2(f,dz)+atan2(.30*sin(e),.33+.30*cos(e))
        u,e=degrees(u),-degrees(e)
        pose(a,i,(t,u,e,pitch-u-e,0,0,roll))

def grip(a,i):
    return node('Palm pivot',a.hand[i],(0,-.01,-.08))

def skin(name,parent,rows,c=None,loop=True):
    n=len(rows[0])
    return mesh(name,parent,[v for row in rows for v in row],
        [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
          for j in range(len(rows)-1) for i in range(n if loop else n-1)],c)

def shadow(width=.5,white=False):
    return ball('Ground contact',None,(0,.05,-.012),(width,width*.8,.009),
                  .12 if white else .34,n=40)

def canopy(head):
    hat=node('Boundary • scalloped bonnet',head,(0,0,.05))
    def hem(t):
        r=.66+.017*cos(9*t)
        return r*cos(t),r*sin(t),-.10+.034*cos(9*t)+.024*cos(3*t)
    ring=[hem(2*pi*i/126) for i in range(126)]
    skin('Shirred satin brim',hat,[[(x*k,y*k,h+z*k*k) for x,y,z in ring] for k,h in [(.21,.15),(.46,.117),(.72,.075),(.9,.022),(.985,0),(1,-.025),(.983,-.046),(.956,-.044)]],1)
    lathe('Crown',hat,[(0,.295,.295),(.136,.26,.26),(.23,.21,.21),(.264,.13,.13),(.281,.017,.017)],1,40)
    for i in range(9):
        pts=[]
        for j in range(17):
            x,y,z=hem(2*pi*(i+j/16)/9)
            pts.append((x*1.03,y*1.03,z-.03-.10*sin(pi*j/16)))
        tube('Festoon',hat,pts,.008,1)
    rod('Finial',hat,(0,0,.26),(0,0,.485),.044,.003,1)
    tube('Spiral',hat,[((.079-i*.0016)*cos(i*.54),(.079-i*.0016)*sin(i*.54),.29+i*.0043) for i in range(39)],.009,1)
    return hat

def handfan(base):
    f=node('Concertina',base)
    for i in range(18):
        off=i/17-.5
        leaf=node('Rib %02d'%i,f)
        for t,deg in [(145.5,3),(145.61,79),(145.74,86),(146.15,86),(146.4,95),(147.2,103)]:
            key(leaf,t,r=(0,deg*off,0))
        rod('Bamboo',leaf,(0,0,-.025),(0,0,.365),.004,.006,1)
        mesh('Pleated leaf',leaf,[(x*z,y*z,z) for z in [.03,.19,.372+.005*(i%2)] for x,y in [(-.061,.023),(0,-.012),(.061,.023)]],[(0,1,4,3),(1,2,5,4),(3,4,7,6),(4,5,8,7)],1)
    return f

TAKE_A=[
    (140,142.10,'Opening eye'),
    (142.1,147.37,'Fan of the boundary'),
    (147.37,154.27,'Cloud dancers'),
    (154.27,155.12,'Counterpoint'),
    (155.12,159.78,'Wind report'),
    (159.78,161.02,'Spinning nib')]

def first_take():
    shot(*TAKE_A[0],0)
    # The iris is a real volume just above the crown. Its ring rolls down
    # into the scalloped folds as the camera tilts out of the zenith.
    S=1/.134
    screen=node('Eyelid cradle',stage.pivot,s=S)
    eyelid(screen)
    panel=box('Outer field',screen,(0,5,0),(7,.1,7),1)
    size(panel,(142.03,7,.1,7),(142.14,.00001))
    size(screen,(142.17,S),(142.24,.000001))
    with Set('I • Zenith',1,S,(-1.012,0,1.516),(0,-4,1.222)) as first:
        iris(screen)
        yukari()
    with Set('II • Turntable',1) as second:
        heaven()
    with Set('III • Raven',0,.3,(1.009,0,1.446),(8.565,1.21,1.749),-43) as third:
        free,local,wings=journalist()
    first.park(out_at=147.85)
    second.park(in_at=147.1)
    third.park(in_at=154.68,out_at=161.36)
    contour_to_plumes(wings)
    import lapel
    lapel.fall(second.o)
    lapel.fold(second.o)
    second.park(out_at=155.72)
    first.camera()
    second.camera()
    third.camera()
    stage.camera.location.y=-74
    return third,free,local

def yukari():
    a=actor('Yukari',c=1,hair=.99,skirt=.89,sleeve='puff')
    size(a.root,(140,.00001),(140.49,.00001),(140.75,1))
    h=canopy(a.head)
    size(a.skirt,(142.1,1,1,.93))
    shade=shadow(.68,True)
    size(shade,(141.44,.001),(141.86,.55,.44,.009),(142.6,.68,.53,.01))
    move(a.root,(147.18,0,0,0),(147.448,.048,0,0),(147.79,.27,0,0))
    bend(a.root,(140,0,0,-80),(141.48,0,0,-27),(142.1,0,0,15),(142.7,0,0,90),(143.4,0,0,207),(144,0,0,312),(144.7,0,0,446),(145.48,0,0,630),(147,0,0,630))
    bend(h,(140,0),(141.73,0),(142.1,3,0),(142.92,-9,-7),(143.45,6,11),(144.25,-11,-7),(144.9,3,9),(145.35,-18,-6),(145.9,-16,3),(146.44,-13,2),(146.68,-25,-1),(147.15,-27,1))
    bend(a.skirt,(142.1,0),(143,5,8),(143.7,-8,11),(144.45,3,9),(145.22,-7,12),(145.68,2,-3),(146.7,-2))
    bend(a.hair,(142,8,13),(143.1,14,7),(143.95,6,13),(145.25,5,16),(145.74,1,-5),(146.05,3,1))
    bend(a.head,(140,0),(141.7,0),(142.1,3),(143.25,1,-6),(144.55,-3),(145.25,-11),(145.75,0),(146.23,-5),(146.57,4))
    opening=node('Trailing aperture',None,(0,2,2.4))
    lathe('Last glimmer',opening,[(0,.001,.001),(.069,.021,.021),(.2,.104,.104),(.59,.375,.375),(.93,.49,.49),(1.46,.53,.53),(4,.54,.54)],1,48)
    size(opening,(142.01,.00001),(142.1,2.8),(142.69,1.29),(143.35,.91),(144,.80),(144.5,.19,.8,1),(144.76,.001,.8,1))
    move(opening,(142.01,.19,.54,3.83),(142.1,.03,.5,2.79),(142.6,0,.32,2.36),(143.6,0,.32,2.4),(144.6,0,2,2.46))
    arm(a,-1,(142,.14,1,-180),(144.87,.17,1.01,-180),(145.34,.28,1.35,-180),(145.58,.32,1.31,-180),(145.94,.35,1.308,-180),(146.19,.465,1.45,-180),(146.38,.492,1.57,-180),(146.53,.625,1.50,-90),(147.18,.63,1.524,-90),(147.31,.606,1.554,-90),(147.49,.524,1.71,-94),(147.62,.453,1.836,-99),(147.85,.356,1.862,-105))
    curl(a,-1,142,65)
    pose(a,1,(141.4,4,-31,9,16),(143.3,14,-54,12,24),(144.7,11,-42,14,11),(145.49,4,-56,11,16),(146.31,7,-46,7,9))
    curl(a,1,144.2,19,3)
    curl(a,1,146.09,42,1)
    follow_through(a,141.58,147.67,.34)
    bend(a.body,(141,0),(144.91,-1,2,-4),(145.42,3,-2,-8),(146.29,4,1,5),(146.56,1,0,-3),(147.18,0))
    f=handfan(grip(a,-1))
    bend(f,(142,0,180,-90),(145.46,0,180,-90),(145.7,0,177,-90),(146.08,0,185,-90),(146.4,0,130,-90),(146.535,0,180,-90),(147.214,0,180,-90),(147.267,0,156,-90),(147.321,0,122,-90),(147.37,0,105,-90),(147.49,0,101,-90),(147.72,0,84,-90))
    size(f,(142,.25,.3,1),(145.49,.25,.3,1),(145.63,1),(146.67,1.078,1,1.108),(147.15,1.164,1,1.173),(147.55,1))
    camera((140,0,1.85,4.8,0,90),(141.1,0,1.85,4.8,0,90),(141.72,-.041,1.855,3.309,0,67,21),(141.948,-.046,1.91,3.049,0,46,35),(142.1,-.056,2.015,3.03,0,31,24),(142.34,-.02,1.917,3.36,0,13),(143.28,0,1.78,3.7,0,7),(144.08,0,1.73,3.6,0,7),(144.88,0,1.76,3.58,0,7),(145.17,-.005,1.61,1.73,0,2),(145.94,-.142,1.463,1.136),(146.38,-.166,1.52,1.03),(146.64,-.55,1.51,.92),(147.118,-.923,1.53,.65),(147.24,-.966,1.523,.583),(147.335,-1.009,1.518,.546))
    focus((139.72,1.2),(139.86,.22),(140,.24),(140.5,.24),(141.75,.27),(142.1,1,.12),(143.1,.2,.04),(144.7,.3),(145.7,.16),(146.41,.16),(146.49,2.6),(146.58,.62),(147.24,.3),(147.3,1.38),(147.39,.47),(147.8,.26))

def wreath(a,kind):
    p=a.head
    if kind=='stone':
        ball('Brim',p,(0,0,.128),(.30,.287,.033),n=40)
        lathe('Boater',p,[(.12,.196,.196),(.201,.185,.185),(.225,.15,.15)],n=36)
        for i in D:
            ball('Peach',p,(i*.151,.035,.186),(.081,.078,.067))
            for k in [0,1]:
                tube('Leaves',p,[(.126*i,0,.19),(.19*i,-.014,.208),((.244+.093*k)*i,-.04,.333-.146*k)],[.02,.039,.001])
    else:
        for i in D:
            tube('Loop',p,[(.119*i+.125*i*cos(k*pi/18),.10,.065+.09*sin(k*pi/18)) for k in range(37)],.009)
            for k in D:box('Hair tie',p,(.204*i,.07,-.035+.02*k),(.031,.031,.047),r=(25,29*i,3))
    return p

def heaven():
    a=actor('Tenshi',hair=.888,skirt=.72,sleeve='puff')
    wreath(a,'stone')
    s=shadow(.52,True)
    size(a.root,(147.1,.00001),(147.167,.00001),(147.218,1))
    size(s,(147.1,.00001),(147.167,.00001),(147.233,.52,.416,.009))
    bend(a.root,(147.37,0,0,-24),(148.6,0,0,-44),(149.08,0,0,-87),(149.42,0,0,-226),(149.8,0,0,-491),(150.25,0,0,-783),(150.79,0,0,-888),(151.25,0,0,-900),(151.78,0,0,-873),(152.23,0,0,-896))
    bend(a.head,(147.37,4,-4,-15),(148.5,-1,0,-23),(149.1,0,8,-29),(149.67,-7,3,-45),(150.21,5,-7,-40),(150.91,4,0,-3),(151.63,-6,8,-37),(152.2,0,0,-5))
    bend(a.body,(147.37,-1,0,6),(148.74,1,3,4),(149.07,6,3,-9),(149.3,-3,2,-19),(149.7,-5,-6,-6),(150.05,3,7,-13),(150.47,-4,-3,6),(150.94,1,0,0))
    bend(a.skirt,(147.37,0,5),(148.65,0,10),(149.43,-11,22),(149.78,-6,6),(149.97,-12,18),(150.48,0,-4),(150.82,4,3),(151.12,1,0))
    size(a.skirt,(149.17,1),(149.54,1.35,1.29,.879),(149.72,1.586,1.526,.653),(149.94,1.611,1.613,.768),(150.37,.97,.99,1.02),(150.61,1.14,1.09,.97),(150.94,1))
    bend(a.hair,(147.37,3,-4),(148.36,7,-2),(149.12,9,-6),(149.48,18,-38),(149.86,12,-57),(150.28,9,-11),(150.66,14,14),(151.1,3,-4),(151.84,4,10),(152.21,1,0))
    for i in D:
        pose(a,i,(147.37,20,-47,0,32 if i==1 else 7),(149,26,-44,14,27),(149.4,0,-13,8,67),(149.71,6,-5,2,95),(149.99,0,-14,13,69),(150.38,4,-15,8,9),(151,17,-34,9,12),(151.34,-20,-92,10,19))
        bend(a.leg[i],(147,-4*i,-5*i),(149.05,-7*i,-3*i),(149.7,-12*i,6*i),(150.18,-6*i,2*i),(150.56,-2*i,-3*i))
        bend(a.knee[i],(149,0),(149.74,8+6*i),(150.38,4))
    # The outside hand settles on the belt before the pirouette.
    bend(a.elbow[1],(147.37,-52,55),(148.49,-44,49),(149.04,-31,37),(149.33,-12,2))
    bend(a.leg[-1],(148.74,-6,1),(149.26,-21,7),(149.68,-17,10),(150.13,-9,-2))
    bend(a.knee[-1],(148.74,8),(149.26,36),(149.68,58),(150.15,24))
    bend(a.foot[-1],(148.74,4),(149.68,21),(150.18,-14))
    move(a.root,(148.62,0,0,0),(149.133,.03,0,-.054),(149.45,-.012,.006,.011),(149.82,-.015,.013,.029),(150.2,.014,0,-.046),(150.54,0,0,0))
    pose(a,1,(151.48,-14,-104,19,50),(151.8,-9,-132,-1,69),(152.13,-6,-135,-5,68))
    bend(a.elbow[1],(151.38,-91),(151.81,0,-109),(152.12,-1,-102))
    curl(a,1,151.48,27,2)
    ball('Fruit',a.hand[1],(-.02,0,-.17),.035)
    tube('Leaf',a.hand[1],[(-.02,0,-.17),(-.02,.04,-.206),(-.02,.05,-.25)],[.003,.016,.001])
    # Two later pans land on matching headroom and an echoed hand-on-hip.
    b=actor('Iku',hair=.94,skirt=.79,sleeve='puff')
    wreath(b,'heaven')
    move(b.root,(147.37,4,0,0))
    size(b.root,(147.29,.000001),(147.76,1))
    c=actor('Tenshi',hair=.89,skirt=.72,sleeve='puff')
    wreath(c,'stone')
    move(c.root,(147.37,8,0,0))
    size(c.root,(147.29,.000001),(147.76,1))
    for model in [b,c]:
        pose(model,-1,(147.37,21,-56,-5,38),(153.1,17,-43,-10,31))
        bend(model.elbow[-1],(147.37,-57,-51),(153,-43,-58))
        bend(model.head,(147.37,1),(153.4,0),(153.89,5,2,-3))
    portrait(c,True)
    portrait(b)
    camera((147.37,0,1.222,4.05,0,0),(147.95,0,1.35,4.058,0,7),(148.52,0,1.002,2.48,0,2),(149.18,0,1.074,2.37),(149.81,.023,1.119,2.3),(150.27,0,1.336,1.98),(150.94,0,1.7,1.07),(151.54,0,1.76,.99),(152.115,0,1.765,1.05),(152.34,2,1.739,1.11),(152.56,4,1.72,1.132),(152.977,4,1.72,1.132),(153.218,6,1.73,1.11),(153.45,8,1.765,1.12),(153.91,8,1.765,1.12),(154.073,8.263,1.784,.938),(154.27,8.403,1.771,.821))
    focus((149.1,.26),(149.69,1),(150.3,.3),(152.1,.25),(152.23,3.5),(152.68,.25),(153,.25),(153.16,4.5),(153.53,.25),(153.94,.25),(154.16,4),(154.27,2))

    # A fourth seat at the end of the row. The camera stays with Tenshi
    # from the smile to her profile, revealing her neighbour from the side.
    d=actor('Iku',hair=.94,skirt=.74,sleeve='puff')
    wreath(d,'heaven')
    portrait(d)
    size(d.root,(147.29,.000001),(147.76,1))
    tube('Woven loop',d.head,[(.126,.018+.215*cos(tau*j/36),.173+.081*sin(tau*j/36)-.094*cos(tau*j/36)) for j in range(37)],.009)
    tube('Curling scarf',d.body,[(.018,-.048,.563),(.031,-.145,.549),(.017,-.206,.511),(.009,-.207,.506),(.011,-.185,.481),(.043,-.148,.47),(.034,-.11,.442)],[.015,.012,.009,.008,.011,.017,.037])
    for mdl,i,x in [(c,-1,8),(d,1,9.242)]:
        move(mdl.root,(153.86,x,0,0),(154.23,x,0,0),(154.47,8.565+i*.402,0,0),(154.747,8.565+i*.409,0,0),(154.892,8.565+i*.368,0,0),(155.009,8.565+i*.384,0,0),(155.182,8.565+i*.382,0,0),(155.313,8.565+i*.591,0,0),(155.46,8.565+i*.93,0,0),(155.702,8.565+i*.84,0,0))
        bend(mdl.root,(153.83,0,0,0),(154.24,0,0,-i*74),(154.45,0,0,-i*90),(155.02,0,0,-i*90))
        bend(mdl.head,(153.914,2,0,-i*6),(154.19,3,0,-i*13),(154.44,5),(154.68,-1 if i<0 else 5),(155.13,-7))
        bend(mdl.body,(153.8,0),(154.03,1,1,-7*i),(154.35,4,0,2*i),(154.57,0))
        follow_through(mdl,153.87,155.32,.65)
    camera((154.49,8.565,1.797,.647),(154.703,8.565,1.801,.633),(154.889,8.565,1.771,.457),(155.02,8.565,1.748,.367))
    focus((154.3,1.96),(154.49,.26),(154.8,.27),(155.05,.86))
    from autumn_flow import whirling_silk
    whirling_silk(a)
    follow_through(a,147.28,152.27,.77)

def wing(a,i):
    w=node('Raven wing',a.body,(i*.12,.08,.44))
    rows=[]
    for k in range(39):
        t=k/38
        dx=.08*i*t
        y=.99*t
        z=.183*sin(1.05*pi*t)-.209*t
        rows.append([(dx+.067*sin(j*pi/8),y,z+(.118+.052*sin(pi*t))*(1-t**4)*cos(j*pi/8)) for j in range(16)])
    skin('Mantle',w,rows)
    for k in range(32):
        t=k/32
        y=.038+.921*t
        z=.173*sin(1.05*pi*t)-.196*t
        length=.077+.535*sin(pi*t)**2.1
        v=.105+.37*t**2
        x=.075*i*t+.023*cos(13*t)
        tube('Primary %02d'%k,w,[(x,y,z),(x,y+v*.15,z-length*.38),(x,y+v*.55,z-length*.79),(x,y+v,z-length*(1+.065*cos(2.4*k)))],[.039,.048,.028,.0007],n=8)
    bend(w,(155.12,-12,4,29*i),(155.9,2,0,14*i),(157.9,-3,0,8*i),(159.3,7,0,16*i))
    return w

def journalist(flight=False):
    a=actor('Aya',hair=.335,skirt=.47,sleeve='puff')
    bend(a.root,(155.12,0,0,-90))
    wings=[]
    move(a.root,(155,-.238,0,0),(155.406,-.238,0,0),(155.746,-.081,0,0),(156.078,0,0,0))
    cap=lathe('Tokin',a.head,[(.18,.107,.1),(.296,.078,.067),(.299,.054,.051)],n=6)
    for i in D:
        tube('Side cord',a.head,[(i*.083,-.052,.207),(i*.174,-.098,.1),(i*.203,-.096,-.124)],.006)
        ball('Pom',a.head,(i*.203,-.096,-.134),.028)
        curl(a,i,155.12,74)
        wings.append(wing(a,i))
    bend(a.head,(155.12,26),(157.3,16),(157.83,22),(158.41,-4),(158.9,-7),(159.58,6))
    arm(a,-1,(155.12,.365,1.29,-121),(157.85,.378,1.294,-121),(158.52,.437,1.198,-113),(159.13,.503,1.094,-113))
    book=node('Reporter’s notebook',grip(a,-1),(0,-.008,-.053),r=(-18,0,0))
    box('Stack',book,(0,0,0),(.087,.03,.14))
    for i in D: box('Cover',book,(0,.033*i,0),(.093,.006,.145))
    for j in range(10):rod('Stitch',book,(.017*j-.081,-.03,-.15),(.017*j-.081,.03,-.15),.004)
    keys=[]
    for k in range(16):
        keys.append((155.12+k*.185,.304+.011*cos(1.35*k),1.385+.022*sin(1.7*k),-135))
    arm(a,1,*keys,(158.12,.224,1.454,-137),(158.53,.257,1.479,-135),(159,.283,1.575,-131),(159.32,.294,1.615,-125),(159.61,.287,1.648,-118),(159.78,.31,1.703,-121))
    p=node('Pen seat',grip(a,1))
    bend(p,(155.12,0,-137,90),(157.45,0,-131,90),(158.31,0,-137,90),(159.01,0,-111,90),(159.47,0,-73,90),(159.78,0,-31,90))
    bend(a.hair,(155.12,-16),(157.8,-11),(158.4,-2),(159.6,-8))
    curl(a,1,159.55,73)
    curl(a,1,159.73,-7,5)
    # Both arms converge on the same notebook page. The tip traverses the
    # paper in its local coordinates even if the left hand moves.
    hand_shift(a,-1,[(155.12,(0,-.167,.08)),(157.85,(0,-.167,.08)),(158.52,(0,-.097,0)),(159.13,(0,0,0))])
    strokes=[]
    for n,(t,*_) in enumerate(keys):
        tip=Vector((-.056+.007*n,-.039,-.077+.015*sin(n*2.86)+.004*n))
        strokes.append((t,lambda tip=tip:book.matrix_world@tip,1))
    strokes.append((158.12,(0,0,0),0))
    keep_contact(a,1,p,(-.143,0,0),strokes)
    # The physical quill is unparented. Match the palm up to the instant
    # of release, then let a common spin and ballistic arc span both shots.
    launch=[]
    for t in sorted(set([k[0] for k in keys]+[155.68,157.45,158.12,158.31,158.53,159,159.15,159.32,159.47,159.56,159.61])):
        evaluate(t)
        launch.append((t,p.matrix_world.copy()))
    free=node('Quill • living spiral')
    pose_track(free,launch)
    m=launch[-1][1]
    origin=m.translation
    local=node('Free spin')
    key(local,159.61,p=origin,r=(0,0,0))
    shift=node('Quill centre',local,p=-origin)
    free.parent=shift
    for t,x,z,angle in [(159.68,-.364,1.963,69),(159.78,-.462,2.327,141),(159.92,-.513,2.829,250),(160.11,-.474,3.259,360),(160.26,-.386,3.401,454),(160.45,-.310,3.36,570),(160.65,-.293,3.109,752),(160.78,-.269,2.836,862),(160.83,-.264,2.706,869),(160.9,-.259,2.487,869),(161.02,-.253,2.118,869)]:
        key(local,t,p=(x,origin.y,z),r=(0,angle,0))
    size(free,(160.59,1),(160.83,.961),(161.02,.941))
    # The arm opens in a small overshoot, then recoils.
    pose(a,1,(159.89,-91,-50,26),(160.16,-63,-43,16),(160.75,4,-85,0))
    bend(a.head,(159.73,-4),(160.17,-21),(160.65,-9))
    camera((155.12,1.009,1.446,1.224,0,0,43),(155.401,1.009,1.436,1.142,0,0,40),(155.612,.948,1.264,1.156,0,0,34),(155.825,.756,1.257,1.292,0,0,24),(156.04,.477,1.55,1.33),(156.38,.189,1.546,1.367),(156.85,-.124,1.535,1.23),(157.98,-.192,1.523,1.22),(158.86,-.191,1.534,1.09),(159.32,-.326,1.651,.661),(159.65,-.348,1.751,.51),(159.73,-.377,1.93,.592),(159.80,-.352,2.106,.63),(159.92,-.352,2.431,.608),(160.15,-.352,3.217,.539),(160.45,-.352,3.414,.427),(160.72,-.352,3.015,.363),(160.83,-.352,2.744,.32),(161.02,-.352,2.204,.227))
    focus((155.12,.32),(155.52,.25),(158.9,.26),(159.62,.74),(159.78,2.2),(160.16,1.8),(160.55,2.1),(160.97,.5))

    return free,local,wings

def horn(h,i):
    # Rounded spiral and two raised turns, shared across the cut.
    path=[(0,0,0,.064),(.119,.009,.095,.055),(.286,.029,.21,.038),
          (.36,.038,.272,.032),(.40,.04,.302,.029),(.44,.04,.329,.025),
          (.476,.04,.349,.021),(.493,.04,.359,.019),(.514,.04,.373,.015),
          (.538,.04,.389,.012),(.56,.04,.413,.008),(.577,.04,.437,.0003)]
    items=[tube('Spiral',h,[(x*i,y,z) for x,y,z,r in path],[r for x,y,z,r in path],n=16)]
    for x,z,r in [(.4,.302,.029),(.511,.369,.019)]:
        items.append(ball('Twist',h,(i*(x+.017),.04,z),(.79*r,r,r),n=16))
    return items

def drink():
    a=actor('Suika',hair=1.238,skirt=.56,sleeve='bare')
    portrait(a)
    bend(a.root,(161.02,0,0,-90))
    for i in D:
        h=node('Spiral horn',a.head,(i*.129,.026,.129),(0,0,i*52))
        horn(h,i)
        bend(h,(161.02,0,0,i*52),(164.43,0,0,i*52),
             (165.55,18,-i*22,i*48),(166.23,19,-i*18,i*51),(167.36,17,-i*19,i*52))
        if i==1:seat=h
        ball('Ribbon',a.head,(i*.136,.195,.073),(.13,.097,.123),r=(35,24*i,-14*i))
        tube('Ribbon tail',a.head,[(i*.032,.155,.08),(i*.133,.241,.064),(i*.185,.303,-.064)],[.033,.068,.001])
    bend(a.hair,(161,-11),(162.3,2),(163.3,15),(164.2,9),(165.29,7),(166,42),(167.25,53))
    bend(a.head,(161,31),(161.75,14),(162.02,15),(162.6,0),(163.39,-7),(164,-3),(164.5,-9),(165.11,-12),(165.69,-55),(166.32,-44),(167.28,-47),(167.7,-53),(168.11,-72))
    from autumn_flow import pour
    pour(a)
    pose(a,-1,(161,21,-18,4),(161.84,37,-74,31,18),(162.287,54,-96,42,14),(162.69,55,-102,42,16),(163.21,56,-96,40,17),(164.05,53,-94,39,16),(164.72,54,-95,39,15),(165.8,29,-45,4))
    curl(a,-1,161.81,16,2)
    arm(a,1,(161,.22,1.08,-150),(162,.274,1.15,-150),(162.29,.408,1.395,-150),(162.82,.456,1.53,-150),(163.6,.421,1.56,-150),(164.04,.441,1.56,-150),(164.59,.416,1.58,-150),(165.11,.451,1.555,-150),(165.49,.467,1.751,-150),(165.84,.423,1.9,-150),(166.39,.412,1.92,-150),(167.37,.439,1.97,-150),(167.9,.505,1.884,-150),(168.26,.543,1.804,-150))
    curl(a,1,161,66)
    hand_shift(a,1,[(t,(0,d,0)) for t,d in [(161,0),(162,.026),(162.29,.124),(162.82,.18),(163.6,.19),(164.04,.19),(164.59,.19),(165.11,.188),(165.49,.086),(165.84,0),(166.39,0)]])
    pivot=node('Counter rotation',grip(a,1),r=(150,0,0))
    axis=node('Wrist centre',pivot,r=(0,0,90))
    g=node('Hyotan',axis)
    move(g,(161,-.184,0,.083),(162,-.136,0,-.078),(162.294,-.155,0,.078),(162.531,-.19,0,.159),(162.76,-.196,0,.209),(163.5,-.219,0,.199),(164.8,-.223,0,.194),(165.15,-.161,0,.208),(165.71,.137,.096,.396),(166.23,.157,.116,.372),(166.68,.152,.124,.363),(167.31,.194,.148,.359),(167.61,.208,.152,.371),(167.9,.192,.154,.435),(168.26,.196,.154,.533))
    bend(g,(161,0,35),(162.05,0,47),(162.37,0,86),(162.76,0,104),(163.34,0,101),(164,0,104),(164.57,0,99),(165.21,0,103),(165.8,0,173),(166.17,0,178),(166.82,0,174),(167.51,0,173))
    ball('Flask',g,(0,0,0),(.196,.19,.216),n=36)
    ball('Bulb',g,(0,0,.246),(.147,.147,.167),n=36)
    lathe('Glazed lip',g,[(.33,.086,.086),(.401,.032,.032),(.45,.024,.024),(.454,.017,.017)])
    # Pivot the flask about the lips for the held beat, then release it
    # above the face. The chain is a hierarchy, propagating the wrist's
    # change in angular velocity toward its loose end.
    lip=lambda:a.head.matrix_world@Vector((0,-.164,-.116))
    keep_contact(a,1,g,(0,0,.454),[(t,lip,k) for t,k in [(162,0),(162.29,0),(162.68,.81),(162.82,1),(163.14,1),(163.6,1),(164.04,1),(164.32,1),(164.59,1),(165.11,1),(165.28,.64),(165.49,0),(165.84,0)]])
    hand_shift(a,1,[(t,(0,dy,0)) for t,dy in [(165.49,0),(165.84,.081),(166.39,.076),(166.65,.069),(167.12,.047),(167.37,.041),(167.9,.042),(168.26,.04)]])
    from autumn_motion import limb
    limb((a.arm[1],a.elbow[1],a.hand[1]),[(t,(0,0,0)) for t in [162.68,162.82,163.14,163.6,164.04,164.32,164.59,165.11]],(.33,.30),(.467,.0,-.277))
    # A second solve through the hold also constrains the small
    # interpolation errors between the large actions.
    correction=[((f-1)/30,lip,1) for f in range(4886,4955,2)]
    keep_contact(a,1,g,(0,0,.454),correction)
    # The first few centimetres of lift must also clear the nose.
    # Lift the whole forearm on an arc, then draw the neck of the flask
    # a little farther out in its loop before the last bead detaches.
    depart=[]
    easing=[]
    for f,dx,dz in [(4954,0,0),(4956,-.018,.004),(4958,-.046,.014),
                    (4959,-.061,.021),(4960,-.078,.028),(4962,-.101,.044),
                    (4964,-.108,.061),(4966,-.108,.065),(4968,-.099,.059),
                    (4970,-.072,.043),(4972,-.041,.026),(4974,-.016,.011),
                    (4976,0,0)]:
        t=(f-1)/30
        evaluate(t)
        depart.append((t,Vector((dx*.76,0,dz*.86))))
        easing.append((t,g.location.copy()+Vector((dx*.374,0,dz*.14))))
    for t,p in easing:key(g,t,p=p)
    hand_shift(a,1,depart)
    gourd_cord(axis,g)
    chain=node('Chain',axis)
    bend(chain,(162,0,26),(162.44,0,-12),(162.91,0,9),(163.32,0,-5),(163.78,0,3),(164.68,0,-2),(165.48,0,5),(165.9,0,15),(166.27,0,-10),(166.79,0,6),(167.14,0,-3),(167.46,0,2))
    for j in range(18):
        theta=radians(50 if j%2 else -25)
        joint=node('Flexible link',chain,(0,0,-.072 if j else 0))
        phase=j*.023
        for t,k in [(162,-2),(162.44,2.22),(162.91,-1.8),(163.32,.93),(163.78,-.7),(164.68,0),(165.48,-1),(165.9,-2.52),(166.27,2),(166.79,-1.1),(167.14,.6),(167.46,0)]:
            key(joint,t+phase,r=(k*.34,k,0))
        chain=joint
        tube('Link',chain,[(.021*cos(k*pi/9)*cos(theta),.021*cos(k*pi/9)*sin(theta),.052*sin(k*pi/9)) for k in range(19)],.008,n=7)
    drop=node('Tear',g,(0,0,.451))
    nectar=lathe('Nectar',drop,[(0,.001,.001),(.001,.001,.001),(.003,.0013,.0013),(.006,.0018,.0018),(.009,.0025,.0025),(.013,.004,.004),(.018,.007,.007),(.022,.009,.009),(.027,.011,.011),(.031,.011,.011),(.035,.009,.009),(.038,.006,.006),(.0395,.003,.003),(.04,.0001,.0001)])
    nectar.shape_key_add(name='Neck')
    pearl=nectar.shape_key_add(name='Round')
    for v in pearl.data:
        theta=atan2(v.co.y,v.co.x)
        t=v.co.z/.04
        radius=.011*sqrt(max(0,1-(2*t-1)**2))
        v.co=(radius*cos(theta),radius*sin(theta),.026+.039*(t-.5))
    for t,k in [(167.57,0),(167.96,.98),(168.3,1)]:
        pearl.value=k
        pearl.keyframe_insert('value',frame=frame(t))
    size(drop,(167.21,.001),(167.74,.514),(167.96,.514,.514,.31),(168.45,1.34,1.34,.71))
    move(drop,(167.22,0,0,.451),(167.73,0,0,.453))
    # The wrist reaches away as the head draws back into the negative
    # space. The camera follows the droplet between them.
    move(a.root,(167.72,0,0,0),(167.94,.033,0,0),(168.27,.082,0,0))
    move(drop,(167.78,.003,0,.462),(167.9,.005,-.852,.481),(168.13,.005,-.85,.526),(168.51,.018,-.85,.63))
    camera((161.02,.107,2.433,.349,0,0,-69),(161.16,.11,2.399,.443,0,0,-67),(161.31,-.089,2.26,.609,32,12,-41),(161.47,0,2.04,.912,79,22,-5),(161.64,-.065,1.778,1.256,62,9,-3),(161.92,-.077,1.614,1.479,28),(162.284,-.086,1.556,1.461,13),(162.624,-.044,1.614,1.435,12),(163.076,-.032,1.633,1.395,9),(163.55,-.036,1.645,1.395,8),(164.85,-.071,1.655,1.391,7),(165.7,-.208,1.754,1.241),(166.65,-.214,1.846,.94),(167.21,-.239,1.892,.565),(167.66,-.228,1.894,.321),(167.91,-.228,1.892,.146),(168.06,-.222,1.876,.089),(168.23,-.221,1.841,.093),(168.367,-.223,1.819,.137))
    focus((161.02,.7),(161.4,1.5),(162.2,.27),(165.26,.24),(165.57,.81),(166,.35),(168.06,.61),(168.47,1.25))

    # Settle on each beat as she lifts the vessel. The grip stays
    # closed since the complete arm and bottle inherit the same sway.
    move(a.root,(161.84,0,0,0),(162.636,-.018,-.01,-.016),
         (163.071,.006,0,.012),(163.505,.023,.016,-.019),(163.94,.011,.01,.007),
         (164.375,-.016,-.022,-.016),(164.81,.004,-.011,.006),(165.245,.014,0,-.021),
         (165.68,.009,.002,.017),(166.115,-.003,0,-.007),(166.55,.004,0,.008),(166.98,0,0,0))
    atlas(a)
    follow_through(a,161.11,167.4,.27)
    return drop,nectar,seat

TAKE_B=[(161.02,168.52,'Last drop from the gourd'),(168.52,174.3,'The doll'),(174.3,180.58,'Headlong')]

def second_take(third,free,local):
    with Set('IV • Over the shoulder',0,35.533,(-.223,-.85,1.807),(0,0,1.621)) as fourth:
        drop,nectar,seat=drink()
    with Set('V • The strings',0) as fifth:
        alice,doll,strings,carrier=marionette()
    fifth.park(in_at=168.19,out_at=174.5)
    nectar_skirt(drop,nectar,alice,carrier)
    fourth.park(in_at=161.033,out_at=168.267)
    with Set('VI • Flight',0,.382,(-.379,0,1.608),(-1.743,0,.145)) as sixth:
        dive(doll,strings)
    # The first five seconds have a much larger world scale than the
    # miniature. The long lens travels toward the miniature before tilting.
    sixth.park(in_at=168.33,out_at=188.63)
    fourth.camera()
    fifth.camera()
    sixth.camera()
    stage.camera.location.y=-104
    stage.camera.data.clip_end=340
    for t in [168.23,168.367]:
        evaluate(t)
        p=stage.pivot.location.copy()
        p.y=0
        key(stage.pivot,t,p=p)
    rig=convey(fourth,fifth,sixth,third)
    evaluate(161.033)
    move(rig,(160.603,600,0,0),(160.7,*rig.location))
    quill_to_horn(free,local,seat)

def marionette():
    a=actor('Alice',hair=.389,skirt=.765,sleeve='puff')
    b=actor('Shanghai • Nitori',hair=.895,skirt=.664,sleeve='bare',hat='none')
    butterfly(b)
    for m in [a,b]:
        tube('Hairband',m.head,[(.218*cos(j*pi/24),-.027,.235*sin(j*pi/24)) for j in range(25)],.021)
    for i in D:
        pose(b,i,(168.52,5,-13,0,13),(172.4,1,-21,0,9),(173.42,-7,-11,0,5),(173.76,-25,-15,0,9),(173.98,-18,-21,0,10),(174.23,-13,-19,0,13))
        arm(a,i,(168.52,.24,1.246,-96),(170.01,.288,1.22,-98),(170.69,.34,1.303,-103),(171.2,.341,1.314,-104),(172.07,.347,1.196,-80),(172.84,.391,1.083,-59),(173.39,.433,1.064,-69),(173.58,.466,1.033,-63),(173.83,.455,1.068,-57))
        curl(a,i,168.52,39)
        bend(a.leg[i],(168.52,12*i,2*i),(170.32,1*i,.3*i))
    bend(a.root,(168.52,0,0,39),(169.42,0,0,188),(170.19,0,0,254),(170.68,0,0,270))
    bend(a.head,(168.52,23),(170.72,12),(171.4,17),(172.31,-7),(172.74,-13),(173.18,5))
    bend(a.skirt,(168.52,8,4),(169.56,-6,13),(170.53,4,-3),(171.31,0))
    bend(a.hair,(168.52,4,12),(170.4,-13,-6),(171.01,-11,5),(171.7,-16,0),(172.6,14,1))
    s=shadow(.54)
    s.location=(.15,.24,-.01)
    size(s,(168.52,.001),(169.04,.001),(169.6,.54,.43,.008))
    b.root.parent=a.root
    size(b.root,(168.52,.344),(171.15,.351),(172.41,.395),(173.62,.397),(174.3,.373))
    move(b.root,(168.52,0,-.38,.864),(170.51,0,-.443,.978),(171.19,0,-.433,.955),(172.25,0,-.453,.749),(172.96,0,-.495,.609),(173.39,0,-.502,.614),(173.58,0,-.483,.535),(173.91,0,-.573,.391),(174.3,0,-1.218,-.125))
    bend(b.root,(168.52,0,0,180),(170.68,4,0,180),(171.92,-4,2,180),(173.12,1,1,180),(173.5,-12,0,180),(173.828,-46,0,180),(174.29,-69,0,180))
    bend(b.hair,(173.4,0),(173.72,-9),(174.08,-27),(174.26,-19))
    for i in D:
        bend(b.knee[i],(173.1,19),(173.67,4),(174.16,5+4*i))
        bend(b.leg[i],(173.1,-4,3*i),(173.63,-13,-5*i),(174.29,-6+6*i,-6*i))
    bend(a.hair,(172.32,3),(172.92,1),(173.28,-4))
    bend(b.skirt,(173.43,4),(174.24,-13))
    size(b.skirt,(168.52,.978,.978,1.12),(173,1,1,1.08),(174.2,1.15,1.31,1.21))
    # Dolly and doll move in different parent spaces. Solve both hands
    # on the little waist until her weight slips past the fingertips.
    bend(a.body,(168.52,0),(170.83,3),(171.42,2),(172.81,2),(173.49,5),(173.68,9),(174.04,4))
    for i in D:
        station=Vector((-.163*i,.015,.99))
        times=[168.52,169.23,170.01,170.51,170.69,171.2,171.67,172.07,172.25,172.84,172.96,173.25,173.39,173.5,173.58]
        targets=[(t,lambda:b.root.matrix_world@station,1) for t in times]
        targets.extend([(173.63,lambda:b.root.matrix_world@station,.41),(173.72,(0,0,.018),0),(173.83,(0,0,0),0)])
        keep_contact(a,i,a.hand[i],(0,0,-.09),targets)
        curl(a,i,173.47,44)
        curl(a,i,173.65,20,2)
        curl(a,i,173.77,-7,4)
        curl(a,i,174.13,9,3)
    camera((168.467,0,1.613,4.87,0,19),(168.6,0,2.308,4.868,0,64),(168.89,0,2.671,4.88,0,79),(169.32,0,2.11,5.016,0,61),(169.87,0,1.86,3.635,0,34),(170.52,-.048,1.311,2.458,0,5),(170.93,-.173,1.449,2.109),(171.69,-.197,1.458,1.617),(172.3,-.255,1.439,1.234),(172.92,-.325,1.485,.959),(173.38,-.481,1.41,.84),(173.61,-.689,1.096,.919),(173.82,-.979,.749,1.014),(174.04,-1.374,.476,1.244),(174.19,-1.593,.315,1.364))
    focus((168.52,.95),(169.21,1.09),(170.42,.32),(173.42,.26),(173.79,1.55),(174.21,2.4))

    # Retain the old doll placement as an editable spatial guide. Its
    # world poses are transferred to the common airborne mass control.
    anchor=b.root.copy()
    stage.scene.collection.objects.link(anchor)
    anchor.name='String endpoints'
    carriage=node('Fluid body')
    a.root.parent=carriage
    follow_through(a,168.64,174.05,.48)
    return a,b,anchor,carriage

def dive(a,anchor):
    # One head and one pair of articulated arms throughout the fall.
    visor=ball('Visor',a.head,(0,-.158,.047),(.19,.153,.024),n=30)
    size(visor,(173.83,.00001),(174.17,.091,.087,.015),(174.53,.19,.153,.024))
    for i in D:
        lathe('Water cuff',a.elbow[i],[(-.273,.043,.053),(-.268,.046,.054),(-.239,.044,.053),(-.222,.042,.049),(-.068,.057,.062),(.018,.055,.057)],n=20)
        lathe('Fitted sleeve',a.arm[i],[(-.363,.059,.061),(-.318,.063,.066),(-.116,.077,.078),(-.018,.075,.081)],n=20)
    bend(a.hair,(174.43,10),(175.03,12),(175.8,2),(176.52,18),(177.15,4),(177.49,22),(178.42,3),(179.17,34),(179.75,-6))
    size(a.skirt,(174.3,1.08,1.05,1.1),(175.24,1.03,1.06,1.03),(175.81,1.34,1.43,.908),(175.966,1.52,1.54,.757),(176.2,1.58,1.5,.94),(177.11,1.14,1.14,1.04),(179.2,.94,.93,1.12))
    backpack(a)
    # Rotation around centre of mass. Local translation leaves feet fixed on contact.
    pivot=node('Airborne centre')
    a.root.parent=pivot
    a.root.animation_data_clear()
    key(a.root,174.3,p=(0,0,-1),s=1)
    bend(a.root,(174.3,0,0,-270),(175.08,0,0,-258),(175.51,0,0,-163),(175.91,0,0,-94),(176.38,0,0,-90))
    bend(pivot,(174.3,0,-62),(174.65,0,-38),(175.06,0,-18),(175.42,0,-6),(175.86,0,-2),(176.43,0,-4),(178.61,0,-3),(178.9,0,-51),(179.39,0,-182),(179.88,0,-177),(180.44,0,-184))
    move(pivot,(174.3,0,0,1.129),(174.61,0,0,.827),(174.79,0,0,.85),(175.06,0,0,.937),(175.38,0,0,.967),(175.56,0,0,.989),(175.74,-.038,0,.918),(175.95,-.166,0,1.055),(176.1,-.259,0,.981),(176.22,-.366,0,.899),(176.41,-.6,0,1.064),(177.21,-1.269,0,1.119),(178.45,-1.743,0,1.074),(179.13,-2.215,0,.52),(179.88,-2.275,0,-.674),(180.18,-2.277,0,-3.518),(180.35,-2.277,0,-5.065),(180.58,-2.277,0,-6.807))
    carry_doll(a,anchor,pivot,Set.current.basis)
    sh=shadow(.473)
    move(sh,(174.3,.45,0,-.003),(175.4,.183,0,-.003),(176.2,-.24,0,-.003),(176.75,-.84,0,-.003),(177.23,-1.18,0,-.003))
    size(sh,(174.3,.002),(174.48,.401,.122,.006),(174.9,.568,.29,.015),(175.47,.491,.301,.017),(176.63,.574,.332,.022),(177.07,.001))
    bend(a.body,(173.6,0),(174.3,-7),(174.96,-14),(175.45,-7,1,-9),(175.74,9,6,-15),(175.94,7,-4,13),(176.19,13,4,-11),(176.41,7,-5,12),(176.78,14,3,-9),(177.1,14),(178.57,28),(179.1,15),(179.5,3))
    bend(a.head,(173.4,2),(174.21,-3),(174.3,-7),(174.95,2),(175.56,7),(176.25,11),(177.31,-17),(178.18,-5),(179.22,26),(180,-8))
    bend(a.skirt,(174.3,-13,3),(175.16,-19,-7),(175.61,4,6),(175.98,13,-16),(176.26,17,14),(176.46,14,-14),(177.1,19,6),(179.01,-15,-5),(180,0,0))
    for i in D:
        bend(a.leg[i],(174.3,-12*i,3*i),(174.7,18*i,5*i),(175.6,-12*i,-2*i),(175.96,-32*i),(176.34,35*i),(176.68,-38*i),(177.15,33*i),(178.16,-28*i),(179.09,23*i),(179.51,3*i))
        bend(a.knee[i],(174.3,3),(175.6,4),(175.91,30-23*i),(176.27,38-33*i),(176.6,36+29*i),(177,41-31*i),(178.8,41+21*i),(179.68,7))
    # Roll from the first heel into a toe-off, compress into the turn
    # and recover with two alternating high-knee steps.
    bend(a.foot[-1],(174.3,-15),(174.66,-7),(174.82,-8),(175.36,6),(175.57,23),(175.79,27),(175.96,-4),(176.23,-5),(176.45,24),(176.93,-14),(178.4,11))
    bend(a.foot[1],(174.3,-14),(174.83,11),(175.37,-7),(175.62,-9),(175.81,8),(175.98,24),(176.2,23),(176.41,-17),(176.68,-7),(177.09,18),(178.4,5))
    plant(a,-1,pivot,174.72,175.26,[(174.53,0),(174.7,.81),(174.79,1),(174.98,1),(175.1,1),(175.26,.88),(175.41,.64),(175.60,0)])
    plant(a,1,pivot,175.51,175.78,[(175.36,0),(175.51,.66),(175.6,1),(175.74,1),(175.82,.69),(175.91,0),(175.96,0)])
    plant(a,-1,pivot,176.1,176.24,[(175.96,0),(176.08,.77),(176.14,1),(176.22,1),(176.27,.83),(176.34,0)])
    pose(a,1,(174.36,-37,-18),(174.54,-39,-21),(174.87,-23,-13),(175.4,3,-12),(175.87,-57,-91),(176.02,-34,-106),(176.21,28,-61),(176.33,-17,-97),(176.49,-57,-88),(176.715,-32,-108),(177,-41,-103,-4),(177.29,-87,-50,8),(177.61,-110,-13,9),(178.3,-111,-16,5),(178.79,-96,-19,-3),(179.45,-171,-5,3),(180.37,-175,-5,-1))
    pose(a,-1,(174.36,-31,-16),(174.65,-20,-8),(175.33,17,-15),(175.69,26,-12),(176.05,29,-16),(176.42,-31,-39),(176.83,40,-53),(177.16,-59,-54,3),(177.46,-22,-56,2),(177.91,-7,-93,-4),(179.06,2,-33),(179.42,-12,-11))
    curl(a,1,174.3,26,1)
    curl(a,1,176.5,79,0)
    curl(a,1,177.29,12,6)
    curl(a,1,178.46,4,7)
    curl(a,1,179.42,11,3)
    bend(a.hand[1],(177.48,3,0,17),(177.93,-12,-2,4),(178.19,-7,1,-5),(178.41,-4,0,7),(178.82,17,0,11),(179.34,3,0,-5))
    for j,knuckle in enumerate(a.finger[1]):
        key(knuckle,178.41,r=((-23,-6,-2,8,19)[j],(50,4,9,11,22)[j],0))
    camera((174.3,-.379,1.724,3.581,4,11,-5),(174.71,-.239,1.46,3.343,2,25,-16),(175.51,-.087,1.159,2.782,0,14,-7),(176.11,-.24,1.022,2.584,0,10),(176.74,-.965,1.518,1.58),(177.34,-1.847,1.64,1.225),(177.75,-2.265,1.574,.751),(178.02,-2.475,1.425,.535,0,0,24),(178.32,-2.579,1.587,.463,0,0,8),(178.49,-2.672,1.605,.456,0,0,13),(178.635,-2.974,1.512,.513,0,0,17),(178.704,-3.111,1.317,.633,0,0,14),(178.805,-3.221,.93,.831,0,0,15),(178.889,-3.059,.512,1.059,0,0,6),(179.01,-2.791,.022,1.219,0,0,-4),(179.22,-2.291,-.302,2.894),(179.74,-2.35,-.73,4.53),(180.26,-2.282,-3.406,3.53),(180.58,-2.282,-4.075,3.45))
    focus((174.3,2),(174.86,.56),(175.73,.53),(176.23,1.28),(177.3,.35),(178.46,.71),(178.9,2),(179.4,.8),(180.12,1.3),(180.57,.56))
    from autumn_flow import running_silk
    running_silk(a)
    # At contact swap to a water-white duplicate of the articulated meshes.
    # Their own action and each parent joint are shared exactly with the diver.
    foam=node('Waterline silhouette')
    origin=node('Impact origin',None,(-2.282,0,-5.195))
    line=swell(origin)
    size(origin,(179.64,.000001),(179.85,1))
    pairs=[]
    for ob in list(a.root.children_recursive):
        if ob.type!='MESH':continue
        wet=ob.copy()
        bpy.context.scene.collection.objects.link(wet)
        wet.data=ob.data.copy()
        pairs.append((ob,wet))
        wet.material_slots[0].link='OBJECT'
        wet.material_slots[0].material=mat(1)
        wet.parent=foam
        follow=wet.constraints.new('COPY_TRANSFORMS')
        follow.target=ob
        follow.mix_mode='REPLACE'
        follow.owner_space='WORLD'
        follow.target_space='WORLD'
        displace=wet.constraints.new('COPY_LOCATION')
        displace.target=foam;displace.use_offset=True
        displace.target_space='LOCAL'
        wet.location=(0,0,0)
        wet.rotation_euler=(0,0,0)
        wet.scale=(1,1,1)
    # Project the exposed part of each wet mesh down onto the water
    # plane, in world space. Only the underwater half of the articulated
    # body inverts. The airborne half is still visible in the splash.
    move(foam,(180.1,0,321,0),(180.13,0,-3,0))
    clipping={}
    for ob,wet in pairs:
        if not wet.data.shape_keys:wet.shape_key_add(name='Unclipped')
        clipping[ob]=[]
    for f in range(5404,5414):
        t=f/30
        evaluate(t)
        z=line.matrix_world.translation.z+.011
        for ob,wet in pairs:
            m=ob.matrix_world.copy()
            inv=m.inverted_safe()
            pts=[m@v.co for v in ob.data.vertices]
            if max(p.z for p in pts)<z:continue
            cap=wet.shape_key_add(name='Waterline %04d'%(f+1),from_mix=False)
            for v,p in zip(cap.data,pts):
                p.z=min(z,p.z)
                v.co=inv@p
            clipping[ob].append((f,cap))
    for states in clipping.values():
        for f,cap in states:
            for offset,value in [(-1,0),(0,1),(1,0)]:
                cap.value=value
                cap.keyframe_insert('value',frame=f+1+offset)
    # The garden shares this very water line, plume and 182 travelling beads.


def swell(parent):
    line=node('Impact swell',parent)
    jet=lathe('Splash plume',line,[(0,.236,.169),(.23,.159,.177),(.68,.127,.095),(.978,.078,.066),(1.28,.022,.033),(1.4,.002,.002)],0)
    size(jet,(180.17,.01),(180.26,1.27,1,1.12),(180.35,1.09,1,2.89),(180.56,.45,.45,1.73))
    box('Surface',line,(0,0,-16),(5,.2,16),0)
    # The pressure ridge fans away from the contact point below the spray.
    swell_rows=[]
    for j in range(77):
        x=(j-38)*.095
        z=.17*exp(-x*x*.71)+.055*sin(8*x+.5)*exp(-x*x*.34)
        swell_rows.append([(x,-.15,-.22),(x,.15,-.22),(x,.15,z),(x,0,z+.039),(x,-.15,z)])
    skin('Crest',line,swell_rows,0)
    for k in range(31):
        x=(k-15)*.039
        tube('Spray',line,[(x,0,.0),(x*1.26,0,.176),(x*1.39,0,.19+(.43+.26*sin(k*.3)**2)*cos(k*1.24)**4)],[.151,.076,.001],0)
    size(line,(180.1,.55,1,.051),(180.17,.569,1,.167),(180.26,.59,1,.621),(180.55,1.13,1,1.23),(180.94,1.81,1,1.06))
    move(line,(180.145,0,-2,.754),(180.29,0,-2,1.31),(180.58,0,-2,1.76),(180.8,0,-2,2.37),(180.96,0,-2,3.11))
    # Once the swell covers frame it can move behind the next set.
    move(line,(181.08,0,-2,3.29),(181.17,0,12,3.29))
    blossoms(parent)
    return line


def build():
    second_take(*first_take())
    third_take()

TAKE_C=[(180.58,188.50,'Blossom wind'),(188.5,195.96,'Arc of the harvest'),
        (195.96,199.47,'Crown splash'),(199.47,203.5,'Shrine maiden returns')]

def third_take():
    bg(154.967,0);bg(155,1);bg(180.93,1);bg(180.967,0)
    with Set('VII • Garden',1,1,(-1.322,-.2,1.516),(.528,-.021,.762)) as garden_set:
        fabric=petals()
    with Set('VIII • Harvest',1) as harvest_set:
        arc,pts=harvest()
    weave_spindle(fabric,arc,pts)
    # Translate the pool under the real point instead of building a
    # substitute. The travelling camera will descend more than 20 m.
    point=(-.951,0,.093)
    with Set('IX • Pool',1,1,(0,0,.218),point) as pool_set:
        splash=ripple()
    with Set('X • Shrine',1,.344,(0,0,.521),(-.951,0,-20.325)) as shrine_set:
        reimu,visitor,slot,mirror=shrine()
    rebound_to_reimu(reimu,splash)
    harvest_set.park(in_at=188.16)
    garden_set.park(in_at=181.43,out_at=189.29)
    shrine_set.park(in_at=196.25)
    pool_set.park(in_at=195.08)
    for piece in [garden_set,harvest_set,pool_set,shrine_set]:piece.camera()
    if getattr(stage,'with_mirror',False):
        from mirror_link import bridge
        bridge(stage,reimu,visitor,slot,mirror)
    export_take(TAKE_A+TAKE_B+TAKE_C,'From the eyelid to a mirror. One continuous spatial stage.')

def parasol(parent):
    p=node('Parasol hinge',parent)
    stem=rod('Stem',p,(0,0,-.048),(0,0,1.126),.011,.008)
    hook=tube('Handle',p,[(.089*(1+cos(k*pi/18)),0,-.061-.089*sin(k*pi/18)) for k in range(18,-5,-1)],.018)
    bend(hook,(182,0,0,88),(185.9,0,0,90),(187.24,0,0,90))
    cloth=node('Fold',p,(0,0,1.023))
    rows=[]
    for j in range(19):
        u=j/18
        row=[]
        for k in range(144):
            a=k*tau/144
            r=.642*sin(1.37*u)*(1+.022*u*u*cos(12*a))
            z=-.414*(1-cos(1.37*u))+.038*u**6*cos(12*a)
            row.append((r*cos(a),r*sin(a),z))
        rows.append(row)
    silk=skin('Scalloped silk',cloth,rows)
    def gather(o,rib=None):
        o.shape_key_add(name='Shelter')
        closed=o.shape_key_add(name='Gather')
        for j,v in enumerate(closed.data):
            n,k=divmod(j,144 if rib is None else 10)
            k=k if rib is None else rib*12
            u=n/18
            a=k*tau/144
            r=(.011+.057*sin(pi*u)**1.19+.007*u)*(.917+.083*cos(12*a))
            offset=v.co.copy()-Vector(rows[n][k])
            v.co=Vector((r*cos(a),r*sin(a),-.811*u-.014*u**5*cos(a*12)))+offset
        for t,k in [(185.32,0),(185.56,.07),(185.756,.639),(185.89,.967),(186.01,1),(186.14,.98),(186.38,1)]:
            closed.value=k
            closed.keyframe_insert('value',frame=frame(t))
    gather(silk)
    for k in range(12):
        gather(tube('Spoke',cloth,[row[12*k] for row in rows],.005),k)
    # The folded spindle expands into the staff that Elly catches.
    sleeve=lathe('Wrapped silk',p,[(-.022,.042,.042),(.147,.055,.055),(.262,.041,.041),(.417,.029,.029),(.825,.006,.006)],1)
    size(sleeve,(187.37,.1,.1,1),(187.89,.71,.71,1),(188.3,1,1,1))
    size(cloth,(185.32,1),(185.61,1.14,1.14,1.26),(185.91,1),(186.63,.93,.91,1),(187.29,1),(188.4,1.05,1.05,1))
    bend(cloth,(182,0,0,0),(185.96,0,0,226),(187.72,0,0,276))
    size(stem,(188.267,1),(188.38,.0001,.0001,.0001))
    size(hook,(188.32,1),(188.48,.001))
    size(sleeve,(188.43,.0001))
    return p,cloth

def petals():
    return garden()

def blossoms(parent):
    # A burst with a different phase, tumbling axis and drift for each petal.
    rng=random.Random(1382)
    u=rng.uniform
    for j in range(182):
        x,y,z=u(-1,1),u(-1,1),u(-1,1)
        x*=sqrt(max(.09,1-z*z))*(.78+.27*z)
        off=u(0,.17)
        h=u(.031,.089)
        leaf=lathe('Blossom',parent,[(-1,.03,.01),(-.48,.3,.1),(.24,.451,.099,0,.11),(.849,.226,.065,0,.248),(1,.01,.01,0,.295)],1,n=7)
        # A plump drop opens into a curved petal without changing its
        # centre of mass. Outermost seeds blossom last.
        leaf.shape_key_add(name='Petal')
        bead=leaf.shape_key_add(name='Bead')
        for idx,v in enumerate(bead.data):
            k=idx%7
            jz=idx//7
            th=k*tau/7
            r=(.005,.526,.692,.421,.003)[jz]
            v.co=(r*cos(th),r*sin(th),(-.909,-.62,0,.736,.909)[jz])
        for t,k in [(180.54,1),(181.11+off,.75),(182.02+off,0)]:
            bead.value=k
            bead.keyframe_insert('value',frame=frame(t))
        move(leaf,(180.29,0,-3.54,.962),(180.46,.15*x,-3.58+.19*y,.56+.429*z),(180.58,.41*x,-3.55+.31*y,.74+.592*z),(181.145+off,.713*x,-3.48+.76*y,.834+.987*z),(182.13+off,1.84*x,1.128*y,1.7+1.57*z),(184.14,3.1*x-1.58,2*y,1+2*z),(186.09,4.5*x-3.025,.9*y,.82+2.22*z),(188.4,6*x-5,1.84*y,.26+2.21*z))
        size(leaf,(180.267+off*.5,.000001),(180.457+off*.49,.016),(180.58,.019),(181.2+off,.024),(182.22,h),(184.45,h*.86),(187.4,h*.44),(188.25,.001))
        bend(leaf,(180.58,u(-90,90),u(0,360),u(-180,180)),(184.21,u(404,876),u(-700,-150),u(100,900)),(188.3,u(1055,1585),u(-1210,-823),u(1120,1480)))

def garden():
    a=actor('Yuuka',hair=.414,skirt=.924,sleeve='puff')
    bend(a.root,(180.58,0,0,90))
    # The body yields to the sudden rotation about the shoulder.
    bend(a.body,(182.04,4),(183.48,2),(184.81,-4),(185.38,5),(185.96,7),(186.35,3),(186.68,-6),(186.89,-3),(187.14,4),(187.41,-1),(187.69,0))
    move(a.root,(180.58,-3.84,0,0),(182.29,-2.77,0,0),(182.84,-1.11,0,0),(183.68,-.375,0,0),(184.86,-.26,0,0),(185.6,-.129,0,0),(186.36,.021,0,0),(187.27,0,0,0))
    bend(a.head,(182.22,32),(184.17,16),(184.71,10),(185.42,26),(186.53,14),(187.07,-8),(187.72,8))
    bend(a.hair,(182.48,8),(183.58,18),(184.25,7),(184.81,15),(185.81,11),(186.21,17),(186.69,3),(187.21,21),(187.74,3))
    bend(a.skirt,(182.1,27,-5),(183.56,23,7),(184.32,29,-4),(185.26,19,8),(186.12,26,4),(187.43,14,0))
    arm(a,-1,(182,.153,1.297,-129),(184.2,.248,1.293,-126),(185.37,.336,1.223,-101),(185.89,.256,1.005,-58),(186.31,.278,1.02,-63),(186.61,.365,1.581,-139),(186.89,.101,2.137,-165),(187.21,-.598,1.592,-262),(187.7,-.627,1.545,-266),(188.4,-.627,1.526,-270))
    arm(a,1,(182,.14,1.205,-90),(184.83,.222,1.23,-112),(185.72,.286,1.094,-78),(186.31,.229,1,-44),(186.82,-.201,1.071,-3),(187.73,.205,1.014,-22))
    for i in D: curl(a,i,182,62)
    # Record hand position at the key poses; the wrist is the parasol pivot.
    p,cloth=parasol(grip(a,-1))
    for t,pitch,lean in [(182,-129,-19),(183.6,-127,-37),(184.68,-126,-44),(185.12,-112,-24),(185.43,-98,18),(185.71,-72,72),(185.99,-57,109),(186.31,-63,112),(186.61,-139,69),(186.89,-165,-8),(187.21,-262,-91),(187.73,-266,-87),(188.4,-270,-90)]:
        key(p,t,r=(lean-pitch,0,0))
    # The second hand closes the runner and immediately releases.
    keep_contact(a,1,a.hand[1],(0,0,-.081),[(t,lambda f=f:p.matrix_world@Vector((0,.011,f)),w) for t,f,w in [(182,.11,0),(183.6,.139,.38),(184.2,.151,.51),(184.83,.219,.78),(185.16,.242,.93),(185.37,.227,1),(185.54,.184,1),(185.72,.114,1),(185.95,.075,.51),(186.09,.06,0),(186.31,.06,0)]])
    curl(a,1,185.51,67)
    curl(a,1,185.86,33,3)
    curl(a,1,186.29,12,4)
    curl(a,1,186.91,31,2)
    # The palm is still below the fabric when the transfer starts.
    curl(a,-1,188.24,59)
    curl(a,-1,188.45,19,4)
    curl(a,-1,188.63,3,5)
    arm(a,-1,(188.64,-.56,1.27,-285),(188.95,-.43,1.08,-311))
    move(a.root,(188.46,0,0,0),(189.24,.94,.83,0))
    follow_through(a,182.34,188.19,.52)
    camera((180.58,0,1.12,3.45),(181.08,0,1.1,3.131),(181.66,0,1.37,2.25),(182.57,0,1.46,2.11),(183.41,0,1.384,2.47,15),(184.19,0,1.323,2.5),(185.21,0,1.306,2.52),(185.96,0,1.32,2.409),(186.92,0,1.376,2.43),(187.31,-.259,1.48,1.73),(187.62,-.513,1.537,1.424),(188.07,-.983,1.592,.778),(188.39,-1.282,1.591,.571))
    focus((180.58,.56),(181.18,.7),(181.97,1.6),(183.21,.37),(185.31,.39),(185.74,1.37),(186.21,.41),(186.94,2.3),(187.32,.52),(188.44,.29))

    return cloth

def crescent(arc):
    tube('Crescent',arc,[(-1.196-.135*sin(pi*k/48)+.273*(k/48)**5,0,-1.447*k/48) for k in range(49)],[(.143*(1-(k/48)**2)+.001,.034*(1-(k/48)**2)+.001) for k in range(49)],n=12)

def harvest():
    a=actor('Elly',hair=.51,skirt=.827,sleeve='puff')
    # The camera rounds Elly as she changes grip. Rotate her about the two
    # hands, keeping the contact point over the centre of the staff.
    path=node('Elly • arrival')
    move(path,(187.91,2.4,1.2,0),(188.21,.767,.379,0),(188.51,.168,.044,0),(188.75,.051,0,0),(188.94,0,0,0))
    turn=node('Heel turn',path,(.542,0,0))
    a.root.parent=turn
    key(a.root,188.5,p=(-.542,0,0),r=(0,0,90))
    move(a.root,(188.5,-.542,0,0),(188.95,-.542,0,-.056),(189.16,-.542,0,-.071),(189.79,-.542,0,-.027),(190.08,-.542,0,-.052),(190.63,-.542,0,0))
    for i in D:
        bend(a.leg[i],(188.5,-7*i),(189.09,-18+6*i),(189.67,-7*i),(189.96,-12+12*i),(190.53,-3*i))
        bend(a.knee[i],(188.5,2),(189.09,34),(189.67,9),(189.96,25),(190.53,3))
    bend(a.hair,(188.5,-31),(189.06,-33),(189.52,-18,-12),(190.11,7,-38),(190.62,9,17),(190.99,-7,-6),(191.42,3,3),(192.17,1,0))
    bend(a.skirt,(188.5,0),(189.66,6,9),(190.17,-8,-23),(190.66,3,11),(191.06,-2,-4),(191.63,0))
    bend(turn,(188.5,0,0,-180),(189.38,0,0,-180),(189.79,0,0,-145),(190.08,0,0,-67),(190.46,0,0,0))
    move(turn,(188.5,.542,0,0),(189.4,.542,0,0),(189.83,.479,0,0),(190.19,.568,0,0),(190.53,.542,0,0))
    lathe('Straw hat',a.head,[(.063,.284,.297),(.083,.31,.321),(.098,.271,.294),(.114,.215,.204),(.187,.201,.191),(.24,.155,.158),(.263,.068,.058)],n=42)
    for i in D:
        for k in range(5):
            z=-.054-k*.071
            ball('Braid',a.head,(.157*i,.177,z),(.095,.107,.103))
    bend(a.body,(188.5,29),(189.32,29),(189.95,5),(190.53,-3),(191.41,1),(193.86,3))
    bend(a.head,(188.5,22),(189.97,2),(190.69,-18),(191.54,-16),(192.21,-8,2,-6),(192.69,-12,-3,-2),(193.46,-15),(193.88,-12),(194.56,-16))
    bend(a.body,(192.2,-2,-3,1),(192.62,.5,1,1),(193.09,2,4,-2),(193.55,-.5,2,2))
    move(a.root,(191.10,-.553,0,-.011),(191.53,-.545,.012,0),(192.02,-.527,.024,-.014),
         (192.46,-.535,.016,0),(192.89,-.556,-.008,-.017),(193.31,-.548,0,-.005),(193.9,-.542,0,0))
    for i in D:
        arm(a,i,(188.29,.258,1.672,-51),(188.5,.403+.057*i,1.545+.052*i,-36),(188.65,.467+.065*i,1.374,-27),(188.97,.5+.068*i,1.132+.041*i,-22),(189.43,.514+.065*i,1.161+.041*i,-22),(189.97,.289+.092*i,1.117,-61),(190.2,.241+.064*i,1.121,-48),(190.39,.278+.091*i,1.217,-66),(190.78,.229+.109*i,1.304-.09*i,-108),(191.46,.238+.116*i,1.311-.099*i,-108))
        curl(a,i,188.37,28,3)
        curl(a,i,188.71,16,3)
        curl(a,i,188.94,9,4)
        curl(a,i,189.24,67,1)
    # A single sweeping stylized crescent and a matching curved staff.
    arc=node('Long arc')
    pts=[]
    for j in range(67):
        u=j/66
        pts.append((-1.322+2.183*u,.016*cos(pi*u),.132*sin(pi*u)-.197*u-.782*u**4-.037*exp(-((u-.161)/.068)**2)))
    # The same folded parasol mesh extends along this centreline.
    knot=node('Echo at the rim',arc,(-1.322,0,0))
    tube('Flourish',knot,[(.164,0,.007),(0,0,.007),(-.071,0,.044),(-.038,0,.087)],[.048,.048,.021,.002])
    size(knot,(188.37,.00001),(188.68,.45),(188.99,1))
    crescent(arc)
    size(arc,(188.16,1))
    move(arc,(188.5,1.171,-.021,.757),(188.96,1.15,-.016,.774),(189.37,1.145,-.021,.822),(189.96,.271,.045,1.177),(190.49,.114,0,1.558),(190.96,.06,0,1.614),(191.86,.038,0,1.639),(194,.023,0,1.634),(194.84,-.028,0,1.54))
    bend(arc,(188.5,0,-1),(189.36,0,-1),(189.98,0,7),(190.64,0,4),(191.43,0,0),(194.12,0,0))
    # Hold the two contacts on the curved centreline. Their separation
    # contracts as the near palm slides over the top, then opens again.
    def clasp(x):
        u=(x+1.322)/2.183
        return arc.matrix_world@Vector((x,.016*cos(pi*u),.132*sin(pi*u)-.197*u-.782*u**4-.037*exp(-((u-.161)/.068)**2)))
    for i in D:
        targets=[]
        for t,x,span,load in [(188.5,-.566,-.108,0),(188.65,-.573,-.109,0),(188.76,-.553,-.112,.317),(188.93,-.556,-.113,1),(188.97,-.556,-.113,1),(189.2,-.556,-.113,1),(189.43,-.552,-.112,1),(189.62,-.317,-.071,1),(189.82,.063,.101,1),(189.97,.197,.164,1),(190.08,.217,.168,1),(190.2,.231,.156,1),(190.39,.249,.139,1),(190.58,.244,.129,1),(190.78,.259,.126,1),(191.07,.266,.13,1),(191.46,.273,.131,1),(192.03,.281,.127,1),(192.35,.282,.124,1),(192.57,.282,.124,1),(193.05,.278,.124,1),(193.42,.279,.124,1),(193.86,.282,.124,1),(194.84,.271,.123,1)]:
            targets.append((t,lambda x=x+span*i:clasp(x),load))
        keep_contact(a,i,a.hand[i],(0,0,-.087),targets)
    camera((188.5,.523,.849,.539,1),(188.92,.564,.934,.599,12),(189.28,.557,.969,.68,13),(189.58,.404,1.053,.989,9),(189.93,.038,1.206,1.681),(190.19,-.218,1.326,1.751),(190.5,-.378,1.36,1.671),(191.08,-.213,1.381,1.644),(191.72,-.082,1.415,1.498),(192.4,-.028,1.453,1.34),(193.81,-.032,1.491,1.246),(194.4,-.529,1.327,1.19),(194.93,-.823,1.012,.981),(195.33,-1.197,.504,.837),(195.74,-1.017,.166,.751),(195.96,-.962,.113,.652))
    focus((188.5,.3),(188.91,1.35),(189.25,.26),(190.26,.74),(191.22,.21),(194.05,.27),(194.76,.98),(195.8,.35))

    move(path,(194.37,0,0,0),(195.56,.187,0,0),(196.35,.244,0,0))
    follow_through(a,188.25,195.1,.47)
    return arc,pts

def ripple():
    neck=lathe('Surface tension',None,[(-1,.007,.007),(-.55,.005,.005),(-.28,.004,.004),(0,.002,.002)])
    move(neck,(195.96,0,0,.22))
    size(neck,(195.82,.00001),(195.96,.35,.35,.004),(196.022,1,1,.022),(196.062,.35,.35,.034),(196.098,.001,.001,.004))
    drop=node('Falling pearl')
    ball('Pearl',drop,(0,0,0),1,n=32)
    move(drop,(195.96,0,0,.217),(196.028,0,0,.202),(196.087,0,0,.167),(196.21,0,0,.026),(196.57,0,0,-1.451),(197.31,0,0,-9.29),(197.8,0,0,-17.665),(197.94,0,0,-20.2))
    size(drop,(195.82,.0001),(195.96,.003),(196.037,.008,.008,.012),(196.12,.012),(196.71,.022),(197.31,.046),(197.82,.067),(197.94,.001))
    splash=node('Milk crown',None,(0,0,-20.2))
    rows=[]
    for j in range(12):
        u=j/11
        row=[]
        for k in range(198):
            th=tau*k/198
            prong=u**3*(.5+.5*cos(18*th))**4
            r=.16-.045*sin(pi*u)+.056*prong
            row.append((r*cos(th),r*sin(th),.187*u+.067*prong))
        rows.append(row)
    crown=skin('Splash crest',splash,rows)
    size(crown,(197.79,.001),(197.961,.82,.82,.739),(198.112,1),(198.289,1.26,1.26,.47),(198.433,.68,.68,.001),(198.53,.001))
    for i in range(18):
        th=tau*i/18
        d=node('Satellite',splash)
        ball('Bubble',d,(0,0,0),1,n=14)
        move(d,*[(t,r*cos(th),r*sin(th),z) for t,r,z in [(198.066,.137,.158),(198.31,.379,.289),(198.55,.571,.231),(198.734,.684,.036)]])
        size(d,(198.06,.001),(198.32,.027),(198.62,.031),(198.72,.023),(198.79,.001))
    for j in range(3):
        ring=tube('Wave',splash,[(cos(k*pi/64),sin(k*pi/64),0) for k in range(129)],.72)
        t=[198.122,198.561,199.109][j]
        size(ring,(t,.001),(t+.142,.163,.163,.127),(t+.233,.27,.27,.169),
             (t+.406,.413,.413,.087),(t+.599,.574,.574,.041),(t+.819,.672,.672,.017))
        # Radial diffusion reduces the section as well as the height.
        slim=shape(ring,'Dissipation',[(t+.061,0),(t+.193,.555),(t+.42,.811),(t+.584,.965),(t+.724,1)])
        for n,v in enumerate(slim.data):
            q=pi*(n//10)/64
            v.co=(cos(q),sin(q),0)
    base=ball('Pool',splash,(0,0,0),.001,n=48)
    size(base,(197.79,.001),(197.9,.21,.21,.016),(198.1,.209,.209,.018),(198.47,.0001),(198.81,.001,.001,.001),(199.36,.156,.156,.021))
    # A co-moving dolly overtakes the drop once before it hits the pool.
    for t in [195.96,196.21,196.57,196.78,197.11,197.31,197.54,197.8,197.9]:
        bpy.context.scene.frame_set(round(t*30)+1)
        z=next((k for k in drop.animation_data.action.fcurves if k.array_index==2 and k.data_path=='location')).evaluate(round(t*30)+1)
        dy=.071 if t<196.3 else .28*cos((t-196.55)*pi/.7)
        if t==195.96:cam(t,-.011,.238,.652)
        else:cam(t,0,z+dy,.91,0,0 if t<197.79 else 19)
    # Rebound is the same scale and position as the next figure's crown.
    camera((198.09,0,-19.956,.981,0,24),(198.327,0,-19.91,1.052,0,27),(198.586,0,-19.810,1.061,0,27),(198.863,0,-19.767,1.099,0,25),(199.15,0,-19.691,1.102,0,20),(199.33,0,-19.637,1.109,0,17),(199.47,0,-19.607,1.118,0,13))
    focus((197.51,.49),(197.93,1.13,.1),(198.25,.51),(198.575,1.67),(199.2,.84))

    return splash

def shrine():
    a=actor('Reimu')
    bend(a.root,(199.47,0,0,-180),(201.25,0,0,-180),(201.89,0,0,-212),(202.76,0,0,-269),(203.35,0,0,-270))
    move(a.root,(199.21,0,0,.191),(199.567,0,0,.189),(200.3,0,0,.18),(201.27,0,0,0))
    move(a.hat,(199.32,0,0,.102),(200.38,0,0,.089),(201.67,0,0,.031),(202.31,0,0,0))
    bend(a.head,(199.47,23),(200.51,11),(201.55,0),(202.16,-7,5,-18),(202.78,-15,0,-4),(203.33,-13),(203.5,-14))
    bend(a.hair,(199.47,0),(201.62,3,-2),(202.36,11,15),(202.95,5,-6),(203.5,4,0))
    for i in D:
        pose(a,i,(199.47,4,-5,0,1),(200.076,1,-6,0,1),(201.28,3,-6,0,2),(201.81,11,-8,1,28),(202.4,47,-11,7,22),(202.95,19,-9,0,9),(203.5,5,-8,0,5))
        curl(a,i,201.22,25)
        curl(a,i,201.96,4,7)
    # A little of the water's upwards momentum remains in the
    # low sleeve folds. Pull the cuff clear of the flaring hem.
    for elbow in a.elbow.values():
        for sleeve in elbow.children:
            if sleeve.name.startswith(('Bell sleeve',)):
                size(sleeve,(199.245,.978,1,.91),(199.667,1,1,.95),(200.895,1))
    size(a.hat,(199.47,.781,.97,.315),(200.67,.89,.96,.57),(201.61,.96,.93,.84),(202.92,.97,.97,.91),(203.5,1))
    size(a.skirt,(199.34,1.21,1.08,1.24),(199.64,1.18,1.013,1.26),(200.37,1.09,1.03,1.18),(201.28,1))
    for loop in a.hat.children_recursive:
        if not loop.name.startswith('Gathered loop'):continue
        drape=shape(loop,'Silk unfolds',[(199.31,0),(199.56,1),(200.71,.689),(201.733,0)])
        for v in drape.data:
            x,y,z=v.co
            tilt=abs(x)/.321
            v.co.z-=.327*tilt**2
            v.co.y+=.061*tilt**2
    move(a.root,(203.19,0,0,0),(203.5,1.51/3,0,0))
    # The returning partner is already behind the moving white slit.
    # Both actors share the next take's relative size, pose and line of sight.
    mirror=node('Reversal',None,(0,.324,(5.188+2.09)/3),(0,180,0),1/3)
    visitor=actor('Marisa',c=0)
    visitor.root.parent=mirror
    bend(visitor.head,(203.5,-2))
    for i in D:
        pose(visitor,i,(203.5,3,-4,-9,90))
        for j,f in enumerate(visitor.finger[i]):
            key(f,203.5,r=((-25*.82 if not j else (j-2.3)*6*.82),i*2*(.45 if not j else .81+.07*j),0))
    size(mirror,(202.85,.00001),(202.95,1/3))
    slot=box('Mirror opening',None,(0,2,1.4),(.000001,.1,3))
    move(slot,(202.867,0,2,2.46),(203.17,0,2,2.331),(203.35,0,2,1.764),(203.5,0,2,1.71))
    size(slot,(202.95,.000001,.1,.011),(203.2,.055,.1,.149),(203.35,.102,.1,.801),(203.5,.408/3,.1,1.101))
    camera((199.51,0,2.261,3.256,0,12),(199.87,0,2.258,3.019),(200.23,0,2.227,2.889),(201.21,0,1.936,2.68),(201.95,0,1.762,2.39),(202.79,0,1.704,1.398),(203.5,0,5.188/3,3.68/3))
    focus((199.47,.95),(200.14,.32),(203.2,.27),(203.49,1.84))
    return a,visitor,slot,mirror
