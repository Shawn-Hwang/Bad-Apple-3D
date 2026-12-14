"""A thrown curved panel opens sideways. Its two horns turn into sleeves.
The shot rotates around vertical Z. Y is the dancer's back and +Z is up."""
from stage import *
from overlap import smooth
import stage

def ft(f):return (f-1)/30

def pirouette(turn,a):
    for f,spin in [(1317,-150),(1321,-70),(1325,5),(1330,95),(1335,181),
        (1340,271),(1345,361),(1350,450),(1355,542),(1360,635),(1364,708),
        (1367,753),(1370,784),(1374,797),(1379,796),(1387,788),(1396,752),
        (1401,731),(1406,720)]:
        key(turn,ft(f),r=(0,0,spin))
    # The pivot is initially inside the porcelain, in the chest. Hover over
    # the centre of the garment as it unfolds, then settle on the floor.
    for f,s in [(1320,.00002),(1322,.113),(1324,.422),(1326,.65),
                (1328,.801),(1331,.889),(1336,.966),(1342,1)]:
        key(a.root,ft(f),p=(0,0,1.48*(1-s)),s=s)

def unwind(piece,turn,a):
    sc=stage.scene
    # The actual corner vector is measured on the manufactured 3D piece.
    # Create an orthonormal local basis from this and the chord of the rim.
    data=piece.data.vertices
    nx=49;ny=25;count=nx*ny
    A=data[0].co;B=data[nx-1].co;C=data[count-1].co;D=data[count-nx].co
    chord=(C-A).normalized()
    normal=chord.cross(D-B).normalized()
    binormal=normal.cross(chord)
    basis=Matrix((chord,binormal,normal)).transposed().to_4x4()
    center=sum((v.co for v in data),Vector())/len(data)
    centre_inv=Matrix.Translation(-center)
    def orient(phi,roll,bias):
        return (Matrix.Rotation(radians(phi),4,'Z') @
                Matrix.Rotation(radians(roll),4,'X') @
                Matrix.Rotation(radians(bias),4,'Y') @
                basis.transposed() @ centre_inv)
    # Flight after the break. The centroid travels in three dimensions
    # with the lens passing underneath its arc. Bank and roll are independent.
    sc.frame_set(1265)
    e=piece.rotation_euler.copy()
    for f,x,y,z,spin,tumble,bank,size in [
        (1268,-.497,-3.19,2.33,27,13,-12,1.),
        (1272,-.77,-2.914,2.41,83,53,-11,.97),
        (1276,-1.117,-2.404,2.536,151,82,-18,.97),
        (1280,-1.497,-1.897,2.616,217,139,-24,.955),
        (1284,-1.843,-1.416,2.652,308,183,-24,.928),
        (1288,-2.054,-.914,2.667,371,237,-33,.896),
        (1292,-2.113,-.482,2.636,457,282,-36,.856),
        (1296,-2.005,-.136,2.547,539,333,-34,.844),
        (1300,-1.775,.177,2.36,619,370,-36,.829),
        (1303,-1.548,.333,2.17,684,409,-33,.799),
        (1306,-1.291,.318,1.996,746,436,-29,.749),
        (1310,-.967,.349,1.783,829,474,-36,.742),
        (1314,-.682,.293,1.626,893,504,-39,.735),
        (1318,-.365,.212,1.53,955,538,-24,.768),
        (1321,-.142,.113,1.48,1021,539,-13,.79),
        (1323,-.018,.032,1.48,1053,540,-4,.807),
        (1324,0.,0.,1.48,1066,540,0,.816)]:
        sc.frame_set(f)
        world=Matrix.Translation((x,y,z))@Matrix.Scale(size,4)@orient(spin,tumble,bank)
        local=piece.parent.matrix_world.inverted()@world
        e=local.to_euler('XYZ',e)
        key(piece,ft(f),p=local.translation,r=tuple(map(degrees,e)),s=size)
    # From the last quarter revolution the ceramic shares its axis with
    # the dancer. There is no second piece and no independent scale gate.
    sc.frame_set(1324)
    base=piece.matrix_world.copy()
    wheel=turn.matrix_world.copy()
    grip=piece.constraints.new('CHILD_OF')
    grip.name='Ceramic • shared spin axis'
    grip.target=turn;grip.inverse_matrix=wheel.inverted()
    grip.influence=0;grip.keyframe_insert('influence',frame=1323)
    grip.influence=1;grip.keyframe_insert('influence',frame=1324)
    grip.id_data.animation_data.action.fcurves.find(grip.path_from_id('influence')).keyframe_points[0].interpolation='CONSTANT'
    relative=base.inverted()@wheel
    basis=piece.shape_key_add(name='Curved porcelain')
    previous=basis
    for name,stage_index,keys in [
       ('Two corners • young sleeves',0,[(1318,0),(1321,.29),(1323,.736),(1324,1)]),
       ('Spread • cuffs at wrist',1,[(1324,0),(1326,.58),(1328,1)]),
       ('Gather • elbows',2,[(1328,0),(1330,.51),(1332,1)]),
       ('Drape • beneath pleats',3,[(1332,0),(1335,.38),(1339,1)])]:
        shape=piece.shape_key_add(name=name)
        shape.relative_key=previous
        previous=shape
        for j,pt in enumerate(shape.data):
            u=j%nx/(nx-1);v=(j//nx)%ny/(ny-1)
            side=1 if j<count else -1
            s=u+v-1
            r=(u-v)/max(.00001,1-abs(s))
            left=1 if s>0 else -1
            if stage_index<3:
                s1=abs(s)
                t=.74*s1+.26*s1*s1
                w=(1-smooth(max(0,(t-.045)/.563)))**.755
                wing=(.68,.792,.424)[stage_index]
                x=s*(.836+.164*s*s)*wing
                if not stage_index:x*=1.075 if s>0 else .898
                # A cupped oval at the centre, and a stepped lip along
                # the two sleeves, tapering to the original corner vertices.
                outside=(.075,.066,.036)[stage_index]
                if stage_index==0 and s<0:outside*=1.34
                arc=(.289,.302,.23)[stage_index]
                cuff=1+.38*exp(-((t-.894)/.078)**2)
                radius=(w*arc+(1-w)*outside*cuff)*sqrt(max(0,1-t**7))
                y=abs(x)*(.158 if stage_index else .041)+r*radius
                z=1.457+(.051+.045*t)*(stage_index>0)-(.105 if stage_index==2 else 0)
                z+=side*(.88*radius*sqrt(max(0,1-r*r))+.003)
                z-=.14*w*(stage_index>0)
            else:
                h=v
                az=tau*u+.415
                rad=(.287-.144*h)*(1+.026*cos(9*az))-.01*(j//count)
                x,y=rad*cos(az),.934*rad*sin(az)
                z=.603+.421*h+.012*cos(9*az)
            pt.co=relative@Vector((x,y,z))
        for f,val in keys:
            shape.value=val
            shape.keyframe_insert('value',frame=f)
    sc.frame_set(1340)
    mount=node('Underskirt • ceramic seam',a.skirt)
    mount.matrix_basis=a.skirt.matrix_world.inverted()@piece.matrix_world
    fasten=piece.constraints.new('COPY_TRANSFORMS');fasten.target=mount
    fasten.name='Under the apron'
    fasten.influence=0;fasten.keyframe_insert('influence',frame=1339)
    fasten.influence=1;fasten.keyframe_insert('influence',frame=1340)

def splinters(j,obj,center):
    # Differing restitution and lift produce a shallow fan of fragments.
    # The handles and foot rebound less than the light pieces at the rim.
    drifts=[
        (.63,.47,.21,-14,-43,-61),(.18,.68,.62,46,68,18),
        (-.54,.34,.65,45,37,62),(-.36,-.61,.62,-38,-52,50),
        (.03,-.67,.42,17,48,55),(.81,-.22,.49,-44,24,-55),
        (.86,.76,.87,39,33,-61),(.56,.75,.99,68,29,3),
        (-.82,.64,.84,-51,-41,-12),(-.79,-.63,.41,62,-47,8),
        None,(.69,-.34,.47,47,28,-16)]
    x,y,z,rx,ry,rz=drifts[j]
    for f in [1269,1274,1281,1291,1304,1317]:
        dt=(f-1265)/30.
        vel=(1-exp(-3.2*dt))
        p=center+Vector((x*vel,y*vel,z*vel-.716*dt*dt))
        e=Vector((rx,ry,rz))*(1-exp(-2.64*dt))
        key(obj,ft(f),p=p,r=e)
    # Clear the empty hemisphere behind the lens after all the fragments
    # are below the stage. Otherwise they cross the descending camera.
    key(obj,ft(1318),s=1)
    key(obj,ft(1327),s=.000001)
