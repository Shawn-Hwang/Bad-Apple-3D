"""The rabbit relay and pirouette.

Angle curves are authored at the base and the tip of each physical ear.
The tip wave travels up a strip of connected, inextensible sections. A
single phase curve advances each set of Blender absolute shape keys.
"""
from stage import *
import numpy as np
from bisect import bisect_right

def curve(points):
    # C1 interpolant. Keep the direction of each monotone stretch, including
    # long rotations crossing 180 degrees. Reversals have a horizontal tangent.
    times,*axes=zip(*points)
    pieces=[]
    for y in axes:
        rate=[(b-a)/(t-s) for a,b,t,s in zip(y,y[1:],times[1:],times)]
        m=[0]+[2*a*b/(a+b) if a*b>0 else 0 for a,b in zip(rate,rate[1:])]+[0]
        pieces.append((y,m))
    def at(t):
        if t<=times[0]:return points[0][1:]
        if t>=times[-1]:return points[-1][1:]
        j=bisect_right(times,t)-1
        d=times[j+1]-times[j]
        u=(t-times[j])/d
        return tuple(y[j]+(y[j+1]-y[j])*u*u*(3-2*u)+
           u*(1-u)*d*((1-u)*m[j]-u*m[j+1]) for y,m in pieces)
    return at

def arc(o,keys,translate=False):
    """Expose the continuous timing in the Blender graph editor. 
    Vector handles on each segment are the analytic endpoint velocities."""
    attr='location' if translate else 'rotation_euler'
    for t,*values in keys:
        setattr(o,attr,values if translate else ang(values))
        o.keyframe_insert(data_path=attr,frame=1+30*t)
    for fc in o.animation_data.action.fcurves:
        if fc.data_path!=attr:continue
        k=fc.keyframe_points
        v=[p.co.copy() for p in k]
        rates=[(b.y-a.y)/(b.x-a.x) for a,b in zip(v,v[1:])]
        tangents=[0]+[2*x*y/(x+y) if x*y>0 else 0 for x,y in zip(rates,rates[1:])]+[0]
        for j,p in enumerate(k):
            dl=(v[j].x-v[j-1].x)/3 if j else .5
            dr=(v[j+1].x-v[j].x)/3 if j+1<len(v) else .5
            p.interpolation='BEZIER'
            p.handle_left_type='FREE'
            p.handle_right_type='FREE'
            p.handle_left=v[j]-Vector((dl,dl*tangents[j]))
            p.handle_right=v[j]+Vector((dr,dr*tangents[j]))
        fc.update()

def relax(u):
    x=max(0.,min(1.,u))
    return x*x*(3-2*x)

