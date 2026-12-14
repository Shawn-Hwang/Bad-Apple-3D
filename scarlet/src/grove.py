"""One world, one continuous move across frames 1741–2355.
The four editorial handles are copies with identical geometry, animation and
camera motion. Set the playback range on any one of them to see the entire arc.
"""
import stage
from stage import *
from cast import actor,bow,flounce
from nape import bob

YOU = (0,0,0)
YUY = (-3.45,6.,0)
TREE = (8.60,5.55,0)
FAN_HEADING = -125.5
YUKI = '01   Youmu'
HANA = '02   Yuyuko'
WOOD = '03   Saigyou Ayakashi'
AIR = '04   Wind and light'


def angles(o,*poses):
    for t,x,y,z in poses:
        key(o,t,r=(x,y,z))


def performance():
    # Each interval is a different edit range through one camera move.
    for a,b,name in ((1741,1883,'Half phantom'), (1884,1916,'Saigyou Ayakashi'),(1917,2125,'Ghost of spring'),(2126,2355,'Crossing')):
        scene=shot((a-1)/30,b/30,name,0)
        scene['long_take_start']=1741
        scene['long_take_end']=2355
        scene['unit']='metres'
        scene['camera_notes']='Dolly • aim for orbit, Lens for lateral / radial track and focal length. Extend 1741-2355.'
        photography(scene)
        # Organise the physical locations and effects for scene editing.
        for label,fn in ((YUKI,dancer),(HANA,ghost),(WOOD,sakura),(AIR,squall)):
            coll=bpy.data.collections.new(label)
            scene.collection.children.link(coll)
            old=set(scene.collection.objects)
            fn()
            for item in list(scene.collection.objects):
                if item not in old:
                    coll.objects.link(item)
                    scene.collection.objects.unlink(item)
        scene.timeline_markers.new('Blossom into boat',frame=2125)
        scene.timeline_markers.new('Bow crosses the optical axis',frame=2173)
        scene.timeline_markers.new('Half light',frame=2347)
        scene.timeline_markers.new('First light',frame=1741)
        scene.timeline_markers.new('Clear the canopy',frame=1884)
        scene.timeline_markers.new('Two figures in the grove',frame=1898)
        scene.timeline_markers.new('Far bank',frame=1917)


def photography(s):
    camera=s.camera
    pivot=stage.pivot
    lens=camera.data
    lens.type='PERSP'
    lens.sensor_fit='HORIZONTAL'
    lens.sensor_width=36
    lens.name='Grove • 36 mm gate'
    lens.clip_start=.01
    lens.clip_end=180
    # time, truck, target height, field height, distance, base azimuth,
    # elevation of film axis, fraction of travel from one dancer to the other
    track=[
      (58,-1.31,1.495,.46,3.9,0,0,0),
      (58.28,-1.204,1.483,.68,3.8,0,0,0),
      (58.6,-1.068,1.604,1.21,3.62,0,0,0),
      (58.95,-.754,1.633,1.751,3.117,1,-2,0),
      (59.35,-.438,1.702,1.961,3.236,0,-2,0),
      (59.78,-.153,1.507,2.116,3.213,0,-1,0),
      (60.3,.073,1.349,2.154,3.12,0,0,0),
      (60.82,.099,1.281,2.137,3.06,0,0,0),
      (61.43,.058,1.283,2.098,3.04,0,0,0),
      (62,.038,1.251,1.78,2.576,0,0,0),
      (62.49,.025,1.268,1.624,1.833,0,0,0),
      (62.564,.026,1.269,1.628,1.849,0,0,0),
      (62.70,.033,1.661,1.949,4.19,-35,1,0),
      (62.80,-.616,2.611,2.833,7.66,-56,4,0),
      (62.90,-1.608,3.087,3.89,11.12,-61,5,0),
      (63.00,-1.94,3.425,5.115,14.6,-63,6,0),
      (63.14,-1.25,3.61,6.38,17.9,-67,6,.32),
      (63.25,-.13,3.516,6.426,18.9,-71.3,6,.5),
      (63.39,-.04,3.45,6.064,17.87,-76.8,6,.59),
      (63.53,.534,3.286,5.126,14.83,-85.6,5,.72),
      (63.635,.735,2.79,2.933,9.71,-98,4.6,.84),
      (63.736,.536,2.022,1.591,5.69,-114,2.4,1),
      (63.855,.246,1.661,1.023,3.322,FAN_HEADING,0,1)]
    for t,x,z,h in [(64.22,.267,1.621,1.016),(64.62,.266,1.61,.985),(65.10,.303,1.619,1.009),(65.58,.314,1.613,1.011),(66.08,.335,1.61,.976),(66.41,.297,1.61,.994),(66.8,.31,1.618,1.017),(67.26,.238,1.614,.972),(67.78,.387,1.61,.994),(68.41,.228,1.601,.985),(69,.262,1.597,.983),(69.50,.316,1.67,.927),(69.94,.4,1.734,.801),(70.38,.482,1.765,.589),(70.55,.522,1.743,.481),(70.80,.504,1.738,.43)]:
        # Close the viewing cone after the handoff to leave both banks
        # out of frame during the solo. Match the framing at subject depth.
        distance=4.84-1.53*max(0,min(1,t-69.1))
        # Keep her cheek and the blossom in the left two-thirds.
        x+=.065*min(1,max(0,(t-67.01)*1.37))*min(1,max(0,(69.95-t)*1.25))
        track.append((t,x,z+.031*min(1,max(0,69.80-t)),h,distance,FAN_HEADING,0,1))
    for t,x,z,h,d,yaw,up,travel in track:
        key(pivot,t,p=(YUY[0]*travel,YUY[1]*travel,z),r=(up,0,yaw))
        key(camera,t,p=(x,-d,0),r=(90,0,0))
        lens.lens=27*d/h
        lens.keyframe_insert('lens',frame=frame(t))
    for t,b,g in [(58,.72,.19),(58.9,.46,.27),(59.79,.32,.15),(60.7,.32,.19),(61.18,.79,.24),(61.7,.36,.12),(62.65,.24,.06),(62.82,.88,.1),(63,.33,.044),(63.49,.31,.031),(63.68,.96,.073),(63.75,.83,.058),(63.88,.35,.04),(64.35,.18,.023),(70.42,.18,.014),(70.8,.56,.044)]:
        fx(t,b,g)


