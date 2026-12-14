"""Head studies for the three performers, cut in their own head space.
The base shell carries the scalp. Individual tapered volumes hang outside it.
No geometry is generated in camera coordinates."""
from stage import *
from cast import flounce
from finish_mesh import turn,lock

def remove(node):
    for ob in list(node.children):remove(ob)
    bpy.data.objects.remove(node,do_unlink=True)

def bob(a,style):
    head=a.head
    for obj in list(head.children):
        if obj.name.startswith(('Crown','Bangs','Plait','Butterfly','Side ponytail')):remove(obj)
    for obj in list(a.hair.children):remove(obj)
    a.hair.scale=(1,1,1)
    maid=style=='Maid'
    child=style=='Prism'
    randomizer=random.Random({'Moon':1724,'Prism':1187,'Maid':2462}[style])
    rand=randomizer.uniform
    # The gap from chin to collar accommodates a nod without closing the nape.
    head.location.z=.833 if not maid else .819
    head.location.y=-.022 if style=='Moon' else -.009
    for ob in a.body.children:
        if ob.name.startswith('Collar'):
            for v in ob.data.vertices:
                v.co.z=.556+(v.co.z-.556)*.52
        if ob.name.startswith('Neck'):
            for v in ob.data.vertices:v.co.x*=.85
    # Maintain a small but definite profile at the bridge and a curved lip.
    for ob in head.children:
        if ob.name.startswith('Nose'):
            for v in ob.data.vertices:
                u=(v.co.z+.073)/.023
                v.co.y+=.002*exp(-u*u)
        if ob.name.startswith('Face'):
            for v in ob.data.vertices:
                z=v.co.z
                if z<-.096 and v.co.y<-.10:
                    w=max(0,1-abs(v.co.x)/.048)
                    v.co.y-=w*(.0095*exp(-((z+.124)/.009)**2)+.004*exp(-((z+.139)/.008)**2))
    # The dome and the inner hair volume are two solids. Nape is cut well
    # above the shoulders. Strands around the ears are longer than the occiput.
    x=.188 if maid else .181
    turn('Crown',head,[(-.077,.157,.109,0,.066),(-.024,x,.15,0,.047),
         (.024,x+.004,.193,0,.016),(.084,x+.002,.197,0,.015),
         (.134,x-.008,.175,0,.012),(.179,.149,.154,0,.013),
         (.206,.114,.123,0,.014),(.222,.073,.077,0,.015),(.231,.012,.021,0,.016)],None,64)
    turn('Back • volume',a.hair,[(-.143,.086,.046,0,.095),(-.109,.161,.084,0,.085),
        (-.063,.183,.114,0,.077),(.005,.179,.137,0,.054),
        (.061,.157,.139,0,.047),(.138,.122,.102,0,.051)],None,48)
    # Twenty-five sections run diagonally into the fringe. The centre
    # leaves enough open space around the bridge of the nose in profile.
    for j in range(25):
        u=(j-12)/12;q=1.57*u
        yaw=rand(-.112,.102)
        z=rand(-.035,.004)-.068*abs(u)**4
        if maid:z-=.009
        pts=[]
        for v,r,w in [(0,.145,.035),(.18,.181,.034),(.46,.195,.031),(.69,.196,.024),(.85,.198,.012),(.95,.202,.004),(1,.212,.00045)]:
            angle=q+yaw*v+.057*sin(v*pi)
            pts.append((.141*(1-v)+z*v,w,.75*w,r*sin(angle),.007-r*cos(angle)))
        lock('Bangs • swept',head,pts[::-1],None,j,q,front=True)
    # A flared but cutaway perimeter. Lock tips sit well away from the
    # neck when the hair swings, with small groups separating at the ends.
    for j in range(38):
        q=(j/37-.5)*4.32
        h=rand(-.023,.02)
        end=-.183+.078*sin(q)**2+h
        if maid:end-=.011
        if child:end+=.012
        flick=rand(.023,.052) if not maid else rand(.011,.044)
        sweep=rand(-.13,.12)
        pts=[]
        for v,r,w in [(0,.127,.041),(.28,.165,.041),(.52,.173,.034),(.72,.17,.031),(.83,.17,.022),(.942,.16,.010),(1,.159,.00048)]:
            e=max(0,(v-.648)/.352)
            radius=r+e**1.8*flick
            a0=q+sweep*v**2
            tx=radius*sin(a0);ty=.026+radius*cos(a0)+.012*v
            tz=.124*(1-v)+end*v+.006*sin(q*11)*v
            pts.append((tz,w,w*.92,tx,ty))
        lock('Layered tress • nape',a.hair,pts[::-1],None,j,q,True)
    for i in (-1,1):
        for j in range(10):
            dz=rand(-.019,.022)
            u=j/9
            gap=rand(-.015,.014)
            z=-.141+dz+u*.038
            if maid:z-=.009
            if child:z+=.027
            x=i*(.13+.043*u)
            y=-.092+.14*u
            pts=[(z,.0004,.0003,x+i*(.041*u+.018+gap),y-.022),
                 (z+.029,.009,.007,x+i*(.012+gap),y-.021),
                 (z+.057,.019,.014,x+i*.016,y-.006),
                 (-.063,.021,.022,x+i*.019,y),(.002,.029,.024,x+i*.023,y),
                 (.084,.024,.023,x,y)]
            lock('Layered tress • temple',a.hair,pts,None,40+j,i*1.35,True)
    # Wispy tips under the jaw help distinguish the neat front from
    # the lifted nape, especially during a profile turn.
    for side in (-1,1):
        for j in range(5):
            y=-.104+.012*j
            x=(.114+.009*j)*side
            z=-.136+rand(-.009,.008)
            tube('Wisp • cheek',a.hair,[(x,y,.018),(x,y,-.072),
                (x*.89,y+.002,-.109),(x*.78,y-.004,z)],
                [.021,.022,.014,.0002],n=9)

