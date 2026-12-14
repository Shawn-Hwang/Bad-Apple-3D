"""Grove depth of field and crisp secondary exposures for the stage gestures."""
from inertia import ramp
import numpy as np
from PIL import Image,ImageFilter

def layer(m,f,raw):
    if 1741<=f<1884:
        # The far bank is optically distinct. Blur only the samples behind
        # the focal interval. Near petals, the dancer and spirit retain focus.
        if 1754<f<1883:
            # The original camera data can lag on a random seek into a
            # scene strip. Read it from the graph used by Model.draw.
            import bpy
            c=m.s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            focal=m.w*m.aa*c.lens/c.sensor_width
            limit=focal/5.46-(focal/c.clip_start+1)
            strength=ramp(f,1754,1760)*(1-ramp(f,1880,1883))
            high=np.where(m.depth<limit,m.color,0).astype('uint8')
            far=Image.fromarray(high)
            if m.aa>1:far=far.resize((m.w,m.h),Image.Resampling.BOX)
            close=np.maximum(0,raw.astype('i2')-np.asarray(far))
            remote=far.filter(ImageFilter.GaussianBlur(strength*1.75*m.w/512))
            raw=np.maximum(close,np.asarray(remote)).astype('uint8')
        if f<1837:
            from arc_light import halo
            raw=halo(m,raw,(1-.44*ramp(f,1751,1767))*(1-ramp(f,1829,1837)))
    if 3742<f<3752:
        # The leading pulse scatters light only around its world-space
        # marker. Keep the hand and the opposite side of the frame sharp.
        from bpy_extras.object_utils import world_to_camera_view
        s=m.s;mark=next((o for o in s.objects if 'Light wave • front' in o.name),None)
        if mark is None:return raw
        import bpy
        dg=bpy.context.evaluated_depsgraph_get()
        x,y,_=world_to_camera_view(s,s.camera.evaluated_get(dg),mark.evaluated_get(dg).matrix_world.translation)
        cx=m.w*x;cy=m.h*(1-y);q=m.w/512
        i0=max(0,int(cx-26*q));i1=min(m.w,int(cx+26*q))
        j0=max(0,int(cy-18*q));j1=min(m.h,int(cy+18*q))
        if i0<i1 and j0<j1:
            Y,X=np.ogrid[j0:j1,i0:i1]
            u=((X+.5-cx)/q)**2;v=((Y+.5-cy)/q)**2
            scatter=.37*np.exp(-u/108-v/12)+.143*np.exp(-u/324-v/61)
            flare=ramp(f,3742,3743)*(1-ramp(f,3747,3752))
            region=raw[j0:j1,i0:i1]
            region[:]=np.rint(region+(255-region)*scatter*flare).astype('uint8')
    return raw

def polarity(f,bright):
    # The flying white figure is in front of black meshes over a white world.
    return bright or 3752.8<=f<3786.

def trail(f,shutter):
    if 1741<=f<1754:return (0,)
    if 1791<f<1808:return (.49,.24,.115)
    if 1814<f<1822:return (.22,.28,.155,.08)
    if 1830<=f<1845:return (.171,.263,.107)
    if 1880<f<1891 or 1906<f<1919:return (.31,.38,.21,.1)
    if 1965<f<1979:return (.255,.23,.115)
    if 1979<=f<2097:return (.28,.19,.079)
    if 2210<f<2306:return (.21,.16)
    if 3710<f<3728:return (.31,.28,.15)
    if 3736<f<3753:return (.26,.35,.17)
    if 3754<=f<3764:return (.33,.4,.22,.11)
    if 3764<=f<3779:return (.283,.32,.16,.081)
    return None

def defocus(f,blur):
    # Leave the intended optical collapse intact through both shoulders
    # of its curve. Switch at settled samples below the ordinary soft cap.
    if 1741<=f<1756 or 4176<=f<4197:return blur
    if blur>=9:return blur
    return min(blur,.34)+max(0,blur-1)*.13
