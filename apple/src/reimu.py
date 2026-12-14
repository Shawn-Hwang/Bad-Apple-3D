"""Two pulses in each weight shift. Times in the choreography use 30 fps film units.
Ground coordinates in metres, x to camera right, dancer walks in -y.
Rig, pose, apparel and camera are independent of image files."""
from overture import *
from inertia import track, ramp
from overlap import walk,follow_through
from grasp import cradle

motion=[(1.37,2.91,.40),(2.91,6.64,.27),(6.64,7,.5)]
B=30*60/138
# Alternating support every two beats. One full cycle is just under 1.74 s.
T=2*B
COUNT=144.92
def beat(f):
    n=floor((f-COUNT+5)/T)
    return f-COUNT-T*n,(-1 if n%2 else 1)
def act(o,f,loc=None,rot=None,scale=None):
    for name,v in [('location',loc),('rotation_euler',ang(rot) if rot is not None else None),('scale',vec(scale) if scale is not None else None)]:
        if v is not None:
            setattr(o,name,v);o.keyframe_insert(name,frame=f)
def channels(f):
    # Starting at the low point of the wide pulse, a longer suspension is
    # followed by a quick compression on the same leg. The next rebound
    # transfers the load. Grounded hips, shoulder arc and head overlap.
    # Symmetry only at the joins. Uneven compressions and recoveries within a step.
    offset,=track(f,[(1,0),(121,0),(127,-.26),(132,.12),(146,.08),(156,.24),(164,0),(171,.4),(179,-.22),(184,.06),(196,.03),(210,.4)])
    q0=(f-COUNT+offset)%T
    dip,=track(q0,[(0,1),(1.8,.885),(5,.33),(8.52,.058),(9.65,.121),(12.69,.951),(14.44,.766),(18.52,.15),(21,.264),(24.1,.805),(T,1)])
    # Signed coordinates for the two passes of the torso. Spline keys describe
    # settling on the hip, hanging over it, and pushing away.
    q=(f-COUNT)%(T*2)
    def pend(keys,lag=0):
        r=(q-lag)%(2*T)
        return track(r,[(step*T+x,val*(-1 if step%2 else 1)) for step in (-1,0,1,2) for x,val in keys])[0]
    hip=pend([(0,-.118),(4,-.144),(8,-.146),(12,-.126),(14.6,-.081),(18,-.018),(20,.026),(24,.093)])
    spine=pend([(0,6.8),(5,6.05),(9,3.72),(12,1.0),(13.9,.3),(17,-.73),(20,-3.6),(24,-6.23)])
    crown=pend([(0,9.62),(5,8.85),(9,8.48),(12,5.8),(15,1.8),(18,-4.1),(21,-8.09)])
    # The belt leads. She keeps her eyes on the viewer while she
    # carries the shoulder line across more slowly than her centre of mass.
    hip+=pend([(0,.039),(4,.03),(8,.017),(12,.003),(15,-.002),(18,-.024),(21,-.034)])
    spine+=pend([(0,-.88),(4,-.75),(8,-.85),(12,-.67),(15,-.275),(18,.54),(21,.93)])
    # Rotate the chest over the planted leg rather than sweeping the
    # entire silhouette sideways. Conserve the head arc at the neck.
    damp=ramp(f,75,119)
    centre=pend([(0,.012),(4,.026),(8,.036),(12,.031),(15,.017),(18,.003),(21,-.004),(23,-.009)])*(.16+.651*damp)
    hip+=centre
    spine-=degrees(centre/.815)
    end=ramp(f,196.3,210)
    accent,=track(f,[(1,1),(106,1),(122,1.067),(137,1.012),(149,.925),(160,1),(171,1.107),(182,1.13),(190,.98),(210,1)])
    hip=hip*(1-end)+.034*end
    spine=spine*(1-end)+1.03*end
    crown=crown*(1-end)+2.33*end+2.1*ramp(f,197,205)*(1-ramp(f,205,210))
    # Crouch from the hip, then add a smaller elastic response in the upper back.
    z=.963-.038*(.5+accent*(dip-.5))+.003*sin((f-74)*pi/T)
    return q,hip,z,dip,spine,crown
