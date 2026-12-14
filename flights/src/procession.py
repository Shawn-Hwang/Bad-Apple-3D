"""Front tracking dolly. The actor shifts weight without yawing the lens.
The hand and the ballistic arc are two drivers of one fruit in world space."""
from stage import *
from inertia import track,ramp
def ft(f):return (f-1)/30
def launch(actor,hand,apple):
    import stage
    sc=stage.scene
    # Keep a motion socket under the palm. Release a single fruit, matching
    # position and angular velocity before the unobstructed parabola.
    socket=node('In the palm',hand)
    socket.location=apple.location
    socket.rotation_euler=apple.rotation_euler
    socket.animation_data_create()
    socket.animation_data.action=apple.animation_data.action
    apple.animation_data_clear()
    apple.parent=None
    driver=apple.constraints.new('COPY_TRANSFORMS')
    driver.target=socket
    driver.name='Palm until launch'
    driver.influence=1
    driver.keyframe_insert('influence',frame=359)
    driver.influence=0
    driver.keyframe_insert('influence',frame=360)
    sc.frame_set(359)
    p=socket.matrix_world.translation.copy()
    angles=socket.matrix_world.to_euler()
    def flight(f):
        dt=(f-359)/30
        return p+Vector((-.38*dt+.087*dt*dt,.042*dt,6.98*dt-3.84*dt*dt))
    # Bake the launch as a ballistic parabola. Avoid Euler gimbal changes
    # by composing a spin about a world axis with a slower local precession.
    apple.rotation_mode='QUATERNION'
    q0=socket.matrix_world.to_quaternion()
    previous=q0.copy()
    for n in range(718,891):
        f=n*.5
        phi=-16.97*(f-377.56)-360+6.7*sin((f-379)*.14)
        pitch,=track(f,[(359,-10),(373,32),(376,37),(384,9),(390,-5),(404,-12),(414,7),(427,37),(441,6),(445,4)])
        spin=Quaternion((0,1,0),radians(phi))
        tilt=Quaternion((1,0,0),radians(pitch))
        roll=Quaternion((0,0,1),radians(-73+(f-359)*4.25))
        q=spin@tilt@roll
        if f<366:
            # Remove the initial orientation mismatch in the moving basis.
            origin=(Quaternion((0,1,0),radians(-16.97*(359-377.56)-360+6.7*sin(-20*.14)))@
                    Quaternion((1,0,0),radians(-10))@Quaternion((0,0,1),radians(-73)))
            q=q@(origin.inverted()@q0).slerp(Quaternion(),ramp(f,359,366))
        q.make_compatible(previous)
        previous=q.copy()
        apple.rotation_quaternion=q;apple.location=flight(f)
        for prop in ('location','rotation_quaternion'):apple.keyframe_insert(prop,frame=f)
    # Let go at the launch time. A partial transform would pull the airborne
    # fruit back toward the hand between samples.
    for c in apple.animation_data.action.fcurves:
        if c.data_path=='location':
            # At the last baked key AUTO_CLAMPED would ease to zero while the
            # tracking camera still travels. Keep their approach velocities equal.
            for q in c.keyframe_points:
                if q.co.x>=441:q.interpolation='LINEAR'
            c.update()
        if 'Palm until launch' in c.data_path:
            for pt in c.keyframe_points:pt.interpolation='CONSTANT'
            for pt in c.keyframe_points:
                if pt.co.x==360:pt.co.x=359.0625
            c.update()
    
    for f,soft in [(367,2.2),(377,.3),(414,.35),(437,.56),(442,.98),(445,1.15)]:fx(ft(f),soft)
    for f,tag in [(205,'Last step'),(216,'Move to profile'),(359,'Release'),(387,'Apex')]:
        sc.timeline_markers.new(tag,frame=f)

