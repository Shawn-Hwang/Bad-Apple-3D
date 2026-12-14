"""Volume, twists and moving ends for Elly and the mirror partners."""
from stage import *
from finish_mesh import lock,turn as rounded
from closing_motion import t,turn,travel,sample
from cast import bow
from autumn_stage import portrait

def remove_children(node,prefix):
    for o in list(node.children):
        if o.name.startswith(prefix):
            for v in list(o.children_recursive)[::-1]:bpy.data.objects.remove(v,do_unlink=True)
            bpy.data.objects.remove(o,do_unlink=True)

def field_hat(a):
    # Flat crown, angled brim, little bow on the left side of the hat.
    # Only a corner of it is visible in profile as the head lifts.
    h=node('Straw • woven crown',a.head,(0,0,.002),(-7,0,0))
    rounded('Straw hat',h,[(.027,.20,.20),(.045,.229,.225),(.087,.208,.212),(.177,.187,.172),(.208,.176,.155),(.224,.126,.125),(.23,.024,.02)],1,64)
    brim=rounded('Rolled brim',h,[(.024,.211,.207),(.036,.293,.302),
          (.059,.321,.339),(.088,.323,.341),(.103,.306,.324),(.111,.208,.219)],1,64)
    for v in brim.data.vertices:
        x,y,z=v.co
        v.co.z+=.012*(y/.32)**2+.006*(x/.32)**3
        v.co.y-=.004
    bow(h,1,(.174,.009,.144),.54,(6,-8,-21))
    side=next(o for o in h.children if o.name.startswith('Butterfly'))
    turn(side,(5693,6,-22,-21),(5704,6,-21,-14),(5716,37,-2,-7),(5740,34,-4,-8))
    turn(h,(5679,-3,4),(5697,-5,1),(5703,-4,-6),(5715,-10,1),
         (5724,-11,0),(5787,-12,0),(5823,-11,1))

def elly(a):
    """Profile turn: the temple tucks under the cheek. The nape is a
    rolled low chignon with three wrapped locks and a few loose wisps.
    """
    portrait(a)
    field_hat(a)
    a.head.scale=(.978,.983,1.071)
    a.head.location.z=.757
    a.head.location.y=.033
    # Tuck the necklace under the low chignon, which falls to the clavicle.
    for i in (-1,1):
        travel(a.arm[i],(5675,.185*i,0,.507),(5698,.183*i,0,.48),
               (5713,.179*i,0,.452),(5739,.18*i,-.013,.409),(5806,.18*i,-.013,.398))
    for o in a.head.children:
        if o.name.startswith('Nasal bridge'):
            for v in o.data.vertices:
                v.co.y-=.014*max(0,min(1,(.1-v.co.z)/.13))
    # Push the fringe away from the nose, with tips separated by depth.
    for o in a.head.children:
        if o.name.startswith('Bangs'):
            for v in o.data.vertices:
                x,y,z=v.co
                fall=max(0,(.111-z)/.145)
                v.co.y-=fall**1.3*.021*max(0,-y/.204)
                v.co.z-=.017*fall
    for j in range(11):
        u=(j-5)/5
        m=sin(j*2.4)
        x=.093*u
        k=.011*m+.032*abs(u)
        lock('Forelock • wind point',a.head,[
            (-.016-k,.0008,.0008,x+.021,-.223-.012*m),
            (.004-k*.6,.01,.01,x+.009,-.212),
            (.054,.027,.023,x,-.181),
            (.11,.023,.02,x,-.149)],1,j,.45*u,front=True)
    remove_children(a.hair,('Layered tress','Back • volume'))
    rounded('Rolled under • nape',a.hair,[(-.268,.036,.047,0,.131),
       (-.238,.121,.103,0,.14),(-.174,.156,.119,0,.153),
       (-.088,.193,.123,0,.138),(.031,.201,.122,0,.081),(.123,.158,.09,0,.062)],1,48)
    # The rolls sit on either side of the neck. Pivots retain volume
    # while their outer curls swing half a beat behind the face.
    for side in (-1,1):
        nape=node('Chignon • wind '+str(side),a.hair,(.109*side,.101,-.104))
        for j in range(3):
            phi=j*tau/3
            pts=[];radius=[]
            for k in range(35):
                u=k/34
                theta=phi+tau*u*1.27
                pts.append((side*(.009+.039*cos(theta)),
                        .019+.084*sin(pi*u)+.037*sin(theta),
                        .062-.294*u+.022*cos(theta)))
                radius.append(.044+.048*sin(pi*u)**.71)
            tube('Rolled knot',nape,pts,radius,1,n=14)
        turn(nape,(5684,-16,-7*side),(5698,-4,-12),(5706,11,-14),
             (5714,4,16),(5726,-3,-6),(5746,1,2),(5805,0),(5830,4,3))
        cheek=node('Braid • temple root',a.head,(side*.157,-.042,-.009))
        for j in range(3):
            phi=tau*j/3
            pts=[];radius=[]
            for k in range(46):
                u=k/45
                theta=phi+2.05*tau*u
                r=.023+.019*sin(pi*u)
                pts.append((side*(.007+r*cos(theta)-.04*u*u),
                          -.006-.007*u+.065*u**3+r*sin(theta),
                          .053-.303*u+.012*cos(theta)))
                radius.append(.017+.033*sin(pi*u)**.71)
            tube('Cheek • woven coil',cheek,pts,radius,1,n=14)
        turn(cheek,(5680,-21),(5698,-9,-7),(5705,6,-16),
             (5714,9,9),(5723,4,-4),(5740,6,2),(5784,7,-1),(5819,4,1))
        for j in range(8):
            m=.007*cos(3.7*j)
            lock('Layered tress • nape',a.hair,[
                (-.429+.038*cos(j*2.4),.0007,.0007,.093*side,.164+.024*sin(j)),
                (-.318,.011,.014,.099*side,.159+m),
                (-.255,.022,.02,.112*side,.183+m),
                (-.178,.033,.022,.122*side,.158+m),
                (-.092,.039,.032,.127*side,.141+m)],
                1,j,side*.51)
    turn(a.hair,(5657,-23),(5674,-26),(5687,-14,-6),(5698,6,-18),
               (5706,9,-24),(5716,9,12),(5726,11,-4),
               (5744,7,1),(5766,9,0),(5801,11,0),(5825,2,0))
    turn(a.head,(5657,19),(5688,13),(5694,8),(5701,11),
               (5709,6),(5719,-13),(5738,-15),(5757,-12,1,-3),
               (5771,-13,0,-1),(5787,-14),(5801,-13),(5814,-7),(5824,-2),(5837,-3))
    # Near and far arms overlap as she takes the weight on the shoulder.
    for side in (-1,1):
        for o in a.arm[side].children:
            if o.name.startswith(('Puffed','Sleeve')):o.scale*=1.23
    for o in a.body.children:
        if o.name.startswith('Bodice'):
            for v in o.data.vertices:
                k=max(0,1-abs(v.co.z-.15)/.34)
                v.co.y*=1.28+k*.26
                v.co.y+=.033*k

