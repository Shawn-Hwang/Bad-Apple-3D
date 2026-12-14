"""A continuous studio from the finger gesture to the streak of light.
The cup tumbles in the same horizontal plane as the dancer. One fragment
unwinds into an overskirt. A single ribbon of light changes into the mobile.
All shapes are sculpted on volumes, before projection and shutter sampling.
"""
from stage import *
import stage
from overlap import follow_through
def ft(f):return (f-1)/30

def overhead(t,x,z,h):
    cam(t,x-.116,1.38,h,pitch=90)
    key(stage.pivot,t,p=(x-.116,z-2.5,1.38))

def match_cup():
    from scarlet import vampire,fracture
    a,socket=vampire()
    table=node('Porcelain • proscenium',None,(-.116,-2.5,1.38),(-90,0,0))
    k=1/.121
    setpiece=node('Tea room',table,(.716*k,0,-.729*k),s=k)
    a.root.parent=setpiece
    # Transform the original shot to the falling cup's scale, including
    # its lens. The hand-off at 1231 preserves the complete world matrix.
    frames=sorted(set(int(q.co.x) for curve in stage.pivot.animation_data.action.fcurves for q in curve.keyframe_points))
    for f in frames:
        stage.scene.frame_set(f)
        p=stage.pivot.location
        overhead(ft(f),(p.x+.716)*k,(p.z-.729)*k,stage.camera.data.ortho_scale*.75*k)
    # In the preceding, miniature set the grip is filmed from a boom
    # 1/104th the scale of this one. Preserve the same lens midpoints
    # and straight dolly intervals on both sides of the 60 Hz edit.
    for curve in stage.pivot.animation_data.action.fcurves:
        if curve.data_path=='location':
            for point in curve.keyframe_points:
                if 1088<=point.co.x<=1091:point.interpolation='LINEAR'
            curve.update()
    for f,gate in [(1088.5,.357857),(1089.5,.360117),(1090.5,.362010),(1091.5,.385500)]:
        stage.camera.data.ortho_scale=gate*k
        stage.camera.data.keyframe_insert('ortho_scale',frame=f)
    cup=node('Released porcelain',table)
    shard=fracture(cup)
    grip=cup.constraints.new('COPY_TRANSFORMS');grip.target=socket
    grip.name='Held • porcelain'
    grip.influence=1;grip.keyframe_insert('influence',frame=1230)
    grip.influence=0;grip.keyframe_insert('influence',frame=1231)
    # Lift the offstage ensemble above the shot before collapsing it.
    # Otherwise a glancing ray can catch a returning wrist during the drop.
    key(a.root,ft(1231),p=(0,0,0),s=1)
    key(a.root,ft(1235),p=(0,0,2.13),s=1)
    key(a.root,ft(1240),p=(0,0,3.7),s=.00001)
    key(a.skirt,ft(1224),s=1);key(a.skirt,ft(1229),s=(.68,.56,1))
    return shard

