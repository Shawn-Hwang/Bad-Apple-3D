"""From the library through the Sanzu River, 00:28.50 – 01:18.50.
All surface profiles, volumes, costumes, staging and animation are procedural.
No image inputs. The shattered porcelain is generated as separate solid shells.
"""
from stage import *
from cast import actor,bow,flounce

# Centred shutter lengths in frames. Leave holds and inversion beats crisp.
motion=[
    (28.50,29.02,.71), (30.86,31.77,.40), (31.97,32.61,.42),
    (33.68,34.14,.58), (34.16,35.19,.32), (35.2,36.31,.51),
    (36.34,36.64,.298),(36.64,37.02,.415), (38.96,39.52,.38), (40.51,41.31,.73),
    (41.85,42.11,.54), (42.36,43.16,.4), (43.2,44.08,.59),
    (44.08,45.70,.407),(45.70,45.87,.285), (46.11,46.93,.53), (47.09,48.22,.44),
    (49.06,49.51,.55), (50.16,50.94,.24), (51.5,52.29,.38),
    (52.56,53.45,.83), (53.54,54.73,.41), (56.04,56.2,.47),
    (57.10,57.25,.42), (58.19,59.18,.39), (59.86,60.81,.61),
    (61.03,61.42,.23), (62.63,62.88,.44), (62.89,63.50,.33), (63.51,63.65,.29), (63.66,63.89,.126),
    (65.64,66.35,.39), (66.94,67.81,.34), (69.84,70.79,.52),
    (70.85,71.83,.48), (72.07,73.06,.42), (73.53,74.89,.56),
    (76.76,77.81,.4),
]


def shell(rows, inner):
    """Skin both sides of a regular surface patch and bridge its boundaries."""
    n,w=len(rows),len(rows[0]); size=n*w
    verts=[v for layer in (rows,inner) for r in layer for v in r]
    faces=[]
    for i in range(n-1):
        for j in range(w-1):
            a=i*w+j
            q=(a,a+1,a+1+w,a+w)
            faces.extend([q,tuple(k+size for k in q[::-1])])
    for h in ([j for j in range(w)], [w*i+w-1 for i in range(n)],
              [size-1-j for j in range(w)], [size-w-w*i for i in range(n)]):
        for a,b in zip(h,h[1:]): faces.append((b,a,a+size,b+size))
    return verts,faces

def porcelain(sector,upper):
    """Lathed radial shards with matching saw-tooth breaks."""
    profile=[(.001,-.78),(.37,-.78),(.50,-.81),(.54,-.78),(.50,-.71),(.49,-.57),(.54,-.47),(.63,-.38),(.73,-.30),(.82,-.18),(.91,-.04),(.966,.11),(.994,.25),(1,.39),(.992,.48),(.97,.51)]
    rows,inner=[],[]
    # Every upper panel is cut with the same oblique seam at the rim,
    # leaving two opposing corners on the large front panel. Each cut
    # goes right through the china, so the pieces still close as a cup.
    for index in (range(25) if upper else range(10)):
        j=9+index/4 if upper else index
        a,b=[],[]
        divisions=48 if sector==4 and upper else 12
        for i in range(divisions+1):
            theta=(sector+i/divisions)*pi/3
            low=int(j);frac=j-low
            r0,z0=profile[low];r1,z1=profile[min(15,low+1)]
            radius=r0+(r1-r0)*frac;z=z0+(z1-z0)*frac
            seam=max(0,1-abs(j-9))
            r=radius+(.013*cos(7*theta)+.009*sin(5*theta))*seam
            z+=(.064*sin(4*theta+.2)+.014*cos(11*theta+.57))*seam
            face=max(0,min(1,(-sin(theta)-.06)/.73))
            bias=max(-1,min(1,(j-12)/3))*max(0,min(1,(j-6)/3))
            u=theta+.31*bias*face+.038*sin(j*1.27+2*theta)+.018*cos(3*theta+.8*j)
            a.append((r*cos(u),r*sin(u),z))
            r2=max(.001,r-.047)
            b.append((r2*cos(u),r2*sin(u),z+(.055 if j<4 else -.008)))
        rows.append(a);inner.append(b)
    return shell(rows,inner)