def advance(f):
    # Smooth deceleration. The rig and the dolly have the same forward travel.
    f=min(210,f)
    delta=max(0,f-184)
    return .243/T*(210-f+(delta**2-26**2)/52)
def footwork(a,f,i,hip,h):
    # Each stance is pinned at a separate floor mark. During roll the
    # ankle runs on a circular arc about the ball of the foot.
    origin=COUNT+(T if i==1 else 0)
    step=floor((f-origin+4)/(T*2))
    start=origin+step*(T*2)
    age=f-start
    s=ramp(age,22,2*T-5.6)
    floorY=advance(start+9)*(1-s)+advance(start+2*T+9)*s
    stride=1-.88*ramp(f,186,213)
    rise=.055*sin(pi*s)**1.12*stride
    pitch=radians((8.6*exp(-((age-7.8)/3.57)**2)+15*exp(-((age-20.2)/4)**2)+7*sin(2*pi*s)*sin(pi*s))*stride)
    p=Vector((0,-.206,-.088))
    ankle=Vector((i*(.114+.028*sin(pi*s)),floorY-advance(f)-.206,max(.0,rise)))-Matrix.Rotation(pitch,3,'X')@p
    x,y,z=ankle-Vector((hip+.103*i,0,h))
    L,R=.47,.44
    knee=acos(min(1,max(-1,(x*x+y*y+z*z-L*L-R*R)/(2*L*R))))
    thigh=atan2(y,hypot(x,z))-atan2(R*sin(knee),L+R*cos(knee))
    lean=atan2(-x,-z)
    ankle_rot=Matrix.Rotation(-thigh-knee,3,'X')@Matrix.Rotation(-lean,3,'Y')@Matrix.Rotation(pitch,3,'X')
    act(a.leg[i],f,rot=(degrees(thigh),degrees(lean),0))
    act(a.knee[i],f,rot=(degrees(knee),0,0))
    act(a.foot[i],f,rot=tuple(map(degrees,ankle_rot.to_euler())))
    return L*sin(thigh)
def pleating(a):
    # The leg pushes on the inside of the fabric. One morph per knee:
    # distribute each lift across several pleats and let the hem swing with it.
    pads=[]
    for item in a.skirt.children:
        if not item.name.startswith(('Dress','Petticoat')):continue
        item.shape_key_add(name='Rest')
        for i in [-1,1]:
            press=item.shape_key_add(name='Knee clearance • '+('L' if i>0 else 'R'))
            for v in press.data:
                x,y,z=v.co
                side=ramp(i*x,-.17,.117)
                load=ramp(-z,.032,.397)*(.62+.48*side)*ramp(-y,-.095,.113)
                v.co.y-=.253*load
                v.co.x+=.029*i*load
                v.co.z+=.029*load*ramp(-z,.28,.51)
            pads.append((press,i))
    a.pads=pads
