"""Action-space helpers for Autumn. Only authored poses are sampled here.
Generated Blender animation consists entirely of normal editable transforms.
"""
from stage import *
from mathutils import Euler, Vector

def evaluate(t):
    sc=bpy.context.scene
    sc.frame_set(frame(t))
    return sc

def pose_track(o,items,loc=True,rot=True):
    # Pick a continuous branch, even as a limb crosses a vertical pole.
    prev=o.rotation_euler.copy()
    for t,m in items:
        q=m.to_quaternion()
        e=q.to_euler('XYZ',prev)
        if loc:key(o,t,p=m.translation)
        if rot:key(o,t,r=tuple(map(degrees,e)))
        prev=e

def limb(joints,targets,lengths,preferred=None):
    """Three-dimensional closed-form 2-link solve.
    targets is an ordered list of time and displacement from the drafted
    hand or foot transform, measured in world space. Use the draft's bend
    plane as a pole vector; preserve world wrist/ankle orientation.
    """
    a,b,c=joints
    s1,s2=lengths
    cache=[]
    down=Vector((0,0,-1))
    pole=None
    for t,delta in targets:
        evaluate(t)
        tolocal=a.parent.matrix_world.inverted()
        x,y,z=[tolocal@o.matrix_world for o in joints]
        start=x.translation
        end=z.translation+tolocal.to_3x3()@Vector(delta)
        d=end-start
        length=min(max(abs(s1-s2)+.003,d.length),s1+s2-.0007)
        d.normalize()
        hint=(y.translation-start) if preferred is None else Vector(preferred)
        perp=hint-d*d.dot(hint)
        if perp.length<.01:perp=(pole if pole is not None else d.orthogonal())
        perp.normalize()
        pole=perp
        axis=(s1*s1-s2*s2+length*length)/(2*length)
        v1=d*axis+perp*sqrt(max(0,s1*s1-axis*axis))
        v2=d*length-v1
        # Minimal angular change relative to the artist's pose keeps twist.
        def aim(base,vec):
            q=base.to_quaternion()
            return (q@down).rotation_difference(vec.normalized())@q
        u,v=aim(x,v1),aim(y,v2)
        w=z.to_quaternion()
        cache.append((t,u,u.inverted()@v,v.inverted()@w))
    for index,o in enumerate(joints,1):
        prev=None
        for row in cache:
            t=row[0]
            if prev is None:
                evaluate(t)
                prev=o.rotation_euler.copy()
            # Blender has separate f-curves per axis. Always choose a
            # compatible Euler branch to prevent full turns between poses.
            e=row[index].to_euler('XYZ',prev)
            key(o,t,r=tuple(degrees(v) for v in e))
            prev=e

def hand_shift(a,i,targets):
    limb((a.arm[i],a.elbow[i],a.hand[i]),targets,(.33,.30))

def keep_contact(a,i,anchor,local,targets):
    """Hold a fixed point in the palm on a moving 3D grip."""
    delta=[]
    for t,target,weight in targets:
        evaluate(t)
        actual=anchor.matrix_world@Vector(local)
        desired=target() if callable(target) else Vector(target)
        delta.append((t,weight*(desired-actual)))
    hand_shift(a,i,delta)

def plant(a,i,pivot,first,last,steps):
    """Plant the sole on the XY plane for a loaded step, then roll to toe."""
    assert a.root.parent==pivot
    rest=(a.leg[i],a.knee[i],a.foot[i])
    anchor=Vector((0,-.055,-.084))
    evaluate((first+last)*.5)
    pos=a.foot[i].matrix_world@anchor
    pos.z=.002
    deltas=[]
    for t,load in steps:
        evaluate(t)
        point=a.foot[i].matrix_world@anchor
        # Do not drag the other side of the pelvis as the body turns.
        goal=(pos-point)*load
        if goal.length>.31:goal=goal.normalized()*.31
        deltas.append((t,goal))
    limb(rest,deltas,(.47,.44),(0,-1,0))