def ear(a,i,short,c):
    if short:
        # Root splay, tip splay, curl station, front pitch and tip pitch.
        drive=curve([
            (121.28,31,163,.34, -4, 2), (121.46,65,163,.25,-4,-9),
            (121.56,71,158,.38, 4,14), (121.679,61,76,.56,-3,-14),
            (121.716,63,74,.51, -5,-10),(121.804,66,113,.41,2,6),
            (121.896,57,163,.26,6,14), (121.984,59,167,.25,10,4),
            (122.049,47,146,.26, 9,-6),(122.109,31,149,.26,-4,15),
            (122.174,25,173,.26, -7,21),(122.308,37,174,.286,-12,1),
            (122.473,53,173,.25,-15,-5)])
        t0,t1=121.25,122.6
        span=.416
    else:
        # Asymmetry persists through the entire turn. The near ear has a
        # soft kink while the far one recoils upwards then curls forward.
        left=i<0
        drive=curve([
           (122.006,14,95,.52, 2,-17),
           (122.192,31,93,.55, 3,  0),
           (122.267,23,68,.49, 4,  8),
           (122.332,14,65 if not left else 36,.54,1,-12),
           (122.432,10,42 if not left else 15,.61,-3,-9),
           (122.491, 7,43 if not left else 32,.61,-4,-8),
           (122.538, 5,73 if not left else 42,.53,1,15),
           (122.594, 6,111 if not left else 50,.509 if not left else .682,3,20),
           (122.637, 5,118 if not left else 111,.468 if not left else .662,5,32),
           (122.711, 10,107 if not left else 88,.494 if not left else .57,3,13),
           (122.776, 10,72 if not left else 34,.546,-3,4),
           (122.827, 8,72 if not left else 15,.47,-5,-6),
           (122.903, 5,76 if not left else 6,.44,3, -3),
           (122.962, 10,63 if not left else 7,.38,1, 7),
           (123.067, 8,24,.365,8,13 if left else 66),
           (123.215, 6,17,.245,7,12 if left else 55),
           (123.383, 9,18,.352,6,2 if left else 56),
           (123.519, 8,14,.42,12,33 if left else 56),
           (123.636, 5,22,.4, 9,36 if left else 78),
           (123.72, 11,38,.46,-6,80 if left else 49),
           (123.812,6,48,.48,-6,16 if left else 36),
           (123.927,4,21,.45,4 if left else 17,24 if left else 53),
           (124.064,4,24,.56,-5,38 if left else 16),
           (124.152,7,35,.53,0,-17 if left else 27),
           (124.265,4,16,.51,15,24 if left else 49),
           (124.33, 12,16,.39,8 if left else 24,35 if left else 69),
           (124.46, 6,17,.436,6 if left else 27,31 if left else 68),
           (124.576,7,19,.392,5 if left else 21,30 if left else 66),
           (124.687,6,17,.442,6 if left else 23,29 if left else 63),
           (124.822,8,18,.53,7,29 if left else 38),
           (124.99,13,13,.68,-5,9)])
        t0,t1=122.,125.1
        span=.527
    # Each ring follows the integrated tangent. Length stays fixed even
    # when the bend doubles back or points partly into the camera.
    n=30
    count=55
    theta=np.arange(n)*tau/n
    # Pack the final quarter of the rings into a circular cap. At HD the
    # tip otherwise appears pointed even for a rounded radius function.
    u=np.r_[np.linspace(0,.826,39,endpoint=False),
            .826+.174*np.sin(np.linspace(0,.5*pi,count-39))]
    du=np.diff(u)[:,None]
    width=(.042+.025*np.exp(-((u-.776)/.208)**2)) if short else (.039+.028*np.exp(-((u-.79)/.199)**2))
    width*=np.sqrt(np.maximum(.0004,1-(np.maximum(0,u-.826)/.174)**2))
    ring=np.zeros((count,n,3))
    ring[:,:,0]=width[:,None]*np.cos(theta)
    ring[:,:,1]=(.69 if short else .813)*width[:,None]*np.sin(theta)
    def mesh_frame(t):
        lag=.009*(i==-1)+(.039 if short else .026)*u**1.64
        attrs=np.array([drive(t-dt) for dt in lag])
        base,tip,curl,front,flick=attrs.T
        length=.51 if short else .423
        # Limit the bend near the tip to retain distinct front/back walls.
        mix=np.clip(.5+(u-curl)/length,0,1)
        mix=mix*mix*(3-2*mix)
        bend=np.radians(i*(base+(tip-base)*mix))
        pitch=np.radians(front+(flick-front)*mix)
        c1,s1,c2,s2=np.cos(bend),np.sin(bend),np.cos(pitch),np.sin(pitch)
        tangents=np.stack([s1,-s2*c1,c2*c1],axis=-1)
        centres=np.zeros_like(tangents)
        centres[1:]=np.cumsum((tangents[1:]+tangents[:-1])*.5*span*du,axis=0)
        bx=np.stack([c1,s1*s2,-s1*c2],axis=-1)
        by=np.stack([0*c1,c2,s2],axis=-1)
        return (centres[:,None,:]+ring[:,:,0:1]*bx[:,None,:]+ring[:,:,1:2]*by[:,None,:]).reshape(-1,3)
    ob=bridge('Lop' if short else 'Spring',a.head,mesh_frame(t0).tolist(),n,c)
    ob.location=(i*(.074 if short else .077),.007,.124 if short else .136)
    basis=ob.shape_key_add(name='Relaxed')
    shapes=ob.data.shape_keys
    shapes.use_relative=False
    basis.interpolation='KEY_CATMULL_ROM'
    N=round((t1-t0)*60)
    for k in range(1,N+1):
        t=t0+k/60
        step=ob.shape_key_add(name='Flex %.3f'%t,from_mix=False)
        step.interpolation='KEY_CATMULL_ROM'
        step.data.foreach_set('co',np.ascontiguousarray(mesh_frame(t),dtype='f').ravel())
    # Absolute, subframe-resolved cache. Blender evaluates intermediate
    # shutter samples on the same cubic path without easing at every key.
    for t,u in [(t0,0.),(t1,step.frame)]:
        shapes.eval_time=u
        shapes.keyframe_insert(data_path='eval_time',frame=1+t*30)
    for fc in shapes.animation_data.action.fcurves:
        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
    return ob