def tailor(a):
    # Close fitting bodice with a separate bell below the elbow.
    for ob in a.body.children:
        if ob.name.startswith('Bodice'):ob.scale.x=.851
        if ob.name.startswith('Butterfly') and ob.location.z<.3:ob.animation_data_clear();ob.scale=(.28,.44,.41)
    # Acromion to the neck: carry the trapezius into the neck.
    lathe('Shoulder mantle',a.body,[(.481,.198,.084),(.527,.198,.092),(.554,.191,.089),(.571,.172,.082),(.593,.137,.076),(.619,.112,.069),(.642,.078,.065)],None,48)
    for ob in a.skirt.children:
        for v in ob.data.vertices:
            d=ramp(-v.co.z,0,.52)
            if v.co.z>0:v.co.x*=.876+.124*ramp(v.co.z,.0,.12)
            v.co.x*=.916-.071*d
            v.co.y*=1.06+.02*d
    for i in (-1,1):
        for ob in a.arm[i].children:
            if ob.name.startswith('Upper arm'):ob.scale.x*=1.04
            if ob.name.startswith('Deltoid'):ob.scale.x*=1.07;ob.scale.z*=.96
            if ob.name.startswith('Detached sleeve'):
                ob.animation_data_clear()
                ob.scale=(1.0,.95,.974)
                for v in ob.data.vertices:
                    if i*v.co.x<0:v.co.x*=.93
                    if v.co.z<-.20:v.co.x*=.92
        for ob in a.elbow[i].children:
            if ob.name.startswith('Detached silk'):
                ob.animation_data_clear();ob.scale=(.868,1.04,1.05)
            if ob.name.startswith('Gravity'):
                ob.animation_data_clear()
                for hang in list(ob.children):bpy.data.objects.remove(hang,do_unlink=True)
                ob.location.z=-.10
                # Bell lip and folded lining. The outer edge falls in an arc
                # with a leading corner at the elbow and a taper at the wrist.
                rows=[(-.477,.016,.034,.024),(-.462,.042,.070,.028),(-.419,.063,.099,.03),(-.36,.082,.110,.036),(-.279,.093,.129,.027),(-.23,.103,.159,.024),(-.169,.104,.187,.008),(-.156,.103,.193,.004),(-.15,.132,.182,0),(-.095,.115,.17,0),(.009,.097,.15,0),(.095,.086,.118,0),(.162,.079,.101,0)]
                silk=flounce('Sleeve • bias cut',ob,rows,None,12,.036,.008)
                for v in silk.data.vertices:
                    d=-v.co.z
                    if i*v.co.x<0:
                        v.co.x*=1-.115*ramp(d,-.153,.0)-.19*exp(-((d-.15)/.028)**2)
                    v.co.x+=i*(.018*ramp(d,-.13,.03)+.013*ramp(d,.16,.39))
                    if d>.36:v.co.x+=i*.008*ramp(d,.36,.476)
                    v.co.z+=.025*ramp(-i*v.co.x,-.07,.0)*ramp(d,.195,.36)
                    v.co.y+=.107*ramp(d,.02,.24)
    for o in a.head.children:
        if o.name.startswith('Temple ribbon'):
            for v in o.data.vertices:
                v.co.z*=1.108
                v.co.x*=.98
    for knot in a.hat.children:
        for o in knot.children:
            if o.name.startswith('Gathered loop'):
                for v in o.data.vertices:
                    x=abs(v.co.x)
                    v.co.z+=.011*ramp(x,.05,.13)-.032*ramp(x,.25,.34)+.002*sin(v.co.x*370)
                    v.co.x*=1+.027*ramp(x,.23,.34)+.017*sin(261*v.co.z)*ramp(x,.26,.31)
            if o.name.startswith('Ribbon tail'):
                side=1 if o.data.vertices[0].co.x>0 else -1
                for j,v in enumerate(o.data.vertices):
                    x,z,rx,rz=[(.247,-.27,.023,-.002),(.267,-.228,.046,-.004),(.178,-.135,.048,.029),(.04,.032,.043,.056)][j//14]
                    t=j*tau/14
                    v.co.x=side*(x+rx*cos(t))
                    v.co.z=z+rz*cos(t)+.014*sin(t)
    for i in [-1,1]:
        for j in range(5):
            x=i*(.175+.007*j)
            h=.309+.143*sin(j*2+2.3)
            lathe('Airy • sidelock',a.hair,[(-h,.0007,.0007,x+.061*i,.021*j),(-.78*h,.007,.008,x+.032*i,.018*j),(-.34*h,.016,.013,x,.017*j),(.05,.018,.018,x,.012*j)],None,10)
    # Raised edges of the folded collar.
    for i in (-1,1):
        vs=[(.053,-.054,.556),(.118,-.026,.588),(.164,.031,.639),(.064,.061,.644),(.048,-.039,.578),(.11,-.01,.594),(.161,.039,.638),(.046,.068,.646)]
        mesh('Upturned collar',a.body,[(i*x,y,z) for x,y,z in vs],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],0)
