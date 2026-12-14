"""Doll to runner. The bend in the runway is a physical curve. Contact
positions refer to the stage floor, the camera has its own dolly and roll.
All timing charts below are authored in score frames. One stride = two beats.
"""
from stage import *
from overlap import smooth
from closing_motion import t,turn,travel,lens,sample
from autumn_seams import shape,Set,carry_doll
from lunar import articulated
from finish_mesh import lock,turn as turned

def alice_and_doll(a,b):
    # A soft sailor collar and shoulder cape carry the mass of the bob.
    # The small waist bow is tucked beneath this costume.
    for o in a.body.children:
        if o.name.startswith('Butterfly'):o.scale*=.24
    turned('Capelet',a.body,[(.386,.204,.158,0,-.013),(.408,.213,.173,0,-.01),
           (.48,.227,.161,0,-.018),(.543,.215,.127,0,-.005),
           (.599,.14,.114,0,.01),(.621,.102,.093,0,0)],None,48)
    turned('Silk waist',a.body,[(-.014,.197,.154,0,.005),(.17,.158,.12,0,0),
               (.264,.162,.126,0,-.006),(.382,.207,.17,0,-.026),(.452,.209,.17,0,-.015)],None,40)
    a.hand[1].scale=a.hand[-1].scale=(1.12,1.11,1.17)
    for piece in b.skirt.children:
        if piece.name.startswith(('Dress','Petticoat')):
            for point in piece.data.vertices:
                point.co.xy*=1+.084*smooth(-point.co.z/.47)
    turned('Doll cape',b.body,[(.164,.201,.142),(.287,.216,.154),
           (.48,.244,.182),(.556,.225,.137),(.605,.103,.105)],None,28)
    # Turn the bob in onto the nape. Leave staggered ends close to the
    # neck and longer temple locks on either side of the face.
    for j,o in enumerate(a.hair.children):
        if o.type!='MESH':continue
        for pt in o.data.vertices:
            x,y,z=pt.co
            k=smooth((.017-z)/.205)
            pt.co.x*=1-.168*k*k
            pt.co.y+=k*((.189+.21*(y-.15)) - y) - .024*k*k
            pt.co.z-=k*(.031+.012*sin(j*2.947))
    for i in (-1,1):
        for j in range(6):
            u=j/5
            rows=[(-.296+.037*sin(j*2.63),.0003,.0003,i*(.131+.009*u),-.016+.088*u),
                  (-.208,.019,.016,i*.158,-.054+.114*u),(-.151,.028,.027,i*.174,-.07+.125*u),
                  (-.058,.031,.03,i*.185,-.082+.155*u),(.039,.031,.041,i*.173,-.068+.141*u),
                  (.124,.043,.041,i*.137,-.038+.126*u)]
            lock('Tucked bob',a.hair,rows,None,j,i*pi*.492)
    # Give Shanghai a proper long mantle. The same topology can be drawn
    # into the nape by the reversible crown during flight.
    for o in b.hair.children:
        if o.type!='MESH':continue
        for v in o.data.vertices:
            k=smooth((.047-v.co.z)/.672)
            v.co.x*=1+.151*k
            v.co.y+=.051*k
            v.co.z-=.078*k
    for j in range(17):
        u=j/8-1;phase=2.719*j
        x=.182*u
        y=.067+.129*cos(u*1.42)
        rows=[(-.879+.064*sin(phase),.0001,.0001,x*.856+.03*cos(phase),y+.082+.033*sin(phase*1.63)),
              (-.759+.031*sin(phase),.021,.024,x*.996,y+.099),
              (-.60,.042,.052,x*1.069,y+.101),
              (-.37,.051,.064,x*1.085,y+.082),
              (-.222,.052,.071,x*1.051,y+.067),
              (-.104,.055,.067,x,y+.035),(.044,.039,.056,x*.988,y),
              (.119,.047,.05,x*.71,y*.67)]
        lock('Shanghai • long mantle',b.hair,rows,None,j,u*1.45)
    # The band finishes with a pair of narrow folded cloth points. The
    # approaching cap draws these down at the same rate as the bow lobes.
    ears=node('Shanghai • ribbon points',b.head)
    for i in (-1,1):
        tube('Tiny folding bow',ears,[(i*.021,.097,.168),(i*.067,.116,.245),
              (i*.096,.132,.322),(i*.111,.169,.38)],[.034,.055,.025,.001],n=14)
    for f,s in [(5199,1),(5215,.99),(5227,.38),(5234,.001)]:key(ears,t(f),s=s)
    # The long side locks are free of the collar during the tumble.
    turns=node('Falling sidelocks',b.head)
    for j in range(8):
        i=-1 if j<4 else 1
        ang=.57*j
        x=i*(.138+.021*sin(j))
        tube('Shanghai • side curl',turns,
            [(x,.011,.055),(x*1.17,.045,-.119),
             (x*1.21,.057,-.216),(x*1.16,.106,-.344),
             (x*1.16,.185+.03*sin(ang),-.466),(x*.924,.196+.047*sin(j),-.56+.09*sin(j*1.88))],
             [.035,.048,.043,.036,.025,.001],n=12)
    turn(turns,(5193,0),(5200,-12),(5208,-35),(5214,-49),
         (5220,-42),(5226,-37),(5231,-38),(5238,0))
    for f,s in [(5207,1),(5217,.816),(5225,.724),(5233,.565),(5243,.21)]:
        key(turns,t(f),s=(1,s,s))
    for o in b.head.children:
        if o.name.startswith('Bangs'):
            for v in o.data.vertices:
                k=smooth((.107-v.co.z)/.206)
                v.co.z-=.02*k
                v.co.y+=.008*k