class Growth:
    """Lightweight indexed branch mesh, grown as tapering sweeps in space."""
    def __init__(self):
        self.v=[]
        self.f=[]

    def sweep(self,pts,radii,n=6):
        base=len(self.v)
        pts=list(map(Vector,pts))
        for i,(p,r) in enumerate(zip(pts,radii)):
            axis=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
            if i==0:u=axis.orthogonal().normalized()
            v=axis.cross(u).normalized()
            u=v.cross(axis).normalized()
            start=len(self.v)
            for j in range(n):
                a=tau*j/n
                self.v.append(tuple(p+u*(r*cos(a))+v*(r*sin(a))))
                if i:
                    k=start+j; l=start+(j+1)%n
                    self.f.append((k-n,l-n,l,k))
        self.f.extend([tuple(reversed(range(base,base+n))),tuple(range(start,start+n))])

    def blossoms(self,p,rx,ry,rz,t):
        # Uneven, overlapping spherical heads, never cards or flat discs.
        start=len(self.v)
        n=14
        m=9
        for i in range(m+1):
            b=(i/m-.5)*pi
            c=cos(b)
            for j in range(n):
                a=tau*j/n
                r=1+.071*sin(4*a+3*b+t)+.066*cos(7*b-t)-.045*cos(5*a-6*b+t)
                self.v.append((p[0]+rx*c*cos(a)*r,p[1]+ry*c*sin(a)*r,p[2]+rz*sin(b)*(1+(r-1)*c)))
                if i:
                    k=start+i*n+j
                    l=start+i*n+(j+1)%n
                    self.f.append((k-n,l-n,l,k))