def turns(o,*keys):
    for t,x,y,z in keys:key(o,t,r=(x,y,z))

def handpose(a,i,t,u,e,w=0,tw=0,spread=0,angle=0):
    key(a.arm[i],t,r=(-u,-i*spread,angle))
    key(a.elbow[i],t,r=(-e,0,0))
    key(a.hand[i],t,r=(-w,0,tw))

def close(a,i,t,f,point=0):
    for j,part in enumerate(a.finger[i]):
        curl=(.35 if j==0 else (1-point) if j==1 else .94+.02*j)
        key(part,t,r=((2-j)*6*(1-f),i*curl*f*100,0))

def library(seed=False,inline=False):
    if inline:pass
    elif seed:shot(26.70,28.5,'04   A seed',1)
    else:shot(28.5,36.32,'Grimoire',1)
    a=actor('Patchouli')
    for i in (-1,1):
        for obj in a.elbow[i].children:
            if obj.name.startswith('Bell sleeve'):
                obj.scale=(.68,.52,.895)
                key(obj,33.84,s=(.68,.52,.895))
                key(obj,34.09,s=(.56,.415,.68))
    a.skirt.scale=(.975,.976,.893)
    # Book tucked against her ribs. Root is offset below the floating character.
    book=node('Grimoire • clasp',a.body,(.205,.067,.305),(-9,33,4))
    box('Fore edge',book,(0,0,0),(.128,.046,.169))
    for d in (-1,1):box('Board',book,(0,d*.052,0),(.139,.009,.18))
    rod('Spine',book,(-.125,0,-.178),(-.125,0,.178),.059)
    tube('Silk',book,[(.07,0,-.13),(.07,0,-.235),(.11,.005,-.284)],[.013,.012,.002])
    # Unfurl counterclockwise in camera space on entering
    for t,angle,yaw,roll in [(30.45,0,-6,0),(30.91,0,37,-2),(31.22,0,7,0),(31.85,0,-34,0),(32.55,0,-100,0),(33.18,0,-90,0),(34.04,0,-90,0)]:
        key(a.root,t,r=(angle,roll if t>28.85 else 0,yaw))
    turns(a.body,(30.81,-4,0,2),(31.35,4,-3,-5),(32.55,4,0,0),(33.79,-6,0,-2),(34.12,3,0,0),(35.41,3,0,0))
    turns(a.hair,(30.91,-2,-10,0),(31.7,-3,9,0),(32.45,2,5,0),(33.37,-3,0,0),(33.98,6,0,0),(34.55,0,0,0))
    turns(a.head,(30.65,-3,7,-25),(31.77,9,0,-19),(32.4,5,0,-9),(33.85,-16,0,0),(34.22,6,0,0),(34.72,2,0,5),(35.45,3,0,1))
    turns(a.skirt,(31.11,2,1,-35),(32.63,-3,2,33),(33.38,0,0,-10))
    turns(a.leg[-1],(30,0,0,0))
    turns(a.knee[-1],(30,0,0,0))
    for t,u,e,w,v,b,q in [(29.7,14,9,0,0,5,0),(30.16,13,6,0,0,2,1),(30.67,23,68,0,0,4,49),(31,59,44,13,14,1,50),(31.42,83,22,-5,65,0,-32),(31.92,88,9,23,48,0,-26),(32.11,73,14,24,68,0,-20),(32.31,37,18,-18,47,0,8),(32.45,17,10,-26,25,0,5),(32.64,-10,9,-26,0,0,0),(33.2,77,7,-36,26,0,0),(33.4,94,6,-13,51,0,0),(33.60,114,12,26,54,0,0),(33.76,119,16,24,58,0,0),(33.88,68,49,28,19,0,0),(33.97,47,83,27,8,0,0)]:
        handpose(a,-1,t,u,e,w,v,b,q)
    for t,u,e,w in [(31.11,22,122,-6),(32.4,-13,8,0),(34.1,0,3,0)]:handpose(a,1,t,u,e,w,0,4,-55)
    close(a,-1,33.71,0)
    close(a,-1,33.95,.41,1)

    
    for x in [(30.17,.584,1.25,1.91),(31,-.114,1.25,1.9),(32,-.168,1.32,1.77),(33,-.175,1.474,1.36),(33.8,-.316,1.644,1.07),(34.22,-.253,1.622,.69),(34.89,-.249,1.609,.626),(35.18,-.248,1.597,.533)]:cam(*x)
    for t,r in [(33.87,0),(34,2),(34.18,0),(35.3,0),(35.79,.95),(36,0),(36.17,.71),(36.3,.71)]:fx(t,r)

    from metamorph import transform
    transform(a,book)
    import gesture
    gesture.library(a)
    from metamorph import pulse
    pulse(a,book)
    from overlap import follow_through
    follow_through(a,28.68,36.32,.92)
    from metamorph import drape
    drape(a)
    return a