def draw_in(a):
    """The very same long locks shorten under the cap. Two small wind
    knots sweep through the air a few frames later than the head."""
    for o in a.hair.children:
        if o.type!='MESH':continue
        k=shape(o,'Nape draws in',[(t(f),v) for f,v in
                 [(5205,0),(5210,.058),(5218,.315),(5225,.723),(5232,.93),(5241,1)]])
        for v in k.data:
            if v.co.z<.109:
                u=.109-v.co.z
                k1=smooth(u/.306)
                v.co.z=.109-.275*u-.047*k1
                v.co.x*=1-.193*k1
                v.co.y-=k1*(v.co.y-.177)*.45
    # A close central nape prevents a transparent notch between the cap
    # and the collar at profile angles. Soft tapers overlap the shoulder.
    at=node('Nape • gusset',a.head)
    for f,s in [(5211,.0001),(5223,.57),(5231,1)]:key(at,t(f),s=s)
    turned('Under cap',at,[(-.279,.104,.089,0,.077),(-.221,.128,.113,0,.078),
           (-.136,.166,.152,0,.059),(-.041,.185,.156,0,.053),
           (.077,.185,.144,0,.048)],None,44)
    for f,s in [(5216,1),(5247,.925),(5278,.901),(5307,.89),(5346,1)]:key(a.head,t(f),s=s)
    for i in (-1,1):
        knot=node('Wind knot',a.head,(i*.137,.093,.077))
        for j in range(7):
            phase=tau*j/7
            x=.029*sin(phase);y=.019*cos(phase)
            tipz=-.267-.029*sin(4*phase)
            tube('Water lock',knot,[(0,0,0),(x+.021*i,.052+y,.004),
                (x+.033*i,.105+y,-.027),(x+.047*i,.132+y,-.082),
                (x+.052*i,.152+y,-.138),(x+.047*i,.153+y,-.186),
                (x+.041*i,.156+y,-.225),(x+.021*i,.162+y,tipz)],
                [.015,.031,.037,.039,.037,.031,.022,.0005],n=12)
        for f,s in [(5207,.014),(5217,.123),(5226,.44),(5234,.68),(5245,.89),(5262,.924),(5284,.934),(5291,.996),(5303,1.014),(5322,.939)]:key(knot,t(f),s=s)
        # Delayed pitch of the tied section. Alternate left and right tips
        # around the cap rather than opening a large fan on every footfall.
        poses=[(5218,-5),(5230,1),(5239,-13),(5245,-6),(5251,13),
               (5258,-14),(5265,2),(5271,-8),(5278,4),(5285,-10),
               (5291,27),(5296,14),(5302,-22),(5306,32),(5311,11),
               (5317,29),(5324,9),(5331,16),(5343,3),(5354,18),
               (5372,-9),(5393,36),(5408,-13)]
        for f,r in poses:
            turn(knot,(f+int(i>0),r,i*(4+4*sin(f)),i*(5+5*cos(f*.44))))
        for j,o in enumerate(knot.children):
            k=shape(o,'Tip drag',[(t(f+(j%3)),max(0,(r+8)/42)) for f,r in poses])
            for v in k.data:
                u=smooth(-v.co.z/.249)
                v.co.y+=u*(.167+.028*cos(j*2.06))
                v.co.z+=u*(.042+.027*sin(j*3.59))

