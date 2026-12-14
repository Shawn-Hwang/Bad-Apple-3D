"""The last strides of the river runner, 30 Hz score frames.
Apply to a native VI/Flight scene before publication. All movements act on the
real articulated hierarchy. No reference assets or screen-space deformation.
"""
from math import radians,pi,sin,cos,acos,atan2
from mathutils import Euler,Matrix,Vector

def smooth(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)

def weight(f,a,b,c,d):
    return smooth((f-a)/(b-a))*smooth((d-f)/(d-c))

def sample(poses,f):
    """Monotone Hermite on unequal beat subdivisions."""
    if f<=poses[0][0]:return tuple(poses[0][1:])
    if f>=poses[-1][0]:return tuple(poses[-1][1:])
    i=next(i for i in range(len(poses)-1) if poses[i+1][0]>=f)
    a,b=poses[i:i+2]
    dt=b[0]-a[0]
    u=(f-a[0])/dt
    def slope(i,j):
        if i==0 or i==len(poses)-1:return 0
        a,b,c=poses[i-1:i+2]
        l=(b[j]-a[j])/(b[0]-a[0])
        r=(c[j]-b[j])/(c[0]-b[0])
        return 0 if l*r<=0 else 2*l*r/(l+r)
    return tuple(x+(y-x)*smooth(u)+u*(1-u)*dt*((1-u)*slope(i,j)-u*slope(i+1,j)) for j,(x,y) in enumerate(zip(a[1:],b[1:]),1))

def eul(*r):
    return Euler(tuple(map(radians,r)),'XYZ')
def X(r):return Matrix.Rotation(radians(r),3,'X')
def Y(r):return Matrix.Rotation(radians(r),3,'Y')
def Z(r):return Matrix.Rotation(radians(r),3,'Z')

def curves(o,path):
    ad=o.animation_data
    if ad and ad.action:
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    if bag.slot_handle==ad.action_slot.handle:
                        for c in bag.fcurves:
                            if c.data_path==path:yield c

def base(o,prop):
    c=sorted(curves(o,prop),key=lambda q:q.array_index)
    if not c:
        v=tuple(getattr(o,prop))
        return lambda _:v
    assert len(c)==3,(o,c)
    return lambda f:tuple(k.evaluate(f) for k in c)

# Upper arm, elbow, wrist pitch, pronation, lateral sweep and wrist side bend.
REACH=[
 (5306,-43,-112,57,6,8,0),
 (5309,-69,-98,14,19,11,-2),
 (5312,-101,-39,-15,38,16,-5),
 (5315,-106,-22,-16,39,13,-4),
 (5319,-103,-21,-10,38,7,1),
 (5323,-108,-29,6,33,14,3),
 (5326,-106,-25,0,32,10,0),
 (5329,-102,-17,-9,32,9,-3),
 (5333,-103,-19,-21,43,8,-2),
 (5336,-110,-24,-14,45,10,3),
 (5339,-110,-23,-12,43,11,4),
 (5343,-100,-30,-4,41,10,-1),
 (5345,-103,-26,-7,40,8,-1),
 (5347,-113,-10,-3,35,4,0),
 (5350,-116,-20,0,39,5,1),
 (5353,-116,-18,1,37,6,2),
 (5357,-104,-21,-15,39,10,-3),
 (5361,-102,-24,-4,61,9,-2),
 (5365,-108,-22,-2,63,9,0),
 (5368,-108,-26,6,59,11,0),
 (5371,-113,-34,3,55,13,0),
 (5374,-127,-31,6,54,16,0),
 (5381,-162,-10,3,28,5,0),
 (5387,-171,-5,2,5,0,0)]
FAR=[
 (5306,33,-44,0),(5309,13,-64,0),(5311,-24,-80,-12),(5313,-47,-93,-19),(5316,-54,-93,-17),
 (5321,-22,-81,-3),(5324,2,-65,0),(5329,19,-51,0),
 (5333,4,-59,-6),(5336,-33,-95,-17),(5339,-45,-94,-51),
 (5342,-49,-94,-50),(5345,-22,-91,-15),(5351,24,-45,-3),(5363,-2,-55,0)]