def choreograph(a,grip,folds,travel,cords,f):
    q,hip,z,dip,spine,crown=channels(f)
    stop=ramp(f,196,211)
    p=tau*q/(2*T)
    w=cos(p-.27)*(1-stop)
    side=sin(p-.47)*(1-stop)
    act(travel,f,(0,advance(f),0))
    act(a.root,f,(hip,0,z-1),(0,0,0))
    act(a.body,f,rot=(.9+1.35*dip,spine,0))
    act(a.head,f,((-.029*cos(p-.01)-.001*sin(p+.21))*(1-stop),0,.819-.0065*dip),rot=(2.6-2*dip,crown-spine,0),scale=(.86,1,1))
    act(a.skirt,f,rot=(1.6-1.1*dip,2.38*cos(p-.72)*(1-stop),1.5*side))
    # Delay the longer locks and the knot relative to the shoulder girdle.
    act(a.hair,f,rot=(-8+2.9*sin(p*2-.6),-15.6*cos(p-.55)*(1-stop),2*side),scale=(.741,.97,.846))
    act(a.hat,f,rot=(1.3*sin(p*2-1.1),1.02*sin(p-.87)+1.03*(.46+.54*cos(p-.14)),1.75*side),scale=(.815,.76,.914))
    for ob in a.head.children:
        if ob.name.startswith('Temple ribbon'):
            side0=1 if ob.data.vertices[0].co.x>0 else -1
            act(ob,f,rot=(-3,-(17+10.5*(1-ramp(f,109,128)))*cos(p+.31)-3.22*side0,0))
    for knot in a.hat.children:
        for o in knot.children:
            if o.name.startswith('Ribbon tail'):
                i=1 if o.data.vertices[0].co.x>0 else -1
                act(o,f,rot=(0,-.87*cos(p-.64),0),scale=(.896-.197*i*cos(p-.43)*(1-stop),1,1.222))
    # Flex the two collar points over the clavicles.
    for obj in a.body.children:
        if obj.name.startswith('Upturned collar'):
            side0=1 if obj.data.vertices[0].co.x>0 else -1
            act(obj,f,scale=(1-.281*side0*cos(p+.8)*(1-stop),1,1))
    for i,drape in cords:
        drape.value=(.5+.5*i*cos(p+.216))**2.21*(1-stop);drape.keyframe_insert('value',frame=f)
    for i in (-1,1):
        reach=-footwork(a,f,i,hip,z)
        for pad,id in a.pads:
            if i!=id:continue
            pad.value=ramp(reach,.04,.32)
            pad.keyframe_insert('value',frame=f)
        pull=i*w
        upper=-3+17*pull+5*i*side
        elbow=-11-5*pull+1.6*dip
        near=1-ramp(f,109,131)
        s=(q+2.1*near+T*(1+(i<0)))%(2*T)-T
        spread,bell,fold=track(s,[(-T,7,9,-4),(-22,8.3,3,-3),(-18,8.8,1,-2),(-14,8,1.8,1),(-10,7.5,5.6,4),(-6,7.9,5.9,6),(-.5,6,3,2),(2,1.6,1,-1),(5,-1.3,1,-2),(8,-.9,2,-2),(13,4.5,2,-3),(18,6.8,4,-4),(T,7,9,-4)])
        # Open the narrowing triangular space on each exchange. The
        # bell clears the hip slightly later than the upper cuff.
        exchange,flare=track(s,[(-T,1,-.8),(-22,4.21,1.1),(-17,4.2,.4),(-13,2.7,1),(-9,2.06,.81),(-6,2.48,.75),(-3,2.1,.4),(.1,1.84,1.3),(3,-.62,-.6),(7,-.42,-.19),(11,-.35,-.66),(16,-1.17,-1.4),(22,.18,-.6),(T,1,-.8)])
        settle,breathe=track(s,[(-T,0,0),(-23,1.7,1),(-18,.3,.8),(-14,.6,.3),(-9,1.25,.7),(-4,1.25,.5),(0,.7,1.36),(3,-.37,-1),(10,-.83,.18),(16,-1.3,.38),(20,-.6,-.4),(T,0,0)])
        # The elbow floats, but wrist and heavy lining return toward the
        # waist earlier on the second beat.
        inward,=track(s,[(-T,.47),(-22,.76),(-18,1),(-14,.89),(-11,.36),(-7,0),(1,0),(6,.08),(15,.16),(21,.32),(T,.47)])
        spread+=exchange+settle-.88*inward
        bell+=flare+breathe-4.36*inward
        fold-=2.85*inward
        if i==-1:
            # Draw in the unloaded arm during the close of the introduction.
            spread=spread*(1-stop)+.7*stop
            bell=bell*(1-stop)
        if i==1:
            upper+=stop*(5-upper);elbow+=stop*(-26-elbow)
            spread+=stop*(15-spread);bell*=1-stop;fold*=1-stop
        # Each arm swings around its own shoulder as the chest inclines.
        low=max(0,i*cos(p+.1))**1.5*(1-stop)
        tuck=low*(.017+.011*near)
        spread+=tuck*60
        lead=(.36-.187*ramp(f,93,118))*(1-stop)*(4.95*sin(p-.31)+1.25*sin(3*p-.24))
        act(a.arm[i],f,(i*(.172-tuck),0,.521+.005*i*side-.009*low),rot=(upper,-i*spread-spine-lead,0))
        act(a.elbow[i],f,rot=(elbow,-i*bell+.83*lead,0))
        wrist=(-26-14*stop if i==1 else -23)-upper-elbow
        ahand=Matrix.Rotation(radians(wrist),3,'X')@Matrix.Rotation(radians(i*84),3,'Z')
        act(a.hand[i],f,rot=tuple(map(degrees,ahand.to_euler())))
        if i==1:act(grip,f,rot=(wrist,0,0))
        act(folds[i],f,rot=(-upper-elbow-4+4*i*w,i*(bell*.81-fold)+.16*lead,0),scale=(.966,1,.99))
