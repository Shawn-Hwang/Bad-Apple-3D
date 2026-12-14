"""Two long auxiliary camera takes in the scarlet and white garden sets.
All rotations are degrees. Width refers to the horizontal gate in scene units.
"""
from studio import *

def dolly(f,*marks):
    """Monotonic Hermite track. A through move needn't stop at each mark."""
    if f<=marks[0][0]:return marks[0][1:]
    if f>=marks[-1][0]:return marks[-1][1:]
    i=next(i for i in range(len(marks)-1) if marks[i+1][0]>=f)
    a,b=marks[i:i+2]
    dt=b[0]-a[0];t=(f-a[0])/dt
    def tangent(j,k):
        if j==0 or j==len(marks)-1:return 0
        l,c,r=marks[j-1:j+2]
        d=(c[k]-l[k])/(c[0]-l[0]);e=(r[k]-c[k])/(r[0]-c[0])
        return 2*d*e/(d+e) if d*e>0 else 0
    return tuple(lerp(a[k],b[k],smooth(t))+dt*t*(1-t)*((1-t)*tangent(i,k)-t*tangent(i+1,k))
                 for k in range(1,len(a)))

room='Tea room'
bowl='Released porcelain'
chip='Porcelain • 1.4'
stage='Pirouette • centre of mass'
light='Starlight • bending spar'
wing='Flandre • Root'
near=['Youmu • Root','Phantom','Ray']
far='Far bank'
blossoms=['Petal • %03d'%i for i in range(212)]
hull='Fold • heel'

def tea(m,f):
    # The proscenium itself is vertical. Keep the flying cup and the
    # girl upright until the cup takes off, then unwind into world space.
    mat=obj(m,room).matrix_world
    wrist=pos(m,'Wrist.R');cup=pos(m,bowl)
    if f<=1231:
        x,y,z,width,yaw,pitch=dolly(f,
            (1091,-.48,.18,1.44,.54,-13,9),
            (1099,-.27,.04,1.49,1.17,2,34),
            (1107,-.12,-.29,1.50,2.08,21,21),
            (1131,0,0,1.07,3.28,55,17),
            (1164,0,-.06,1.12,3.32,-14,8),
            (1190,-.28,-.02,1.60,1.65,-6,18),
            (1215,-.32,0,1.55,1.22,-32,26),
            (1231,-.32,0,1.55,.48,-55,17))
        ctr=wrist.lerp(mat@Vector((x,y,z)),ease(f,1091,1105)).lerp(cup,ease(f,1204,1229))
        return look(m,room,mat.inverted_safe()@ctr,width,yaw,pitch,include='Porcelain • proscenium',local=True)
    shard=pos(m,chip)
    width,yaw,pitch=dolly(f,(1231,.48*8.264,-55,17),(1245,3.35,-71,31),
                          (1264,4.35,-86,40),(1284,7.64,-60,34),(1308,1.77,-41,24),
                          (1317,1.71,-37,24),(1326,3.28,-30,24))
    ctr=cup.lerp(shard,ease(f,1273,1307)).lerp(Vector((0,0,1.08)),ease(f,1318,1325))
    _,width=look(m,None,ctr,width,yaw,pitch,include=[chip,stage] if f>=1318 else bowl)
    rot=Euler((radians(90-pitch),0,radians(yaw))).to_quaternion()
    cam=(mat.to_quaternion()@rot).slerp(rot,ease(f,1231,1296)).to_matrix().to_4x4()
    cam.translation=ctr+cam.to_3x3()@Vector((0,0,max(20,width*2.8)))
    return cam.inverted_safe(),width

def turn(m,f):
    # Cross the pirouette at waist height and ride the spark to the next set.
    x,y,z,width,yaw,pitch=dolly(f,
        (1326,0,0,1.08,3.28,-30,24),(1369,0,0,1.06,3.17,27,10),
        (1418,-.22,0,1.5,2.27,-20,19),(1433,-.21,-.05,1.68,2.30,-29,17),(1453,.05,-.1,1.52,1.87,-31,12),
        (1472,-.15,-.16,1.53,2.38,19,25),(1487,-4.95,-.09,1.43,1.07,37,29),
        (1503,-4.86,-.04,1.42,1.28,14,20),(1539,-4,0,1.16,3.62,-31,14),
        (1580,-4,0,1.13,3.48,-56,24),(1611,-4,0,1.1,3.58,-15,35),
        (1668,-4,0,1.41,2.82,48,14),(1703,-4,0,1.44,2.54,17,7),
        (1740,-4,0,1.15,3.48,-39,24))
    ctr=Vector((x,y,z))
    if 1468<=f<=1518:
        fly=pos(m,light)-Vector((.27,0,0))
        ctr=ctr.lerp(fly,ease(f,1468,1476)*(1-ease(f,1494,1518)))
    return look(m,None,ctr,width,yaw,pitch,include=[chip,stage,light,wing])

def garden(m,f):
    # One orbit through the blocking of the garden, then a macro push
    # into the falling petal. Both dancers and the roots share coordinates.
    x,y,z,width,yaw,pitch=dolly(f,
        (1741,-.41,0,1.28,3.97,-36,23),(1778,0,0,1.27,3.99,-89,14),
        (1818,0,0,1.28,3.94,-161,26),(1841,0,0,1.44,4.34,-140,34),
        (1860,.25,1.55,1.90,8.37,-111,33),(1875,2.03,3.2,3.29,17.35,-73,29),
        (1888,2.47,3.78,4.13,21.27,-50,27),(1914,2.28,3.78,4.08,20.9,-15,23),
        (1931,-1.15,5.09,1.87,9.12,4,15),(1948,-3.19,6,1.09,3.43,16,18),(1985,-3.45,6,1.09,3.25,66,24),
        (2019,-3.45,6,1.25,3.05,24,31),(2058,-3.53,5.88,1.43,2.48,-83,13),
        (2086,-3.76,5.9,1.62,1.91,-114,17),(2106,-4.02,6,1.72,.82,-138,14),
        (2114,-4.67,6.26,1.74,.373,-144,21),(2125,-4.67,6.26,1.74,.16,-147,24))
    ctr=Vector((x,y,z)).lerp(pos(m,'Current'),ease(f,2088,2119))
    if f>=2101:width=lerp(width,obj(m,hull).matrix_world.to_scale().x*7.1,ease(f,2101,2115))
    if f<1841:parts=near
    elif f<=1954:parts=near+[far,'Sakura • roots']
    else:parts=[far]+(['Current'] if f>=2080 else [])
    return look(m,None,ctr,width,yaw,pitch,include=parts+blossoms,exclude='Reflected light')

def ferry(m,f):
    # Ride the actual animated fold to the river, before circling the boat.
    x,y,z,width,yaw,pitch=dolly(f,
        (2125,0,0,0,7.1,-147,24),(2137,0,0,0,7.79,-132,32),(2152,0,0,.37,6.44,-109,25),
        (2197,.10,0,.42,5.87,-58,21),(2215,.16,0,.36,5.82,-26,25),(2244,.64,0,.85,3.85,3,33),
        (2295,.82,0,.82,2.79,41,14),(2355,.58,0,.90,3.42,113,24))
    return look(m,hull,(x,y,z),width,yaw,pitch,include='Current')

def shot(m,f):
    if f<=1326:return tea(m,f)
    if f<1741:return turn(m,f)
    if f<=2125:return garden(m,f)
    return ferry(m,f)