def sakura():
    # The flowering crown grows north, the exposed limbs south.
    tree=node('Sakura • roots',p=TREE,r=(0,0,-95),s=(1.072,1.055,.952))
    old=Growth()
    old.sweep([(0,.11,-.155),(.038,.071,.3),(.022,.05,1.24),(.228,-.102,2.04),(.295,-.112,2.81),(.07,-.01,3.45),(-.49,.03,4.35),(-.863,.246,5.08),(-.93,.416,5.67),(-.877,.363,6.35),(-1.415,.25,7.16),(-1.56,.05,7.51)],[.632,.501,.42,.375,.329,.328,.32,.279,.253,.18,.081,.045],22)
    r=random.Random(128)
    for i in range(9):
        a=i*tau/9
        old.sweep([(0,.05,.64),(.31*cos(a),.36*sin(a),.419),(.503*cos(a),.507*sin(a),.144),(.649*cos(a+.14),.656*sin(a+.14),-.12)],[.28,.215,.113,.025],n=9)
    mesh('Trunk and knees',tree,old.v,old.f)

    def twig(g,p,direction,levels,rad):
        p=Vector(p)
        v=Vector(direction)
        k=v.length
        end=p+v
        bending=Vector([r.uniform(-.145,.145) for j in range(3)])*k
        mid=p+v*.54+bending
        g.sweep([p,p+v*.23+bending*.79,mid,p+.777*v-bending*.19,end],[rad,rad*.89,rad*.696,rad*.524,rad*(.467 if levels else .028)],n=(8 if levels>2 else 5))
        if levels:
            a=v.normalized()
            # A tapering main line and lateral, with a third bud on older wood.
            for j in range(2+(levels>=2 and r.random()<.37)):
                q=Vector([r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.915,1.21)])
                tangent=(a+q*(.371 if j==0 else 1.093)).normalized()
                twig(g,end if not j else mid,tangent*k*r.uniform(.536,.729),levels-1,rad*(.597 if j==0 else .51))

    # Mature limbs, each resuming growth with an independent spatial fan.
    scaffold=[
        [(.17,0,1.578),(.66,-.04,2.07),(1.44,-.17,2.39),(2.26,-.39,2.96),(3.2,-.44,3.59),(4.192,.36,3.916)],
        [(.26,-.11,2.197),(.78,-.21,2.71),(1.48,.253,3.17),(2.59,.557,3.43),(3.25,1.05,3.65)],
        [(.22,-.084,2.724),(.833,-.446,3.58),(1.456,-1.371,3.931),(2.148,-1.51,4.17),(2.932,-1.687,4.787)],
        [(-.235,.06,3.745),(.297,.6,4.564),(.913,.877,4.991),(1.693,1.074,5.27),(2.643,1.639,5.986)],
        [(-.617,.095,4.59),(-.26,-.479,4.82),(.249,-.616,5.28),(.973,-.894,5.97),(1.412,-.917,6.51)],
        [(-.87,.246,5.16),(-.734,.196,5.94),(-.146,-.02,6.57),(.392,.384,7.12)],
        [(.221,-.104,2.061),(-.833,.46,2.625),(-2.44,.231,3.12),(-4.512,.02,3.518)],
        [(-.22,.091,3.827),(-1.656,.048,4.326),(-3.294,-.08,5.35)],
        [(-.812,.21,5.19),(-1.731,.126,5.73),(-2.144,-.603,6.42)]]
    for j,points in enumerate(scaffold):
        g=Growth()
        g.sweep(points,[.177*(1-i/len(points))**1.405 for i in range(len(points))],n=13)
        if j<6:
            for i,(u,v) in enumerate(zip(points,points[1:])):
                for f in (.34,.872):
                    p=Vector(u).lerp(Vector(v),f)
                    direction=Vector(v)-Vector(u)
                    offset=Vector((r.uniform(-.47,.813),r.uniform(-.78,.74),r.uniform(-.03,1.114)))
                    v0=(direction*.77+offset).normalized()*r.uniform(.56,.868)
                    twig(g,p,v0,3 if f>.8 else 2,.069 if i<2 else .047)
            twig(g,points[-1],Vector((.58,r.uniform(-.43,.45),.39)),4,.037)
        mesh('Limb • %02d'%(j+1),tree,g.v,g.f)

    # Bloom heads attached to the lower/inner lateral trees, with finer clumps
    # around the perimeter and high relief across the front of the crown.
    r=random.Random(9636)
    for j,(x,y,z,rx,ry,rz) in enumerate([
        (-2.87,.11,2.884,2.531,1.093,1.15),
        (-3.909,.207,3.488,1.948,1.29,1.34),
        (-3.416,-.327,4.456,1.976,1.113,1.395),
        (-2.471,.07,5.239,1.793,1.238,1.461),
        (-1.723,.009,6.334,1.33,1.199,1.405),
        (-1.489,-.114,7.411,1.15,.907,1.121),
        (-.992,-.11,3.108,.879,1.167,1.227),
        (-1.442,.24,4.504,1.063,.922,1.376),
        (-2.612,.826,3.626,1.25,.94,1.28)]):
        g=Growth()
        g.blossoms((x,y,z),rx,ry,rz,r.random()*tau)
        for k in range(41):
            a=2.398*k
            u=(k-20)/20.5
            c=sqrt(1-u*u)
            d=r.uniform(.8,1.036)
            p=(x+rx*cos(a)*c*d,y+ry*sin(a)*c*d,z+rz*u*d)
            size=r.uniform(.132,.408)
            g.blossoms(p,size,size*.88,size*1.08,a)
        mesh('Blossoms • %02d'%(j+1),tree,g.v,g.f)