def stream(a):
    """The cluster at the nape stays with the skull. The lower portion
    of each bundle follows the turn, then twists back towards the body."""
    def value(k,track,delay):
        k.slider_min=-1.
        for t,d in track:
            k.value=d
            k.keyframe_insert('value',frame=1+30*(t+delay))
    for j,o in enumerate(a.hair.children):
        if not o.name.startswith(('Layered','Back')):continue
        core=o.name.startswith('Back')
        u=0 if core else sin(j*2.40)
        v=0 if core else cos(j*2.40)
        src=o.shape_key_add(name='Drape')
        left=o.shape_key_add(name='Spiral wake',from_mix=False)
        back=o.shape_key_add(name='Trailing tips',from_mix=False)
        for p,q,r in zip(src.data,left.data,back.data):
            x,y,z=p.co
            w=max(0,-z+.033)**1.83
            q.co=p.co+Vector((-.288-.106*u,.014*v,.068))*w
            r.co=p.co+Vector((.067*v,.125+.057*u,.027))*w
        value(left,[(122.48,0),(122.84,.066),(123.087,.258),(123.31,-.091),
          (123.503,0),(123.724,.715),(123.869,1),(124.077,.573),(124.223,.816),
          (124.318,.42),(124.47,-.389),(124.65,.196),(124.765,-.084),(124.927,.18)],.028*u)
        value(back,[(122.6,.083),(122.83,.033),(123.22,.24),(123.545,.102),(123.753,.749),
          (123.97,.91),(124.24,.65),(124.367,.878),(124.56,.126),(124.78,.3),(124.93,.56)],.043*v)
    
