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
    for j in (range(9,16) if upper else range(10)):
        a,b=[],[]
        divisions=48 if sector==4 and upper else 12
        for i in range(divisions+1):
            theta=(sector+i/divisions)*pi/3
            radius,z=profile[j]
            r=radius+(.017*cos(7*theta)+.020*sin(5*theta))*(j==9)
            z+=.096*sin(4*theta+.2)* (j==9)+.03*cos(11*theta+.57)*(j==9)
            u=theta+.055*sin(j*1.4+2*theta)+.03*cos(3*theta+.8*j)
            a.append((r*cos(u),r*sin(u),z))
            r2=max(.001,r-.047)
            b.append((r2*cos(u),r2*sin(u),z+(.055 if j<4 else -.008)))
        rows.append(a);inner.append(b)
    return shell(rows,inner)

def bat_surface(side):
    # Folded membrane, four curved scallops, bent spindle up to each main joint.
    left,right=[],[]
    knots=[(.05,.04,-.12),(.39,.076,-.115),(.69,.265,-.082),(.91,.045,-.104),(1.16,-.12,-.17)]
    for j in range(4):
        x0,t0,l0=knots[j];x1,t1,l1=knots[j+1]
        for i in range(0 if j==0 else 1,13):
            u=i/12
            x=x0+u*(x1-x0)
            z=t0+u*(t1-t0)-(.018 if j<2 else .012)*sin(u*pi)
            low=l0+(l1-l0)*u+.066*sin(pi*u)
            a,b=[],[]
            for k in range(7):
                f=k/6; h=z+f*(low-z)
                y=.08*x+.08*sin(pi*f)+.036*sin(u*pi)*f+.04*(1-x)
                a.append((side*(x-.022*f),y-.012,h)); b.append((side*(x-.022*f),y+.012,h))
            left.append(a);right.append(b)
    return shell(left,right)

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
    a=actor('Remilia');bats=[]
    a.head.scale=(1.038,1.084,1.025)
    # Ruffle extending past the front of the hair.
    flounce('Mob cap • lace',a.head,[(.026,.227,.301,-.013),(.053,.241,.291,-.011),(.096,.197,.216)],None,23,.052,.013)
    for i in [-1,1]:
        bat=node('Rib • %i'%i,a.body,(.081*i,.12,.44))
        mesh('Silk',bat,*bat_surface(i));bats.append((i,bat))
        bat.scale=(.96,1,.98)
        tube('Spar',bat,[(.05*i,.04,.00),(.392*i,.05,.031),(.523*i,.05,.1),(.686*i,.063,.266),(.701*i,.063,.30)],[.044,.041,.052,.017,.0001])

        rod('Joint',a.body,(.105*i,.026,.446),(.232*i,.176,.413),.061,.044)
    # Both hands hold the shallow cup securely until release.
    turns(a.hair,(36.32,5,-20,0),(37.24,0,7,0),(38.7,0,0,0),(39.4,5,-16,0),(39.81,2,8,0),(40.59,3,0,0))
    cup=node('A drop of tea',a.body,s=.119)
    key(cup,36.35,s=.0001);key(cup,36.65,s=.0001)
    import gesture
    gesture.vampire(a,cup,bats)
    for t,r in [(36.17,.71),(36.36,.71),(36.56,.5),(36.81,0),(40.38,0),(40.63,1),(40.84,2),(41,.5)]:fx(t,r)

    return a,cup

