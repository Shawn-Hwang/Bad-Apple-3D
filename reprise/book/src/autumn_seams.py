"""Shared physical bridges between Autumn sets."""
import stage
from stage import *

def iris(parent):
    # Coordinates in the aperture frame. Fall toward the crown along
    # the optical axis, leaving the rim behind the pupil.
    iris=node('Pupil',parent,(0,-.85,0),(-90,0,0))
    ball('Pearl',iris,(0,0,0),.716,1,n=56)
    for t,sz in [(140,.00001),(140.37,.00001),(140.41,1),(140.65,.983),(140.83,(.91,.91,.26)),(141.01,.00001)]:
        key(iris,t,s=sz)
    for t,z in [(140,2.7),(140.77,2.23),(141.01,1.818)]:key(iris,t,p=(0,1.85-z,0))
    return iris

def eyelid(parent=None):
    def size(o,*keys):
        for t,*xyz in keys:key(o,t,s=xyz)
    def bend(o,*keys):
        for t,*a in keys:key(o,t,r=(a+[0]*3)[:3])
    # Volumetric spindle. The white iris hands over to the real hat seen from above.
    lid=node('Lid',parent or stage.pivot,(0,4,0))
    rows=[]
    for j in range(65):
        u=j/32-1
        r=.005+.5+.5*cos(pi*u)
        rows.append([(u,.1*r*sin(i*pi/8),r*cos(i*pi/8)) for i in range(16)])
    o=bridge('Opening seam',lid,[p for row in rows for p in row],16,0)
    o.shape_key_add(name='Basis')
    arc=o.shape_key_add(name='Lower eyelid')
    for v in arc.data:
        v.co.z-=.66*(1+cos(pi*v.co.x))
    arc.slider_max=7
    for t,k in [(140,0),(140.18,6),(140.28,4),(140.4,.36),(140.5,0)]:
        arc.value=k;arc.keyframe_insert('value',frame=round(t*30)+1)
    size(lid,(139.42,.0001,.0001,.0001),(139.501,2.984,1,.611),(139.568,6.432,1,.288),(139.615,6.87,1,.163),(139.759,7,1,.051),(140,7,1,.051),(140.13,4.1,1,.048),(140.28,3,1,.084),(140.38,2.85,1,.68),(140.51,2.8,1,1.29),(140.75,2.9,1,.85),(141,3.15,1,.71),(141.28,3.62,1,.89),(141.65,3.88,1,1.20),(141.95,4.45,1,1.81),(142.1,6.04,1,3.74))
    bend(lid,(140,0),(141.3,0),(141.74,0,-18),(141.94,0,-42),(142.1,0,-56))
    return lid

class Set:
    """Place a complete set and its camera path in one common 3D frame.
    Cameras retain their authored orthographic span relative to the set.
    Timed parking is only used for pieces clear of the camera's field.
    """
    current=None
    def __init__(self,title,ink,scale=1,pole=(0,0,0),anchor=(0,0,0),roll=0):
        self.title,self.ink,self.scale,self.roll=title,ink,scale,roll
        self.R=Matrix.Rotation(radians(-roll),4,'Y')
        self.p=Vector(anchor)-scale*(self.R@Vector(pole))
        self.basis=Matrix.Translation(self.p)@self.R@Matrix.Scale(scale,4)
        self.moves=[]
    def __enter__(self):
        self.o=node(self.title,None,self.p,(0,-self.roll,0),self.scale)
        self.before=set(stage.scene.objects)
        stage.ink=self.ink
        Set.current=self
        return self
    def __exit__(self,*args):
        Set.current=None
        self.parts=[o for o in stage.scene.objects if not o.parent and o not in self.before]
        for o in self.parts:o.parent=self.o
    def park(self,in_at=None,out_at=None):
        # Move nested assemblies out of the way only when off-camera.
        for t,is_in in [(in_at,True),(out_at,False)]:
            if t is None: continue
            t=round(t*30)/30
            away=self.p+Vector((320,0,0))
            key(self.o,t-1/30 if is_in else t,p=away if is_in else self.p)
            key(self.o,t if is_in else t+1/30,p=self.p if is_in else away)
    def camera(self):
        for t,x,z,h,yaw,pitch,roll in self.moves:
            if self.roll and (yaw or pitch):raise ValueError('Expected a pure roll')
            p=self.basis@Vector((x,0,z))
            stage.cam(t,p.x,p.z,h*self.scale,yaw,pitch,roll+self.roll)
            key(stage.pivot,t,p=p)
    @classmethod
    def record(cls,t,x,z,h,yaw=0,pitch=0,roll=0):
        if cls.current:cls.current.moves.append((t,x,z,h,yaw,pitch,roll))
        stage.cam(t,x,z,h,yaw,pitch,roll)