def turn(a,y,knuckles):
    arc(a.root,[(t,x,y,z) for t,x,z in [
        (122.056,.018,-1.11),(122.153,.024,-.69),(122.223,.008,-.298),
        (122.302,-.009,-.113),(122.402,-.009,-.085),(122.49,.004,-.106),
        (122.564,.009,-.159),(122.618,.006,-.209),(122.676,-.006,-.183),
        (122.752,-.012,-.156),(122.824,-.004,-.116),(122.928,.009,-.035),
        (123.052,.014,.014),(123.168,.015,.021),(123.32,.028,.042),
        (123.531,.028,.008),(123.658,.013,-.025),(123.824,-.009,.036),
        (123.971,.029,-.013),(124.12,.052,-.027),(124.31,.061,.007),
        (124.495,.06,-.018),(124.733,.06,0),(124.855,.048,.019),
        (124.92,.219,.024),(125.067,.602,.042)]],True)
    arc(a.root,[(t,0,0,r) for t,r in [(122.1,4),(122.42,-3),(122.57,4),
        (122.71,-4),(122.824,4),(122.952,-23),(123.046,-61),(123.14,-78),
        (123.397,-85),(123.523,-83),(123.606,-92),(123.692,-129),
        (123.79,-188),(123.9,-251),(124,-304),(124.101,-358),
        (124.21,-410),(124.297,-443),(124.382,-453),(124.52,-448),
        (124.72,-450),(124.945,-436)]])
    arc(a.body,[(122.23,4,0,0),(122.41,-2,-1,0),(122.64,3,1,4),
        (122.91,-1,0,-6),(123.157,2,0,-4),(123.37,3,0,0),(123.53,5,0,3),
        (123.664,2,-2,-13),(123.801,-7,2,-8),(123.98,3,0,7),
        (124.142,-4,0,-18),(124.33,2,2,-1),(124.48,1,-1,3),
        (124.717,2,0,0),(124.907,-9,3,7)])
    arc(a.head,[(122.13,10,-3,1),(122.389,-5,1,-2),(122.574,7,2,4),
        (122.709,-3,0,-4),(122.88,-2,-2,-9),(123.043,5,1,-14),
        (123.237,7,-1,-6),(123.428,7,0,0),(123.595,-8,-2,-12),
        (123.704,-2,-4,-16),(123.859,-4,2,-10),(123.949,-4,1,7),
        (124.079,4,1,5),(124.224,1,-4,-8),(124.332,-6,1,2),
        (124.517,-1,1,-4),(124.729,-4,0,0),(124.89,5,0,-6)])
    arc(a.hair,[(122.32,1,0,0),(122.5,6,0,0),(122.73,-3,-1,-2),(123.1,-3,1,2),
        (123.437,-7,0,0),(123.588,4,0,2),(123.714,13,2,10),(123.87,17,0,9),
        (123.949,12,2,6),(124.17,15,2,4),(124.3,4,3,-2),(124.53,2,-2,7),
        (124.747,7,1,0),(124.906,1,-1,0)])
    stream(a)
    for i in [1,-1]:
        lathe('Jacket cuff',a.elbow[i],[(-.307,.057,.061),(-.293,.056,.061),
          (-.255,.051,.056),(-.246,.056,.062),(-.16,.06,.071),(-.06,.064,.069),(.008,.055,.062)],1)
        lathe('Blazer',a.arm[i],[(-.331,.056,.061),(-.267,.065,.068),
          (-.143,.069,.077),(-.08,.08,.084),(.016,.077,.081),(.045,.059,.061)],1)
    # Be sure to pull the hand back close to the chin before unfolding.
    poses=[(123.31,-8,-11,0,4,0),(123.452,-10,-42,1,7,3),
         (123.55,-14,-67,2,11,6),(123.64,-19,-106,-8,5,-2),
         (123.79,-16,-111,3,13,-4),(123.87,-42,-103,6,10,-8),
         (123.931,-59,-89,-2,12,-5),(124.031,-70,-83,-6,11,-7),
         (124.086,-105,-58,-28,3,-7),(124.132,-93,-61,-43,4,-6),
         (124.175,-89,-65,-17,4,-9),(124.2,-91,-42,0,4,-11),
         (124.25,-92,-17,1,2,4),(124.288,-93,-5,0,0,4),
         (124.42,-90,-1,0,1,2),(124.71,-90,-2,0,0,1),
         (124.82,-96,-14,0,1,4),(124.896,-65,-92,0,0,11)]
    arc(a.arm[1],[(t,x,-s,z) for t,x,e,z,s,w in poses])
    arc(a.elbow[1],[(t,e,0,0) for t,x,e,z,s,w in poses])
    arc(a.hand[1],[(t,w,0,-6) for t,x,e,z,s,w in poses])
    for j,o in enumerate(a.finger[1]):
        arc(o,[(123.36,(j-2.5)*4,18,0),(123.56,-12 if j==0 else 0,33 if not j else 66,0),
          (123.73,0,31 if not j else 68,0),(123.929,(-63 if j==0 else 0),6 if j==0 else (0 if j==1 else 65),0),
          (124.26,-60 if not j else (j-2)*2,0 if j<2 else 71,0),(124.73,-63 if not j else 0,3 if j<2 else 69,0)])
    knuckles(a,1,[(123.36,.13),(123.54,.77),(123.73,.96),(123.871,(0,0,.93,.98,.91)),(124.71,(0,0,.86,.97,.93))])
    for ob in a.elbow[1].children_recursive:
        if ob.type=="MESH": ob.active_material=mat(1)
    idle=[(123.35,7,-11),(123.6,19,-18),(123.78,29,-23),(123.93,8,-58),(124.117,13,-47),
        (124.278,22,-18),(124.434,12,-13),(124.731,8,-13)]
    arc(a.arm[-1],[(t,x,12,0) for t,x,e in idle])
    arc(a.elbow[-1],[(t,e,0,0) for t,x,e in idle])
    for s in (-1,1):
        arc(a.leg[s],[(123.52,-3,0,0),(123.84,19*s-6,0,0),(124.13,-6*s-16,0,0),(124.41,-10*s-12,0,0)])
        arc(a.knee[s],[(123.47,4,0,0),(123.72,27,0,0),(124.1,8+4*s,0,0),(124.42,2,0,0)])
    a.skirt.scale=(.78,.716,1.04)
    arc(a.skirt,[(123.58,0,0,0),(123.87,1,4,27),(124.25,4,-4,34),(124.45,1,-3,33),(124.72,0,0,6)])
