"""A four-beat turn, a leading elbow and a circular follow-through.
The dance is posed in body-length units with the real arm segments intact.
Landmarks are three-dimensional bearings; all rotations remain editable."""
from stage import *
from overlap import sample_pose,smooth

def ft(f):return (f-1)/30

def interpolate(rows,x):
    """Shape preserving Hermite interpolation with zero tangent at accents."""
    if x<=rows[0][0]:return rows[0][1:]
    if x>=rows[-1][0]:return rows[-1][1:]
    j=next(k for k in range(len(rows)-1) if x<=rows[k+1][0])
    def slope(index,i):
        if index==0 or index==len(rows)-1:return 0
        p,q,r=rows[index-1:index+2]
        d=(q[i]-p[i])/(q[0]-p[0])
        e=(r[i]-q[i])/(r[0]-q[0])
        return 2*d*e/(d+e) if d*e>0 else 0
    a,b=rows[j:j+2]
    length=b[0]-a[0]
    u=(x-a[0])/length
    return tuple(A+(B-A)*u*u*(3-2*u)+u*(1-u)*length*((1-u)*slope(j,i)-u*slope(j+1,i))
                 for i,(A,B) in enumerate(zip(a,b)) if i)

# Two angles for each of upper arm, forearm and palm. The last value is
# pronation. Bearings are continuous through the crossing of the torso.
RIGHT=[
    (1365,81,-66,84,-63,84,-64,5),
    (1368,53,-32,47,-29,42,-42,12),
    (1372,22,-14,24,-12,26,-13,24),
    (1378,17,21,57,44,36,61,9),
    (1383,18,41,72,57,54,49,2),
    (1386,21,0,85,62,83,46,4),
    (1388,48,-17,116,56,107,66,-8),
    (1390,81,-35,110,58,90,55,-11),
    (1393,88,-52,94,68,92,68,-10),
    (1396,79,-64,105,56,91,45,1),
    (1400,70,-68,128,42,105,24,1),
    (1403,53,-41,127,-7,106,-48,0),
    (1405,53,-41,108,-48,79,-52,-8),
    (1408,72,-38,101,-58,102,-62,-9),
    (1412,92,-55,108,-78,105,-94,-15),
    (1416,104,-74,118,-95,123,-97,-18),
    (1419,116,-65,126,-84,171,-15,-11),
    (1422,117,-68,129,-85,148,43,-5),
    (1429,116,-72,128,-91,139,43,-6),
    (1432,113,-68,139,-89,158,-92,0),
    (1436,57,-38,142,-45,153,-49,1),
    (1438,30,1,141,-8,145,-10,0),
    (1440,38,19,136,12,132,4,0),
    (1443,29,49,112,37,118,22,8),
    (1446,63,58,123,77,135,69,12),
    (1449,82,65,147,88,168,76,15),
    (1454,84,64,145,86,161,78,14),
    (1462,83,66,144,84,165,79,13),
    (1469,85,65,143,86,155,80,9),
    (1471,83,65,145,80,160,83,8),
    (1471.5,67,0,142,66,143,60,12),
    (1472,69,-48,131,77,133,65,9),
    (1472.5,81,-56,123,18,105,16,5),
    (1473,96,-76,96,-72,100,-71,1),
    (1473.5,100,-125,104,-111,105,-112,-5),
    (1474,94,-176,107,-163,95,-166,-2),
    (1475,71,-177,89,-181,84,-186,-7),
    (1476,111,-198,121,-203,111,-204,-2),
    (1477,116,-226,115,-232,107,-235,-2),
    (1479,103,-257,110,-246,97,-254,4),
    (1482,86,-274,101,-265,96,-260,5)]
LEFT=[
    (1365,83,98,86,93,84,95,11),
    (1368,78,132,76,138,85,134,12),
    (1371,74,162,67,153,58,153,25),
    (1374,28,153,51,127,14,127,35),
    (1378,22,154,41,117,14,106,17),
    (1384,15,95,35,32,18,21,9),
    (1387,41,100,53,11,43,12,15),
    (1391,43,72,50,-34,34,-44,21),
    (1395,17,68,70,-51,83,-61,26),
    (1399,18,5,82,-72,107,-75,54),
    (1402,33,-24,97,-73,105,-84,71),
    (1406,38,-56,105,-49,79,-52,65),
    (1410,49,-77,138,26,113,11,34),
    (1415,64,-94,153,14,149,11,12),
    (1423,66,-92,151,19,142,22,11),
    (1430,64,-88,149,16,138,21,12),
    (1435,39,-66,147,-34,138,-47,12),
    (1438,34,-21,93,-48,98,-55,12),
    (1440,31,-16,81,-43,87,-62,17),
    (1446,18,78,77,-31,60,-44,12),
    (1452,14,66,83,-13,65,-37,14),
    (1464,14,62,91,-12,73,-31,13),
    (1470,17,61,91,-4,72,-34,15),
    (1472,26,68,68,22,58,19,21),
    (1473,38,85,89,26,117,-23,25),
    (1474,41,75,65,17,33,-14,27),
    (1476,21,94,26,33,32,8,22),
    (1480,12,107,27,99,22,111,23)]
