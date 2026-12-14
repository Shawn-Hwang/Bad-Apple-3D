"""Local fixes to the last pass of the 30 Hz character animation.

When keeping a hand on a moving target, the IK positions were authored
every two frames. Several older, single-frame blocking poses in between
still belonged to the earlier pass. Remove only those obsolete keys.
Retain the unmodified bends and timing of the neighbouring solved poses.
"""
from math import radians

def locate(actor,prefix):
    return next(o for o in actor.children_recursive if o.name.startswith(prefix))

def remove_keys(ob,indices,attr='rotation_euler'):
    for fcurve in ob.animation_data.action.fcurves:
        if fcurve.data_path!=attr:continue
        keys=fcurve.keyframe_points
        for j in range(len(keys)-1,-1,-1):
            if round(keys[j].co.x) in indices:
                keys.remove(keys[j],fast=True)
        fcurve.update()

def arm_keys(a,side,frames):
    for part in ('Shoulder','Elbow','Wrist'):
        remove_keys(locate(a,part+'.'+side),frames)

def apply(sc,solved=None):
    if sc.get('closing_contacts'):return
    if sc.get('display_rate')==60:raise ValueError('Use the 30 Hz scene.')
    start=sc.frame_current
    a=sc.objects.get('Tenshi • Root')
    if a:
        # Shape the high part of the outer thigh as it joins the pelvis.
        # Its cross-section tucks under the waist seam of the fitted skirt.
        for side in ('R','L'):
            thigh=locate(locate(a,'Hip.'+side),'Thigh')
            assert not thigh.data.shape_keys
            for v in thigh.data.vertices:
                u=min(1,max(0,(v.co.z+.218)/.21))
                u=u*u*(3-2*u)
                v.co.x*=1-.162*u
                v.co.y*=1-.073*u
            thigh.data.update()
        # The same issue as the later hand solves occurred once as the
        # inside hand opened through the pirouette, once as the left palm
        # arrived behind the hip under the long hair.
        arm_keys(a,'R',[4475])
        remove_keys(locate(a,'Elbow.R'),[4480])
        arm_keys(a,'L',[4517])
    a=sc.objects.get('Alice • Root')
    if a:
        for side,i in (('R',1),('L',-1)):
            arm_keys(a,side,[5122,5186,5206,5207,5208,5210,5213,5215,5216])
            # Continue each wrist away from the falling dress in one
            # smooth arc. Open the hand along the forearm. Soften the
            # elbow after the fingertips lose contact with the doll.
            for f,upper,bend,palm in [
                   (5207,(-48,-4*i,2*i),(-14,-5*i,2*i),(-10,7*i,1*i)),
                   (5210,(-53,-5*i,1*i),(-20,-4*i,3*i),(2,4*i,-1*i)),
                   (5214,(-58,-5*i,0),(-23,-4*i,1*i),(11,3*i,-1*i)),
                   (5218,(-58,-4*i,-1*i),(-21,-4*i,1*i),(7,4*i,-1*i))]:
                for tag,rot in zip(('Shoulder','Elbow','Wrist'),(upper,bend,palm)):
                    o=locate(a,tag+'.'+side)
                    o.rotation_euler=tuple(map(radians,rot))
                    o.keyframe_insert(data_path='rotation_euler',frame=f)
    a=sc.objects.get('Suika • Root')
    if a and not sc.get('single_last_drop'):
        g=sc.objects['Hyotan']
        rim=sc.objects['Pour line • lip']
        frames=[4993,5001,5015,5049]
        if solved is None:
            spout={}
            for f in range(4972,5054):
                sc.frame_set(f)
                spout[f]=rim.matrix_world.translation.copy()
        arm_keys(a,'L',frames)
        # Keep the same world-space spout locus. Replace the offset that
        # formerly compensated for each old hand pose in the bottle's
        # parent space. The lower lip and every bead remain untouched.
        if solved is None:
            solved={}
            for f in range(4972,5054):
                sc.frame_set(f)
                delta=spout[f]-rim.matrix_world.translation
                solved[f]=g.location+g.parent.matrix_world.inverted().to_3x3()@delta
        for f,position in solved.items():
            g.location=position
            g.keyframe_insert(data_path='location',frame=f)
    sc['closing_contacts']=1
    sc.frame_set(start)
    return solved
