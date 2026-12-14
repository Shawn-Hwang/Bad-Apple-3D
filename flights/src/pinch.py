"""Three-phalange arcs in palm space. All joints and tips are authored here.
The stem is measured on the evaluated fruit, never on a rendered outline."""
from stage import *
from inertia import ramp
def palm_release(sc,root,cam):
    # The old camera had two independent tracking keys one frame apart.
    # Carry the dolly through the release before following the free fruit.
    for f,z in [(786,-8.8912),(788,-8.895),(790,-8.9011),(791,-8.902),(792,-8.9008),(793,-8.8952),(794,-8.8837)]:
        sc.frame_set(f)
        loc=cam.parent.location.copy();loc.z=z
        loc.y=-.2602*(1-ramp(f,785,796))
        cam.parent.location=loc
        cam.parent.keyframe_insert('location',frame=f)
    # Follow through the fingers, then let the falling centre take over.
    saved=[]
    for f in range(758,802):
        sc.frame_set(f)
        p=cam.parent.location.copy();span=cam.data.ortho_scale
        c=ramp(f,760,775)*(1-ramp(f,789,797))
        p.x+=.023*c;p.z-=.013*c+.012*ramp(f,786,792)*(1-ramp(f,792,799))
        saved.append((f,p,span*(1-.041*c)))
    for f,pt,span in saved:
        cam.parent.location=pt;cam.data.ortho_scale=span
        cam.parent.keyframe_insert('location',frame=f)
        cam.data.keyframe_insert('ortho_scale',frame=f)
    sc.frame_set(774)
    wrist=root.parent
    skin=sc.objects['Pome • continuous skirt lining']
    def stalk_tip():
        ob=skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return ob.matrix_world@(sum((v.co for v in ob.data.vertices[-80:]),Vector())/80)
    core=skin.shape_key_add(name='Calyx • grip',from_mix=False)
    for i,point in enumerate(core.data):
        u=i//80
        point.co.x*=.811+.189*ramp(u,18,22)
        point.co.y*=.811+.189*ramp(u,18,22)
        point.co.z-=.212*ramp(u,0,20)
    for f,v in [(728,0),(756,.22),(767,.73),(777,1),(786,1),(790,.926),(793,.81),(799,0)]:
        core.value=v;core.keyframe_insert('value',frame=f)
    for o in root.children:
        if o.name.startswith('Heel'):o.scale*=.745
        if o.name.startswith('Thenar'):o.scale*=.82
    # Dorsal pad and the interossei blend the palm into the extending wrist.
    sc.frame_set(775)
    rest=wrist.matrix_world.to_3x3().normalized().transposed()
    dorsal=[]
    extents=[(-156,2,-64,-62),(-150,13,-66,-52),(-141,20,-65,-39),(-127,29,-63,-22),(-119,34,-61,-14),
        (-108,37,-56,-4),(-98,39,-53,4),(-82,42,-46,16),
        (-62,44,-34,26),(-42,43,-29,35),(-25,40,-24,39),
        (-9,38,-26,40),(5,35,-31,38),(18,32,-35,33),(45,22,-39,18),(64,3,-36,-29)]
    for x,depth,bottom,top in extents:
        for j in range(32):
            theta=tau*j/32
            dorsal.append(rest@Vector((x,depth*cos(theta),.5*(top+bottom)+.5*(top-bottom)*sin(theta)))*.001)
    bridge('Dorsal arch',root,dorsal,32,1)
    for bone in list(root.children):
        old=next((o for o in bone.children if o.name.startswith('Digit •')),None)
        if not old:continue
        which=bone.name.split('.')[0]
        # Longitudinal sections, capsule ends and slight narrowing over
        # each flexor joint. The thumb faces the index across the stalk.
        rings=[(-.041,.94),(.01,.97),(.09,1),(.21,.984),(.30,.95),(.36,.986),(.41,.96),(.5,.907),(.61,.875),(.66,.88),(.71,.85),(.8,.744),(.87,.683),(.92,.576),(.962,.412),(.985,.293),(1.,.048)]
        n=18
        def target(f):
            F=int(f);sc.frame_set(F,subframe=f-F)
            loc=wrist.matrix_world.translation
            tr=bone.matrix_world
            inv=tr.inverted()
            P=(tr.translation-loc)*1000
            stem=(stalk_tip()-loc)*1000
            motion=ramp(f,790.8,794.4)
            rest=Vector((-66,-29,-103))
            stem=stem.lerp(rest,ramp(f,790.4,792))
            swing=sin((f-765)*.22)
            if which=='Thumb':
                A=P+Vector((18,-2,-40))
                B=stem+Vector((32,-5,-2))
                C=stem+Vector((1,-3,-6))
                B+=Vector((13,-3,-8))*motion
                C+=Vector((29,-1,-7))*motion
                radius=14.5
            elif which=='Index':
                A=P+Vector((-4,-3,-57))
                B=stem+Vector((-39,3,-13))
                C=stem+Vector((2,3,-5))
                B+=Vector((-12,-5,-6))*motion
                C+=Vector((-23,-2,-7))*motion
                radius=12.1
            else:
                i=('Middle','Ring','Little').index(which)
                release=ramp(f,789.5+i*.5,794+i*.4)
                # Distal phalanges curl back toward the fruit, in sequence.
                A=P+Vector(((-24,-50,-67)[i],-6,(-38,-25,-11)[i]))
                B=P+Vector(((-44,-76,-110)[i],-12,(-90,-67,-40)[i]))
                C=P+Vector(((1,-51,-89)[i],-15,(-114,-94,-77)[i]))
                C.z+=4*cos(.3*f+i)-10*release
                C.x+=3*swing-11*release
                B.x-=8*release;A.x-=4*release
                radius=(12.8,11.7,10.3)[i]
            def position(t):
                return P*(1-t)**3 + 3*A*t*(1-t)**2 + 3*B*t*t*(1-t) + C*t**3
            pts=[]
            for t,w in rings:
                pos=position(t)
                inward=(position(t+.001)-position(t-.001)).normalized()
                X=Vector((0,1,0)).cross(inward).normalized()
                Y=inward.cross(X)
                for j in range(n):
                    ang=tau*j/n
                    v=pos+radius*w*(X*cos(ang)+Y*sin(ang)*.923)
                    pts.append(inv@(loc+v*.001))
            return pts
        times=[747,751,755,758,760,762,764,766,768,770,773,777,781,785,787,788.5,789,790,791,792,793,794,795,796,798,800,802]
        base=target(times[0])
        obj=bridge('Digit • '+which,bone,base,n,1)
        obj.shape_key_add(name='Palm • approach')
        for i,f in enumerate(times[1:],1):
            shape=obj.shape_key_add(name='Articulation • '+str(f),from_mix=False)
            for p,co in zip(shape.data,target(f)):p.co=co
            for j in range(i-1,min(i+2,len(times))):
                shape.value=float(j==i)
                shape.keyframe_insert('value',frame=times[j])
        for c in obj.data.shape_keys.animation_data.action.fcurves:
            for pt in c.keyframe_points:pt.interpolation='LINEAR'
        bpy.data.objects.remove(old,do_unlink=True)