def arc_mesh(parent,c=None):
    # This exact swept volume passes through both studios. A tangent
    # near x=-.57 fills the gate as the first character leaves the shot.
    return tube('Light arc',parent,[(-1.63,0,-.023),(-1.598,0,-.006),(-1.5,0,.008),
        (-1.1,0,.018),(-.69,0,.016),(-.33,0,.008),(-.123,0,0),(.217,0,-.01)],
        [.0001,.012,.018,.021,.022,.021,.02,.023],n=18,c=c)


def transition_arc():
    # In the grove the gesture begins 3.998 m from the entrance pupil.
    # Express the same visible span in the orthographic studio's metres.
    beam=node('Moonbeam')
    arc_mesh(beam,0)
    ratio=.217/(27*3.99792/228.913)
    for t,x,z,wide,height,r in [
        (56.77,24.0,1.492,1.15,1.782,-4),(56.87,3.11,1.492,1.15,1.782,-4),(57.02,1.697,1.455,1.15,2.041,-4),(57.066,1.375,1.455,1.15,2.042,-3.9),(57.10,1.118,1.451,1.15,2.031,-3.4),(57.16,.382,1.394,1.17,2.021,-2.9),
        (57.40,.096,1.394,1.13,1.398,-2.7),(57.64,0,1.391,.944,1.088,-2.1),
        (57.82,0,1.389,.649,.677,-2.24),(57.966,0,1.389,ratio,ratio,-2.38),
        (58,0,1.389,ratio,ratio,-2.38)]:
        px=-4+x+.56967*wide
        pz=1.401-.01602*ratio if t>=57.966 else z-.015*height-sin(radians(r))*.56967*wide
        key(beam,t,p=(px,-2,pz),r=(0,r,0),s=(wide,height,height))
    crossing_glints(True)


def crossing_glints(outgoing=False):
    # Both cameras see the two corners of the lit mantle slip away.
    # They pass below the lower edge during the initial pull back.
    rig=node('Reflections')
    c=0 if outgoing else None
    if outgoing:
        ratio=.217/(27*3.73/228.913)
        rig.location=(-4+1.31*ratio,-1.69,1.401-1.495*ratio)
        rig.scale=(ratio,)*3
    for side in (-1,1):
        glint=node('Passing flare',rig)
        tube('Veil',glint,[(0,0,-.12),(.021*side,0,0),(.013*side,0,.051)],[.036,.016,.0001],c)
        jewel=node('Crystal glint',rig)
        lathe('Spark',jewel,[(-.012,.001,.001),(-.001,.012,.007),(.016,.006,.004),(.021,.001,.001)],c,n=5)
        for f,x,z,x1,z1,w in [
            (1734,.269,1.33,.213,1.677,.001),(1737,.258,1.311,.224,1.697,.41),
            (1739,.219,1.292,.234,1.702,.948),
            (1740,.213,1.283,.239,1.706,1),(1741,.219,1.28,.248,1.711,1),
            (1744,.345,1.103,.367,1.841,.21),(1748,.5,.855,.611,2.063,.001),
            (1756,.829,.321,.773,2.42,.001)]:
            t=(f-1)/30
            key(glint,t,p=(-1.31+.004*(f-1741)+x*side,-.17,z),s=w)
            key(jewel,t,p=(-1.31+x1*side,-.17,z1),r=(0,24*side,6),s=w)


