"""One camera and one set of animated objects from the grazing facet of
the crescent all the way through the eyelid. All distances in metres.
"""
from stage import *
import stage
from autumn_seams import Set

BAND_SCALE=.674/.881
BAND_ANCHOR=Vector((0,10.08,1.99))
BAND_ORIGIN=Vector((-3.168,0,1.631))
DISTANT=110.0

def crescent():
    """Extend the actual approaching moon arc from Scarlet in the same
    optical space. Its tangent is the initial inversion boundary."""
    from ferry import moon_edge,edge_pose
    vs,faces,centre,roll=moon_edge()
    height=1.45
    arc=mesh('River • shared crescent',stage.pivot,vs,faces,1)
    for f in range(2352,2356):
        p,r,s=edge_pose(f)
        key(arc,(f-1)/30,p=p*height,r=r,s=s*height,linear=True)
    key(arc,78.5,p=(0,-82,0),s=.0001)
    # Both patches agree at x=0. The rest of the arc can pass the
    # camera once clear of the aperture.
    invert(78.46667,1)

def chamber(orb):
    """The lens enters the luminous moon with the trio already standing
    inside it. The rear shell of the same sphere becomes the cyclorama.
    """
    for t,x,y,z,radius in [
        (110.8,0,8,1.59,.68),(110.97,.394,9.556,1.81,3.68),
        (111.28,2.4,12.61,3.16,10.88),(111.53,2.471,13.18,2.99,11.68),
        (113.6,2.48,13.08,2.01,11.86),(117.6,1.99,13.613,1.93,11.87),
        (119.54,1.91,13.9,1.93,11.02),(120.24,.11,18.,1.95,3.11),
        (120.61,0,19.48,1.97,.00001)]:
        key(orb,t,p=(x,y,z),s=radius)
    # White support for the reverse side, hidden by the spherical surface.
    bg(111.32,0);bg(111.52,1)

def theatre():
    return Set('Prismriver • chamber of the moon',0,BAND_SCALE,BAND_ORIGIN,BAND_ANCHOR)

def optical_mode(t,mode):
    data=stage.camera.data
    data.type=mode
    keys(data,'type',t)

def objective(t,d,h,linear=False):
    key(stage.camera,t,p=(0,-d,0),linear=linear)
    stage.camera.data.lens=27*d/h
    keys(stage.camera.data,'lens',t,linear=linear)

def band_approach():
    optical_mode(78.5,'ORTHO')
    optical_mode(110.866667,'PERSP')
    # The orthographic limit and the first perspective frustum meet on
    # the full moon. Drift into its interior, then swing down to the trio.
    objective(110.8,20,.452)
    for t,x,y,z,h,d in [
        (110.867,-.165,.562,1.642,.541,19.26),
        (111.053,.411,4.33,2.497,1.439,14.24),
        (111.237,1.843,8.909,3.717,2.148,8.36),
        (111.371,2.425,10.08,3.993,2.644,5.723)]:
        cam(t,x,z,h);key(stage.pivot,t,p=(x,y,z));objective(t,d,h)

def band_view(t,x,z,h,yaw,pitch,roll,d):
    centre=BAND_ANCHOR+BAND_SCALE*(Vector((x,0,z))-BAND_ORIGIN)
    cam(t,centre.x,centre.z,h*BAND_SCALE,yaw,pitch,roll)
    key(stage.pivot,t,p=centre)
    objective(t,d*BAND_SCALE,h*BAND_SCALE)

def rack():
    """Keep the head at fixed image scale as the perspective relaxes.
    Pull the camera back and lengthen the focal length in proportion.
    Only change the projection at its near-orthographic limit."""
    for t,d in [(119.76667,3.37),(119.837,4.24),(119.97,6.656),
                (120.19,14.36),(120.37,33.763),(120.548,73.829),(120.7,DISTANT)]:
        objective(t,d,.674)
    optical_mode(120.767,'ORTHO')
    key(stage.camera,120.85,p=(0,-DISTANT,0))
    key(stage.camera,121.68,p=(0,-20,0))
    key(stage.pivot,119.76667,p=BAND_ANCHOR)
    key(stage.pivot,120.85,p=BAND_ANCHOR)
    key(stage.pivot,121.54,p=(0,0,1.99))

def aperture(skin):
    """Transfer the freshly merged vertex field from the tilted courtyard
    into the spinning cradle of the next camera. Its x/y/z dimensions are
    preserved in the change of basis, including the depth of the hat."""
    from autumn_seams import eyelid,iris
    H=1.291
    gate=node('Eyelid cradle',stage.pivot,s=1.0)
    k=4.8/H
    carrier=node('Mountain • in aperture coordinates',gate,(-.283*k,0,-1.457*k),s=k)
    skin.parent=carrier
    eyelid(gate)
    iris(gate)
    panel=box('Outer field',gate,(0,5,0),(7,.1,7),1)
    key(panel,139.31,s=.00001)
    key(panel,139.43,s=(7,.1,7))
    return gate

def leave_court(court,gale,gate,scale,old_target):
    """Roll the cradle from its low angle to the common zenith while
    opening the camera gate around it. It stays at the same angular size.
    """
    S=1/.134
    station=Set('Zenith',1,S,(-1.012,0,1.516),(0,-4,1.222))
    target=station.basis@Vector((0,0,1.85))
    for t,q in [(139.36667,0),(139.427,.05),(139.536,.46),(139.613,.81),(139.76667,1),(140,1),(141.1,1)]:
        k=(1-q)*scale*1.291/4.8+q*S
        key(gate,t,s=k)
        point=old_target.lerp(target,q) if q<1 else target
        cam(t,point.x,point.z,4.8*k,pitch=-47+137*q)
        key(stage.pivot,t,p=point)
        key(stage.camera,t,p=(0,-20-84*q,0))
    # Move the vacant architecture off the tracking path. The screen has
    # just taken ownership of all visible meshes at the matching 3D pose.
    for set_ in (court,gale):
        p=set_.o.location.copy()
        key(set_.o,139.36667,p=p)
        key(set_.o,139.4,p=p+Vector((315,0,0)))

def dome():
    """Front and rear poles follow the camera axis. Once the camera enters
    the globe, the near rim opens backwards into a hemispherical backdrop.
    The camera can then retreat to a very long lens unobstructed."""
    n=128
    def surface(extent):
        for j in range(65):
            polar=extent*(.000002+.999996*j/64)
            for i in range(n):
                azimuth=tau*i/n
                yield (sin(polar)*cos(azimuth),cos(polar),sin(polar)*sin(azimuth))
    o=bridge('Harvest moon • cyclorama',None,list(surface(pi)),n,1,cap=False)
    o.location=(0,8,1.59)
    o.shape_key_add(name='Globe')
    aperture=o.shape_key_add(name='Open near hemisphere')
    for v,pt in zip(aperture.data,surface(1.608)):v.co=pt
    for t,v in [(111.428,0),(112.278,.308),(113.633,1)]:
        aperture.value=v
        aperture.keyframe_insert('value',frame=frame(t))
    return o