def bonnet(a,child=False):
    """The short gathered brim turns up at the crown on the bow side,
    down at the opposite temple. A projection at the front catches the light."""
    h=a.hat
    for obj in list(h.children):remove(obj)
    n=120
    points=[]
    rows=[(.018,.192,.204),(.005,.235,.249),(.024,.254,.263),(.038,.249,.259),(.061,.215,.225),(.082,.177,.178)]
    for j,(z,w,d) in enumerate(rows):
        for k in range(n):
            t=tau*k/n
            pleat=sin(15*t+.4)*.005+cos(7*t)*.003
            sway=(.008*sin(3*t-.4)+.004*sin(17*t))*sin(j*pi/5)
            if child:
                tuck=.46+.54*max(0,-cos(t))**2
                brim=1-.21*(1-tuck)
                bend=.013*cos(t)
            else:
                brim=1+.043*max(0,-sin(t))**3
                bend=.019*cos(t)+.014*max(0,-sin(t))**3
            points.append((cos(t)*(w*brim+pleat)-.006,sin(t)*(d*brim+pleat),z+bend+sway))
    bridge('Mob cap • gathered brim',h,points,n,None)
    turn('Soft cap',h,[(.028,.179,.19),(.047,.204,.204),(.086,.208,.212),
        (.128,.206,.209),(.17,.194,.196),(.201,.179,.181),(.223,.162,.17),
        (.241,.138,.142),(.25,.106,.112),(.253,.045,.064),(.253,.004,.004)],None,64)
    if not child:
        hat_knot(a)
        for i in (-1,1):
            for j in range(5):
                x=i*(.084+j*.014)
                turn('Layered tress • jaw',a.hair,[(-.175-.009*cos(4*j),.0005,.0006,x,-.104-.019*sin(4*j)),
                      (-.129,.014,.018,x*1.04,-.101),(-.11,.022,.019,x*1.07,-.091),(-.042,.032,.034,x*1.10,-.078)],None,10)

        for side in (-1,1):
            tube('Pleat • ear',h,[(.201*side,0,.073),(.239*side,.014,.035),
                (.267*side,.023,.004),(.284*side,.032,-.001)],[.042,.043,.031,.002])
        for i in (-1,1):
            for j in range(9):
                t=j/8
                tube('Layered tress • turned end',a.hair,[(.134*i,-.046+.14*t,.015),
                    (.17*i,-.033+.151*t,-.045),(.183*i,-.031+.156*t,-.071),
                    ((.218+.022*sin(4*j))*i,.001+.157*t,-.093+.041*sin(3*j))],[.032,.038,.023,.00023])