def path():
    """The pelvis follows a curved runway. Integrate distance backwards
    from the reach for the petals so its downstream poses stay in place."""
    route=[(5228,93,.025),(5233,90,.036),(5244,74,.054),(5254,48,.063),
           (5265,-2,.057),(5276,-41,.063),(5285,-71,.070),(5298,-90,.078),
           (5304,-90,.042),(5312,-90,.016),(5317,-90,.012)]
    points={}
    x,y=-1.269,0.
    for f in range(5317,5225,-1):
        yaw,s=sample(route,f)
        points[f]=(x,y,yaw)
        x-=s*sin(radians(yaw))
        y+=s*cos(radians(yaw))
    return points

def bob(f):
    # Loading at the body attacks measured by footfalls.py. Lower stance
    # before lift-off; allow the two feet to be airborne through the crest.
    u=(f-5233)%13
    rise=sample([(0,-.116),(2,-.072),(4,.018),(6,.093),(7,.103),
                 (8,.079),(10,-.019),(12,-.092),(13,-.116)],u)[0]
    scale=.55+.45*smooth((f-5234)/29)
    return (.964+rise*scale)+.01*sin((f-5239)*pi/13)

def footprint(a,i,route,offset):
    # One rolling sole per support phase. Load moves from the heel to
    # the toe. The toe does not slide as the travelling hips pass over it.
    for f in range(5230,5309):
        beat=5233+offset+26*floor((f-5233-offset+3)/26)
        age=f-beat
        hipx,hipy,yaw=route[f]
        power=.72+.28*smooth((f-5233)/32)
        pelvis=bob(f)
        if f<5233:pelvis+=.023*(5233-f)
        if f>5300:pelvis+=.095*smooth((f-5300)/8)
        pitch=sample([(-3,-8),(0,0),(3,17),(5,42),(8,57),(11,65),
                      (14,49),(17,19),(20,-12),(22,-11)],age)[0]
        C=Matrix.Rotation(radians(yaw),3,'Z')
        target=beat if age<11 else beat+26
        support=1-smooth((age-4)/5) if age<11 else smooth((age-18)/5)
        advance,lift=sample([(4,-.211,.073),(6,-.327,.229),(8,-.399,.329),
                   (10,-.355,.368),(13,-.107,.317),(15,.11,.251),
                   (17,.319,.208),(20,.39,.118),(22,.292,.048),(23,.23,.012)],age)
        if beat==5220:advance+=.187*smooth((age-13)/6)
        p=Vector((i*(.104+.021*sin((age-6)*.231)), -advance*power,1-pelvis+.088+lift*power))
        B=Matrix.Rotation(radians(pitch),3,'X')
        basis=B
        if support>0 and target in route:
            px,py,bearing=route[target]
            # Ground truth is the toe anchor at midstance. The same target
            # eases the flying foot into support and out through toe-off.
            A=Matrix.Rotation(radians(bearing),3,'Z')
            toe=Vector((px,py,0))+A@Vector((i*.105,-.435 if target==5246 else -.265,0))
            sole=(0,-.206,-.088) if pitch>=0 else (0,.064,-.088)
            anchor=toe+A@Vector((0,.206+sole[1],0))
            ankle=anchor-A@B@Vector(sole)
            stance=C.transposed()@(ankle-Vector((hipx,hipy,pelvis)))+Vector((0,0,1))
            p=p.lerp(stance,support)
            basis=Matrix.Rotation(radians((bearing-yaw)*support),3,'Z')@B
        articulated(t(f),a.leg[i],a.knee[i],a.foot[i],p,(0,-1,.0),basis,leg=True)