def fracture(cup):
    parts=teacup(cup)
    for t,x,z in [(41,-.463,-2.62),(41.18,-.31,-.32),(41.4,-.13,.946),(41.65,-.01,1.37),(41.86,-.059,.994),(42,-.11,.02),(42.135,-.11,-1.05),(42.2,-.11,-1.085)]:
        key(cup,t,p=(x,0,z))
    turns(cup,(41,0,0,-89),(41.27,4,1,-33),(41.63,8,12,-12),(42.13,3,18,-4),(42.58,0,23,0))
    rng=random.Random(201)
    for j,(o,center) in enumerate(parts):
        key(o,42.12,p=center,r=(0,0,0))
        if j==10:
            # Follow a single rotating shard up through the spray.
            for t,x,y,z,r in [(42.39,-.6,-.77,1.04,18),(42.72,-1.56,-.99,2.1,69),(43.02,-2.16,-1,2.68,137),(43.32,-2.56,-1.2,3.22,210),(43.81,-1.75,-2.4,3.38,447),(44.133,-1.05,-2.85,3.3,625)]:key(o,t,p=(x,y,z),r=(r*.193,r,r*.15))
        else:
            v=Vector((rng.uniform(-1,1)+center.x*.86,center.y*.54,rng.uniform(.1,1.7)))
            spin=Vector((rng.uniform(-126,126),rng.uniform(-115,115),rng.uniform(-100,100)))
            for dt in [.15,.46,.83,1.18,1.76]:
                key(o,42.12+dt,p=center+v*dt-Vector((0,0,dt*dt*.88)),r=spin*dt)
            key(o,43.4,s=1);key(o,43.7,s=.00001)
    invert(42+2/30,0);invert(42.1,1)
    from relay import overhead
    for x in [(41,0,0,5.68),(41.41,0,0,5.04),(42.13,0,0,4.02),(42.69,.06,.14,4.12),(43,-.166,.56,3.87),(43.22,-.82,1.33,3.73),(43.4,-1.14,2.88,3.33),(43.87,-.41,2.751,2.84),(44.04,.116,2.5,2.65)]:overhead(*x)
    for t,r in [(41,.65),(41.4,0),(42,.47),(42.11,1.7),(42.16,0),(43,.2),(43.35,2),(43.5,.7),(44,1.1),(44.11,2.55)]:fx(t,r)

    return parts[10][0]

def maid():
    a=actor('Sakuya')
    # Sweep the fringe back, soften the blocky outer locks and model a
    # crescent of lace that remains legible when she turns in profile.
    for obj in list(a.head.children)+list(a.hair.children):
        if obj.name.startswith(('Bangs','Layered','Crown')):
            obj.scale.y*=.878
            if obj.name.startswith('Layered'):obj.scale.z*=.91
    for j in range(17):
        q=(j/16-.5)*pi*.93
        p=(.198*sin(q),-.048,.231*cos(q)+.011)
        ball('Lace • fan',a.head,p,(.034,.05,.036),n=10)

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
                           (1435,-25,12),(1454,-43,18),(1474,-7,36)]:
            key(strip,(f-1)/30,r=(tilt+6*i,i*9,yaw+i*6))
        # The tips begin against the apron. Let them lift into view as
        # the camera circles below the broad edge of the petticoat.
        for f,k in [(1321,.46),(1349,.51),(1357,.597),(1364,.79),(1371,1)]:
            key(strip,(f-1)/30,s=(1,k,1))
    for i in (-1,1):
        for j in range(6):
            # Rounded tips frame the temples; a second edge of lace is
            # visible in side view once the camera clears the crown.
            u=(j-2.5)*.027
            tube('Bob • fringe',a.hair,[(i*.152,u,.072),(i*.176,u,-.061),
               (i*.183,u+.006,-.138),(i*.189,u+.033,-.206),
               (i*(.212+.021*sin(j)),u+.046,-.24+.014*sin(j*5.9))],
               [.032,.042,.038,.023,.001],n=11)
            ball('Headband • pearl',a.head,(i*.126,u,.208-1.41*u*u),(.042,.031,.055),n=12)
    for j in range(9):
        q=pi*((j/8)-.5)*.63
        ball('Crest • fan',a.head,(.219*sin(q),-.038,.233*cos(q)),
                   (.041,.03,.047),r=(0,degrees(q),0),n=16)
    for t,h,pitch,roll,z in [(46.07,1.834,0,0,1.551),(46.48,1.684,0,0,1.566),(47.14,1.704,0,0,1.556),(47.79,1.74,0,0,1.525),(48.15,1.288,0,0,1.647),]:
        cam(t, -.058 if t>46.3 and t<48 else 0,z,h,pitch=pitch,roll=roll)
    turns(a.root,(46.42,0,0,23),(46.83,0,0,-55),(47.5,0,0,-79),(47.81,0,0,-73),(48.22,0,0,23),(48.61,0,0,51),)
    turns(a.body,(44.13,0,0,0),(45.87,-4,0,2),(46.44,-4,-2,0),(47.48,-9,0,-3),(48.16,3,0,3),)
    turns(a.head,(44.2,-17,0,0),(45.5,2,0,-17),(45.83,-2,2,-28),(46.13,1,-1,-27),(46.8,4,-4,-5),(47.38,-11,-5,4),(48.05,1,9,-36),(48.61,3,0,-89),)
    turns(a.skirt,(44.13,0,0,0),(45.76,5,-13,-52),(46.08,3,6,-7),(46.91,-3,-4,21),(48,0,14,27),(48.6,0,-6,-21),(49.29,-4,-9,33))
    turns(a.hair,(44.18,2,5,0),(45.32,5,-13,-18),(45.58,7,-16,-15),(45.87,-1,5,7),(46.02,-6,7,0),(46.9,-5,-5,0),(47.83,9,5,0),(48.46,2,-9,0),(49.16,5,18,0))
    for i in (-1,1):
        for t,v,u in [(44.00,25,15),(44.13,55,14),(44.25,73,7),(44.43,87,0),(45.43,89,-2),(45.55,78,-3),(45.69,59,-6),(45.84,25,-6),(46,9,5)]:handpose(a,i,t,u,2,0,i*(9 if t<=45.43 else 46 if t<=45.62 else 69),v)
        cuff=node('Lace cuffs',a.elbow[i],(0,0,-.252))
        for j in range(9):
            theta=2*pi*j/9
            ball('Picot',cuff,(.053*cos(theta),.053*sin(theta),0),(.026,.023,.026),n=8)
    for t,u,e,w,q in [(46.13,9,33,1,-16),(46.55,29,98,9,-63),(46.98,19,119,0,-46),(47.48,13,127,9,-39),(47.91,18,96,8,-21),(48.42,3,123,11,-34),(49.03,2,119,0,-30),(49.29,41,72,-21,-35)]:handpose(a,1,t,u,e,w,18,7,q)
    for t,u,e,w,q in [(46.23,7,26,-11,37),(46.58,18,42,-20,57),(46.93,79,10,-26,3),(47.22,108,5,8,2),(47.4,111,9,38,0),(47.62,109,10,34,0),(47.84,71,72,7,3),(48,16,113,0,51),(48.36,36,100,8,23),]:handpose(a,-1,t,u,e,w,28,2,q)
    close(a,-1,47.27,0);close(a,-1,47.57,.83);close(a,-1,49.11,.97);close(a,-1,49.29,0)
    for t,r in [(44.12,1.4),(44.33,.17),(45.58,.21),(45.82,0),(47.78,0),(48.06,1),(48.18,0),(49.06,0),(49.21,3),(49.32,1.25)]:fx(t,r)

    return a