def teacup(parent):
    parts=[]
    for j in range(2):
        for i in range(6):
            v,f=porcelain(i,j)
            center=sum((Vector(p) for p in v),Vector())/len(v)
            shard=mesh('Porcelain • %s.%s'%(j,i),parent,[Vector(q)-center for q in v],f)
            shard.location=center
            parts.append((shard,center))
    h,c=parts[11]
    tube('Loop',h,[Vector(v)-c for v in [(x,0,z) for x,z in [(.95,.30),(1.09,.39),(1.19,.4),(1.27,.37),(1.315,.304),(1.32,.216),(1.287,.125),(1.23,.033),(1.097,-.063),(.77,-.212)]]],.065)
    return parts

def vampire():
    import couture, nocturne
    a=actor('Remilia',hat='none')
    couture.bob(a,'Moon')
    couture.bonnet(a)
    couture.shoulders(a)
    bats=[(i,nocturne.fan(a,i)) for i in (-1,1)]
    # Both hands hold the shallow cup securely until release.
    turns(a.hair,(36.32,5,-20,0),(37.24,0,7,0),(38.7,0,0,0),(39.4,5,-16,0),(39.81,2,8,0),(40.59,3,0,0))
    cup=node('A drop of tea',a.body,s=.119)
    key(cup,36.35,s=.0001)
    import gesture
    gesture.vampire(a,cup,bats)
    for t,r in [(36.17,.71),(36.36,.71),(36.56,.5),(36.81,0),(40.38,0),(40.63,1),(40.84,2),(41,.5)]:fx(t,r)

    return a,cup

def fracture(cup):
    parts=teacup(cup)
    for t,x,z in [(41,-.463,-2.62),(41.18,-.31,-.32),(41.4,-.13,.946),(41.65,-.01,1.37),(41.86,-.059,.994),(42,-.11,.02),(42.135,-.11,-1.05),(42.2,-.11,-1.085)]:
        key(cup,t,p=(x,0,z))
    turns(cup,(41,0,0,-89),(41.27,4,1,-33),(41.63,8,12,-12),(42.13,3,18,-4),(42.58,0,23,0))
    for j,(o,center) in enumerate(parts):
        key(o,42.12,p=center,r=(0,0,0))
        if j==10:
            # The tumbling front shard is driven by the dancer's spinning
            # coordinate system from here on. See loom.unwind.
            continue
        else:
            from loom import splinters
            splinters(j,o,center)
    invert(42+2/30,0);invert(42.1,1)
    from relay import overhead
    for x in [(41,0,0,5.68),(41.41,0,0,5.04),(42.13,0,0,4.02),(42.69,.06,.14,4.12),(43,-.166,.56,3.87),(43.22,-.82,1.33,3.73),(43.4,-1.14,2.24,3.66),(43.63,-.77,2.76,3.28),(43.87,-.338,2.694,2.994),(44.04,.044,2.56,3.01)]:overhead(*x)
    for t,r in [(41,.65),(41.4,0),(42,.47),(42.11,1.7),(42.16,0),(43,.2),(43.35,2),(43.5,.7),(44,1.1),(44.11,2.55)]:fx(t,r)

    return parts[10][0]

