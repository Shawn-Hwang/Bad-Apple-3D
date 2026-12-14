"""Two character close-ups. Dimensions in metres. Local forward is -Y."""
from stage import *
import stage as S
from inertia import track,ramp
from reimu import act
from finish_mesh import inbetweens,turn
from cast import bow
from types import SimpleNamespace
rx=lambda a:Matrix.Rotation(radians(a),3,'X')
rz=lambda a:Matrix.Rotation(radians(a),3,'Z')
def clean(o):
    for sub in list(o.children):clean(sub)
    bpy.data.objects.remove(o,do_unlink=True)
def setval(k,f,v):
    k.value=max(0,min(1,v));k.keyframe_insert('value',frame=f)
def trans(ob,f,p=None,mat=None,scale=None):
    if mat is not None:
        ob.rotation_mode='QUATERNION'
        q=mat.to_quaternion()
        if q.dot(ob.rotation_quaternion)<0:q.negate()
        ob.rotation_quaternion=q;ob.keyframe_insert('rotation_quaternion',frame=f)
    act(ob,f,p,None,scale)
def focus(f,point,uv,h,yaw=90,blur=.33,tilt=0):
    # The dolly travels in an arc. The given sensor coordinate sets the aim
    # of the camera, never the shape of the model.
    R=rz(yaw)@rx(90-tilt)
    u,v=uv
    aim=point-R@Vector(((u-256)*h/384,(192-v)*h/384,0))
    act(S.pivot,f,aim,(-tilt,0,yaw))
    S.camera.data.ortho_scale=h*4/3
    S.camera.data.keyframe_insert('ortho_scale',frame=f)
    S.post['blur']=float(blur);S.post.keyframe_insert('["blur"]',frame=f)
def face(a,marisa=False):
    # Sectioned cranium. The profile includes a nasal root, alar base,
    # philtrum, cupid's bow, a mandibular hinge and a recessed oral cavity.
    for o in list(a.head.children):
        if o.name.startswith(('Face','Nose')):clean(o)
    from portrait import sculpt
    sculpt(a,marisa)
    a.marisa=marisa
    a.lip=node('Lip • upper contact',a.head,(0,-.172,-.096))
    a.chin=node('Lip • lower contact',a.head)
    if marisa:
        # A continuous dark mouth cavity behind the separate lip ridges.
        ball('Oral vestibule',a.head,(0,-.139,-.105),(.027,.012,.009),n=22)
    # Cut back heavy bangs just above the bridge, split ends into wisps.
    for o in list(a.head.children):
        if o.name.startswith('Bangs'):
            for v in o.data.vertices:
                x,y,z=v.co
                v.co.y+=.018*ramp(-v.co.y,.15,.214)
                if z<.04:
                    v.co.z+=.022*ramp(-z,-.032,.067)+max(0,-z-.024)*ramp(-y,.091,.175)*.94
                v.co.y*=.97
        if o.name.startswith('Crown'):
            for v in o.data.vertices:
                if v.co.z<.044 and v.co.y<0:v.co.z+=.026*ramp(-v.co.y,.01,.15)
    for j in range(-12,13):
        u=j/12
        x=.126*u;y=-sqrt(.205**2-x*x)
        depth=.022+.013*cos(3.37*j)+.01*sin(1.4*j)+.003*cos(.7*j)
        rows=[(-depth,.0003,.0003,x+.007,y+.015),(.001,.008,.006,x,y+.001),(.044,.014,.011,x*.96,y-.003),(.102,.017,.014,x*.85,y+.036),(.143,.021,.014,x*.81,y+.076)]
        turn('Fringe • separated tip',a.head,rows,None,10)
    for i in (-1,1):
        for j in range(7):
            # Wispy ends, with a slight return to the side of the forehead.
            x=i*(.012+.017*j)
            y=-.203+.035*(j/7)**2
            turn('Fringe • wisps',a.head,[(-.031-.010*cos(j*1.7+i),.00013,.00013,x+.004,y+.013+.006*sin(j*2.2)),(-.012,.004,.0035,x,y-.002),(.017,.006,.004,x-.004,y-.007),(.069,.012,.011,x-.009,y+.019)],None,10)
        for j in range(4):
            x=i*(.018+.021*j)
            turn('Fringe • outward',a.head,[(.065+j*.008,.0005,.001,x,-.232+.007*j),(.073+j*.006,.006,.005,x,-.216+.003*j),(.125,.014,.013,x,-.151)],None,12)