def dancer():
    from scarlet import close,handpose,bind
    a=actor('Youmu',hair=.313,skirt=.464,hat='none')
    a.skirt.scale=(1.113,1.152,.981)
    plume=bow(a.head,None,(-.119,-.123,.15),.565,(0,-45,77),True)
    angles(plume,(58,0,-49,76),(60,1,-39,84),(60.51,8,-27,12),(61.39,-4,-35,19),(62.4,7,-62,104))
    for lock in a.hair.children:
        lock.scale.x*=.913
        lock.scale.y*=.869
    a.root.location=YOU
    crossing_glints()
    # Straight trails at the waist.
    for i in (-1,1):
        tail=node('Orbit',a.body,(.15*i,-.002,.047),r=(0,i*21,0))
        angles(tail,(58,0,i*17,85),(59.5,0,i*19,107),(60.35,0,i*16,149),(60.72,0,i*14,203),(61.44,0,i*19,248),(62.75,0,i*20,255),(63.12,0,i*18,148),(63.63,0,i*15,143))
        if i==-1:
            cradle=tail
            for f,x,y,z in [(1741,-.136,-.002,.042),(1811,-.145,0,.043),(1828,-.041,.089,.037),(1843,.21,.149,.182),(1853,.193,.125,.101),(1867,.158,.069,-.121),(1878,.165,.054,-.131),(1888,-.145,.003,.037)]:
                key(cradle,(f-1)/30,p=(x,y,z))
            tube('Orbit • lower ribbon',tail,[(-1.136,0,.035),(-1.126,0,.026),(-1.096,0,.011),(-.915,0,-.006),(-.696,0,-.009),(-.246,0,-.004),(0,0,0),(.431,0,.001)],[.006,.018,.027,.032,.035,.033,.032,.031])
            for f,sx in [(1741,.64),(1793,.668),(1821,.686),(1831,.497),(1846,.793),(1862,.879),(1884,.844),(1893,.643)]:
                key(tail,(f-1)/30,s=(sx,1,1))
        else:
            tube('Orbit • upper ribbon',tail,[(-.687,0,.013),(-.394,0,.01),(.117,0,0),(.599,0,.012),(.701,0,.025)],[.017,.02,.022,.024,.003])
            rod('Orbit',tail,(-.341,0,-.061),(-.341,0,.061),.011)
    # Circling phantom.
    spirit=node('Phantom')
    ball('Lantern',spirit,(0,0,0),(.179,.141,.181),n=24)
    tube('Wisp',spirit,[(0,0,0),(.131,0,-.041),(.23,0,-.087),(.29,0,-.165),(.436,0,-.254),(.547,0,-.247),(.679,0,-.203)],[.166,.121,.081,.05,.036,.021,.001])
    for t,x,z,r in [(58.34,.63,2.39,-19),(58.91,.421,2.225,159),(59.14,.492,2.158,334),(59.45,.433,2.289,364),(59.91,.553,2.381,517),(60.48,1.079,2.149,553),(61.15,.927,2.287,424),(62,1.72,2.399,53),(62.67,1.526,2.317,-10),(63,.219,1.896,-222),(63.25,-.145,1.929,-231),(63.5,-.496,1.512,-243),(64,-.117,1.934,-345)]:
        travel=min(1,max(0,(t-62.61)/.387))
        key(spirit,t,p=(x,-.2+travel*.911,z),r=(0,r,-67*travel))
    angles(a.root,(58,0,0,-82),(59.11,0,0,-99),(59.77,0,0,-124),(60.12,0,0,-152),(60.49,0,0,-171),(60.84,0,0,-197),(61.26,0,0,-210),(61.78,0,0,-222),(62.72,0,0,-235),(63.09,0,0,-318),(63.81,0,0,-331))
    angles(a.body,(58,3,0,0),(59.19,3,-4,-13),(59.83,-3,2,-8),(60.14,-2,1,-21),(60.79,-2,-4,-13),(61,4,5,5),(61.36,-5,2,-22),(62.62,-3,0,-7),(63.04,0,0,7))
    angles(a.head,(58.8,-3,0,0),(59.41,-14,0,7),(60.01,-6,0,-36),(60.66,3,0,-32),(61.17,9,0,-8),(61.4,-8,0,-9),(62.73,-5,0,-3))
    angles(a.hair,(59.53,0,0,0),(60.45,4,-19,3),(60.73,-5,12,0),(61.46,2,-3,0),(62.33,-4,0,0),(62.98,6,7,-4),(63.46,-6,-5,2))
    angles(a.skirt,(58.82,1,6,0),(59.75,3,16,-29),(60.26,1,-16,47),(60.74,-4,18,32),(61.39,5,5,17),(62.42,9,0,14))
    for i in (-1,1):
        angles(a.leg[i],(58,3*i,-9*i,0),(59.65,8*i,-9*i,0),(60.26,5*i,-8*i,0),(60.76,1*i,-9*i,0),(61.15,5*i,-10*i,0),(61.53,8*i,-9*i,0),(62.73,8*i,-10*i,0),(63.17,6*i,-9*i,0))
        close(a,i,58,.88)
    for t,u,e,b in [(58,76,24,0),(58.71,84,28,1),(59.07,52,125,9),(59.5,58,123,7),(59.85,8,146,14),(60.17,-24,118,23),(60.4,-16,77,19),(60.66,13,18,43),(61.03,27,21,28),(61.14,67,22,16),(61.34,108,4,7),(61.46,107,1,6),(61.61,103,3,8),(62.2,41,29,4),(62.53,17,48,4),(62.76,10,55,4),(63,2,7,4),(63.44,-12,18,8),(63.89,-14,11,7)]:handpose(a,-1,t,u,e,0,0,b)
    for t,u,e,b in [(58,8,29,11),(60.05,-35,106,7),(60.8,23,16,24),(61.24,-32,122,27),(61.55,-15,61,17),(61.8,1,37,18),(62.47,-24,73,16)]:handpose(a,1,t,u,e,0,0,b)
    beam=node('Ray')
    pivot=node('Pivot',a.hand[-1],(0,0,-.079))
    bind(beam,pivot)
    arc_mesh(beam)
    rod('Ring',beam,(-.127,0,-.079),(-.127,0,.079),.016)
    angles(beam,(58,0,-2.38,0),(58.29,0,-1.19,-13),(58.72,0,-.48,-27),(59.33,0,0,-44),(59.63,0,0,-39),(60.08,0,32,0),(60.53,0,43,5),(60.62,0,216,15),(60.77,0,219,0),(61.03,0,237,0),(61.067,0,267,0),(61.10,0,321,1),(61.1333,0,364,2),(61.167,0,411,3),(61.2,0,466,4),(61.233,0,518,4),(61.30,0,603,6),(61.33,0,624,7),(61.4,0,673,0),(61.46,0,681,0),(62.7,0,690,0),(63,0,744,45),(63.39,0,743,40))
    # Two reciprocal aim constraints converge on the same pair of points.
    # Their positions are independent. Only orientation is blended here.
    for o,goal,axis,start,finish in [(cradle,pivot,'TRACK_X',1830,1843),(beam,cradle,'TRACK_NEGATIVE_X',1841,1845)]:
        c=o.constraints.new('DAMPED_TRACK')
        c.target=goal
        c.track_axis=axis
        for f,q in [(start,0),(finish,1),(1878,1),(1887,0)]:
            c.influence=q
            c.keyframe_insert('influence',frame=f)
    for f,sx in [(1741,1),(1805,.974),(1820,.845),(1836,.665),(1843,.66),(1848,.536),(1872,.445),(1885,.002)]:
        key(beam,(f-1)/30,s=(sx,1,1))
    streamer=node('Comet • tip',pivot)
    link=streamer.constraints.new('COPY_ROTATION')
    link.target=beam
    tube('Ribbon of light',streamer,[(0,0,0),(.382,0,.003),(.446,0,.004),(.493,.004,-.021),(.473,.009,-.088),(.442,.014,-.198)],[.019,.018,.018,.029,.022,.0003])
    for f,s in [(1827,.0001),(1833,.79),(1840,.875),(1855,1.01),(1879,.925),(1887,.09)]:
        key(streamer,(f-1)/30,s=s)
    from overlap import follow_through
    bob(a,False)
    follow_through(a,58,63.7,.92)
    # A faint light fan left behind by the twirl.
    follow=node('Afterglow')
    bind(follow,pivot)
    for j in range(33):
        w=node('Tail',follow,p=(0,.129,0),r=(0,-3.42*j,0))
        tube('Tail',w,[(-.13,0,0),(-1.48,0,0),(-1.57,0,0)],[(.013,.014),(.068,.068),(.036,.036)],c=.535*(1-j/33)**1.67)
    for t,r,s in [(61,218,.0001),(61.03,237,.679),(61.067,267,.726),(61.1,321,.708),(61.133,364,.696),(61.167,411,.683),(61.2,466,.709),(61.233,518,.682),(61.30,603,.699),(61.33,624,.662),(61.4,673,.604),(61.46,681,.0001)]:key(follow,t,r=(0,r,0),s=s)