def maid():
    import couture
    a=couture.maid(actor('Sakuya',hat='none'))
    # The back bow catches up with the turn through two silk strips.
    # Twist the broad face of the strips as they drop behind the hips.
    for i in (-1,1):
        strip=node('Apron • trailing ribbon',a.body,(i*.067,.144,.157))
        tube('Apron tie',strip,[(0,0,0),(.056*i,.131,-.014),(.079*i,.224,-.035),
          (.106*i,.312,-.077),(.138*i,.372,-.114),(.157*i,.397,-.126)],
          [(.012,.026),(.015,.033),(.012,.03),(.01,.027),(.009,.026),(.002,.006)],n=12)
        for f,tilt,yaw in [(1320,0,-24),(1331,1,-34),(1354,6,-48),(1362,4,-88),
                           (1366,-5,-81),(1372,-37,-19),(1376,-54,4),
                           (1385,-47,11),(1397,-31,27),(1405,-15,-31),(1421,-42,-8),
                           (1435,-25,12),(1454,-52,28),(1471,-47,12),(1474,-9,72),(1477,-22,85)]:
            key(strip,(f-1)/30,r=(tilt+6*i,i*9,yaw+i*6))
        # The tips begin against the apron. Let them lift into view as
        # the camera circles below the broad edge of the petticoat.
        for f,k in [(1321,.64),(1331,.91),(1349,.932),(1357,.944),(1364,.88),(1371,1),(1380,.829),(1398,.754),(1410,.689),(1442,.723),(1468,.825),(1474,.572)]:
            key(strip,(f-1)/30,s=(1,k,1))
    turns(a.body,(44.13,0,0,0),(45.4,-1,0,0))
    turns(a.head,(44.2,-13,0,0),(45.32,1,0,-8),(45.45,2,0,-13))
    turns(a.skirt,(44.13,0,0,0),(45.76,5,-13,-52),(46.08,3,6,-7),(46.91,-3,-4,21),(48,0,14,27),(48.6,0,-6,-21),(49.29,-4,-9,33))
    turns(a.hair,(44.18,2,5,0),(45.32,5,-13,-18),(45.58,7,-16,-15),(45.87,-1,5,7),(46.02,-6,7,0),(46.9,-5,-5,0),(47.83,9,5,0),(48.46,2,-9,0),(49.16,5,18,0))
    for i in (-1,1):
        for f,v,u,bank,roll in [(1320,88,0,9,3),(1324,88,0,12,3),(1331,89,0,12,7),
            (1344,89,0,13,6),(1354,90,-1,13,6),(1361,89,-2,11,8),
            (1364,86,-3,10,19),(1366,76,-3,7,33),(1369,49,-1,1,59),
            (1373,24,-5,-5,69),(1378,10,5,0,69),(1381,9,5,0,69)]:
            handpose(a,i,(f-1)/30,u,3,2,i*roll,v,i*bank)
        cuff=node('Lace cuffs',a.elbow[i],(0,0,-.252))
        for j in range(9):
            theta=2*pi*j/9
            ball('Picot',cuff,(.053*cos(theta),.053*sin(theta),0),(.016,.016,.017),n=9)
    for t,r in [(44.12,1.4),(44.33,.17),(45.58,.21),(45.82,0),(47.78,0),(48.06,1),(48.18,0),(49.06,0),(49.21,3),(49.32,1.25)]:fx(t,r)

    return a