def dolly():
    # Open from within the bodice, staying on the cloth as the dancer
    # changes sides. Clear the right edge of the shoulder on frame 44.
    for f in range(1,35,3):
        _,hip,z,_,spine,_=channels(f)
        cam((f-1)/30,hip+.491*sin(radians(spine)),z+.491,.062+.022*ramp(f,1,35))
    for f,x,z,h in [(37,-.004,1.484,.093),(39,-.004,1.503,.105),(45,-.011,1.546,.197),(49,-.049,1.537,.213),(53,-.004,1.541,.276),(57,.038,1.509,.32),(60,.035,1.507,.337),(65,.013,1.491,.411),(76,.013,1.50,.562),(81,-.006,1.509,.671),(91,-.014,1.47,.823),(103,-.009,1.437,1.016),(111,.008,1.402,1.13),(117,-.003,1.392,1.204),(121,-.001,1.378,1.26),(132,0,1.353,1.408),(146,0,1.35,1.502),(166,0,1.334,1.541),(179,0,1.332,1.535),(188,0,1.347,1.516),(197,0,1.357,1.511),(201,-.022,1.396,1.398),(206,-.011,1.467,1.188),(209,-.024,1.504,1.083),(212,-.049,1.515,1.011)]:
        cam((f-1)/30,x,z,h)
def build():
    sc=shot(0,7,'Reimu • Two beats',1)
    invert(0,1)
    a=actor('Reimu',c=0)
    refine_ribbons(a)
    grip,apple=palm(a,1,c=0)
    folds={i:ribbon_sleeve(a,i,i==1) for i in (-1,1)}
    for i in (-1,1):fingers(a,i,0,34 if i>0 else 42)
    key(apple,0,r=(91,-7,-8))
    fruit(apple,c=0)
    cradle(a,1)
    travel,cords=walk(a,grip,folds[1])
    # Remove old staging keys before this shot is authored.
    for o in [a.hat,a.arm[1],a.arm[-1],a.hair,a.head,travel]:o.animation_data_clear()
    tailor(a);pleating(a)
    dolly()
    for n in range(430):
        f=n*.5+1
        choreograph(a,grip,folds,travel,cords,f)
    follow_through(a,0,7,.68)
    for f,blur in [(1,.3),(45,1.16),(53,2),(62,1.75),(78,1.14),(116,.50),(145,.365),(194,.36),(210,1.1)]:
        fx((f-1)/30,blur)
    sc.frame_set(144)
