"""Palm-space contact for the first and last apple. Five weighted digits
are bent around separate small circles of the same three-dimensional fruit.
The authored rotation of each wrist remains the source of motion."""
from stage import *

def cradle(a,i,last=False):
    from gesture import hand_details
    from metamorph import k
    s=bpy.context.scene
    s.frame_set(6492 if last else 263)
    # The apple lies above the palm. In the neutral metacarpal space its
    # centre is along -X for the left hand and +X for the right.
    hand_details(a,i)
    for j,finger in enumerate(a.finger[i]):
        digit=next(v for v in finger.children if v.name.startswith('Digit'))
        if not digit.data.shape_keys:digit.shape_key_add(name='Open')
        bend=digit.shape_key_add(name='Fruit • contact',from_mix=False)
        if last:
            intervals=[(6470,0),(6473+j*.46,.28),(6479+j*.47,1),(6522,1)]
        else: intervals=[(1,1),(349,1),(354+j*.36,.63),(358+j*.35,0)]
        for f,v in intervals:
            bend.value=v;bend.keyframe_insert('value',frame=f)
        for f,v in ([(6474,.66),(6479,1),(6522,1)] if last else [(1,1),(349,1),(354,.65)]):
            k(finger,f,r=(0,0,0))
        # Reset intervening curl keys while gripping. After letting go the
        # artists' original open shapes take over.
        for c in finger.animation_data.action.fcurves:
            if c.data_path!='rotation_euler':continue
            for q in c.keyframe_points:
                if (last and q.co.x>=6474) or (not last and q.co.x<=354):q.co.y=0
            c.update()
        radius=.088 if not last else .089
        cx,cy,dz=(-.087*i,-.009,-.096) if not last else (-.095*i,-.010,-.084)
        heights=[.073,.094,.098,.090,.075]
        base=finger.location.copy()
        for k0,v in enumerate(bend.data):
            u,v0,z=digit.data.vertices[k0].co
            d=max(0,min(1,-z/heights[j]))
            if j:
                # Preserve the volume of every phalanx around its own
                # centreline, including the asymmetry of the fingertip.
                yy=base.y+.003*(j-2.5)*d
                rr=sqrt(max(.001,radius**2-(yy-cy)**2))
                phi=asin(max(-1,min(1,(dz-base.z)/rr)))+heights[j]*d/rr
                x=cx+i*rr*cos(phi)
                h=dz-rr*sin(phi)
                v.co=Vector((x+u*cos(phi),yy+v0,h-i*u*sin(phi)))-base
            else:
                # Thumb closes against the near cheek, opposing the index.
                guide=Vector((cx+i*.046,-.068,dz+.040))
                mid=Vector((-.011*i,-.066,-.039))
                centre=(1-d)**2*base+2*(1-d)*d*mid+d*d*guide
                v.co=centre+Vector((u,v0,0))-base