def crystal():
    import prism
    a=actor('Flandre',sleeve='bare',hair=.39,hat='none')
    prism.attire(a)
    lead=prism.chandelier(a)
    prism.dance(a)
    prism.smile(a)
    turns(a.root,(50.29,0,0,179),(51.61,0,0,174),(52.43,0,0,184),(52.63,0,0,215),(52.76,0,0,274),(52.964,0,0,348),(53.08,0,0,365),(53.44,0,0,360))
    turns(a.body,(50.32,2,0,0),(51.77,-1,0,0),(52.84,4,4,-7),(53.4,0,0,0),(55.66,-3,0,0),(56.23,3,1,0),(57,6,0,0))
    turns(a.hair,(51.36,4,0,0),(51.94,1,-16,-7),(52.5,-4,1,0),(52.89,10,16,-11),(53.36,-6,-9,11),(53.76,0,0,0),(55.9,3,0,0),(56.31,7,0,0))
    turns(a.head,(51.22,6,0,0),(51.49,3,0,6),(51.72,1,-7,31),(51.91,2,-4,68),(52.46,0,0,70),(52.76,4,3,27),(52.96,3,0,-8),(53.37,1,0,0),(54.4,-6,4,0),(55.86,-3,-2,0),(56.23,5,17,0),(56.94,2,14,0))
    # Carry a light counter-pulse into the held smile. Start after the
    # final mobile attaches and ease down before the reflected arc crosses.
    from overlap import smooth
    for f in range(1510,1717,2):
        t=(f-1)/30
        q=tau*(t-.026)*138/240
        w=smooth((f-1510)/52)*smooth((1716-f)/31)
        settle=w*(.007*sin(q*2-.63)+.005*sin(4*q-.9))
        key(a.body,t,p=(.015*w*cos(q-.38),0,1+settle))
        key(a.skirt,t,p=(.015*w*cos(q-.38),0,1+settle),
            r=(1.4*w*sin(q*2-.97),3.2*w*cos(q-1.03),w*3.5*sin(q-1.33)))
    invert(56+5/30,1);invert(56.2,0)
    # These switches are instantaneous full-frame negative changes.
    # A linear split exposes an extra vertical seam at 60 Hz.
    import stage as flip_stage
    for curve in flip_stage.post.animation_data.action.fcurves:
        if curve.data_path=='["split"]':
            for pt in curve.keyframe_points:
                if int(pt.co.x) in (1263,1686):pt.interpolation="CONSTANT"

    from grove import transition_arc
    transition_arc()
    for t,x,z,h in [(51.05,-.211,1.61,1.135),(51.7,-.224,1.598,1.146),(52.42,-.18,1.602,1.152),(52.99,-.016,1.54,1.273),(53.38,0,1.521,1.282),(55.75,0,1.514,1.271),(56.3,0,1.514,1.188),(56.8,0,1.476,1.063),(57.22,0,1.439,.848),(57.63,0,1.425,.518),(57.98,0,1.401,.217)]:cam(t,x-4,z,h)
    cam(58,-4,1.401,.217)
    for t,r,g in [(50.295,.26,0),(50.84,.17,0),(51.2,0,0),(52.62,0,0),(52.86,2,0),(53.27,0,0),(57.03,0,0),(57.22,.59,0),(57.966,.72,0),(58,.72,0)]:fx(t,r,g)

    from overlap import follow_through
    follow_through(a,50.3,58,.81)
    return a,lead

def petal_mesh():
    sheets=[[],[]]
    for i in range(15):
        u=i/14
        petals=[[],[]]
        for j in range(9):
            v=(j-4)/4
            x=2*u-1-.17*max(0,1-4*abs(v))*(u**5)
            z=v*(sin(pi*(u**1.42))**.6)*.375
            y=.36*(u-.31)**2+.116*(1-v*v)*sin(pi*u)
            for k,s in enumerate((-1,1)):petals[k].append((x,y+.018*s,z))
        for k in range(2):sheets[k].append(petals[k])
    return shell(*sheets)

def bind(o,target):
    c=o.constraints.new('COPY_LOCATION');c.target=target

def build():
    from relay import performance
    performance()
