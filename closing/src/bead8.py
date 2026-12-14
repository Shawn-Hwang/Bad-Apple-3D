"""V8 • The suspended pearl

The two closing shots share a world-space contact. The old droplet's origin
belongs to the pool stage, so simply placing it at (0, 0, z) in that frame
left it hanging in empty space. Here its centre, the fluid bridge and the
dolly all use the same 3D landmark. The bridge contracts after pinch-off.
Apply to the 30 Hz closing reel before the master time remap.
"""
import bpy
from math import cos, sin, radians, tau
from mathutils import Matrix, Vector
from stride7 import base, curves, sample, smooth

# Framing guides, measured in screen widths and heights, for the camera dolly.
LEAD=[(5833,.49,1.46),(5840,.402,1.23),(5846,.348,1.3),(5852,.29,1.248),
      (5861,.294,1.015),(5867,.384,.843),(5874,.466,.58),
      (5880,.502,.393),(5885,.502,.222),(5890,.502,.070),(5893,.502,.019),(5895,.502,-.014),
      (5897,.502,-.2)]
# World distance fallen in mm, plus relative radii for the stretch and rebound.
FLUID=[(5859,0,.6,.6),(5871,.65,1.65,2.),(5876,2.3,2.7,3.8),
       (5878,4.2,3.4,4.2),(5879,8.,4.1,5.6),(5880,14.,5.3,7.3),
       (5881,22.5,6.1,8.3),(5881.5,29,6.6,8.9),(5882,40,7.3,9.8),
       (5883,74,8.8,8.4),(5884,120,9.5,9.1),(5886,251,10.9,11.3),
       (5889,550,13.3,13.4),(5892,970,15.2,15.2),(5895,1495,17.3,17.3),
       (5899,2230,20.3,20.3),(5904,3790,23,23),(5915,7700,33,33)]
FOLLOW=[(5890,.914),(5891,1.020),(5892,1.071),(5893,1.026),(5894,.953),(5895,.891),
        (5898,.709),(5901,.487),(5905,.351),(5910,.324),(5916,.18)]

def track(o,path,frames):
    for f,p in frames:
        setattr(o,path,p)
        o.keyframe_insert(data_path=path,frame=f,group='VIII • Contact')
    for c in curves(o,path):
        for k in c.keyframe_points:
            if frames[0][0]<=k.co.x<=frames[-1][0]:
                k.interpolation='LINEAR'
        c.update()

def bridge(obj):
    # A wet cap, concave waist and expanding lower meniscus.
    rows=[(0,-1.3,.10),(.04,-1.1,.82),(.1,-.94,1.17),
          (.18,-.62,1.06),(.26,-.32,.9),(.34,-.13,.72),
          (.44,-.03,.62),(.54,0,.48),(.62,0,.43),(.69,0,.45),
          (.77,0,.58),(.86,0,.83),(.94,0,1.12),(1,0,1.27)]
    n=28
    verts=[(x+r*cos(i*tau/n),r*sin(i*tau/n),-z) for z,x,r in rows for i in range(n)]
    faces=[]
    for j in range(len(rows)-1):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.append((a,a+n,b+n,b))
    faces += [tuple(range(n)),tuple(reversed(range(len(verts)-n,len(verts))))]
    m=bpy.data.meshes.new("Capillary bridge • v8")
    m.from_pydata(verts,[],faces)
    m.materials.append(obj.active_material)
    m.update()
    obj.data=m
    obj.animation_data_clear()
    obj.shape_key_add(name='Capillary neck')
    key=obj.shape_key_add(name='Recoil')
    for j,(z,x,r) in enumerate(rows):
        r*=1-.87*smooth((z-.4)/.58)
        for i in range(n):
            key.data[j*n+i].co=(x+r*cos(i*tau/n),r*sin(i*tau/n),-z)
    for f,val in [(5874,1),(5879,0),(5881.5,0),(5882,1)]:
        key.value=val
        key.keyframe_insert('value',frame=f)