TRAVEL=[
 (5306,0,0),(5312,-.166,-.046),(5317,-.019,.023),
 (5323,-.2,-.002),(5328,.006,.019),(5333,.066,.108),
 (5337,.093,-.056),(5340,.191,-.011),(5343,.204,.112),
 (5345,.146,.122),(5347,-.008,.038),(5349,-.068,-.06),
 (5351,-.073,-.104),(5355,-.123,.025),(5357,-.127,.061),
 (5359.5,-.24,.185),(5361,-.368,.162),(5362,-.322,.041),
 (5365,-.092,.075),(5369,-.024,.058),(5373,.027,.091),(5378,.167,.115),(5387,0,0)]
BANK=[(5333,0),(5337,5),(5342,17),(5346,13),(5351,10),(5355,4),(5357,0)]
# Thumb lift, spread, distal release
FAN=[(5309,0,.5,0),(5314,13,.67,.95),(5318,26,.85,1),
 (5324,27,1.05,1.54),(5328,32,1.08,1.43),(5333,12,.62,.75),
 (5338,3,.65,.51),(5343,6,.74,.93),(5348,22,1.13,1.1),
 (5352,17,1.19,1.25),(5356,8,1.,1.22),(5363,3,.42,1.31),
 (5375,11,.43,.8),(5388,10,.6,1.)]

def tip_keys(mesh,i):
    # Reprofile the tapered ends for the close lens. A second morph
    # rotates two short sections about the anatomical flexion axes.
    keys=mesh.data.shape_keys.key_blocks
    base=keys[0]
    length=max(-v.co.z for v in base.data)
    new=mesh.shape_key_add(name='Reaching • profile',from_mix=False)
    soft=mesh.shape_key_add(name='Reaching • soft tips',from_mix=False)
    soft.relative_key=new
    for p,q,r in zip(base.data,new.data,soft.data):
        u=max(0,-p.co.z/length)
        long=(.046,.164,.105,.092,.083)[i]
        x=-.0088*u*u
        y=-.0023*u**4
        fac=1-.07*smooth(u/.4)-.13*smooth((u-.53)/.46)
        q.co=((p.co.x-x)*fac+x,(p.co.y-y)*fac+y,p.co.z*(1+long))
        v=q.co.copy()
        for at,bend in ((.72,19),(.39,31)):
            centre=Vector((-.0088*at*at,-.0023*at**4,-at*length*(1+long)))
            v=Y(bend*(.91,1.07,1.12,1.24,1.33)[i]*smooth((u-at+.115)/.23))@(v-centre)+centre
        r.co=v
    return new,soft

def floor(hip):
    """Keep the runner on her own runway until the last toe lifts."""
    p=base(hip,'location')
    def ground(f):
        x,y,z=p(f)
        stride=weight(f,5305,5308.5,5352,5361)
        beat=(f-5311)*pi/13
        return (x-.025*stride*sin(2*beat), y+.022*stride*cos(beat),
                z+stride*(.964-.079*cos(2*beat)-z))
    return ground

def step(f,offset,ground,dive):
    # Ages 24..25 load the heel, 0..3 roll off the toe. Between
    # supports the leg folds, then reaches out for its next landing.
    age=(f-5311-offset+2)%26-2
    beat=f-age
    x,y,height=ground(f)
    ex,ey,ez=ground(beat)
    angle=sample([(-2,-6),(0,0),(2,8),(4,30),(7,59),(10,66),
                  (13,53),(16,24),(20,-12),(24,-6)],age)[0]
    pitch=radians(angle)
    dx,h=sample([(-2,-.09,.107),(0,-.045,.088),(2,.014,.13),
            (4,.134,.208),(6,.379,.318),(8,.475,.398),
            (11,.389,.46),(13,.153,.432),(16,-.091,.338),
            (19,-.353,.244),(21,-.317,.193),(23,-.193,.119),
            (24,-.09,.107)],age)
    support=1-smooth((age-2.5)/3) if age<10 else smooth((age-21)/3)
    tx=ex if age<10 else ground(beat+26)[0]
    sole=-.206 if angle>0 else .071
    dx+=support*(-.045+tx-x+sole*(1-cos(pitch))-.088*sin(pitch)-dx)
    h+=support*(.088*cos(pitch)-sole*sin(pitch)-h)
    dz=height-h
    # Sagittal two-link solve. Counter-rotate the sole to land level.
    k=acos(max(-1,min(.999,(dx*dx+dz*dz-.47**2-.44**2)/(2*.47*.44))))
    u=atan2(dx,dz)-atan2(.44*sin(k),.47+.44*cos(k))
    return u+dive,k,pitch-u-k