def expression(a,f,jaw,press):
    setval(a.open,f,jaw);setval(a.pout,f,press)
    act(a.lip,f,(0,(-.1670 if a.marisa else -.1622)-.002*press,-.097+.0006*jaw))
    act(a.chin,f,(0,(-.164 if a.marisa else -.1595)+.003*jaw-.002*press,-.108-.020*jaw))

def apple(a):
    # A continuous dimpled five-lobed shell. Scalloped bite is a volumetric
    # inward deformation along a ball of contact in fruit space.
    a.fruit=node('Apple • centre')
    n=112;verts=[];eaten=[]
    rings=[(-.060,.001,.001),(-.067,.021,.021),(-.073,.036,.036),(-.072,.045,.045),(-.063,.058,.058),(-.045,.071,.071),(-.019,.080,.080),(.009,.082,.082),(.029,.08,.08),(.052,.071,.071),(.064,.059,.059),(.070,.046,.046),(.068,.032,.032),(.059,.018,.018),(.053,.009,.009),(.051,.001,.001)]
    for z,r,*unused in inbetweens(rings,5):
        for j in range(n):
            t=j*tau/n
            w=r*(1+.026*cos(5*t+.21)+.014*sin(t))
            x,y=w*cos(t),w*sin(t)
            h=z+.0032*cos(5*t+.2)*abs(z)/.072
            verts.append((x,y,h))
            # The upper cheek collapses only as the jaw closes. Keep the far
            # cheek intact. Tooth marks span the front of the cut.
            q=(x/.071)**2+((h-.008)/.065)**2
            bite=.0515+.010*q+.0022*sin(x*208+h*15)+.0006*cos(115*h)-.006*ramp(h,.012,.038)
            amount=ramp(1-q,-.23,.24)
            eaten.append((x,y-amount*max(0,y-bite),h-.003*amount*ramp(y,.015,.063)))
    skin=bridge('Apple • flesh',a.fruit,verts,n)
    skin.shape_key_add(name='Unbroken skin');a.bite=skin.shape_key_add(name='Bite • incisor arc')
    for p,q in zip(a.bite.data,eaten):p.co=q
    tube('Apple • stem',a.fruit,[(0,0,.049),(0,.001,.074),(.001,.004,.084),(.004,.005,.092)],[.005,.004,.0038,.0045],None,18)
def erase_hand(a,i):
    for obj in list(a.hand[i].children):clean(obj)
def sculpt_hand(a,i):
    # Neutral hand: fingers point towards -Y, palm faces up.
    erase_hand(a,i)
    w=a.hand[i]
    ball('Carpus',w,(0,0,0),(.034,.038,.031),n=26)
    pad=turn('Palm • cup',w,[(-.097,.024,.008),(-.073,.046,.019),(-.041,.045,.022),(-.021,.039,.023),(.015,.031,.024)],None,38)
    pad.rotation_euler.x=-pi/2
    pad.location.z=-.008
    ball('Thenar muscle',w,(i*.027,-.048,.002),(.031,.044,.024),n=26)
    ball('Metacarpals',w,(0,-.056,-.009),(.043,.049,.022),n=24)
    ball('Thumb • opposition',w,(i*.033,-.017,.031),(.023,.022,.041),n=26)
    a.flex=[];a.digits=[]
    # The fingertips follow different circles on the apple. Each digit is
    # volumetric and retains the same cross sections as it uncurls.
    for j in range(5):
        verts=[];extended=[]
        x=i*[.031,.010,-.011,-.032,.055][j]
        r=[.0101,.0097,.0094,.0091,.0122][j]
        length=[.115,.122,.11,.094,.077][j]
        for k in range(26):
            u=k/25
            rad=r*(1+.064*cos(6*pi*u))*sqrt(max(.0004,1-ramp(u,.876,1)**2))
            for n in range(14):
                t=tau*n/14
                if j!=4:
                    theta=-.055+u*length/.088
                    x0=x*(1+.19*u);rr=sqrt(.087**2-x0*x0)+rad*sin(t)
                    p=(x0+rad*cos(t),-.083-rr*sin(theta),.086-rr*cos(theta))
                    q=(x*(1+.58*u)+rad*cos(t),-.078-length*u,-.004+.013*u*u-rad*sin(t))
                else:
                    ang0=.73+u*1.14
                    rr=.068+rad*sin(t)
                    p=(i*rr*sin(ang0)*.91,-.015-.009*u+rad*cos(t),.086-rr*cos(ang0))
                    q=(i*(.044+.068*u),-.043-.047*u+rad*cos(t),.006+.014*u-rad*sin(t))
                verts.append(p);extended.append(q)
        digit=bridge(['Index','Middle','Ring','Little','Thumb'][j]+' • grip',w,verts,14)
        digit.shape_key_add(name='Wrapped')
        free=digit.shape_key_add(name='Release')
        for p,q in zip(free.data,extended):p.co=q
        a.flex.append(free);a.digits.append(digit)
    a.centre=node('Palm • fruit socket',w,(0,-.083,.086))
    apple(a)