def export_take(group,description):
    """One authored timeline, with identical geometry and F-curves saved
    for each editable editorial range. Extend handles to inspect continuity.
    """
    s=stage.scene
    s['long_take_start']=frame(group[0][0])
    s['long_take_end']=frame(group[-1][1])-1
    s['long_take_notes']=description
    s.timeline_markers.clear()
    for start,end,title in group:s.timeline_markers.new(title,frame=frame(start))
    for start,end,title in group:
        s.name=title
        s.frame_start=frame(start)
        s.frame_end=frame(end)-1
        slug=re.sub('[^A-Za-z0-9_-]+','_',title).strip('_')[:36]
        stage.file='%04d_%s_%s.blend'%(frame(start),stage.seq,slug)
        s.render.filepath='//../renders/'+stage.file[:-6]+'/'
        stage.active=True
        stage.finish()

def shape(o,name,timing):
    if not o.data.shape_keys:o.shape_key_add(name='Rest')
    k=o.shape_key_add(name=name,from_mix=False)
    for t,v in timing:
        k.value=v
        k.keyframe_insert('value',frame=frame(t))
    return k

def nectar_skirt(drop,nectar,alice,carriage):
    """Lift the liquid free of the bottle, then let it become the
    petticoat. No duplicate pearl, projected matte or visibility cut."""
    from autumn_motion import evaluate
    mount=node('Pearl • waist',None,(0,0,1))
    follow=mount.constraints.new('COPY_TRANSFORMS')
    follow.target=alice.skirt
    for t,k in [(168.76,0),(168.95,1)]:
        follow.influence=k
        follow.keyframe_insert('influence',frame=frame(t))
    course=[]
    for t in [167.2,167.39,167.6,167.74,167.78,167.82,167.86,167.9,168,168.12,168.23,168.33,168.44]:
        evaluate(t)
        m=mount.matrix_world.inverted()@drop.matrix_world
        # A drop breaks contact, leaving the moving hand behind. Use an
        # independent free trajectory in metres from the fourth set pole.
        descent={167.78:1.926,167.82:1.917,167.86:1.911,167.9:1.906,168:1.886,168.12:1.867,168.23:1.841,168.33:1.823,168.44:1.808}
        if t in descent:
            m.translation=Vector((-.465*max(0,(168-t)/.22),m.translation.y,.621+35.533*(descent[t]-1.807)))-(m.to_3x3()@Vector((0,0,.026)))
        course.append((t,m))
    nectar.parent=mount
    prev=None
    for t,m in course:
        rad=m.to_quaternion()
        prev=rad.to_euler('XYZ',prev) if prev else rad.to_euler()
        key(nectar,t,p=m.translation,r=tuple(map(degrees,prev)),s=m.to_scale())
    # Final neck anchor sits at the centre of Alice's waist.
    m=course[-1][1].copy()
    m.translation= -(m.to_3x3()@Vector((0,0,.026)))
    key(nectar,168.54,p=m.translation)
    k=shape(nectar,'Rolled drop to pleated hem',[(168.44,0),(168.64,.24),(168.84,.84),(168.966,1)])
    k.relative_key=nectar.data.shape_keys.key_blocks['Round']
    mi=m.inverted()
    # Match each radial ring in the original fluid to the height of
    # one seam. The bottleneck rolls under the waist and the far cap
    # folds into the inner lining.
    stations=[(.001,.096),(.115,.092),(.167,.071),(.181,.011),(.206,-.127),
              (.281,-.31),(.321,-.412),(.365,-.55),(.406,-.67),(.442,-.748),
              (.446,-.768),(.39,-.726),(.254,-.625),(.001,-.55)]
    for j,v in enumerate(k.data):
        r,z=stations[j//32]
        theta=-tau*(j%32)/32+pi
        r*=1+.042*sin(12*theta+z)
        v.co=mi@Vector((r*cos(theta),.9*r*sin(theta),z-.018*r*cos(8*theta)))
    # Alice unfolds out of the same volume, centre held at waist level.
    for t,s in [(168.37,.00001),(168.56,.191),(168.73,.643),(168.93,1)]:
        key(carriage,t,p=(0,0,1-s),s=s)

def carry_doll(a,anchor,pivot,local_to_world):
    """Moving pivot replaces strings. Transfer mass, not just the
    projected outline, into world space before the somersault."""
    from autumn_motion import evaluate, pose_track
    basis=local_to_world.inverted()
    spin=Matrix.Rotation(-pi/2,4,'Z')
    keys=[]
    for t in [168.31,168.44,168.56,168.68,168.76,168.86,168.93,169.05,169.23,169.42,169.59,169.81,170.01,170.19,170.36,170.51,170.68,171.19,171.53,171.92,172.25,172.41,172.71,172.96,173.12,173.39,173.50,173.58,173.68,173.81,173.91,174.01,174.12]:
        evaluate(t)
        x=basis@anchor.matrix_world@Matrix.Translation((0,0,1))@spin
        keys.append((t,x))
    # Work backwards so the Euler branch at the end agrees with free fall.
    evaluate(174.3)
    prev=pivot.rotation_euler.copy()
    for t,m in reversed(keys):
        prev=m.to_quaternion().to_euler('XYZ',prev)
        key(pivot,t,p=m.translation,s=m.to_scale(),r=tuple(map(degrees,prev)))
    key(pivot,174.3,s=1)

def butterfly(a):
    """Ribbon lobes contract into the crown of the cap. One closed mesh,
    from knot through brim, with a free hinge on each escaping lock."""
    n=36
    rows=[]
    for j in range(37):
        x=(j-18)/18
        rad=max(.0001,1-x*x)**.48
        for i in range(n):
            u=tau*i/n
            lobes=.36+1.54*abs(x)**1.2
            rows.append((.229*x,.111+.069*cos(u)*rad,.178+.128*lobes*rad*sin(u)+.048*x*x))
    cap=bridge('Butterfly • reversible crown',a.head,rows,n,None)
    keycap=shape(cap,'Crown unfolds',[(173.66,0),(173.98,.32),(174.32,.93),(174.57,1)])
    for j,v in enumerate(keycap.data):
        x=(j//n-18)/18
        u=tau*(j%n)/n
        rad=max(.0001,1-x*x)**.5
        bill=(max(0,-cos(u))**11)*(max(0,-sin(u))**.21)
        v.co=(.235*x,.004+rad*(.222*cos(u)-.142*bill),.106+rad*(.154*sin(u)-.014*bill))
    for o in a.hair.children:
        if o.type!='MESH':continue
        k=shape(o,'Nape draws in',[(173.56,0),(173.91,.09),(174.29,.75),(174.68,1)])
        for v in k.data:
            if v.co.z<.081:
                u=.081-v.co.z
                v.co.z=.081-.327*u
                v.co.y+=.18*u
    for i in (-1,1):
        knot=node('Wind knot',a.head,(i*.159,.116,.043))
        for j in range(7):
            u=tau*j/7
            x=.035*sin(u)
            y=.03*cos(u)
            tube('Water lock',knot,[(0,0,0),(x+.053*i,.117+y,.07),(x+.073*i,.19+y,-.069),(x+.092*i,.226+y,-.167),(x+.044*i,.205+y,-.316-.065*sin(4*u))],[.014,.043,.057,.034,.0001])
        for t,v in [(173.67,.032),(174.16,.37),(174.43,.95),(174.88,1)]:key(knot,t,s=v)
        for t,r in [(173.89,6),(174.27,33),(174.64,19),(174.92,45),(175.23,8),(175.61,2),(175.92,32),(176.2,21),(176.51,49),(177.12,35),(178.43,29),(179.04,-6),(179.72,54),(180.26,-21)]:
            key(knot,t,r=(r,i*4,13*i*sin(3*t)))

def weave_spindle(cloth,arc,pts):
    """Re-map the umbrella fabric and ribs into the curved white arc.
    The longitudinal parameter is preserved. Each spoke becomes a
    travelling fold on the same 3D surface while the two hands exchange it.
    """
    from autumn_motion import evaluate
    evaluate(188.4)
    rel=cloth.matrix_world.inverted()@arc.matrix_world
    gate=node('Woven hinge',arc)
    gate.matrix_basis=rel.inverted()
    handoff=cloth.constraints.new('COPY_TRANSFORMS')
    handoff.target=gate
    for t,k in [(188.32,0),(188.42,1)]:
        handoff.influence=k
        handoff.keyframe_insert('influence',frame=frame(t))
    for ob in cloth.children:
        size=144 if ob.name.startswith('Scalloped') else 10
        gathered=ob.data.shape_keys.key_blocks['Gather']
        new=shape(ob,'Flowing arc',[(188.247,0),(188.51,.174),(188.714,.68),(188.922,.978),(189.137,1)])
        new.relative_key=gathered
        for j,v in enumerate(new.data):
            u=(j//size)/18
            a,b,c=pts[round(u*66)]
            # Sample analytically between the sparse shoulder and end.
            centre=Vector((-1.322+2.183*u,.016*cos(pi*u),
                    .132*sin(pi*u)-.197*u-.782*u**4-.037*exp(-((u-.161)/.068)**2)))
            slope=(pi*.132*cos(pi*u)-.197-4*.782*u**3)/2.183
            axis=Vector((-slope,0,1)).normalized()
            side=Vector((0,1,0))
            xy=gathered.data[j].co
            th=atan2(xy.y,xy.x)+radians(6)
            radius=(.04+.011*cos(tau*u))*(1+.009*cos(12*th))
            if size==10:radius*=.8
            point=centre+radius*(axis*cos(th)+side*sin(th))
            v.co=rel@point
    # Preserve a closed cross-section at the free end.
    tube('Closure under the knot',arc,[(-1.312,0,.001),(-1.27,0,.002)],.04,1)

def rebound_to_reimu(a,splash):
    """A jet rises under the moving head. The existing facial loops first
    form a spherical bead. Each of the torso loops is a section of the
    jet, held to the underside of that bead through the rebound."""
    from autumn_motion import evaluate
    evaluate(199.47)
    spr=splash.matrix_world.copy()
    body=next(o for o in a.body.children if o.name.startswith('Bodice'))
    face=next(o for o in a.head.children if o.name.startswith('Face'))
    # Time, centre of the returning drop, radius, radius of the column
    poses=[(198.836,.001,.0001,.0001),(198.867,.029,.056,.032),
           (198.934,.136,.071,.055),(198.967,.188,.084,.061),
           (199.0,.265,.089,.065),(199.033,.366,.092,.069),
           (199.067,.424,.092,.073),(199.134,.481,.093,.073),
           (199.198,.508,.094,.072),(199.27,.513,.091,.074),
           (199.334,.514,.089,.077),(199.411,.512,.081,.080)]
    for ob,count in [(body,24),(face,40)]:
        end=199.541 if ob==body else 199.467
        ns=len(ob.data.vertices)//count
        for n,(t,z,rr,rw) in enumerate(poses):
            evaluate(t)
            mat=ob.matrix_world.inverted()@spr
            before=[(poses[n-1][0],0)] if n else []
            after=poses[n+1][0] if n+1<len(poses) else end
            env=shape(ob,('Bead' if ob==face else 'Jet')+' • %04d'%frame(t),before+[(t,1),(after,0)])
            for j,v in enumerate(env.data):
                u=(j//count)/(ns-1)
                p=pi+tau*(j%count)/count
                if ob==face:
                    theta=pi*(u-.5)
                    r=rr*max(.002,cos(theta))
                    h=z+rr*sin(theta)*(1+.067*sin(pi*n/len(poses)))
                else:
                    # A collar from surface tension is thick at the base.
                    # Pinch at the neck, then re-open to both shoulders.
                    neck=min(1,max(0,(199.328-t)/.144))
                    r=rw*(1+.084*exp(-11*u)-(.17+.49*neck)*u**7+.018*cos(3*p+3*u))
                    h=max(.0003,z-(.55+.28*neck)*rr)*u
                v.co=mat@Vector((r*cos(p),r*sin(p),h))
    # Locks, bow, neck and sleeves unroll out of the jet at separate
    # times. Keep the body and the fabric three-dimensional at all times.
    for ob in a.root.children_recursive:
        if ob.type!='MESH' or ob in (body,face):continue
        if ob.name.startswith(('Nose','Ear','Crown')):start,end=199.211,199.373
        elif ob.name.startswith(('Bangs','Layered','Back','Temple')):start,end=199.221,199.485
        elif ob.name.startswith(('Gathered','Ribbon','Sash')):start,end=199.314,199.566
        elif ob.name.startswith(('Dress','Petticoat','Belt','Neck','Collar')):start,end=199.273,199.536
        else:start,end=199.286,199.613
        hidden=shape(ob,'Spring • inside the pool',[(198.904,1),(199.0,.64),(199.131,.22),(199.21,0)])
        rising=shape(ob,'Spring • inside the jet',[(198.904,0),(199.0,.36),(199.131,.78),(199.21,1),(start,1),(end,0)])
        src=spr.inverted()@ob.matrix_world
        dest=src.inverted_safe()
        for j,point in enumerate(ob.data.vertices):
            p=src@point.co
            z=max(.014,min(.508,p.z))
            radius=min(1,.056/max(.001,hypot(p.x,p.y)))
            hidden.data[j].co=dest@Vector((p.x*.0001,p.y*.0001,.0001))
            rising.data[j].co=dest@Vector((p.x*radius,p.y*radius,z))
    for ob in a.root.children_recursive:
        if ob.type!='MESH' or not ob.data.shape_keys:continue
        act=ob.data.shape_keys.animation_data
        if not act:continue
        for fc in act.action.fcurves:
            for pt in fc.keyframe_points:
                if pt.co.x<frame(199.55):pt.interpolation='LINEAR'