def solve_grip(a,i,t,goal):
    """Two-link IK for the palm, solved in the shoulder's local space."""
    from scarlet import handpose
    bpy.context.scene.frame_set(frame(t))
    d=a.body.matrix_world.inverted() @ Vector(goal) - a.arm[i].location
    az=degrees(atan2(d.x,-d.y))
    r=hypot(d.x,d.y)
    alpha=atan2(r,-d.z)
    # Wrist and palm stay straight, stopping just short of a locked elbow.
    l,h=.33,.378
    k=acos(max(-.99,min(.99,(d.length_squared-l*l-h*h)/(2*l*h))))
    u=alpha-atan2(h*sin(k),l+h*cos(k))
    handpose(a,i,t,degrees(u),degrees(k),0,5,0,az)

def ghost():
    from scarlet import close, handpose, petal_mesh, bind
    a=actor('Yuyuko',hair=.414,skirt=.828,hat='none')
    lathe('Padded crown',a.hat,[(.022,.214,.224),(.033,.225,.241),(.051,.229,.245),(.093,.226,.238),(.127,.214,.231),(.164,.196,.214),(.185,.179,.195),(.207,.151,.161),(.225,.115,.126),(.235,.075,.092),(.241,.01,.023)],n=56)
    flounce('Turned brim',a.hat,[(.013,.208,.235),(.018,.23,.246),(.037,.232,.247),(.064,.213,.226)],None,16,.028,.006)
    lathe('Peak',a.hat,[(.06,.124,.043,0,-.2),(.128,.101,.039,0,-.212),(.292,.003,.005,0,-.164)],n=4)
    a.skirt.scale=(.842,.844,1.)
    # Narrow turned brim, layered side curls and a pair of drifting ribbons.
    tube('Turning brim',a.hat,[(0,-.196,.039),(0,-.237,.038),(0,-.264,.03),(0,-.281,.053),(0,-.283,.061)],[(.083,.018),(.064,.019),(.035,.022),(.017,.011),(.003,.004)],n=16)
    flounce('Kimono drape',a.body,[(-.011,.171,.181),(.167,.148,.134),(.344,.151,.146),(.467,.192,.136),(.546,.176,.092)],None,12,.017,.006)
    for t,u,e,v in [(58.13,-7,23,22),(60.29,-6,17,21),(62.78,-6,18,23),(63.35,-7,36,14),(63.99,-3,31,4),(66.42,4,44,6),(67.51,7,38,9),(69.05,11,43,8)]:
        handpose(a,1,t,u,e,8,-8,v)
    bow(a.head,None,(.195,0,.026),.36,(0,45,10),True)
    angles(a.root,(58,0,0,269),(62.74,0,0,282),(63.43,0,0,292),(63.84,0,0,192),(64.32,0,0,161),(65.49,0,0,177),(66.25,0,0,166),(66.83,0,0,179),(67.56,0,0,98),(68,0,0,91),(69.17,0,0,87),(70.4,0,0,86))
    angles(a.body,(64.02,3,4,0),(64.53,1,0,0),(65.24,3,-1,0),(66.19,1,-4,0),(67.43,-3,5,0),(68,3,1,0),(69.81,-6,0,0))
    angles(a.head,(58,7,-4,8),(61.45,1,0,-8),(63,5,0,-11),(63.97,-2,1,13),(64.58,1,0,9),(65.43,6,-8,-18),(66.42,-4,3,-8),(67.31,8,0,-21),(67.79,7,-3,-6),(68.41,-7,-4,0),(69.04,-2,0,0),(70.33,-13,0,4),(70.56,-20,0,5))
    angles(a.hair,(63.6,-21,-8,7),(64,-6,13,6),(64.45,3,-22,0),(65.03,-4,16,0),(66.49,-7,-3,0),(67.33,-14,-7,0),(67.74,-6,5,0),(68.41,-11,0,-8),(69.52,-7,0,3),(70.21,-13,0,0))
    for i in (-1,1):
        for o in a.elbow[i].children:
            if o.name.startswith('Bell sleeve'): o.scale=(.85,.84,.94)
        for o in a.arm[i].children:
            if o.name.startswith('Puffed silk'): o.scale=(.886,.987,.956)
        flounce('Kimono fold',a.arm[i],[(-.368,.107,.116),(-.232,.085,.094),(-.162,.078,.09),(-.121,.078,.081)],None,12,.039,.013)
    from gesture import hand_details
    grip=hand_details(a,-1)
    from metamorph import open_cuffs
    open_cuffs(a)
    for j,digit in enumerate(grip):
        digit.value=.58 if j else .36
    close(a,-1,63.86,.67)

    from gesture import transfer
    transfer(a,False)
    g=node('Pleated fan')
    for j in range(23):
        f=(j-11)/11
        leaf=node('Pleat',g,(0,j*.0003,0))
        box('Leaf',leaf,(0,0,.295),(.028,.009,.185))
        rod('Rib',leaf,(0,0,0),(0,0,.481),.009,.004)
        for t,r in [(65.33,0),(65.71,4),(65.83,23),(66.02,61),(66.35,53),(66.75,62),(67.49,51),(68.5,64),(69.49,57)]:key(leaf,t,r=(0,f*r,(-1)**j*5))
    for t,x,z,r in [(58,-.04,1.045,140),(62.7,.033,1.07,166),(63.4,.032,1.21,186),(63.86,.283,.986,-81),(64.47,.291,.995,-83),(65.31,.298,.996,-65),(65.53,.439,1.063,3),(65.79,.429,1.097,6),(66.06,.481,1.135,-7),(66.39,.483,.88,-22),(66.72,.362,1.004,12),(67.19,.435,1.127,3),(67.57,.421,1.04,22),(68.055,.422,.937,-3),(68.4,.432,1.059,11),(68.91,.468,1.125,4),(69.54,.378,.981,9),(70,.503,.873,-15)]:
        z=max(.861,z-.135)
        # Rotate the working plane with her shoulders as she turns in profile.
        y=.334 - .456*min(1,max(0,(t-66.91)/.65))
        # Keep a fraction of the torso travel in the fan while the wrist
        # compensates for the rest of the weight change.
        bpy.context.scene.frame_set(frame(t))
        pulse=a.root.rotation_euler.to_matrix()@(a.body.location-Vector((0,0,1)))
        solve_grip(a,-1,t,(x+pulse.x*.65,y+pulse.y*.64,z+pulse.z*.54))
        key(g,t,r=(0,r,0))
    bind(g,node('Rivet',a.hand[-1],(.018,0,-.067)))
    # Work locally for the IK, then place the full performer at the fixed mark.
    rig=node('Far bank',p=YUY,r=(0,0,FAN_HEADING))
    a.root.parent=rig
    g.parent=rig
    ball('Reflected light',rig,(.507,.606,.014),(1.347,.172,.014),r=(0,0,48))
    wind=mesh('Windward petal',rig,*petal_mesh())
    for t,x,y,z,w,d in [(63.22,-.42,-1.74,1.08,10,.045),(63.60,-.008,-1.87,1.30,-70,.052),(63.83,.38,-2.138,1.522,-51,.047),(63.9,.592,-2.117,1.533,-38,.043),(64.2,1.179,-2.279,1.299,74,.038)]:
        key(wind,t,p=(x,y,z),r=(1,w,9),s=d)
    from overlap import follow_through
    bob(a,True)
    follow_through(a,58,70.8,.69)
    from ferry import crossing
    crossing(rig)


