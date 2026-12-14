"""One physical camera, the same actors and the same spatial aperture
on either side of the old editorial boundary. Coordinates are measured
in the Reimu/Marisa duet stage, one third of the shrine's scale."""
import copy
from stage import *

def attach(o,ctl):
    c=o.constraints.new('COPY_TRANSFORMS')
    c.name='Continue into the print'
    c.target=ctl
    for f,value in [(6105,0.),(6106,1.)]:
        c.influence=value
        c.keyframe_insert('influence',frame=f)

def bridge(stage,reimu,visitor,slot,mirror):
    import finale,overture
    sc=stage.scene
    sc.frame_set(6106)
    shrine=slot.parent
    frame_of_print=node('XI • Ink',shrine,(0,1/6,5.188/3),s=1/3)
    reimu_control=copy.copy(reimu)
    reimu_control.root=node('Second bow',frame_of_print)
    pole=node('Inverted axis',frame_of_print,(0,.472,2.09),(0,180,0))
    attach(reimu.root,reimu_control.root)
    attach(mirror,pole)
    # Only the controls change space. The two complete skeletons remain
    # intact. The first keys reproduce the exact preceding world poses.
    bpy.context.view_layer.update()
    coords=frame_of_print.matrix_world.copy()
    before=set(sc.objects)
    old_cam=stage.cam
    def local_lens(t,x,z,h):
        p=coords@Vector((x,0,z))
        old_cam(t,p.x,p.z,h*coords.to_scale().z)
        key(stage.pivot,t,p=p)
    finale.cam=overture.cam=local_lens
    stage.ink=1
    try:
        finale.duet((visitor,reimu_control,pole,slot))
    finally:
        finale.cam=overture.cam=old_cam
    for o in sc.objects:
        if o not in before and not o.parent:o.parent=frame_of_print
    sc['shared_limits']=[4201,6573]
    sc['print_handoff']='Mirror opening bends into the seal. Second bow and Inverted axis continue the two original armatures.'
    from curtain import apply as release_follow
    release_follow(stage.scene)