def hem(sc,actor,find):
    """Refit upper and lower pleats to the new knee trajectories in
    actor space. The support envelope is independent of the film camera."""
    import bpy
    import numpy as np
    skirt=find('Skirt • pivot')
    fabrics=[o for o in skirt.children if o.name.startswith(('Dress','Petticoat'))]
    guide=[]
    for side in ('.L','.R'):
        for label,stations in [
          ('Hip',[(.01,.097),(.14,.108),(.28,.104),(.38,.091),(.463,.08)]),
          ('Knee',[(0,.078),(.14,.082),(.24,.077),(.30,.068),(.40,.062),(.44,.055)]),
          ('Ankle',[(.02,.075)])]:
            obj=find(label+side)
            for h,r in stations:guide.append((obj,Vector((0,-.016 if label=='Ankle' else 0,-h)),r))
        boot=next(o for o in find('Ankle'+side).children if o.name.startswith('Boot'))
        for v in list(boot.data.vertices)[::4]:guide.append((boot,v.co.copy(),.033))
    def points(key):
        a=np.empty(len(key.data)*3,'f')
        key.data.foreach_get('co',a)
        return a.reshape((-1,3))
    def ramp(t):
        t=np.clip(t,0.,1.)
        return t*t*(3-2*t)
    raw={o:points(o.data.shape_keys.key_blocks[0]) for o in fabrics}
    plan=[]
    for f in range(5307,5402,2):
        sc.frame_set(f)
        dep=bpy.context.evaluated_depsgraph_get()
        inv=actor.matrix_world.inverted()
        cx,cy,cz,rad=np.array([(*((inv@b.matrix_world)@pos),r) for b,pos,r in guide],dtype='f').T
        for o in fabrics:
            inner=o.name.startswith('Petticoat')
            m=inv@o.matrix_world
            # Rest pleats are retained, with a lift first above the running
            # knee and a little later around the train of the underskirt.
            pts=raw[o]
            x,y,h=pts.T
            q=ramp(-h/.57)
            r=np.maximum(1e-5,np.hypot(x,y))
            dx=x/r;dy=y/r
            a=np.arctan2(y,x)
            phase=(f-5312-int(inner))*pi/13
            z=h*(1-.13*q*(1-smooth((f-5356)/20)))+q*(.024*cos(2*phase-.51)+.028*np.cos(3*a+phase)+.043+.027*np.sin(a*5-2*phase))
            d=z[:,None]+1-cz
            start=np.clip((.056-z[:,None])/(.056+np.maximum(.025,1-cz)),0,1)**.84
            reach=.16+start*(dx[:,None]*cx+dy[:,None]*cy+rad-.16)-.019*np.maximum(0,-d)
            clearance=reach.max(axis=1)+(.038 if inner else .067)+.011*np.cos(21*a+.21)
            gap=np.minimum(.221+2.1*np.maximum(0,-z),clearance)-r
            lift=.5*(gap+np.sqrt(gap*gap+.00018))
            cloth=r+lift+.013*q*np.cos(a*4+phase)
            goal=np.stack((dx*cloth,dy*cloth,1+z),axis=1)
            # Remaining seam offsets are local to the original dress mesh.
            mat=np.asarray(m.inverted(),dtype='f')
            local=goal@mat[:3,:3].T+mat[:3,3]
            seam=ramp((.11-h)/.116)[:,None]
            current=np.empty(pts.size,'f')
            o.evaluated_get(dep).data.vertices.foreach_get('co',current)
            offset=seam*(local-current.reshape((-1,3)))*weight(f,5305,5309,5392,5403)
            plan.append((o,f,pts+offset))
    for o,f,pts in plan:
        key=o.shape_key_add(name='Running hem • %04d'%f,from_mix=False)
        key.data.foreach_set('co',pts.ravel())
        for t,w in [(f-2,0),(f,1),(f+2,0)]:
            key.value=w
            key.keyframe_insert('value',frame=t)
    for o in fabrics:
        ad=o.data.shape_keys.animation_data
        for bag in ad.action.layers[0].strips[0].channelbags:
            for fc in bag.fcurves:
                if 'Running hem' in fc.data_path:
                    for p in fc.keyframe_points:p.interpolation='LINEAR'