def hat_knot(a):
    """Soft bow with hollow loops gathered on a bias."""
    knot=node('Ribbon • rosette',a.hat,(.193,.004,.122),(-7,-2,12))
    ball('Satin knot',knot,(0,0,0),(.058,.043,.062),n=22)
    for side in (-1,1):
        lengths=1.084 if side==1 else .866
        rings=[]
        for j in range(19):
            u=j/18
            z=.081*side*u
            center=Vector((.176*lengths*u,.033*sin(u*pi),z))
            y=.009+.021*u
            amp=.010+.064*u
            for k in range(36):
                a0=tau*k/36
                w=cos(a0)
                px=center.x-.049*side*u*w+.008*u*cos(pi*w)
                py=center.y+.022*sin(2*pi*u)*w+y*sin(a0)+.041*u*w*w
                pz=center.z+amp*w+.005*sin(u*pi)
                rings.append((px,py,pz))
        bridge('Ribbon • rosette loop',knot,rings,36,None)

def shoulders(a):
    # Keep the hands in their articulated scene space. Trim the puff at
    # the root and fit the neckline, preserving room for the elbow.
    for i in (-1,1):
        for o in a.leg[i].children:
            if o.name.startswith('Thigh'):
                for v in o.data.vertices:
                    v.co.xy*=.99-.17*max(0,min(1,(v.co.z+.376)/.22))
        for o in a.arm[i].children:
            if o.type=='MESH' and o.name.startswith(('Puffed','Sleeve cuff')):
                o.scale=(.585,.744,.844)
        ball('Sleeve • seam',a.body,(.133*i,-.002,.515),(.112,.123,.064),r=(0,i*14,0),n=32)
    for j in range(2):
        h=.412+j*.065
        turn('Pleat • jabot',a.body,[(h-.024,.019,.01,0,-.123),(h-.009,.053,.021,0,-.153),
            (h+.006,.068,.023,0,-.164),(h+.024,.039,.012,0,-.179),(h+.031,.006,.0015,0,-.193)],None,28)
    turn('Mantle • tea collar',a.body,[(.462,.192,.134),(.49,.234,.138),
        (.53,.235,.122),(.567,.202,.109),(.589,.152,.091),(.607,.070,.07)],None,36)