def whirl(shard,a):
    # Positive azimuth around the vertical axis. Camera looks down along -Z
    # and is level by the end of the turn. Continue the last few degrees
    # in the shoulders while the hem catches up with the hips.
    turn=node('Pirouette • centre of mass')
    a.root.parent=turn
    key(a.root,ft(1367),r=(0,0,0))
    key(a.root,ft(1374),r=(0,0,4))
    for f,yaw in [(1375,5),(1379,6),(1384,7),(1389,9),(1396,-6),(1401,-28)]:
        key(a.root,ft(f),r=(0,0,yaw))
    from loom import pirouette,unwind
    pirouette(turn,a)
    # The tilt follows a continuous descending orbit. Translate the aim
    # along the vertical film axis to keep the rotating waist centred
    # until the face clears the shoulder line.
    for f,h,p,z,offset,x in [
        (1324,3.10,90,1.39,0,.046),(1329,3.39,90,1.38,-.026,.011),
        (1335,3.384,90,1.38,-.036,0),(1341,3.26,90,1.38,-.043,0),
        (1350,2.831,90,1.38,-.028,0),(1355,2.74,88,1.38,-.061,0),
        (1359,2.534,83,1.38,-.089,0),(1361,2.336,78,1.38,-.134,0),
        (1363,2.043,65,1.38,-.156,.004),(1364,1.89,55,1.38,-.158,.012),
        (1365,1.813,44,1.38,-.127,.018),(1366,1.757,37,1.38,-.083,.014),
        (1368,1.622,23,1.391,-.027,.002),(1370,1.654,10,1.431,.003,-.024),
        (1373,1.754,2,1.49,.009,-.011),(1377,1.855,0,1.526,0,.005),
        (1380,1.856,0,1.545,0,.018)]:
        cam(ft(f),x,z,h,pitch=p)
        key(stage.pivot,ft(f),p=(x,offset*sin(radians(p)),z+offset*cos(radians(p))))
    for f,wx,wy,slant in [(1322,.681,.674,0),(1326,1.01,.944,4),(1333,1.124,.951,4),
         (1348,1.105,.934,-3),(1362,1.079,.891,-2),(1366,1.172,1.119,3),
         (1372,1.064,1.024,-8),(1387,1,1,2)]:
        key(a.skirt,ft(f),s=(wx,wy,1),r=(slant,slant*.67,-18-6*sin(.21*f)))
    # Centrifugal lift rounds the lower pleats. Gravity returns them
    # to a lower, longer bell as the dancer comes to rest.
    for garment in a.skirt.children:
        if not garment.name.startswith(('Dress','Petticoat')):continue
        garment.shape_key_add(name='Hanging')
        bias=garment.shape_key_add(name='Centrifugal lift')
        for pt in bias.data:
            w=max(0,min(1,-pt.co.z/.52))
            # Damp the high frequency pleats near maximum lift, but retain
            # a square bias in the petticoat, rather than a perfectly round disk.
            theta=atan2(pt.co.y/.89,pt.co.x)
            freq=28 if garment.name.startswith('Petticoat') else 21
            press=.023*sin(4*theta)-.032*sin(freq*theta)
            pt.co.xy*=1+.21*sin(pi*w)+(.966*press-.033)*w*w
            pt.co.z+=.073*w*w
        for f,q in [(1321,.27),(1335,.842),(1355,.935),(1364,1),(1372,.41),(1380,0)]:
            bias.value=q;bias.keyframe_insert('value',frame=f)
    unwind(shard,turn,a)
    for i in (-1,1):
        for f,w in [(1321,.35),(1324,.71),(1328,1.19),(1338,1.16),(1362,1.136),(1370,1.09),(1380,1)]:key(a.hand[i],ft(f),s=w)
    # The fingers spread into the air, then curl as the opposite foot
    # takes the weight. Slightly different phases keep the arms alive.
    for i in (-1,1):
        for j,digit in enumerate(a.finger[i]):
            for f,g in [(1320,.08),(1331,.88),(1347,1),(1364,.84),(1373,.27),(1385,.46),(1395,.08)]:
                spread=(-34 if j==0 else (j-2.41)*6.5)*g
                key(digit,ft(f),r=(spread,i*(9 if j==0 else 3+.5*j)*g,0))
        # The trailing foot folds under the dress as she changes support.
        for f,lift,b in [(1323,0,1),(1344,0,3),(1359,0,2),(1363,7,2),
                         (1365,11,1),(1368,8,2),(1374,4,2),(1382,0,1)]:
            key(a.leg[i],ft(f),r=(.87*lift+i*b,-i*b,0))
            key(a.knee[i],ft(f),r=(max(.2,3+lift*2.29+i*b*.58),0,0))
            key(a.foot[i],ft(f),r=(lift*.886,0,i*3))
    from maid_dance import dance
    dance(a,turn)
    follow_through(a,44,49.32,.83)