def apply(s):
    if s.get('stride7'):return
    if s.render.fps!=30:raise ValueError('stride7.apply expects the native 30 Hz scene')
    a=s.objects['Shanghai • Nitori • Root']
    objects=a.children_recursive
    def find(name):return next(o for o in objects if o.name.startswith(name))
    lead=[find(n+'.L') for n in ('Shoulder','Elbow','Wrist','Thumb','Index','Middle','Ring','Little')]
    sh,el,wr,*fingers=lead
    far=[find(n+'.R') for n in ('Shoulder','Elbow','Wrist')]
    body=sh.parent
    head=find('Head')
    hip=a.parent
    aim=s.camera.parent
    flight=hip.parent
    scale=base(flight,'scale')
    trolley=base(flight.parent,'scale')
    legs=[[find(n+'.'+side) for n in ('Hip','Knee','Ankle')] for side in ('R','L')]
    rear=[find(n+'.R') for n in ('Thumb','Index','Middle','Ring','Little')]
    originals={o:base(o,'rotation_euler') for o in lead+far+rear+legs[0]+legs[1]}
    home=s.frame_current,s.frame_subframe
    run=base(hip,'location')
    dive=base(hip,'rotation_euler')
    ground=floor(hip)
    close=[]
    for finger in rear:
        pad=next(c for c in finger.children if c.name.startswith('Digit'))
        keys=pad.data.shape_keys
        old=keys.key_blocks['Distal flexion']
        k=pad.shape_key_add(name='Follow • running fist',from_mix=False)
        for p,q in zip(old.data,k.data):q.co=p.co
        c=next(curves(keys,old.path_from_id('value')))
        close.append((k,c))
    def key(o,prop,v,f):
        if f==5305 or f==5403:v=(1.,)*3 if prop=='delta_scale' else (0.,)*3
        setattr(o,prop,v)
        o.keyframe_insert(prop,frame=f,group='VII • Last strides')
    def turn(o,M,w,f):
        A=Euler(originals[o](f),'XYZ').to_matrix()
        d=(M@A.transposed()).to_euler('XYZ')
        key(o,'delta_rotation_euler',tuple(w*v for v in d),f)
    pads=[]
    for i,finger in enumerate(fingers):
        pad=next(c for c in finger.children if c.name.startswith('Digit'))
        pads.append(tip_keys(pad,i))
    knots=[o for o in head.children if o.name.startswith('Wind knot')]
    caps=[]
    for parent in (sh,far[0]):
        sleeve=next(o for o in parent.children if o.name.startswith('Fitted sleeve'))
        if not sleeve.data.shape_keys:sleeve.shape_key_add(name='Seam')
        cap=sleeve.shape_key_add(name='Gathered shoulder',from_mix=False)
        for p in cap.data:
            if p.co.z>-.05:
                p.co.z=.046
                p.co.x*=.81
                p.co.y*=.85
            elif p.co.z>-.14:
                p.co.z=-.061
                p.co.x*=1.067
                p.co.y*=1.051
        caps.append(cap)
    cloth=next(o for o in el.children if o.name.startswith('Water cuff'))
    if not cloth.data.shape_keys:cloth.shape_key_add(name='Seam')
    cuff=cloth.shape_key_add(name='Rim • extension',from_mix=False)
    for p in cuff.data:
        amount=smooth((-p.co.z-.14)/.132)
        p.co.z-=.008*amount
        p.co.x*=1+.13*amount
        p.co.y*=1+.12*amount
    for n in range(5305*2,5403*2+1):
        f=n/2
        w=weight(f,5306,5313,5367,5388)
        u,e,p,roll,out,bend=sample(REACH,f)
        # The radius follows the revolving palm. Do not ask the wrist
        # alone to carry pronation. Leave some freedom for deviation.
        # The forward shoulder rolls out from under the collar.
        extension=sample([(5306,0),(5313,.024),(5329,.021),(5339,.043),(5349,.064),(5364,.023),(5379,0)],f)[0]
        key(sh,'delta_location',(0,-extension,.39*extension),f)
        opening=weight(f,5363,5377,5398,5403)
        arch=weight(f,5370,5379,5394,5403)
        near=eul(u,-out*(1-opening),0).to_matrix()@Y(-14*opening)
        after=Euler(originals[sh](f)).to_matrix()@Y(-14*opening)
        if f>=5371:
            near=near.lerp(after,1-w)
            wsh=1.
        else:wsh=w
        turn(sh,X(29*arch)@near,wsh,f)
        if f<5371:turn(el,X(e)@Z(-roll*.82),w,f)
        else:
            neutral=Euler(originals[el](f)).to_matrix()
            turn(el,X(-12*arch)@(X(e)@Z(-roll*.82)).lerp(neutral,1-w),1,f)
        turn(wr,Z(roll*.82)@X(p)@Y(bend)@Z(-roll),w,f)
        tw=weight(f,5308,5313,5371,5388)
        key(wr,'delta_scale',(1+.145*weight(f,5306,5315,5363,5377),)*3,f)
        for i,(finger,(profile,pad)) in enumerate(zip(fingers,pads)):
            wave=(f-5316-.42*i)*pi/6.52
            lift,spread,curl=sample(FAN,f-.27*max(0,i-1))
            tx=(-14-lift,-10*spread+6*weight(f,5320,5323,5327,5330),1,8*spread,16*spread)[i]+sin(wave)*(4,1,2,2,2)[i]
            ty=(20-lift*.58,2+9*weight(f,5317,5322,5328,5332),8*spread,13.5*spread,18.5*spread)[i]+cos(wave)*(4,2,3,4,4)[i]
            turn(finger,eul(tx,ty,0).to_matrix(),tw,f)
            profile.value=tw
            profile.keyframe_insert('value',frame=f)
            pad.value=(.17,.22,.34,.49,.67)[i]*tw*curl*(1+.18*cos(wave-.5))
            pad.keyframe_insert('value',frame=f)
        # Rear arm comes forward on the next stride.
        x,y,z=sample(FAR,f)
        fw=weight(f,5305,5308,5352,5364)
        wings=sample([(5305,20),(5308,24),(5312,0),(5318,0),(5325,19),(5332,22),(5336,0),
                      (5345,0),(5349,23),(5356,27),(5364,17)],f)[0]
        farU=eul(x,7+.89*wings,z-.72*wings).to_matrix()
        farE=X(y)
        swing=sample([(5309,0),(5315,-29),(5322,0),(5334,0),(5339,-36),(5342,-42),(5346,-15),(5353,0)],f)[0]
        axis=farU@(Vector((0,0,-.33))+farE@Vector((0,0,-.30)))
        back=Matrix.Rotation(radians(swing),3,axis)@farU
        if f>=5352:
            air=Euler(originals[far[0]](f)).to_matrix()@Y(23*weight(f,5352,5360,5397,5403))
            back=back.lerp(air,1-fw)
            turn(far[0],back,1,f)
        else:turn(far[0],back,fw,f)
        turn(far[1],farE@Z(.52*swing),fw,f)
        turn(far[2],eul(8,0,3).to_matrix(),fw,f)
        key(far[-1],'delta_scale',(1+.12*fw,)*3,f)
        cuff.value=weight(f,5306,5314,5368,5382)
        cuff.keyframe_insert('value',frame=f)
        for cap in caps:
            cap.value=weight(f,5305,5311,5398,5403)
            cap.keyframe_insert('value',frame=f)
        for j,knot in enumerate(knots):
            follow=weight(f,5306,5314,5328,5341)+1.4*arch
            drag=(f-5319-1.51*j)*pi/6.52
            key(knot,'delta_rotation_euler',eul(follow*(-11+6*sin(drag)),0,(-1)**j*17*follow),f)
            key(knot,'delta_scale',(1-.27*follow,)*3,f)
        phase=(f-5323.5)*pi/6.52
        bw=weight(f,5313,5321,5348,5364)
        sway=sin(phase*.5+.6)
        root=Vector(ground(f))-Vector(run(f))
        key(hip,'delta_location',tuple(root),f)
        stride=weight(f,5305,5308.5,5352,5363)
        for j,chain in enumerate(legs):
            angles=step(f,13*j,ground,dive(f)[1])
            for obj,v in zip(chain,angles):
                turn(obj,Matrix.Rotation(v,3,'X'),stride,f)
        # Relax the rear hand before going over the lip.
        fist=weight(f,5308,5312,5346,5354)
        for i,((k,c),finger) in enumerate(zip(close,rear)):
            k.value=max(0,((.28 if i==0 else .96)-c.evaluate(f))*fist)
            k.keyframe_insert('value',frame=f)
            turn(finger,eul(-25 if i==0 else -1.8+i,-29 if i==0 else -72,0).to_matrix(),fist,f)
        key(body,'delta_rotation_euler',eul(2.5*bw*cos(phase-.45)-20*arch,-2.2*bw*sway,-8*bw*sway),f)
        key(head,'delta_rotation_euler',eul(-1.7*bw*cos(phase-.8)-sample([(5306,0),(5332,5),(5346,13),(5354,7),(5362,27),(5370,47),(5376,55),(5388,0)],f)[0],.9*bw*sway,5*bw*sin(phase*.5+.38)),f)
        key(s.camera,'delta_rotation_euler',eul(0,sample(BANK,f)[0],0),f)
        follow=weight(f,5341,5347,5354,5358)
        key(head,'delta_location',(0,.023*follow,.014*follow),f)
        dx,dz=sample(TRAVEL,f)
        dx-=.021*follow
        dx+=sample([(5371,0),(5376,-.121),(5380,.051),(5392,.218),(5403,0)],f)[0]
        dz+=sample([(5371,0),(5376,.122),(5381,.018),(5390,-.175),(5398,-.254),(5403,0)],f)[0]
        # Dolly compensation preserves the arc into the white field.
        dx+=root.x-.044*bw*sin(phase+.6)
        dz+=root.z+.068*bw*cos(phase)
        unit=scale(f)[0]*trolley(f)[0]
        key(aim,'delta_location',(dx*unit,0,dz*unit),f)
    # The centre of the moving stage travels with the optical axis as
    # the waters approach. Refine the framing before the transfer.
    lens=next(curves(s.camera.data,'ortho_scale'))
    # Bake the two end tangents too. Blender's continuous-acceleration
    # solver must not change neighbouring shots just outside the pull.
    guards=[(k,k.handle_left.copy(),k.handle_right.copy())
            for k in lens.keyframe_points if k.co.x in (5371.,5403.)]
    for k in lens.keyframe_points:
        f=k.co.x
        if 5371<f<5403:
            k.co.y*=sample([(5371,1.),(5376,.88),(5380,.792),(5387,.824),
                            (5392,.839),(5399,.924),(5403,1.)],f)[0]
    for k,l,r in guards:
        k.handle_left_type=k.handle_right_type='FREE'
        k.handle_left=l
        k.handle_right=r
    lens.update()
    hem(s,a,find)
    s.frame_set(home[0],subframe=home[1])
    s['stride7']='VII / The last strides'