def maid(a):
    """An arched, stiffened band, edged with individually gathered lace.
    The two narrow side plaits end at the collar, not below the shoulders."""
    bob(a,'Maid')
    # After the turn, the inertia of the locks lifts their free ends.
    # Only lengths below the crosswise comb line are affected.
    for j,strand in enumerate(list(a.hair.children)):
        if not strand.name.startswith(('Layered tress','Wisp','Strand')):continue
        strand.shape_key_add(name='Combed')
        flare=strand.shape_key_add(name='Wake')
        for v in flare.data:
            u=min(1,max(0,(.02-v.co.z)/.236))
            w=u*u*(3-2*u)
            v.co.y+=w*(.089+.047*sin(j*1.74)+.027*sin(3.07*j))
            v.co.z+=w*(.058+.022*sin(j*2.37))
        for f,b in [(1443,0),(1471,.01),(1473,.86),(1475,1),(1477,.71),(1480,.661)]:
            flare.value=b;flare.keyframe_insert('value',frame=f)
    h=a.hat
    for obj in list(h.children):remove(obj)
    tube('Hairband • piping',h,[(.192*sin(j*.084),-.073,.185*cos(j*.084)+.008)
                              for j in range(-14,15)],(.019,.017),n=17)
    for i in (-1,1):
        tube('Lace • wing pleat',h,[(.173*i,-.083,.054),(.192*i,-.11,.086),
             (.214*i,-.094,.104),(.237*i,-.083,.121)], [(.021,.023),(.039,.034),(.032,.024),(.003,.003)],n=14)
    for j in range(-3,4):
        t=j/3
        tilt=.336*j
        stem=Vector((.183*sin(tilt),-.077,.193*cos(tilt)+.006))
        rad=Vector((sin(tilt),-.23,cos(tilt))).normalized()
        along=Vector((cos(tilt),0,-sin(tilt)))
        front=rad.cross(along)
        points=[]
        for u,w,depth in [(0,.028,.017),(.22,.037,.027),(.57,.045,.034),
                (.83,.035,.033),(.97,.026,.024),(1,.022,.015)]:
            for k in range(44):
                q=tau*k/44
                amp=1+.106*cos(q*6+.6*j)
                reach=(.112-.016*abs(t)+.006*sin(2.2*j))*u
                p=(stem+rad*(reach+.0052*u*sin(q*3))+
                   along*(w*amp*cos(q)+u*.008*sin(4*j))+
                   front*(depth*amp*sin(q)-.012*u*u+.015*cos(2.04*j)))
                points.append(p)
        bridge('Crest • gathered petal',h,points,44,None)
        for i in (-1,1):
            t0=stem+i*.019*along
            tube('Lace • kick pleat',h,[t0,t0+.033*rad-.032*front,
                    t0+.07*rad-.055*front+.014*i*along,
                    t0+.058*rad-.06*front+.017*i*along],[.012,.021,.017,.001],n=10)
    for side in (-1,1):
        for j in range(3):
            rows=[]
            for k in range(14):
                u=k/13
                phi=u*9+tau*j/3
                length=.166+.011*cos(j*2.7)
                x=side*(.127+.018*u)+.004*cos(phi)
                y=-.097+.012*u+.006*sin(phi)
                rows.append((-.078-length*u,(1-.57*u)*.008,(1-.46*u)*.008,x,y))
            lock('Layered tress • braid',a.hair,rows[::-1],None,j+side,0)
        tube('Strand • side tie',a.hair,[(side*.15,-.084,-.226),(side*.143,-.086,-.265),
              (side*.158,-.103,-.302)],[.01,.008,.0003])
    for p in list(a.body.children):
        if p.name.startswith('Butterfly') and p.location.y>0:
            for q in list(p.children):
                if q.name.startswith('Ribbon tail'):remove(q)
            p.scale=(.74,1.4,.709)
            p.location.y=.131
            p.location.z=.123
            # The stiff apron loops catch the air above the pleats.
            for side in (-1,1):
                tube('Apron • vandyke',p,[(.064*side,.014,.025),
                     (.169*side,.044,.014),(.225*side,.083,.086),(.263*side,.09,.118)],
                     [.025,.051,.037,.002],n=13)
    for i in (-1,1):
        for ob in a.leg[i].children:
            if ob.name.startswith('Thigh'):
                for v in ob.data.vertices:
                    v.co.xy*=.99-.205*max(0,min(1,(v.co.z+.376)/.22))
        for ob in a.arm[i].children:
            if ob.name.startswith('Puffed silk'):
                ob.scale=(.982,.943,.99)
            if ob.name.startswith('Sleeve cuff'):
                ob.scale=(1.067,1.05,1.04)
    return a