def shoulder_turn(a,arc):
    """Two hands exchange the lead across a half turn. Solve from the
    changing staff tangent in the actor's own space. The hips and scapulae
    drop under the load, with a wider support at the point of reversal.
    """
    from lunar import articulated
    from autumn_motion import evaluate
    from closing_motion import finger_basis
    from overlap import smooth
    controls=[
      # frame, grip centre, hand separation/2, elbow abduction, lift
      (5671,-.556,-.113,.16,-.79),(5684,-.552,-.112,.22,-.76),
      (5689,-.321,-.065,.37,-.74),(5694,-.017,.079,.62,-.65),
      (5698,.143,.121,.51,-.53),(5703,.175,.143,.77,-.49),
      (5707,.218,.151,.918,-.38),(5712,.274,.151,.79,-.19),
      (5719,.302,.126,.35,.171),(5725,.315,.122,.29,.199),
      (5741,.326,.119,.284,.123),(5754,.34,.123,.29,.103),
      (5769,.333,.118,.29,.051),(5789,.34,.118,.311,.03),
      (5805,.339,.117,.31,.027),(5822,.324,.109,.34,.081),
      (5846,.302,.117,.253,.108)]
    caches={i:[] for i in (-1,1)}
    wrist=Vector((0,0,-.087*1.14))
    for f in range(5665,5858):
        evaluate(t(f))
        center,span,flare,lift=sample(controls,f)
        b=a.body.matrix_world.inverted()
        c=b@arc.matrix_world
        w=smooth((f-5672)/10)
        for i in (-1,1):
            x=center+i*span
            u=(x+1.322)/2.183
            z=.132*sin(pi*u)-.197*u-.782*u**4+.19*u**10-.037*exp(-((u-.161)/.068)**2)
            grip=c@Vector((x,.016*cos(pi*u),z))
            M=(b@a.hand[i].matrix_world).to_3x3().normalized()
            amount=smooth((f-5705)/16)
            aim=Vector((-.38*i,-.95,lift+.158*amount-.065*i))
            normal=(.9,-.19*i,.024*i)
            desired=finger_basis(aim,normal)
            R=M.to_quaternion().slerp(desired.to_quaternion(),w).to_matrix()
            # Ease into the analytic grip while the material is unfolding.
            approach=(b@a.hand[i].matrix_world).translation
            point=approach.lerp(grip-R@wrist,smooth((f-5665)/7))-a.arm[i].location
            old_elbow=(b@a.elbow[i].matrix_world).translation-a.arm[i].location
            bent=sample([(5672,0),(5680,-.42),(5694,-.12),(5701,.58),(5706,.56),
                         (5715,.15),(5726,.098),(5750,.093)],f)[0]
            q=Vector((i*flare,bent-.08*amount*i,-1))
            pole=old_elbow.normalized().lerp(q,w)
            caches[i].append((f,point,pole,R))
    evaluate(t(5665))
    for i in (-1,1):
        for f,point,pole,R in caches[i]:
            articulated(t(f),a.arm[i],a.elbow[i],a.hand[i],point+a.arm[i].location,pole,R)
