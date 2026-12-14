"""Moonrise, two hairstyles made in metres. No source imagery or projection maps.

An absolute sequence of 3D hair shapes follows a hand-authored bend history.
The crown & bangs turn with the skull. Gravity acts separately on the lengths.
"""
from stage import *
from finish_mesh import turn, lock
import random

def time(f):return (f-1)/30

def curves(name,parent,poses,cache):
    """Each shape is a volume with a constant vertex order.  C-R interpolation
    carries tip velocity through a pose instead of zeroing it at every key."""
    obj=None
    for f,*params in poses:
        vertices,faces=cache(*params)
        if obj is None:
            obj=mesh(name,parent,vertices,faces)
            shapes=obj.shape_key_add(name='Rest',from_mix=False).id_data
            shapes.use_relative=False
            sample=shapes.key_blocks[0]
        else:
            sample=obj.shape_key_add(name=f'Pose {f}',from_mix=False)
            sample.data.foreach_set('co',[q for pt in vertices for q in pt])
        sample.interpolation='KEY_CATMULL_ROM'
        shapes.eval_time=sample.frame
        shapes.keyframe_insert('eval_time',frame=f)
    return obj

def shell(verts,faces,path,n=14):
    """Sweep a succession of framed ellipses, with a tip and a root cap."""
    base=len(verts)
    for k,(p,e1,e2) in enumerate(path):
        verts.extend(p+e1*cos(tau*u/n)+e2*sin(tau*u/n) for u in range(n))
        if k:
            v=base+(k-1)*n
            faces.extend((v+i,v+(i+1)%n,v+(i+1)%n+n,v+n+i) for i in range(n))
    faces.extend([tuple(reversed(range(base,base+n))),tuple(range(len(verts)-n,len(verts)))])

def style(a,name,length,c):
    """Cut to the reference's rounded temples. Stagger the fine tips in front
    of the eyes, keeping the bridge of the nose clear in the upward glance."""
    e=name=='eirin'
    a.head.scale=(.835,.854,.847) if e else (.82,.842,.862)
    turn('Crown • moonlit',a.head,[
        (-.131,.159,.094,0,.082),(-.063,.186,.134,0,.077),
        (.022,.197,.186,0,.029),(.080,.194,.196,0,.011),
        (.13,.178,.186,0,.01),(.18,.146,.159,0,.011),
        (.212,.105,.115,0,.013),(.229,.061,.072,0,.014),
        (.235,.022,.023,0,.016),(.236,.002,.002,0,.016)],c,72)
    # Fine front strands interlock, but their points do not hide the profile.
    rng=random.Random(801 if e else 404)
    for j in range(31):
        u=(j-15)/15
        theta=1.53*u
        end=rng.uniform(.014,.051)-.106*abs(u)**4
        sway=rng.uniform(-.092,.025)-.032
        flare=rng.uniform(-.004,.018)
        rows=[]
        for f,rx,ry,w in [(0,.125,.12,.033),(.26,.159,.17,.03),(.56,.181,.194,.024),
                         (.77,.192,.205,.017),(.9,.192,.205,.01),(1,.194,.211,.00025)]:
            az=theta+sway*f
            rows.append((.18*(1-f)+end*f,w,w*.67,rx*sin(az),.005-(ry+flare*f**4)*cos(az)))
        lock('Airy fringe',a.head,rows[::-1],c,j,theta,front=True)
    a.hair=node('Gravity • free lengths',a.head)
    if e:
        for i in (-1,1):
            for j in range(6):
                y=.009*j-.095
                tube('Nape • tendril',a.head,[(i*.15,y,.011),(i*.166,y-.006,-.068),
                    (i*.142,y+.015,-.135),(i*.118,y+.02,-.206+.019*cos(j*5))],
                    [.031,.026,.013,.0004],n=12)
        cap(a.head)
        braid(a.hair)
    else:
        curtain(a.hair)
        # A split collar converges on the brooch. A loose point peeks over
        # the yoke when the shoulder rises during the turn.
        for i in (-1,1):
            tube('Silk • folded collar',a.body,[(0,-.059,.574),(i*.092,-.077,.565),
                 (i*.173,-.086,.559),(i*.236,-.094,.549)],
                 [.051,.056,.042,.002],n=22)
            tube('Silk • front tie',a.body,[(0,-.077,.60),(i*.027,-.117,.566),
                 (i*.042,-.11,.53),(i*.064,-.129,.5)],
                 [.026,.024,.017,.0006],n=16)
        # Sleeves worn long, loosened at the elbow.
        for o in list(a.body.children):
            if o.name.startswith('Bodice'):
                for v in o.data.vertices:
                    if v.co.y<0:v.co.y*=.842
        # Keep a clear cheek and a soft neck under the jaw in profile.
        for o in a.body.children:
            if o.name.startswith('Neck'):
                for v in o.data.vertices:
                    v.co.y*=.83
        for i in (-1,1):
            tube('Hime • jaw framing',a.head,[(i*.143,-.072,.05),(i*.155,-.052,-.07),
                 (i*.139,-.009,-.14),(i*.112,.038,-.191)],
                 [.026,.026,.019,.001],n=18)