def receive(apple,receiver,rig,prior):
    import stage
    sc=stage.scene
    sc.frame_set(445)
    anchor=apple.matrix_world.translation.copy()
    delta=anchor-receiver.matrix_world.translation
    roots=[o for o in sc.objects if o not in prior and not o.parent]
    world=node('Night • approach',None,delta)
    for o in roots:o.parent=world
    # Entry is from the top of the frame. The lens follows the apple even
    # before the fingers close on the stem. Hide the sky beyond the stage.
    for f,dx,dz in [(420,18,7),(432,3.1,1.84),(438,1.044,.898),(442,.236,.477),(444,.014,.192),(445,0,0)]:
        key(world,ft(f),p=delta+Vector((dx,0,dz)))
    # The original motion of the rider is in local coordinates. Bake the
    # world offset into the existing camera curves without resampling them.
    for c in stage.pivot.animation_data.action.fcurves:
        if c.data_path!='location':continue
        for q in c.keyframe_points:
            if q.co.x>=445:
                q.co.y+=delta[c.array_index]
        c.update()
    driver=apple.constraints.new('COPY_TRANSFORMS');driver.target=receiver
    driver.name='Catch • pull to lips • release core'
    driver.influence=0;driver.keyframe_insert('influence',frame=444)
    driver.influence=1;driver.keyframe_insert('influence',frame=445)
    for c in apple.animation_data.action.fcurves:
        if 'Catch •' in c.data_path:
            for pt in c.keyframe_points:pt.interpolation='CONSTANT'
    end=receiver.matrix_world.to_quaternion()
    rot=apple.animation_data.action.fcurves
    curves=[rot.find('rotation_quaternion',index=i) for i in range(4)]
    previous=Quaternion([c.evaluate(437.5) for c in curves])
    for n in range(876,891):
        f=n/2
        q=Quaternion([c.evaluate(f) for c in curves])
        # Monotone deceleration along the catch tangent. A direct blend
        # with the still-rotating solution would briefly reverse the stem.
        if n==876:
            start=q.copy()
            axis=q@Vector((0,0,1))
            a0=atan2(axis.x,axis.z)
        u=(f-438)/7
        q=start.slerp(end,ramp(f,438,445))
        v=q@Vector((0,0,1))
        a1=end@Vector((0,0,1))
        goal=atan2(a1.x,a1.z)
        q=Quaternion((0,1,0),goal+(a0-goal)*(1-u)**2.14-atan2(v.x,v.z))@q
        q.make_compatible(previous);previous=q.copy()
        apple.rotation_quaternion=q;apple.keyframe_insert('rotation_quaternion',frame=f)
    for f,n in [(445,'Sign change and catch'),(508,'Bite'),(790,'Stalk release')]:
        sc.timeline_markers.new(n,frame=f)
    # Springy dolly in world coordinates. The lens and camera share the
    # same analytical acceleration as the apple, even at half instants.
    guide=[(363,1.11,.704,.053),(365,.86,.607,.024),(367,.563,.557,.008),
           (371,.416,.552,-.011),(379,.09,.496,-.018),(384,-.077,.468,-.021),
           (392,-.165,.452,-.021),(399,-.129,.442,-.018),(407,-.020,.442,-.016),
           (417,.055,.423,-.017),(421,.054,.41,-.019),(433,-.029,.409,-.022),
           (442,-.052,.415,-.021),(445,-.045,.414,-.015)]
    for f in range(363,446):
        sc.frame_set(f)
        pt=apple.matrix_world.translation.copy()
        dz,h,x=track(f,guide)
        cam(ft(f),pt.x+x,pt.z-dz*h,h)
        if f>=432 and f<445:
            t=(445-f)/13
            key(world,ft(f),p=delta+pt-anchor+Vector((2.12*t*t,0,1.43*t**1.20)),linear=True)
    # Avoid a false deceleration at the moment of capture.
    for c in stage.pivot.animation_data.action.fcurves:
        if c.data_path=='location':
            for pt in c.keyframe_points:
                if 363<=pt.co.x<445:pt.interpolation='LINEAR'
            c.update()
    sc.frame_set(445)
    key(world,ft(445),p=delta)
    sky=sc.objects['Parallax • night']
    key(sky,ft(445),s=0);key(sky,ft(462),s=1)