def ray(a,b,arc):
    # Local origin is a point on the arc. In the rest pose this point is
    # held by a palm. The opposite end becomes the tip of the mobile.
    wing=arc.parent
    from prism import SOCKET
    center=Vector(SOCKET)
    basis=Matrix.Translation(center)@Matrix.Rotation(pi,4,'Z')
    dst=[basis.inverted()@v.co for v in arc.data.vertices]
    arc.parent=None
    arc.name='Starlight • bending spar'
    for j,v in enumerate(arc.data.vertices):
        k=j//10
        x=[.109,.099,.064,.0,-.056,-.135,-.21,-.276,-.338,-.371,-.392][k]
        w=[.021,.021,.014,.017,.024,.024,.023,.021,.014,.008,.0003][k]
        delta=dst[j]-sum(dst[k*10:k*10+10],Vector())/10
        v.co=(x,w*delta.y/delta.length,.005*(k/10)**4+w*delta.z/delta.length)
    arc.shape_key_add(name='Straight • glint')
    bend=arc.shape_key_add(name='Arch • moonlit mobile')
    for v,q in zip(bend.data,dst):v.co=q
    for f,x in [(1499,0),(1503,.067),(1506,.32),(1509,.73),(1513,1)]:
        bend.value=x;bend.keyframe_insert('value',frame=f)
    flare=rod('Gleam',arc,(0,0,-.061),(0,0,.061),.016,n=20)
    for f,x in [(1500,1),(1504,.58),(1507,.00001)]:key(flare,ft(f),s=x)
    # One object switches between a wrist socket, inertial flight and the
    # shoulder linkage. The arc is never replaced with a second silhouette.
    # Weight transfers before the arm sweeps through. The head lags by
    # two frames. Recover to a forward lean as the camera overtakes her.
    grip=node('Palm • star',a.hand[-1],(0,0,-.078))
    guide=node('Mobile • catch',wing,center,(0,0,180))
    c=arc.constraints.new('COPY_LOCATION');c.target=grip
    c.influence=1;c.keyframe_insert('influence',frame=1473)
    c.influence=0;c.keyframe_insert('influence',frame=1474)
    for f,k,r in [(1422,.00001,71),(1430,.00001,91),(1437,.31,84),(1440,.44,72),
             (1443,.48,81),(1446,.52,76),(1449,.769,84),(1454,.78,84),
             (1462,.795,84),(1469,.787,82),(1471,.791,82),(1472,.73,122),(1473,.769,3)]:
        key(arc,ft(f),r=(0,r,0),s=k)
    for f,w in [(1483,.00001),(1495,.00001),(1502,1)]:
        key(b.root,ft(f),p=(-4,0,0),s=w)
    # Release. The body stays behind while the lens races past the glint.
    sc=stage.scene
    sc.frame_set(1473);start=grip.matrix_world.translation.copy()
    sc.frame_set(1505);dest=guide.matrix_world.copy()
    end=dest.translation
    key(arc,ft(1473),p=start)
    for f,x,z,rot in [(1474,start.x-.415,start.z+.045,10),(1476,start.x-1.37,start.z+.033,1),(1479,-2.74,1.64,0),(1482,-4.008,1.54,0),(1487,-4.593,1.483,0),(1494,-4.734,1.432,0),(1499,-4.79,1.421,0),(1505,end.x,end.z,0)]:
        q=tuple(map(degrees,dest.to_euler())) if f==1505 else (0,rot,0)
        key(arc,ft(f),p=(x,end.y,z),r=q,s=1)
    lock=arc.constraints.new('COPY_TRANSFORMS');lock.target=guide
    lock.influence=0;lock.keyframe_insert('influence',frame=1504)
    lock.influence=1;lock.keyframe_insert('influence',frame=1505)
    for f,x,z,h in [(1450,-.23,1.624,1.162),(1462,-.281,1.628,1.114),
            (1470,-.292,1.629,1.081),(1471,-.294,1.641,1.086),
            (1473,-.229,1.645,1.111),(1474,-.322,1.677,1.106),
            (1475,-.433,1.708,1.143),(1476,-.492,1.688,1.17),
            (1477,-.589,1.657,1.173),(1478,-.794,1.648,1.17),
            (1479,-.961,1.673,1.15),(1480,-1.08,1.667,1.111)]:
        cam(ft(f),x,z,h)
    stage.pivot.location=(-1.123,0,1.646)
    stage.pivot.keyframe_insert('location',frame=1480.5)
    # Follow the tip, ease back across the first growing pendant, then
    # release the focus toward the shoulder. Horizontal offsets are composed
    # in camera widths. No frame from the reference enters the dependency graph.
    for f,u,h,v in [(1481,-.241,1.298,.521),(1482,-.098,1.328,.51),(1484,.064,1.25,.52),(1487,.19,1.186,.51),(1490,.26,1.17,.51),(1494,.344,.982,.495),(1497,.439,.744,.5),(1500,.399,.563,.508),(1502,.492,.394,.502),(1504,.569,.303,.512),(1506,.454,.285,.528),(1508,.201,.278,.544),(1510,.062,.319,.573),(1512,.014,.386,.586),(1514,-.008,.453,.578),(1516,-.015,.569,.566),(1518,-.042,.694,.595)]:
        sc.frame_set(f)
        pt=arc.matrix_world@Vector((-.392,0,.005-.005*bend.value))
        cam(ft(f),pt.x+(.5-u)*h*4/3,pt.z+(v-.5)*h,h)
    for f,x,z,h in [(1520,-.636,1.603,.809),(1523,-.472,1.629,.929),(1527,-.301,1.618,1.063)]:
        cam(ft(f),x-4,z,h)
    fx(49.32,1.7);fx(49.48,.2);fx(50.09,.08);fx(50.3,.28)
    for f,w in [(1482,1),(1486,.00001)]:key(a.root,ft(f),s=w)

def performance():
    from scarlet import maid,crystal
    takes=[(36.32,41,'Hospitality'),(41,44.12,'Porcelain'),(44.12,49.32,'Acceleration'),(49.32,50.295,'Shooting star'),(50.295,58,'Crystal smile')]
    if os.getenv('SCARLET_DRAFT'):
        takes=[(36.32,58,'Continuous rehearsal')]
    for start,end,name in takes:
        sc=shot(start,end,name,0)
        sc['long_take_start']=1091;sc['long_take_end']=1740
        shard=match_cup()
        a=maid()
        whirl(shard,a)
        b,arc=crystal()
        ray(a,b,arc)
        for f,n in [(1216,'Release'),(1264,'Impact'),(1318,'Unfurl'),(1325,'Pleats'),(1365,'Lower lens'),(1473,'Palm'),(1505,'Mobile')]:
            sc.timeline_markers.new(n,frame=f)