def cap(parent):
    # Arched nurse's cap, flaring outward as the band rises. The brim and
    # the back are a continuous sewn surface, with no rectangular tabs.
    cap=node('Folded cap',parent,(0,.004,.174),(-11,0,0))
    ball('Pleated crown',cap,(0,.027,.035),(.181,.18,.081),n=32)
    rows=[]
    for z,w,front,back in [(-.061,.14,-.162,.106),(-.028,.174,-.214,.131),
            (.043,.217,-.271,.13),(.071,.232,-.285,.12),(.088,.229,-.278,.098),
            (.094,.215,-.262,.007),(.099,.115,-.192,-.054),(.101,.003,-.131,-.123)]:
        rows.append((z,w,(back-front)*.5,0,(back+front)*.5))
    brim=turn('Fold • raised brim',cap,rows,None,56)
    for v in brim.data.vertices:
        v.co.z-=.032*(v.co.x/.211)**2+.025*max(0,(v.co.y+.15)/.28)**3
    ball('Occipital pad',parent,(0,.085,.032),(.163,.144,.159),n=42)

def braid(root):
    """Long, heavy plait. The end swings past the back once on arrival.
    Three locks spiral around a flexible 3D spine and loosen into a brush."""
    # Upper / lower / fan bend (degrees) and swing across the back.
    poses=[
        (2960,28,28,17,0),(2974,22,30,31,1),(2985,32,45,49,1),
        (2992,26,33,39,0),(2998,10,-11,-21,-3),(3002,9,-6,-14,-4),
        (3008,28,13,-23,-1),(3013,28,24,13,0),(3019,11,8,15,2),
        (3026,2,-8,-8,2),(3036,1,-4,-1,-4),(3058,1,-4,-1,-4),
        (3095,1,-4,-1,-4),(3107,4,-3,-1,1),(3114,9,0,-5,-11),
        (3120,20,5,-18,-16),(3127,20,7,-8,-5),(3137,24,22,17,0)]
    def pose(upper,lower,fan,swing):
        verts=[];faces=[];guide=[];steps=48
        p=Vector((0,.096,-.017))
        for k in range(steps+1):
            u=k/steps
            a=radians((1-u)*upper+u*lower+(fan-lower)*u**4+15*exp(-u*10))
            b=radians(swing*u)
            m=Matrix.Rotation(b,3,'Y')@Matrix.Rotation(a,3,'X')
            if k:p=p+m@Vector((0,0,-.912/steps))
            # Keep the long plait clear of the back of the bodice. A slight
            # sideways arc guides it towards the far shoulder as she reaches.
            back=.146+.126*(1-exp(-5*u))
            delta=max(0,back-p.y)
            follow=u if u<.35 else .35+.12*(u-.35)
            centre=p+Vector((-.414*follow*min(1,delta/.093),delta*(1-exp(-u*13)),0))
            guide.append((u,centre,m))
        for strand in range(3):
            path=[]
            for u,p,m in guide:
                az=tau*(.53*u+strand/3.)
                w=1.27-.48*u-.13*u**10
                x=w*.043*sin(az)
                y=w*.029*sin(2*az+.51)
                r=w*(.086+.003*cos(3*az))
                path.append((p+m@Vector((x,y,0)),m@Vector((r,0,0)),m@Vector((0,r,0))))
            shell(verts,faces,path)
        for j in range(21):
            path=[]
            az=j*tau/21
            _,p,m=guide[-1]
            l=.137+.037*cos(3*az)+.027*sin(7*az)
            for u,r in [(-.41,.021),(0,.023),(.44,.018),(.78,.011),(1,.0005)]:
                centre=p+m@Vector(((.058+.023*u)*sin(az),(.056+.027*u)*cos(az)+.015*u*u,-u*l))
                path.append((centre,m@Vector((r,0,0)),m@Vector((0,r,0))))
            shell(verts,faces,path,9)
        return verts,faces
    curves('Eirin • three-strand braid',root,poses,pose)