def apply(scene):
    if scene.get('bead8'):
        return
    if scene.render.fps != 30:
        raise ValueError('bead8.apply expects the 30 Hz closing scene')
    old=(scene.frame_current,scene.frame_subframe)
    scene.frame_set(5880)
    obs=scene.objects
    p=obs['Falling pearl']
    wet=obs['Surface tension']
    stage=obs['VIII • Harvest']
    cam=scene.camera.parent
    shape=next(k for k in obs['Long arc'].children if k.name.startswith('Crescent'))
    # Mean of the terminal ring, inset just enough for actual surface contact.
    tip=sum((shape.matrix_world@v.co for v in shape.data.vertices[-12:]),Vector())/12
    root=p.parent.matrix_world.translation
    pivot=base(cam,'location')
    width=next(curves(scene.camera.data,'ortho_scale')).evaluate
    before=base(p,'location')
    size=base(p,'scale')
    bridge(wet)
    wet.location=tip-root+Vector((0,0,.0048))
    lens, pitch, zoom, spin, slide, fall, volume, draw = [], [], [], [], [], [], [], []
    # Bake half-frames so the detached sphere stays centred at the 60 Hz
    # master cadence too. Neutral endpoints protect both neighbouring shots.
    for i in range(5833*2,5914*2+1):
        f=i*.5
        # Pivot the outgoing set around the shared landmark. Pitch the
        # incoming camera for foreshortening, with a compensating zoom.
        angle=radians(sample([(5846,0),(5852,6),(5857,20.2),(5861,27.7),(5866,30.8),(5874,31.6),
                              (5881,31.6),(5888,35),(5895,35.5),(5905,0)],f)[0])
        angle_x=-radians(sample([(5849,0),(5856,38),(5864,61.8),(5873,61.5),
                                 (5880,64.4),(5886,70),(5892,74),(5894,76),
                                 (5904,0)],f)[0])
        k=cos(angle_x)
        pitch.append((f,(angle_x,0,0)))
        span=width(f)
        guide=sample([(5851,1.29),(5856,1.02),(5862,.654),(5866,.58),(5874,.68),(5880,.90),
                      (5883,.881),(5886,.913),(5889,1.042),(5890,1.075),
                      (5891,1.138),(5892,1.25),(5893,1.5),(5894,1.85),
                      (5895,2.00),(5904,1.2133)],f)[0]
        span+=(guide-span)*smooth((f-5850)/6)*smooth((5904-f)/2)
        if 5894<f<5904:
            w=sample([(5893,.408),(5894,.448),(5895,.502),(5899,.873),
                      (5902,1.144),(5904,width(5904))],f)[0]
            span+=(w/k-span)*smooth((f-5894)/1.5)
        if 5849<=f<=5904:
            lens.append((f,span*k))
        spin.append((f,(0,angle,0)))
        slide.append((f,tip-Matrix.Rotation(angle,3,'Y')@tip))
        # Suspended bead. Its screen size is art-directed independently of
        # the dolly to maintain continuity through the macro close-up.
        depth,r,h=[.001*x for x in sample(FLUID,f)]
        diameter=sample([(5858,.7),(5873,2.0),(5877,3.8),(5879,4.9),(5881,7.1),
                         (5883,8.8),(5886,9.8),(5889,11.7),(5895,15.0),
                         (5903,18.4),(5915,27)],f)[0]
        r,h=(diameter*span/1024,diameter*span/1024*h/r)
        target=tip-Vector((0,0,depth))
        a=smooth((f-5852)/6)
        change=(target-root-Vector(before(f)))*a
        if f>=5892:
            # C1 tangency to the original falling path on the other side of the shot.
            u=(f-5892)/22
            end=tip.z-root.z-before(5914)[2]
            v0=.157
            v1=before(5913.5)[2]-before(5914.5)[2]
            depth=.970+(end-.970)*smooth(u)+22*u*(1-u)*((1-u)*v0-u*v1)
            change.z=(tip.z-root.z-before(f)[2]-depth)
            change.x*=smooth((5914-f)/20)
            if f==5914:
                change=Vector()
        position=root+Vector(before(f))+change
        fall.append((f,change))
        b=smooth((f-5852)/6)*smooth((5914-f)/9)
        volume.append((f,tuple(1+(k*r1/r0-1)*b for r1,r0 in zip((r,r,h),size(f)))))
        # The bridge is a closed mesh. Even on the last stretched
        # half-frame its bottom ring still overlaps the spherical pearl.
        r1,h1=sample([(5853,1e-8,1e-8),(5859,.00125,.0055),(5875,.0025,.0065),
                  (5878,.0029,.009),(5880,.0038,.0175),(5881,.0038,.025),
                  (5881.5,.00245,.031),(5882,.0038,.018),(5883,.0035,.012),
                  (5885,.002,.008),(5888,1e-8,1e-8)],f)
        draw.append((f,(r1*k,r1*k,h1)))
        # First follow the contact, then let gravity take the bead off
        # screen for a moment before overtaking it from above.
        left,top=sample(LEAD,f)
        x=tip.x+(.5-left)*span*k
        z=tip.z+(top-.5)*.75*span
        v=smooth((f-5890)/4)
        x+=(position.x-tip.x)*v
        z+=(position.z+(sample(FOLLOW,f)[0]-.5)*.75*span-z)*v
        d=smooth((f-5833)/15)*smooth((5914-f)/4)
        zoom.append((f,(Vector((x,0,z))-Vector(pivot(f)))*d))
    for o,path,vals in [(cam,'delta_rotation_euler',pitch),(stage,'delta_rotation_euler',spin),(stage,'delta_location',slide),
                        (cam,'delta_location',zoom),(wet,'scale',draw),
                        (p,'delta_location',fall),(p,'delta_scale',volume)]:
        track(o,path,vals)
    # Preserve both adjacent lens handles exactly, including the original
    # Bezier slopes leading into and out of this shot.
    original=next(curves(scene.camera.data,'ortho_scale'))
    for p0 in original.keyframe_points:
        if p0.co.x in (5815,5833,5849,5904,5914,5920):
            p0.handle_left_type='FREE'
            p0.handle_right_type='FREE'
    for f,w in lens[1:-1]:
        original.keyframe_points.insert(f,w,options={'FAST'})
    for p0 in original.keyframe_points:
        if 5849<=p0.co.x<5904:p0.interpolation='LINEAR'
    original.update()
    scene['bead8']='VIII / Pinch and follow • 5881.5–5882'
    scene.frame_set(old[0],subframe=old[1])