TORSO=[
    # stage azimuth, forward hinge, bank, head turn relative to chest, nod
    (1367,33,-3,-1,-34,1),(1371,57,-4,-2,-51,1),
    (1375,64,-4,-3,-58,2),(1380,62,-5,-4,-61,3),
    (1384,52,-4,-2,-50,1),(1388,31,-1,0,-32,-1),
    (1392,8,0,2,-11,-1),(1396,-16,0,2,15,-1),
    (1401,-48,-3,3,35,-3),(1407,-73,-6,-1,41,-5),
    (1415,-76,-8,-4,23,-5),(1426,-75,-9,-4,10,-9),
    (1433,-68,-6,-2,9,-4),(1437,-31,0,2,-18,3),
    (1440,-2,3,5,-49,5),(1445,21,2,3,-72,3),
    (1451,33,-2,-1,-91,2),(1461,36,-2,-2,-95,1),
    (1469,39,-3,-3,-96,0),(1471,32,0,-1,-86,0),
    (1472,7,11,-2,-59,2),(1473,-43,16,0,-21,4),
    (1474,-93,24,1,17,5),(1475,-124,28,3,36,-2),
    (1476,-136,29,4,49,-4),(1478,-151,27,3,62,0),(1481,-154,24,1,63,-2)]

def dance(a,turn):
    from gesture import hand_details
    first=1364
    # Preserve the first dance phrase. Orient shoulder girdle and tilt the
    # head on the second phrase without spinning the neck through a half-turn.
    def orient(elev,yaw,roll):
        return Matrix.Rotation(radians(yaw),3,'Z')@Matrix.Rotation(-radians(elev),3,'X')@Matrix.Rotation(radians(roll),3,'Z')
    def insert(o,mat,f):
        o.rotation_euler=mat.to_euler('XYZ',o.rotation_euler)
        o.keyframe_insert('rotation_euler',frame=f)
    def lerp(m,n,t):
        return m.to_quaternion().slerp(n.to_quaternion(),t).to_matrix()
    def read(o,f):return sample_pose(o,f).to_matrix()
    # A compact table of dance markers is baked at the same half-frame
    # interval as the final rendering. The skeleton never changes length.
    # A small forward slide of the shoulder girdle clears the puff from
    # the scarf during the cross-body reach.
    for f,s in [(1360,0),(1388,0),(1396,.023),(1404,.008),(1414,0),
        (1439,.01),(1446,.061),(1463,.068),(1471,.062),(1473,.026),(1478,0)]:
        key(a.arm[-1],ft(f),p=(-.2,-s,.53))
    rest={}
    for i in (-1,1):
        rest[i]=[read(o,first) for o in (a.arm[i],a.elbow[i],a.hand[i])]
    for f0 in range(2*first,2*1482+1):
        f=f0/2
        if f>=1367:
            yaw,bend,bank,target,nod=interpolate(TORSO,f)
            rot=sample_pose(turn,f).z
            key(a.root,ft(f),r=(0,0,720+yaw-degrees(rot))) if f==int(f) else None
            for o,r in [(a.root,(0,0,720+yaw-degrees(rot))),(a.body,(bend,bank,0)),(a.head,(nod,-bank*.43,target))]:
                o.rotation_euler=ang(r)
                o.keyframe_insert('rotation_euler',frame=f)
        chest=read(turn,f)@read(a.root,f)@read(a.body,f)
        for i,table in ((1,LEFT),(-1,RIGHT)):
            e1,y1,e2,y2,e3,y3,tw=interpolate(table,f)
            m1=orient(e1,y1,-i*3)
            m2=orient(e2,y2,-i*9)
            hand=orient(e3,y3,tw)
            stages=[chest.transposed()@m1,m1.transposed()@m2,m2.transposed()@hand]
            if i==1 and f>=1473.5:
                # Fold the free arm behind the hip in body space. It rides
                # with the turn and stays outside the bow and the petticoat.
                shoulder=orient(15,121,-3)
                lower=orient(24,132,-9)
                palm=orient(18,106,11)
                final=(shoulder,shoulder.transposed()@lower,lower.transposed()@palm)
                stages=[lerp(x,y,smooth((f-1473.5)/1.5)) for x,y in zip(stages,final)]
            for j,o in enumerate((a.arm[i],a.elbow[i],a.hand[i])):
                insert(o,lerp(rest[i][j],stages[j],smooth((f-first)/3)),f)
    for i in (-1,1):
        curls=hand_details(a,i)
        events=([(1360,.02),(1370,.15),(1380,.65),(1391,.66),(1398,.34),
                (1406,.20),(1416,.025),(1419,.31),(1422,.65),(1426,.823),
                (1433,.87),(1448,.854),(1468,.86),(1472,.88),(1473,.36),
                (1474,.03),(1477,.14)] if i<0 else [
                (1360,.02),(1372,.20),(1385,.69),(1394,.25),(1400,.04),
                (1408,.14),(1416,.27),(1430,.51),(1446,.61),(1460,.68),(1473,.49)])
        for f,g in events:
            for j,v in enumerate(curls):
                v.value=g*(.19 if not j else 1)
                v.keyframe_insert('value',frame=f)
                if f<1368:continue
                curl=(37*g if j else 18*g)
                fan=(-34+21*g if not j else (j-2.5)*6.1*(1-g))
                key(a.finger[i][j],ft(f),r=(fan,i*curl,0))
    for f,q in [(1358,1.16),(1367,1.124),(1373,1.082),(1410,1.052),(1450,1.026)]:
        for i in (-1,1):key(a.hand[i],ft(f),s=q)
    for f,x,z,h in [(1371,-.009,1.447,1.682),(1374,0,1.489,1.762),
           (1378,.023,1.573,1.839),(1384,.027,1.604,1.793),(1392,-.014,1.589,1.775),
           (1401,-.026,1.565,1.742),(1410,-.082,1.544,1.704),(1424,-.109,1.552,1.67),
           (1432,-.092,1.54,1.705),(1437,-.06,1.547,1.629),(1443,-.114,1.612,1.383),
           (1448,-.215,1.624,1.177)]:
        cam(ft(f),x,z,h,pitch=6 if f==1371 else 0)