def run(a,anchor):
    from autumn import size,move,bend,pose,curl,shadow,camera
    from autumn_stage import backpack
    # The cap inherits the original hairline and the runner retains the
    # exact joints and backpack throughout the underwater inversion.
    visor=ball('Visor',a.head,(0,-.161,.047),(.19,.153,.024),n=36)
    size(visor,(173.83,.00001),(174.17,.083,.07,.014),(174.53,.177,.136,.021))
    for i in (-1,1):
        lathe('Water cuff',a.elbow[i],[(-.273,.043,.053),(-.268,.046,.054),(-.239,.044,.053),(-.222,.042,.049),(-.068,.057,.062),(.018,.055,.057)],n=20)
        lathe('Fitted sleeve',a.arm[i],[(-.363,.059,.061),(-.318,.063,.066),(-.116,.077,.078),(-.018,.075,.081)],n=20)
    backpack(a)
    pivot=node('Airborne centre')
    a.root.parent=pivot
    a.root.animation_data_clear()
    key(a.root,174.3,p=(0,0,-1),s=1)
    bend(a.root,(174.3,0,0,90))
    bend(pivot,(174.3,0,-20),(177.23,0,-4),(178.61,0,-3),(178.9,0,-51),(179.39,0,-182),(179.88,0,-177),(180.44,0,-184))
    move(pivot,(174.3,0,0,1.129),(177.21,-1.269,0,1.119),(178.45,-1.743,0,1.074),(179.13,-2.215,0,.52),(179.88,-2.275,0,-.674),(180.18,-2.277,0,-3.518),(180.35,-2.277,0,-5.065),(180.58,-2.277,0,-6.807))
    carry_doll(a,anchor,pivot,Set.current.basis)
    sh=shadow(.473)
    sh.data.materials[0]=mat(.53)
    # The small cast shadow is made of actual volumes on the runway.
    # Knees and heels have their own moving penumbra lobes.
    patches=[ball('Soft ground • '+part,None,(0,0,-.004),(.1,.1,.006),.53,n=28)
          for part in ('shoulders','back','left heel','right heel')]
    for obj in patches:key(obj,t(5229),s=.000001)
    route=path()
    # Lift in the air already alternates the feet in the first bar.
    # Let the camera take over the horizon as the actor meets the floor.
    # Resolve the handoff in actual space, with one continuous approach,
    # rather than snapping from the doll's depth to the new runway.
    x0,y0=route[5229][:2]
    for f in range(5217,5230):
        u=(f-5216)/13
        x=2.118+(x0-2.118)*smooth(u) - u*(1-u)*(1.21*(1-u)+.29*u)
        y=y0*smooth(u)
        z=3.109-2.043*u+.204*sin(pi*u)-.119*sin(pi*u)**2
        key(pivot,t(f),p=(x,y,z))
    turn(pivot,(5227,0,-48),(5230,0,-21),(5233,0,-5),(5237,0,0),
         (5258,0,0),(5295,0,0),(5305,0,-2),(5317,0,-4))
    turn(a.body,(5209,0),(5219,-3),(5224,-6),(5229,-9))
    turn(a.head,(5203,2),(5214,-2),(5222,-5),(5229,1))
    for f in range(5230,5318):
        x,y,yaw=route[f]
        z=bob(f)
        if f<5233:z+=.023*(5233-f)
        if f>5300:z+=.095*smooth((f-5300)/8)
        if f>5306:z=z+(1.119-z)*smooth((f-5306)/11)
        key(pivot,t(f),p=(x,y,z))
        key(a.root,t(f),r=(0,0,yaw))
        key(sh,t(f),p=(x+.073,y+.033,-.003),r=(0,0,yaw))
        axis=.60-.27*(z-.882)
        s=smooth((f-5230)/6)*(1-smooth((f-5301)/8))
        key(sh,t(f),s=(.379*s+.00001,axis*s+.00001,.007))
        phase=(f-5230)*pi/13
        w=smooth((f-5229)/9)*(1-smooth((f-5306)/10))
        load=cos((f-5233)*tau/13)
        lean=sample([(5230,-8),(5240,-10),(5249,-4),(5259,4),(5277,5),(5294,9),
                     (5303,18),(5317,14)],f)[0]
        turn(a.body,(f,lean+w*(4.4*load+1.1*sin(phase)),w*3.68*sin(phase),
             w*(11.7*cos(phase)-1.15*sin(phase*2))))
        turn(a.head,(f,-2-.57*lean-w*(2.7*load+1.1*sin(phase))-7*smooth((f-5302)/15),
             -w*2.21*sin(phase-.5),-w*7.5*cos(phase-.25)))
    key(pivot,t(5230),s=1)
    key(sh,t(5229),s=.000001)
    turn(a.hair,(5222,-18),(5228,-17),(5236,-5),(5242,9),(5249,-5),
         (5257,3),(5262,-7),(5272,3),(5280,-6),(5288,7),(5296,1),(5301,-4),
         (5307,8),(5316,4),(5326,12),(5354,3),(5376,34),(5394,-6))
    turn(a.skirt,(5211,-1),(5218,-14),(5226,-10),(5232,2,1),(5237,9,1),
         (5247,-4,3),(5255,5,-7),(5262,3,7),(5271,1,-9),(5280,5,8),
         (5289,3,-7),(5298,5,7),(5306,9,-6),(5314,17,3),
         (5371,-15,-5),(5401,0,0))
    size(a.skirt,(173.74,1.19,.89,1.285),(174.3,1.099,.983,1.237),(174.493,1.03,1.179,.946),(174.72,.96,1.16,.827),
         (175.13,.974,1.007,.814),(175.408,1.08,1.016,.846),(175.79,.97,1.071,.801),(176.15,1.027,1.092,.849),
         (176.48,1.12,1.216,.873),(177.11,1.14,1.14,1.04),(179.2,.94,.93,1.12))
    for i in (-1,1):
        turn(a.leg[i],(5219,-4-6*i,2*i),(5224,-9+14*i,2*i),(5227,-6+19*i,1*i))
        turn(a.knee[i],(5221,11+6*i),(5225,25-13*i),(5228,19-8*i))
        turn(a.foot[i],(5221,3-5*i),(5226,10+8*i))
        footprint(a,i,route,0 if i==-1 else 13)
        turn(a.leg[i],(5315,33*i),(5346,-28*i),(5374,23*i),(5386,3*i))
        turn(a.knee[i],(5315,41-31*i),(5365,41+21*i),(5391,7))
        turn(a.foot[i],(5316,9-4*i),(5353,7))
        # Fold the raised arms into a two-beat swing. Clavicle rotation
        # leads the upper arm. The wrist closes a few frames later.
        pose(a,i,(173.86,-37-7*i,-21,7,8),(174.23,-51-7*i,-17,13,8),
             (174.32,-48+8*i,-26,9,6))
        for f in range(5232,5263):
            phase=(f-5229)*pi/13
            extent=.57+.43*smooth((f-5231)/26)
            forward=i*cos(phase)
            sag=cos((f-5234)*tau/13)
            u=(4+4*sag)-extent*(39*forward+5*sin(phase)*i)
            e=-78-17*forward-6*sin((f-5232)*tau/13)
            w=smooth((f-5228)/10)
            u=-48+8*i+(u+48-8*i)*w
            e=-26+(e+26)*w
            v=smooth((f-5256)/7)
            u+=((23 if i==1 else -5)-u)*v
            e+=((-49 if i==1 else -26)-e)*v
            pose(a,i,(t(f),u,e,17+8*forward,8+3*sin(phase)*i,0,-5*i))
        # The two accents do not mirror one another. The near wrist comes
        # to the sternum, folds down, and opens into the reaching gesture.
        near=[(5263,23,-49,8,10),(5268,17,-27,2,11),(5270,10,-19,8,9),
           (5272,-13,-45,8,10),(5276,-65,-82,51,-8),(5279,-66,-86,42,-6),
           (5282,-49,-83,20,6),(5285,-19,-83,31,7),(5288,35,-58,13,11),
           (5291,52,-54,14,9),(5294,16,-87,12,9),(5297,-21,-95,33,6),
           (5300,-47,-106,53,7),(5303,-52,-97,49,8),(5306,-43,-112,58,8),
           (5309,-73,-94,23,7),(5312,-111,-32,3,3),(5316,-111,-12,4,3),
           (5320,-107,-8,2,3),(5325,-108,-12,6,3)]
        far=[(5263,-5,-26,12,9),(5268,18,-32,10,11),(5271,28,-35,12,8),
           (5276,55,-16,5,12),(5280,52,-19,1,11),(5283,22,-40,5,6),
           (5286,-6,-69,12,4),(5288,-31,-112,32,7),(5292,-37,-112,35,5),
           (5295,-39,-116,32,6),(5298,-23,-104,16,5),(5301,31,-66,8,8),
           (5306,33,-44,16,9),(5309,13,-64,13,5),(5312,-55,-106,18,5),
           (5316,-54,-86,19,7),(5319,-26,-89,18,8),(5324,-13,-78,12,9)]
        for f,u,e,wr,out in (near if i==1 else far):
            bank=-31*smooth((f-5270)/6)*(1-smooth((f-5281)/5)) if i==1 else 0
            pose(a,i,(t(f),u,e,wr,out,bank,-3*i))
        curl(a,i,174.3,19,2)
        curl(a,i,174.64,44,1)
        curl(a,i,175.19,62,1)
        curl(a,i,176.63,51,1)
    # On the suspended step the palm folds across the sternum. The
    # forearm crosses the body instead of pointing towards her face.
    from autumn_motion import limb,evaluate
    correction=[]
    for f,w in [(5272,0),(5273,.25),(5274,.53),(5275,.873),(5276,1),
                (5277,1),(5278,1),(5279,1),(5280,.847),(5281,.53),(5282,.29),(5284,0)]:
        evaluate(t(f))
        inside=a.body.matrix_world@Vector((.143,-.342,.442))
        actual=a.hand[1].matrix_world.translation
        correction.append((t(f),(inside-actual)*w))
    limb((a.arm[1],a.elbow[1],a.hand[1]),correction,(.33,.30))
    from lunar import knuckles
    for i in (-1,1):
        knuckles(a,i,[(t(f),v) for f,v in [(5201,.14),(5228,.19),(5238,.56),(5258,.57),
                        (5274,.84),(5285,.78),(5294,.94),(5306,.85),(5310,.0 if i==1 else .8),
                        (5334,.0 if i==1 else .5)]])
    # Reach for the water; the run spills into the existing descent.
    pose(a,1,(177.61,-110,-13,9),(178.3,-111,-16,5),(178.79,-96,-19,-3),(179.45,-171,-5,3),(180.37,-175,-5,-1))
    pose(a,-1,(177.91,-7,-93,-4),(179.06,2,-33),(179.42,-12,-11))
    curl(a,1,176.84,69,1)
    curl(a,1,177.08,9,4)
    curl(a,1,177.29,12,5)
    curl(a,1,178.46,4,7)
    curl(a,1,179.42,11,3)
    bend(a.hand[1],(177.48,3,0,17),(177.93,-12,-2,4),(178.19,-7,1,-5),(178.41,-4,0,7),(178.82,17,0,11),(179.34,3,0,-5))
    for j,knuckle in enumerate(a.finger[1]):
        key(knuckle,178.41,r=((-23,-6,-2,8,19)[j],(50,4,9,11,22)[j],0))
    bend(a.body,(177.34,14),(178.57,28),(179.1,15),(179.5,3))
    bend(a.head,(177.34,-17),(178.18,-5),(179.22,26),(180,-8))
    hems(a)
    from autumn_motion import evaluate
    for f in range(5230,5312,2):
        evaluate(t(f))
        x,y,yaw=route[f]
        weight=smooth((f-5230)/5)*(1-smooth((f-5301)/9))
        for j,obj in enumerate(patches):
            if j<=1:
                p=Vector((x+.16+.11*j,y+.104-.079*j,-.004))
                d=(.279,.356,.006)
            else:
                p=a.foot[1 if j==2 else -1].matrix_world.translation.copy()
                p.z=-.004
                d=(.16,.318,.006)
            key(obj,t(f),p=p,r=(0,0,yaw),s=tuple(max(.000001,h*weight) for h in d))
    dolly(route,pivot)
    camera((177.75,-2.265,1.574,.751),(178.02,-2.475,1.425,.535,0,0,24),(178.32,-2.579,1.587,.463,0,0,8),(178.49,-2.672,1.605,.456,0,0,13),(178.635,-2.974,1.512,.513,0,0,17),(178.704,-3.111,1.317,.633,0,0,14),(178.805,-3.221,.93,.831,0,0,15),(178.889,-3.059,.512,1.059,0,0,6),(179.01,-2.791,.022,1.219,0,0,-4),(179.22,-2.291,-.302,2.894),(179.74,-2.35,-.73,4.53),(180.26,-2.282,-3.406,3.53),(180.58,-2.282,-4.075,3.45))

