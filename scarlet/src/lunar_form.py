"""Kinetic sculpture for the moon suite. All surfaces are built from the rigs."""
from stage import *
import stage


def gate(root,*keys_):
    """Translate an entire set off the shooting axis while another fills frame."""
    for t,x in keys_:
        key(root,t,p=(x,0,0))


def change(o,name,coords,keys_):
    sk=o.shape_key_add(name=name,from_mix=False)
    for pt,v in zip(sk.data,coords):pt.co=v
    for t,k in keys_:
        sk.value=k
        sk.keyframe_insert(data_path='value',frame=frame(t))
    return sk


def jade(a,subject,stand):
    """A single loft from foot to tip, first attached to the judge's hand.
    Pose targets are solved in world space then written back into hand space.
    The handle first spreads into trouser folds and its point into the bow."""
    N=28
    # Height, width, depth of tablet, then height/depth/width/offset of lining.
    rows=[
        (-.14,.016,.02,-.01,.123,.153,0),(-.085,.018,.021,.12,.156,.152,0),
        (.03,.018,.021,.42,.159,.164,0),(.074,.019,.021,.687,.148,.15,0),
        (.079,.051,.04,.804,.146,.152,0),(.087,.052,.041,.946,.172,.178,0),
        (.097,.031,.034,1.04,.157,.149,0),(.149,.031,.034,1.136,.137,.125,0),
        (.214,.035,.037,1.242,.154,.136,0),(.282,.037,.042,1.355,.167,.155,-.03),
        (.337,.041,.046,1.461,.178,.196,-.028),(.386,.044,.048,1.515,.208,.209,-.009),
        (.429,.047,.051,1.571,.176,.193,.009),(.473,.052,.053,1.637,.132,.161,-.003),
        (.49,.051,.05,1.675,.143,.149,-.053),(.503,.048,.045,1.746,.194,.192,-.057),
        (.518,.045,.041,1.802,.211,.189,-.059),(.533,.039,.036,1.87,.209,.195,-.063),
        (.548,.031,.029,1.938,.164,.162,-.057),(.561,.02,.018,1.987,.093,.126,-.055),
        (.577,.006,.005,2.054,.038,.093,-.079),(.585,.001,.001,2.152,.002,.003,-.118)]
    source=[];target=[]
    for z,rx,ry,h,d,w,y in rows:
        for k in range(N):
            u=k*tau/N
            source.append(Vector((rx*cos(u),ry*sin(u),z)))
            target.append(Vector((w*cos(u),y+d*sin(u),h)))
    tablets=bridge('Jade • uninterrupted loft',a.hand[1],source,N,None)
    from lunar_motion import tablet_grip
    tablets.location,orientation=tablet_grip()
    tablets.rotation_euler=orientation.to_euler()
    # Roll each section to the nearest orientation of the incoming figure.
    sc=bpy.context.scene
    poses=[]
    for f in range(2530,2548):
        sc.frame_set(f)
        m=tablets.matrix_world.inverted()@stand.matrix_world@Matrix.Rotation(radians(-90),4,'Z')
        p=min(1,max(0,(f-2530)/11));p=p*p*(3-2*p)
        # The inner lining disappears inside the moving figure.
        tuck=min(1,max(0,(f-2539)/8))
        tuck=tuck*tuck*(3-2*tuck)
        def destination(pt):
            x,y,z=pt
            y*=1.23;x*=1.15
            # slight residual inclination of the whole form
            y+=max(0,z-.78)*(-.336*(1-p))
            return m@Vector(((1-.89*tuck)*x,(1-.95*tuck)*y,z*(1-.87*tuck)+1.086*tuck))
        # Align the indexing of all rings to avoid a pinched section at halfway.
        if not poses:
            A=m.to_3x3()@Vector((1,0,0))
            B=m.to_3x3()@Vector((0,1,0))
            rev=1 if A.x*B.y-A.y*B.x>=0 else -1
            delta=round(-rev*atan2(A.y,A.x)*N/tau)
        coords=[]
        for k,s in enumerate(source):
            q=target[k//N*N+(k*rev+delta)%N]
            coords.append(s.lerp(destination(q),p))
        poses.append((f,coords))
    key_cloud(tablets,[(f-1)/30 for f,_ in poses],(v for _,v in poses),'Turn')
    # The loft is now entirely inside the torso. Withdraw the empty handle
    # along with the offstage judge before the next action.
    key(tablets,84.86667,s=1); key(tablets,84.9,s=.000001)
    return tablets


def phoenix_stage():
    # Carry the entire next action in a stage at the very tip of the tablet.
    return node('Phoenix • at tablet tip',None,(-.807,-1.42,1.804),(0,0,0),.192)


def phoenix_camera(stand,*keys_):
    for t,x,z,h in keys_:
        cam(t,stand.location.x+.192*x,stand.location.z+.192*z,.192*h)


def sleeve_flames(a,side,on):
    """Tapered, twisted flame solids under the much softer bloom pass.
    Centres are tracked to the metacarpals, but ascent stays in world Z."""
    set_root=a.root.parent
    sc=bpy.context.scene
    anchor=node('Combustion • palm',set_root)
    samples=[]
    for f in range(frame(on-.14),frame(91.79),2):
        sc.frame_set(f)
        p=set_root.matrix_world.inverted()@a.hand[side].matrix_world@Vector((0,0,-.086))
        samples.append(((f-1)/30,p))
    for t,p in samples:key(anchor,t,p=p)
    for k in range(5):
        flame=node('Flame jet',anchor)
        radius=.061 if not k else .034
        o=lathe('Tongue',flame,[(h,radius*e,radius*e,x,0) for h,e,x in [
            (-.007,.056,0),(.024,.86,0),(.08,1.24,.004),(.122,1,.006),
            (.164,.91,.012),(.217,.73,.007),(.267,.52,-.008),(.32,.28,-.018),
            (.373,.12,-.015),(.434,.008,.002)]],None,14)
        o.shape_key_add(name='Root')
        change(o,'Convection',[(v.co.x+.076*sin(21*v.co.z)*v.co.z,v.co.y+.09*cos(16*v.co.z)*v.co.z,v.co.z) for v in o.data.vertices],
               [(on+j*.093,.5+.5*cos(1.96*j+k)) for j in range(1+int((91.85-on)/.093))])
        key(flame,on-.04,s=.0001)
        for j in range(1+int((91.9-on)/.1)):
            t=on+j*.1;q=j*1.4+k*4.335+side*.6
            a0=min(1,j*.267)
            growth=a0*(1+1.84*min(1,max(0,(t-90.22)/.78)))
            height=.945 if k==0 else .442+k*.068
            x=(k-2)*.036 if k else 0
            key(flame,t,p=(x*growth,.017*sin(k*3.5),0),
                r=(3*sin(q),10*sin(q*.7),4*cos(q)),
                s=(max(.0001,growth),max(.0001,growth),max(.0001,growth*height*(1+.21*sin(q)))))

def swap(o,at,before,after):
    """Cut only between two coincident versions of the same topology."""
    key(o,at-1/30,p=(before,0,0))
    key(o,at,p=(after,0,0))
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='CONSTANT'


def ramp(v,a,b):
    v=min(1,max(0,(v-a)/(b-a)))
    return v*v*(3-2*v)


def key_cloud(o,times,coords,label='Orbit'):
    """Absolute cubic geometry over a single clock. In particular a turn
    through 720 degrees must not decelerate at every intermediate pose."""
    import numpy as np
    ids=[frame(t) for t in times]
    uniform=len(set(b-a for a,b in zip(ids,ids[1:])))==1
    for k,(f,points) in enumerate(zip(ids,coords)):
        block=o.shape_key_add(name=f'{label} {f:04d}',from_mix=False)
        if not k:
            keys=o.data.shape_keys
            keys.use_relative=False
        block.interpolation='KEY_CATMULL_ROM'
        block.data.foreach_set('co',np.asarray(points,dtype='f',order='C').reshape(-1))
        if not uniform or k in (0,len(ids)-1):
            keys.eval_time=block.frame
            keys.keyframe_insert(data_path='eval_time',frame=f)
    if uniform:
        for fc in keys.animation_data.action.fcurves:
            for point in fc.keyframe_points:point.interpolation='LINEAR'


def ensemble_mesh(actors,start,name,ink):
    """Collect only solid, independent actor parts at the start of a
    deformation. The rig is retained offstage, aligned at the switch.
    """
    import numpy as np
    sc=bpy.context.scene
    sc.frame_set(start)
    dg=bpy.context.evaluated_depsgraph_get()
    verts=[];faces=[];offset=0
    for a in actors:
        for ob in sorted(a.root.children_recursive,key=lambda o:o.name):
            if ob.type!='MESH':continue
            oo=ob.evaluated_get(dg)
            pts=oo.data.vertices
            co=np.empty(len(pts)*3,'f')
            pts.foreach_get('co',co)
            m=np.asarray(oo.matrix_world)
            verts.append(co.reshape(-1,3)@m[:3,:3].T+m[:3,3])
            faces.extend(tuple(offset+j for j in p.vertices) for p in oo.data.polygons)
            offset+=len(pts)
    base=np.concatenate(verts)
    skin=mesh(name,None,base.tolist(),faces,ink)
    stage_gate=node(name+' • original cast')
    for a in actors:a.root.parent=stage_gate
    swap(stage_gate,(start-1)/30,0,15)
    swap(skin,(start-1)/30,15,0)
    return skin,base

def converge(actors):
    """Close the eye. Both bodies stretch sideways along the spindle,
    first at the waist and then along the brim and tips of the hair.
    A shallow twist about X gives the two halves distinct depth.
    """
    import numpy as np
    start=frame(139.36667)
    skin,base=ensemble_mesh(actors,start,'Converging spindle',0)
    times=[(f-1)/30 for f in range(start,frame(139.701)+1)]
    def fold(t):
        x,y,z=base.T
        x=x-.283
        z=z-1.457
        pinch=ramp(t,139.349,139.621)
        slide=ramp(t,139.369,139.614)
        a=.071*np.tanh(x*8)*sin(pi*pinch)
        width=x+slide*(1.737*np.tanh(2.16*(x+.074*z))-x)
        r=.505+.5*np.cos(pi*width/(7*1.291/4.8))
        h=z*np.cos(a)+(y-.51)*np.sin(a)
        dep=(y-.51)*np.cos(a)-z*np.sin(a)
        h=(1.-pinch**1.19)*h+pinch*r*.009*np.tanh(2.1*h)
        dep=(1.-pinch)*y+pinch*(1.291/1.2+r*.017*np.tanh(dep*2.1))
        return np.stack((width+.283,dep,h+1.457),axis=1)
    key_cloud(skin,times,map(fold,times))
    # Once inside the volume, follow the common spindle into the next shot.
    key(skin,139.761,p=(0,0,0),s=1,linear=True)
    key(skin,139.972,p=(.282972,1.0757,1.456854),s=.0001,linear=True)
    return skin

def constellation(actors):
    """Take only the editable 3D characters at the onset of the turn.
    Concatenate the solid components in world coordinates. Each existing
    vertex then orbits at a different speed and folds into the lunar sphere.
    The deformation also changes depth. No camera projection is involved.
    """
    import numpy as np
    start=frame(97.16666667)
    skin,base=ensemble_mesh(actors,start,'Celestial centrifuge • full volume',1)
    times=[(n-1)/30 for n in range(start,frame(98.61)+1,2)]
    def wind(t):
        d=t-times[0]
        x,y,z=base.T
        z=z-1.59
        close=ramp(d,.13,.58)
        # The side nearer the waist accelerates first; the hems trail behind.
        axis=x*(1.-close*.23*np.exp(-(x/.24)**2)*np.clip((z+.28)/.3,0,1))
        radius=np.sqrt(axis*axis+z*z+.033*y*y+1e-12)
        angle=d*(1.964+4.53*d)*np.clip(1.-radius/1.182,0,1)+d*.285
        stretch=1.+.127*ramp(d,.23,.627)
        bound=ramp(d,.665,1.29)
        length=radius*stretch
        length+=bound*(np.minimum(length,.681)-length)
        # Settle the complete circlet just inside the three-dimensional moon.
        length*=1.-.167*ramp(d,1.15,1.47)
        scale=length/radius
        c=np.cos(angle);s=np.sin(angle)
        bend=ramp(d,.23,.73)
        return np.stack((scale*(axis*c+z*s),y*(1-.63*bound)+bend*.084*np.sin(angle+2*z),
                         1.59+scale*(z*c-axis*s)),axis=1)
    key_cloud(skin,times,map(wind,times))
    key(skin,98.61,p=(0,0,0),s=1,linear=True);key(skin,98.95,p=(0,0,1.58984),s=.0001,linear=True)
    umbra()
    # Two broadening fabric trains, anchored at the skirts. Their outer
    # edges catch the circular limb before the centre winds shut.
    for sign in (-1,1):
        def train(t):
            d=t-times[0]
            q=ramp(d,.25,1.05)
            span=.014+.914*q
            width=.006+.279*q
            vs=[]
            for n in range(44):
                u=n/43
                h=-(1-u)*.973+u*span
                x=sign*(.341+.052*h)
                r=hypot(x,h)
                a=d*(1.964+4.53*d)*max(0,1-r/1.182)+d*.285
                r0=r*(1.+.127*ramp(d,.23,.627))
                r0+=ramp(d,.665,1.29)*(min(r0,.68)-r0)
                for j in range(16):
                    w=width*(.08+.92*sin(pi*u)**.48)*cos(tau*j/16)
                    dx=x+w
                    dr=hypot(dx,h)
                    an=d*(1.964+4.53*d)*max(0,1-dr/1.182)+d*.285
                    mag=dr*1.095
                    mag+=ramp(d,.665,1.29)*(min(.68,mag)-mag)
                    mag*=1-.16*ramp(d,1.15,1.47)
                    cx=(dx*cos(an)+h*sin(an))*mag/dr
                    cz=(h*cos(an)-dx*sin(an))*mag/dr
                    vs.append((cx,.52+.05*sin(tau*j/16),1.59+cz))
            return vs
        times2=[t for t in times if t>=97.5]
        ribbon=bridge('Skirt train • lunar limb',skin,train(times2[0]),16,1)
        key_cloud(ribbon,times2,map(train,times2))
        # Emerge from the original skirt volume as the impulse begins.
        key(ribbon,97.42,s=.000001,p=(sign*.318,0,1.082))
        key(ribbon,97.565,s=1,p=(0,0,0))


def orbit_place(orb,*keys_):
    for t,r in keys_:key(orb,t,s=r)


def umbra():
    """The dark crescent shrinks from outside in as a single
    curved rib winds around the true sphere."""
    times=[(f-1)/30 for f in range(frame(97.73),frame(98.63)+1)]
    def shape(t):
        t0=t-97.7333
        seq=[]
        sweep=5.55+2.71*ramp(t,97.74,98.53)
        bloom=ramp(t,98.064,98.257)*(1-ramp(t,98.357,98.583))
        for j in range(97):
            u=j/96
            r=.084+.591*u**1.22
            w=.112*(1-u)**1.25+.003
            th=2.41-9.04*t0+sweep*u
            width=w*bloom*(1.-(1-u)**10)
            for k in range(12):
                ang=k*tau/12
                length=r+width*cos(ang)
                seq.append((length*cos(th),-1.18+.12*u+width*.74*sin(ang),
                            1.59+length*sin(th)))
        return seq
    o=bridge('Umbra • tapering sickle',None,shape(times[0]),12,0)
    key_cloud(o,times,map(shape,times))
    key(o,97.7,p=(0,0,0));key(o,98.633,p=(0,0,0));key(o,98.667,p=(0,0,-8))