def chandelier(a):
    for side in (-1,1):
        wing=node('Mobile',a.body,(.057*side,.086,.495))
        for t,z in [(50.3,.415),(51,.415),(52.48,.418),(53.37,.465),(55.78,.47),(56.21,.54),(57.62,.611)]:key(wing,t,p=(.057*side,.086,z))
        pts=[(.059,.0),(.196,-.023),(.269,-.021),(.34,-.029),(.423,-.006),(.533,.052),(.60,.095),(.741,.027),(.896,-.001),(1.029,-.011),(1.197,-.016)]
        arc=tube('Arc',wing,[(u*side,u*.052,v) for u,v in pts],[.022,.019,.019,.019,.021,.02,.02,.019,.018,.018,.0015])
        if side==1:lead=arc
        for t,x,r in [(50.21,0,0),(51.4,1,4),(52.58,-7,22),(52.8,1,22),(53.02,33,0),(53.52,23,8),(53.95,2,3),(54.74,-5,12),(55.66,5,3),(56.25,-2,1),(57,-1,13)]:
            key(wing,t,r=(x,side*3*cos(t*4) if t>50.5 else 0,side*r))
        # Crown, girdle and point, with slight drag at each hinge.
        for idx,((u0,v0),(u1,v1)) in enumerate(zip(pts,pts[1:])):
            if idx in (0,2,5): continue
            u=.45*u0+.55*u1
            v=.45*v0+.55*v1
            if idx>=6:
                u,v={6:(.655,.069),7:(.77,.018),8:(.886,-.003),9:(1.015,-.015)}[idx]
            gem=node('Prism hinge',wing,(side*u,.052*u,v))
            if side==1:
                if idx in (8,9):
                    for f,dx in [(1504,-.037),(1508,-.026),(1514,0)]:
                        key(gem,(f-1)/30,p=(u+dx,.052*u,v))
                for f,w in [(1503+(9-idx)*1.15,.0001),(1506+(9-idx)*1.15,.27),(1509+(9-idx)*1.15,1)]:
                    key(gem,(f-1)/30,s=(w**.39,w**.39,w))
            lathe('Facets',gem,[(-.256,.002,.002),(-.238,.008,.008),(-.082,.047,.044),(-.066,.044,.04),(-.021,.021,.018),(.009,.015,.012)],n=6)
            for t,tx,ty in [(50.28,0,0),(51.3,1,2),(52.59,13,-3),(52.91,35,35),(53.26,22,21),(53.75,-13,10),(54.14,7,-5),(54.69,-2,-2),(55.51,5,7),(56.02,2,2),(56.31,0,0),(57,-4,1)]:
                key(gem,t+.013*idx,r=(tx*.88-.94*idx,side*(ty+idx-.6)+4*cos(idx+3*t),idx*3))

    return lead