def dolly(route,pivot):
    """Camera tilt takes over the initial angle. Actual waist travel
    stays on a level runway. Do not remove the vertical impulse in camera."""
    from autumn_motion import evaluate
    chart=[
      # Frame, horizontal and vertical framing, span, orbit, elevation, bank
      (5217,.572,.479,2.675,0,0,0),(5222,.56,.461,2.927,0,0,0),
      (5226,.58,.569,3.334,0,1,-4),(5229,.594,.638,3.617,0,5,-30),
      (5233,.591,.693,3.891,0,9,-50),(5237,.589,.663,3.623,1,16,-49),
      (5243,.562,.599,3.338,3,20,-41),(5249,.544,.564,3.221,5,19,-32),
      (5255,.54,.546,2.971,8,18,-21),(5261,.55,.514,2.847,27,17,-17),
      (5267,.518,.52,2.679,25,16,-9),(5274,.504,.507,2.476,26,15,-6),
      (5280,.488,.522,2.401,21,11,0),(5286,.513,.562,2.141,16,12,0),
      (5291,.542,.679,1.897,10,7,0),(5298,.563,.74,1.688,2,3,0),
      (5305,.573,.837,1.427,0,0,0),(5312,.642,.887,1.439,0,0,0),
      (5317,.724,.918,1.314,0,0,0)]
    for f in range(5217,5318):
        evaluate(t(f))
        u,v,h,yaw,pitch,roll=sample(chart,f)
        A=Euler(ang((-pitch,0,yaw))).to_matrix()@Euler(ang((90,-roll,0))).to_matrix()
        p=pivot.location.copy()
        if f>=5230:p.z=.96+.16*smooth((f-5299)/16)
        centre=p-A@Vector(((u-.5)*h*4/3,(.5-v)*h,0))
        Set.record(t(f),centre.x,centre.z,h,yaw,pitch,roll,centre.y)

