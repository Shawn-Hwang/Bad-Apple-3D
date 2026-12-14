"""Ease out of the turning seal and absorb the weight of the last apple.
These are three-dimensional F-curve edits in the local 30 fps work scene.
The last catch preserves the previous free-flight trajectory in world space.
"""
from math import radians,sqrt,copysign
from mathutils import Vector

def curve(obj,path,index):
    return obj.animation_data.action.fcurves.find(path,index=index)

def pose(scene,f):
    scene.frame_set(int(f), subframe=f-int(f))

def apply(s):
    if s.get('release_follow'):return
    original=s.frame_current
    seal=s.objects['Turning seal']
    release=s.objects['Release']
    # Anticipate the brake by two beats of the rotating disc. Phase match
    # the new arc with the two lobes before relaxing it to a straight line.
    spin=curve(seal,'rotation_euler',1)
    for k in spin.keyframe_points:
        if k.co.x==6384:k.co.y=radians(940)
        if k.co.x==6392:k.co.y=radians(972)
    spin.update()
    end_angle=spin.evaluate(6394)-radians(990)
    c=curve(release,'rotation_euler',1)
    for k in c.keyframe_points:
        if k.co.x==6394:k.co.y=end_angle
    c.update()
    # Start the unroll on contact. Move the quarters of the S-curve first,
    # then smooth away the residual bend at the axis.
    surf=s.objects['Unfolding • positive']
    keys=surf.data.shape_keys
    # Distribute stations quadratically for a vertical tangent at the axis.
    basis=keys.reference_key
    for j,pt in enumerate(basis.data):
        u=(j//2)/140-1
        x=2.27*u*abs(u)
        z=copysign(sqrt(max(0,.25-(abs(x)-.5)**2)) if abs(x)<.5 else .5-.51*(abs(x)-.5)**2,-x)
        pt.co=(x,.2,z if j%2 else -3)
    for name,seq in [('Unwind',[(6394,0),(6395,.028),(6396,.078),(6397,.158),(6398,.30),(6401,1)]),
                     ('Residual flex',[(6394,0),(6397,.54),(6399,.91),(6402,.53),(6406,0)])]:
        c=curve(keys,keys.key_blocks[name].path_from_id('value'),0)
        c.keyframe_points.clear()
        for f,v in seq:c.keyframe_points.insert(f,v,options={'FAST'})
        for k in c.keyframe_points:
            k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
        c.update()
    for obj in (s.objects['Orchard apple'],s.objects['Seed of light']):
        for c in obj.animation_data.action.fcurves:
            if c.data_path=='scale':
                c.keyframe_points.insert(6394,c.evaluate(6394)*.929)
                c.update()
    # Let the wrist appear a fraction of a frame sooner. Lock the ball's
    # path until the first finger touches. Wrist lag and thumb opposition
    # are separate from the path of the sleeve.
    pad=s.objects['Palm • last contact']
    socket=s.objects['Catching socket']
    elbow=pad.parent
    arm=elbow.parent
    w=next(o for o in elbow.children if o.name.startswith('Wrist.R'))
    path=[]
    for i in range(25):
        f=6466+i*.25
        pose(s,f)
        path.append((f,socket.matrix_world.copy()))
    for o in [arm,elbow]+[o for o in elbow.children if o.type=='EMPTY']:
        if not o.animation_data:continue
        for c in o.animation_data.action.fcurves:
            if c.data_path!='rotation_euler':continue
            for k in c.keyframe_points:
                if k.co.x in (6469,6470,6471):
                    k.co.x-={6469:.46,6470:.34,6471:.0625}[k.co.x]
            c.update()
    for f,m in path:
        pose(s,f)
        m.translation.y=pad.matrix_world.translation.y
        inv=pad.matrix_world.inverted_safe()@m
        socket.location=inv.translation
        socket.rotation_euler=inv.to_euler('XYZ',socket.rotation_euler)
        for channel in ('location','rotation_euler'):
            socket.keyframe_insert(channel,frame=f)
    for o in w.children:
        if not o.name.startswith(('Thumb.','Index.','Middle.','Ring.','Little.')):continue
        digit=next(ob for ob in o.children if ob.name.startswith('Digit'))
        shape=digit.data.shape_keys
        contact=shape.key_blocks['Fruit • contact']
        c=curve(shape,contact.path_from_id('value'),0)
        c.keyframe_points[0].co.x=6469
        k=c.keyframe_points[1]
        k.co.x-=2.02
        k.co.y=.40
        if o.name.startswith('Thumb'):
            k.co.x=6471.18
            k.co.y=.38
        else:
            # A little independent curl, staggered across the fingertips.
            c2=curve(o,'rotation_euler',1)
            for f,q in [(6469.1,-8),(6470,-18),(6471,-14)]:
                c2.keyframe_points.insert(f,radians(q))
            c2.update()
        c.update()
    # A gathered mouth to the sleeve, stopping short of the thumb.
    # Lag in the hanging fold follows gravity as the palm turns over.
    sleeve=next(o for o in elbow.children if o.name.startswith('Detached silk'))
    for pt in sleeve.data.vertices:
        x,y,z=pt.co
        w=min(1,max(0,(-z-.07)/.22))
        pt.co=(x*(1-.10*w),y*(.88-.18*w),z+.032*w)
    drape=next(o for o in elbow.children if o.name.startswith('Gravity'))
    drape.location.z+=.016
    for ob in drape.children:
        for pt in ob.data.vertices:
            w=min(1,max(0,(-pt.co.z+.04)/.26))
            pt.co.y*=.85+.14*w
    c=curve(drape,'rotation_euler',0)
    for k in c.keyframe_points:
        if 6468<k.co.x<6488:
            k.co.y+=radians(10 if k.co.x<6471 else 6 if k.co.x<6474 else -3.2 if k.co.x<=6477 else 1.4)
    c.update()
    # Retain some negative space underneath the rising palm.
    lens=s.camera.parent
    pose(s,6471)
    size=s.objects["Final catch"].matrix_world.to_scale().x
    for axis,offset in [(0,.031),(2,-.047)]:
        c=curve(lens,'location',axis)
        for k in c.keyframe_points:
            weight={6467:.19,6469:.7,6471:1,6473:.94,6477:.58}.get(int(k.co.x),0)
            k.co.y+=weight*size*offset
        c.update()
    s['release_follow']=1
    pose(s,original)