def crystal():
    a=actor('Flandre',sleeve='bare',hair=.39,hat='none')
    lead=chandelier(a)
    # Round bonnet with a single scarf loop and a hanging side queue.
    for o in list(a.head.children):
        if o.name.startswith('Side ponytail'):
            bpy.data.objects.remove(o,do_unlink=True)
        elif o.name.startswith('Butterfly'):
            o.scale=(.275,.275,.275)
    lathe('Cap • gather',a.hat,[(.046,.203,.208),(.071,.207,.212),(.129,.211,.217),(.154,.208,.211),(.185,.199,.199),(.204,.184,.185),(.226,.153,.161),(.241,.121,.126),(.245,.095,.106),(.243,.04,.043)],n=40)
    ball('Loop',a.head,(.238,.079,.099),(.075,.087,.115),r=(0,23,0),n=28)
    tail=node('Bow • pendulum',a.head,(.254,.078,.101))
    rng=random.Random(25)
    for j in range(18):
        ang=tau*j/18
        x0=.046*cos(ang)
        y0=.051*sin(ang)
        dz=rng.uniform(-.061,.029)
        rows=[]
        for t,dx,w,m in [(0,0,.022,.4),(.066,.033,.028,.46),(.166,.055,.028,.69),(.239,.067,.026,.68),(.293,.072,.019,.71),(.318,.071,.011,.59),(.344,.069,.0005,.54)]:
            rows.append((-t+dz*(t/.406)**3,w,w,dx+x0*m,y0*m))
        lathe('Silk lock',tail,rows[::-1],n=10)
    turns(tail,(51.2,1,0,0),(51.85,2,54,4),(52.68,0,21,3),(52.98,-11,6,-26),(53.43,9,-7,7),(54,0,4,0),(55.32,2,0,0),(56.16,0,-6,4),(56.78,8,2,0))
    # Sweep the short side fringe away from the ponytail.
    tube('Bonnet • folded loop',a.hat,[(-.132,0,.074),(-.198,.006,.029),(-.238,.012,.002),(-.261,.018,-.004)],[.043,.042,.029,.002])
    for j in range(17):
        q=.055+j*.006
        lathe('Temple lock',a.hair,[(-rng.uniform(.199,.251),.001,.001,-q,-.028),(-.143,.022,.031,-q,-.022),(-.078,.029,.023,-q*.91,-.02),(.03,.037,.027,-q*.916,-.014)],n=8)
    # Short, continuous shoulder yoke instead of separate puffs.
    lathe('Mantle',a.body,[(.327,.223,.129),(.349,.224,.131),(.438,.219,.148),(.494,.209,.137),(.526,.192,.119),(.561,.168,.097),(.599,.121,.084),(.628,.063,.065)],n=32)
    for i in (-1,1):
        a.arm[i].location.x=i*.176
        for joint in (a.arm[i],a.elbow[i]):
            for ob in joint.children:
                if ob.type=='MESH':
                    ob.scale.x*=.825
                    ob.scale.y*=.824
        a.hand[i].scale=(1.055,1.095,1.133)
        # Finer hair wisps overlap the jaw and hide the collar line from the front.
        for j in range(10):
            u=j/9; z=rng.uniform(-.232,-.18)+u*.042
            x=i*(.082+.108*u)
            lathe('Flyaway',a.head,[(z,.0004,.0004,x+i*.011,-.135),(-.119,.017,.017,x,-.142),(-.05,.038,.028,x,-.125),(.083,.041,.033,x*.88,-.096)],n=9)
    turns(a.root,(50.29,0,0,179),(51.61,0,0,174),(52.43,0,0,176),(52.762,0,0,94),(53.08,0,0,-8),(53.44,0,0,0))
    turns(a.body,(50.32,2,0,0),(51.77,-1,0,0),(52.84,4,4,-7),(53.4,0,0,0),(55.66,-3,0,0),(56.23,3,1,0),(57,6,0,0))
    turns(a.hair,(51.36,4,0,0),(51.94,1,-16,-7),(52.5,-4,1,0),(52.89,10,16,-11),(53.36,-6,-9,11),(53.76,0,0,0),(55.9,3,0,0),(56.31,7,0,0))
    turns(a.head,(51.22,6,0,0),(51.49,3,0,4),(51.91,0,0,-57),(52.46,-3,0,-59),(52.96,3,0,-18),(53.37,1,0,0),(54.4,-6,4,0),(55.86,-3,-2,0),(56.23,10,8,0),(56.94,3,7,0))
    for i in (-1,1):
        # Arms open in staggered time, palms upward, then close on the downbeat.
        dt=(i+1)*.392
        for t,b,w,p,tw in [(50.3,2,0,0,0),(53.19+dt,5,8,8,17),(53.345+dt,6,50,105,53),(53.62+dt,8,39,44,83),(54.18+dt,10,37,42,89),(55.2+dt*.1,12,36,46,91),(55.55,10,38,44,92),(55.94,12,37,42,87),(56.22,13,44,41,123),(57.68,12,48,41,122)]:
            key(a.arm[i],t,r=(-3,-b*i,0))
            key(a.elbow[i],t,r=(-8,-w*i,0))
            # Keep the knuckles level relative to the torso while the elbow unfolds.
            target=Matrix.Rotation(radians(-i*(b+w+p)),3,'Y') @ Matrix.Rotation(radians(i*tw),3,'Z')
            relative=(a.arm[i].rotation_euler.to_matrix() @ a.elbow[i].rotation_euler.to_matrix()).transposed() @ target
            pose=relative.to_euler('XYZ',a.hand[i].rotation_euler)
            key(a.hand[i],t,r=tuple(degrees(v) for v in pose))
            key(a.finger[i][0],t,r=(-48,9*i,0))
        close(a,i,53.21+dt,.82);close(a,i,53.66+dt,0);close(a,i,56,.04);close(a,i,56.23,.71)
        for t in [53.58+dt,55.91,56.23]:
            key(a.finger[i][0],t,r=(-38,7*i,0))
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
    # A separate crescent, like a fine strip of reflected light, appears on her cheek.
    smile=node('Smile',a.head,(0,-.202,-.104),s=.0001)
    tube('Crescent',smile,[(-.057,0,.007),(-.019,0,-.01),(.014,0,-.012),(.053,0,-.003)],[.0001,.006,.004,.0001],c=0)
    # The switch inverts the entire shot, including this black foreground accent.
    key(smile,55.12,s=.001);key(smile,55.52,s=.82);key(smile,56.3,s=1)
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
    for t,x,z,h in [(51.05,-.236,1.596,1.121),(51.7,-.227,1.559,1.121),(52.42,-.2,1.537,1.141),(52.99,-.016,1.474,1.262),(53.38,0,1.506,1.292),(55.75,0,1.489,1.298),(56.3,0,1.504,1.198),(56.8,0,1.476,1.063),(57.22,0,1.439,.848),(57.63,0,1.425,.518),(57.98,0,1.401,.217)]:cam(t,x-4,z,h)
    cam(58,-4,1.401,.217)
    for t,r,g in [(50.295,.26,0),(50.84,.17,0),(51.2,0,0),(52.62,0,0),(52.86,2,0),(53.27,0,0),(57.03,0,0),(57.22,1.02,.25),(57.966,.72,.19),(58,.72,.19)]:fx(t,r,g)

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
    import orchard
    orchard.build([(28.5,36.32,"Grimoire")])
    from relay import performance as palace
    palace()
    from grove import performance
    performance()