def hems(a):
    # Keep the waist fixed. Lift the overlapping underskirt first on
    # one side, then the other. This reacts to the same contact clock.
    for o in a.skirt.children:
        if not o.name.startswith(('Dress','Petticoat')):continue
        delay=1 if o.name.startswith('Petticoat') else 0
        keys=[(t(f),w) for f,w in [(5205,0),(5217,.831),(5225,1),(5232,.864),
                      (5245,.641),(5263,.404),(5281,.56),(5292,.849),(5310,.416),(5342,0)]]
        tuck=shape(o,'Airborne gathering',[(t(f),w) for f,w in [(5207,0),(5214,.612),
                   (5219,.941),(5225,1),(5232,.945),(5239,.477),(5247,0)]])
        for pt in tuck.data:
            x,y,z=pt.co
            u=smooth((-z-.37)/.308)
            pt.co.y-=u*(.245*y+.063)
            pt.co.z-=.042*u-.011*sin(5*atan2(y,x))
        bell=shape(o,'Air in the underskirt',keys)
        for pt in bell.data:
            x,y,z=pt.co
            a0=atan2(y,x);u=smooth(-z/.596)
            bloom=1+u*(-.071+.078*sin(4*a0)+.075*cos(7*a0))+.406*sin(pi*u)
            pt.co=(x*bloom,y*bloom+.078*u,
                   z+u*(.025+.045*cos(5*a0)+.027*sin(7*a0)+.032*sin(a0)))
        for side in (-1,1):
            ts=[(t(f+delay),max(0,side*sin((f-5232)*pi/13))*smooth((f-5209)/12)*(1-smooth((f-5310)/20)))
                for f in range(5208,5332,2)]
            sway=shape(o,'Stride • hem rebound',ts)
            for pt in sway.data:
                x,y,z=pt.co;u=smooth(-z/.647)
                pt.co.z+=u*(.061*side*sin(3*atan2(y,x))+.04*(1-side*sin(atan2(y,x))))
                pt.co.x+=u*.077*side
                pt.co.y+=u*.039*side