def basis(direction,width):
    z=-direction.normalized();y=z.cross(width).normalized();x=y.cross(z).normalized()
    return Matrix((x,y,z)).transposed()
def solve(a,i,f,base,spine,wrist,hand,elbow_side=.16,front=.28):
    # Two-link IK in a pole plane. Never scale either bone.
    shoulder=base+spine@a.arm[i].location
    vec=wrist-shoulder;d=min(.62998,max(.03002,vec.length))
    direction=vec.normalized()
    mid=(.33**2-.3**2+d*d)/(2*d)
    pole=Vector((i*elbow_side,front,-1))
    pole=(pole-direction*direction.dot(pole)).normalized()
    elbow=shoulder+direction*mid+pole*sqrt(max(0,.33**2-mid**2))
    joint=shoulder+direction*d
    upper=basis(elbow-shoulder,Vector((1,0,0)))
    fore=basis(joint-elbow,Vector((1,0,0)))
    trans(a.arm[i],f,None,spine.transposed()@upper)
    trans(a.elbow[i],f,None,upper.transposed()@fore)
    trans(a.hand[i],f,None,fore.transposed()@hand)
    return joint,fore,elbow,d-vec.length
def pose_fruit(a,i,f,base,spine,target,phi,tilt,twist,release=0,pole=.21,front=.28):
    hand=rx(phi)
    offset=hand@a.centre.location
    wrist,fore,elbow,reach=solve(a,i,f,base,spine,target-offset,hand,pole,front)
    centre=wrist+offset
    trans(a.fruit,f,centre,rx(tilt)@rz(twist))
    for k,free in enumerate(a.flex):setval(free,f,release)
    pad_contacts(a,f,hand,tilt,twist,release)
    return centre,fore,elbow,reach

def pad_contacts(a,f,hand,tilt,twist,release):
    """Pose-space skin correctives, keyed in local finger space.
    Sample the modelled fruit every few frames. Adjust each phalanx by
    the local surface normal; smooth along the bone to retain the arc.
    The hand opens by blending these correctives into the uncurled pose.
    """
    from mathutils.bvhtree import BVHTree
    if not hasattr(a,'contact'):
        ob=next(o for o in a.fruit.children if o.name.startswith('Apple • flesh'))
        a.tree=BVHTree.FromPolygons([v.co for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons])
        a.contact=[]
    if not 458<=f<=480 and not (int(f)==f and (int(f)%7==0 or f in (210,211,219,226,336,347,350,353,355,356,357,358,359,444,445,458,462,465,468,472,476,480,487,493,497,502,505,511,515,521,526,533))):
        return
    if release>.999:
        if a.contact:
            for k in a.contact[-1][1]:setval(k,f,0)
        return
    H=hand.transposed()@rx(tilt)@rz(twist)
    start=a.centre.location
    values=[]
    for j,free in enumerate(a.flex):
        obj=a.digits[j]
        k=obj.shape_key_add(name='Contact • %.1f'%f,from_mix=False)
        delta=[]
        for seg in range(26):
            points=[]
            for v in obj.data.vertices[seg*14:seg*14+14]:
                p=H.transposed()@(v.co-start)
                near,n,_,d=a.tree.find_nearest(p)
                points.append(((p-near).dot(n),H@n))
            d,n=min(points,key=lambda x:x[0])
            delta.append(n*max(-.0016,.00014-d))
        for seg in range(26):
            sub=delta[max(0,seg-1):seg+2]
            change=sum(sub,Vector((0,0,0)))/len(sub)
            for v in k.data[seg*14:seg*14+14]:v.co+=change
        values.append(k)
    if a.contact:
        for old in a.contact[-1][1]:setval(old,f,0)
        for new in values:setval(new,a.contact[-1][0],0)
    for k in values:setval(k,f,1-release)
    a.contact.append((f,values))