def squall():
    # Three-dimensional drifts carried over both banks by one wind.
    rng=random.Random(574)
    # Tiny curled petals use a coarser shell than the one in the final close-up.
    verts=[(-1,0,0),(-.4,-.03,.291),(-.4,.035,-.291),(.358,.21,.41),(.358,.19,-.41),(.825,.36,.17),(.767,.324,-.136),(.847,.365,-.245),(.948,.37,-.12)]
    faces=[(0,1,2),(1,3,4,2),(3,5,6,4),(6,7,4),(6,5,8)]
    for i in range(212):
        zone=i%4
        if zone<2:
            x,y,z=rng.uniform(-9,9),rng.uniform(-1,9),rng.uniform(.2,8.7)
            size=rng.uniform(.023,.066)
        elif zone==2:
            x,y,z=rng.uniform(-3,3),rng.uniform(-1,4),rng.uniform(.3,3.85)
            size=rng.uniform(.012,.039)
        else:
            x,y,z=rng.uniform(-5,-1.71),rng.uniform(4.472,8.56),rng.uniform(.5,3.45)
            size=rng.uniform(.009,.022)
        p=mesh('Petal • %03d'%i,None,verts,faces,c=rng.uniform(.923,1))
        phase=rng.random()*tau
        drift=rng.uniform(.11,.35)
        for j in [-1]+list(range(12)):
            t=58 if j<0 else 58.16 if j==0 else 58+1.19*j
            d=t-(67.9 if zone==3 else 61)
            key(p,t,p=(x-d*drift+.12*sin(2*d+phase),y+.164*d+.2*sin(d+5*phase),z-.211*d+.135*sin(d*1.3+phase)),s=size*max(.001,min(1,(69.87-t)*3.7,(t-58.018)*8)),r=(phase*36+t*67,d*119+phase*27,phase*54+22*sin(d)),linear=True)