def curtain(root):
    """Hime cut. Underneath, a weighty curtain with a slight outward curve.
    The looser locks at the temples separate as she turns to the moon."""
    core=node('Kaguya • lower curtain',root)
    # Rounded underlayer under the crown, tapering back to the nape.
    turn('Kaguya • occipital veil',root,[(-.7,.188,.088,0,.142),
        (-.36,.191,.14,0,.115),(-.147,.196,.171,0,.063),
        (-.051,.198,.173,0,.046),(.041,.18,.15,0,.05),(.107,.147,.126,0,.033)],
        None,52)
    # The rear sheet stays close to the body throughout the turn.
    turn('Kaguya • heavy silk',core,[(-1.45,.19,.083,0,.254),(-1.445,.195,.09,0,.254),
        (-1.2,.212,.106,0,.22),(-.69,.215,.128,0,.185),
        (-.33,.201,.151,0,.111),(-.107,.191,.141,0,.097),
        (.024,.184,.138,0,.075),(.081,.143,.102,0,.036)],None,56)
    # A few delicate irregularities at the otherwise blunt hem.
    rng=random.Random(51)
    for i in range(21):
        theta=(i-10)*.151
        x=sin(theta);y=cos(theta)
        bottom=-1.45+rng.uniform(-.009,.009)
        turn('Kaguya • blunt hem',core,[
            (bottom,.003,.002,.189*x,.247+.089*y),
            (bottom+.024,.021,.009,.188*x,.246+.092*y),
            (-1.13,.024,.018,.19*x,.189+.091*y),
            (-.55,.027,.015,.19*x,.161+.093*y),(-.1,.009,.007,.159*x,.076+.12*y)],None,10)
    for f,d in [(3170,0),(3213,0),(3244,-4),(3260,-4),(3268,-7),(3272,-5),(3277,-7),(3285,-5)]:
        key(core,time(f),r=(d,0,0))
    # Bend and twist derive from a short wind impulse while turning. The
    # lengths are integrated along local tangents, keeping their arclength.
    poses=[(3170,0,-90,0),(3210,0,-90,0),(3250,1,-90,0),
        (3260,1,-94,0),(3264,28,-115,4),(3267,50,-144,14),(3270,71,-192,19),
        (3273,76,-252,34),(3275,85,-267,24),(3277,64,-270,5),
        (3280,24,-270,-5),(3284,0,-270,0)]
    def pose(force,yaw,lag):
        verts=[];faces=[]
        for j in range(20):
            side=1 if j<10 else -1
            i=j%10
            theta=(i-4.5)/4.5
            p=Vector((side*(.151-.015*theta*theta),-.039+.084*theta,.024))
            horizon=1.38+.12*sin(1.92*j)
            swing=.95+.081*cos(j*2.17)+.046*sin(j*.79)
            wave=9*sin(j*2.75)
            strand=.006 if i%3==0 else .021+.008*sin(j*1.9)
            path=[]
            for k in range(37):
                u=k/36
                phi=radians(force*swing*(1-exp(-u*(7+2*cos(j*2))))+force*.24*u*u+wave*sin(5*u)*force/100)
                az=radians(90-yaw+lag*(.4+.6*cos(j*1.71))*u)
                m=Matrix.Rotation(az,3,'Z')@Matrix.Rotation(phi,3,'X')
                if k:p=p+m@Vector((0,0,-horizon/36))
                centre=p+Vector((side*.065*sin(pi*min(1,u*1.85)),.30*(1-exp(-u*3.3)),0))
                w=strand*(1-.39*u**2-.591*u**8)
                path.append((centre,m@Vector((w,0,0)),m@Vector((0,.91*w,0))))
            shell(verts,faces,path,10)
        return verts,faces
    curves('Kaguya • flying sidelocks',root,poses,pose)
