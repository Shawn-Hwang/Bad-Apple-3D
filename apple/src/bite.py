"""Marisa • a moving camera, two anchored hands, and a bite in fruit space."""
from performance import *
from cast import actor,flounce
motion=[(14.8,15.2,.08),(15.2,15.7,1.05),(15.7,16.2,1.35),(16.2,17.7,.32)]
def broom(r):
    broom=node('Birch • flight',r,(0,0,.888),( -3,0,0))
    tube('Shaft',broom,[(0,-1.71,.046),(0,-1.67,.047),(0,-.82,.012),(0,-.21,.004),(0,.39,0),(0,.82,.035)],[.018,.044,.041,.048,.054,.073],None,18)
    tube('Spur',broom,[(0,-1.438,.044),(0,-1.23,-.045),(0,-1.1,-.121)],[.019,.026,.023])
    tube('Binding',broom,[(0,.48,0),(0,.66,.03),(0,.99,.034),(0,1.24,.028),(0,1.58,-.053)],[.069,.114,.192,.202,.051],None,22)
    rng=random.Random(968)
    for k in range(151):
        a=k*2.399
        d=.251*sqrt((1+k)/151)
        x,z=d*sin(a),d*cos(a)
        l=rng.uniform(1.53,1.827)-d*.45
        tube('Birch switch',broom,[(x*.32,.54,z*.31),(x*.55,.795,.037+z*.58),(x*.84,1.069,.05+z*.84),(x,1.318,z+.012),(x*.9,l-.123,z*.91-.03),(x*1.04,l,z-.076+rng.uniform(-.06,.06))],[.017,.025,.033,.03,.017,.0004],None,6)
    for y in (.53,.584,.64):
        rod('Twine',broom,(0,y,0),(0,y+.038,0),.129,.127,None,20)
    for o in broom.children:
        if o.name.startswith(('Binding','Birch switch','Twine')):
            for v in o.data.vertices:
                v.co.y=.51+.82*(v.co.y-.51)
                v.co.z*=.914
    return broom

def millinery(a):
    hat=a.hat
    # Folded felt. The brim is a closed annulus with a laced edge.
    ring=[];n=380
    for radius,h in [(.154,.018),(.218,.018),(.361,.006),(.49,-.007),(.523,-.005),(.538,0),(.532,.011),(.497,.018),(.36,.028),(.239,.051),(.166,.06),(.154,.018)]:
        for k in range(n):
            t=tau*k/n
            wing=sin(t);u=(radius-.154)/.384
            r=radius+u**3*(.009*sin(37*t)+.005*cos(71*t)+.008*cos(3*t))
            z=h+u*u*(.023*sin(3*t+.71)+.012*sin(5*t)-.011*wing+.008*cos(37*t))
            ring.append((r*.92*cos(t),r*wing,z))
    bridge('Felt • curling brim',hat,ring,n,None,False)
    frill=[]
    for r,z in [(.461,.006),(.504,-.043),(.516,-.036),(.486,.009),(.461,.006)]:
        for k in range(n):
            t=tau*k/n
            w=.006*cos(47*t)+.005*sin(94*t)
            frill.append(((r+w)*.92*cos(t),(r+w)*sin(t),z+.023*sin(3*t+.71)+.012*sin(5*t)-.011*sin(t)+w))
    bridge('Felt • box pleats',hat,frill,n,None,False)
    turn('Felt • slouched crown',hat,[(.012,.243,.236),(.084,.241,.224),(.134,.227,.218,0,.002),(.204,.202,.205,0,.03),(.282,.169,.196,.008,.081),(.33,.143,.168,.016,.117),(.371,.102,.117,.02,.147),(.398,.021,.022,.023,.154)],None,88)
    turn('Felt • ribbon',hat,[(.034,.254,.239),(.071,.247,.231),(.092,.245,.232),(.116,.24,.225)],None,72)
    tube('Felt • bent tip',hat,[(.008,.093,.268),(.013,.173,.278),(.02,.252,.296),(.027,.318,.303),(.034,.403,.288),(.045,.50,.256),(.06,.579,.245),(.07,.629,.25)],[.099,.121,.105,.086,.07,.048,.022,.001],None,52)
    a.loops=node('Grosgrain • knot',hat,(.073,-.362,.051))
    ball('Pin',a.loops,(0,0,0),(.044,.048,.034))
    for i in (-1,1):
        p=node('Grosgrain • loop',a.loops,(.012*i,0,.009),(-6+8*i,-40*i,-23*i))
        turn('Taffeta',p,[(-.014,.012,.013),(.043,.039,.054),(.13,.068,.096),(.161,.077,.104),(.174,.059,.087),(.18,.02,.042)],None,32)
    for o in hat.children:
        if o.name.startswith(('Felt • bent','Felt • slouched')):
            for v in o.data.vertices:
                d=ramp(v.co.y,.11,.62)
                v.co.y-=.069*d
                v.co.z-=d*.071
        if o.name.startswith(('Felt • curling','Felt • box')):
            for v in o.data.vertices:
                x,y,z=v.co
                side=ramp(abs(x),.11,.298)
                v.co.z-=ramp(-y,-.04,.21)*(.105*side+.018)*ramp(x*x+y*y,.056,.18)
    # Hair streaming aft with loose tips, windward of the shoulder.
    rng=random.Random(535)
    for j in range(19):
        x=rng.uniform(-.153,.153);y=rng.uniform(.092,.237)
        d=rng.uniform(.327,.494)
        tube('Wind • loose strand',a.hair,[(x*.63,.126,.04),(x,y,-.095),(x*1.12,y+.047,-.25),(x*.96,y+.067,-.302),(x*1.02,y+rng.uniform(.073,.173),-d)],[.016,.022,.014,.008,.0002],None,10)
def ride(a):
    broom(a.root)
    a.skirt.rotation_euler.x=radians(12)
    a.skirt.scale=(1.17,1.36,.678)
    flounce('Flying hem',a.skirt,[(-.54,.39,.37),(-.5,.41,.34),(-.46,.38,.338),(-.29,.273,.241)],None,19,.073,.012)
    a.ties=[]
    for j in [-1,1]:
        a.leg[j].rotation_euler=ang((-59,-24*j,0))
        a.knee[j].rotation_euler=ang((94-j*9,0,0))
        a.foot[j].rotation_euler=ang((15,0,0))
        tail=node('Silk • wind',a.body,(.088*j,.126,.157))
        tube('Waist streamers',tail,[(0,0,0),(j*.07,.135,-.027),(j*.09,.33,-.091),(j*.13,.52,-.17),(j*.24,.68,-.16)],[.032,.029,.022,.016,.001])
        a.ties.append(tail)
    erase_hand(a,1)
    # Lead hand braced on the broom, knuckles over the shaft.
    w=a.hand[1]
    ball('Wrist',w,(0,0,0),(.035,.035,.039),n=26)
    ball('Hand • arch',w,(-.027,0,-.033),(.054,.047,.031),n=28)
    for j in range(4):
        y=(j-1.5)*.022
        tube('Gripping digit',w,[(-.034,y,-.044),(-.068,y,-.059),(-.092,y,-.077),(-.103,y,-.103),(-.101,y,-.121),(-.085,y,-.138)],[.015,.013,.012,.011,.01,.004],None,14)
    tube('Thumb',w,[(0,0,-.015),(.008,-.04,-.054),(-.001,-.051,-.104),(-.026,-.051,-.136)],[.02,.018,.014,.006],None,16)

def build():
    sc=shot(14.8,17.7,'Marisa • First bite',0);invert(0,1)
    a=actor('Marisa',hat='none',hair=.55)
    face(a,True);ride(a);millinery(a);sculpt_hand(a,-1)
    for ob in a.head.children:
        if ob.name.startswith(('Bangs','Fringe')):
            for v in ob.data.vertices:
                v.co.z+=.003*ramp(-v.co.z,-.033,.023)
                v.co.y+=.009*ramp(-v.co.z,-.019,.021)
    for ob in a.hair.children:
        if ob.type=='MESH':
            for v in ob.data.vertices:
                v.co.z-=.058*ramp(-v.co.z,.04,.28)
    for side in (-1,1):
        for j in range(3):
            x=side*(.129+.005*j)
            turn('Wind • fine side lock',a.head,[(-.202-.009*j,.0003,.0003,x,-.089-.013*sin(j*5.11)),(-.182,.007,.008,x,-.092),(-.163,.011,.01,x,-.082),(-.117,.015,.015,x,-.079),(-.083,.011,.011,x,-.048)],None,14)
        # Two folded collar points trail behind the chin, leaving the jaw clear.
        turn('Collar • wing',a.head,[(-.203,.001,.002,.102*side,-.034),(-.170,.022,.022,.10*side,-.040),(-.132,.019,.04,.091*side,-.037),(-.106,.009,.02,.08*side,-.002)],None,16)
    ball('Neck • sternomastoid',a.head,(0,.002,-.166),(.083,.081,.095),n=32)
    # Fabric bow gathers high under the chin.
    # Keep shoulder and back of collar behind the jaw.
    for o in list(a.body.children):
        if o.name.startswith('Butterfly'):
            if o.location.y<0:o.scale*=.775
            else:
                o.scale*=1.58
                o.location.y+=.188
                o.location.z+=.043
    for i in (-1,1):
        v=node('Apron • rear bow',a.root,(i*.105,.32,1.133),(-18+i*8,22*i,0))
        turn('Loop • linen',v,[(-.086,.034,.039),(.01,.055,.079),(.114,.104,.114),(.207,.085,.136),(.232,.066,.091),(.241,.024,.044)],None,24)
    # Staging clock in 30fps. The initial held cel is part of the cut.
    torso=[(444,55,24,-5,49),(458,55,24,-5,49),(464,41,29,-7,54),(478,29,38,-12,55),(488,28,36,-13,48),(497,30,36,-15,45),(503,33,39,-16,49),(507,34,44,-16,52),(513,34,45,-14,55),(520,32,41,-12,49),(526,31,38,-11,48),(533,29,34,-13,53)]
    mouth=[(444,0,0),(488,.018,.04),(495,.146,.108),(501,.69,.081),(505,.911,0),(507,.775,.04),(510,.438,.08),(514,.12,.15),(517,.01,.27),(522,0,.45),(527,.103,.17),(532,.05,.07)]
    # Anchor points are distances from the animated maxilla, in metres.
    hand=[(474,-.134,-.38,-.149,30,24,16),(480,-.101,-.219,-.103,2,36,11),(485,-.092,-.194,-.108,-2,40,10),(491,-.061,-.151,-.088,-9,42,7),(497,-.029,-.112,-.087,-12,39,4),(502,-.012,-.08,-.068,-14,37,1),(505,-.004,-.0585,-.057,-18,39,0),(509,0,-.038,-.045,-16,44,0),(513,0,-.017,-.039,-14,46.5,0),(521,0,-.018,-.039,-14,44.5,0),(525,-.009,-.034,-.052,-18,46,0),(529,-.017,-.079,-.066,-16,37,1),(533,-.027,-.099,-.081,-14,38,1)]
    carry=[(444,-.189,-.703,.723,136,21,37),(458,-.189,-.703,.723,136,21,37),(462,-.168,-.702,.832,129,45,56),(468,-.172,-.816,1.131,87,44,32),(474,-.131,-.819,1.339,48,37,19),(480,-.103,-.724,1.414,12,36,15)]
    dolly=[(444,269,218,.411,.1),(458,269,218,.411,.1),(460,141,207,.453,.512),(461,48,194,.504,.81),(464,-317,168,.653,.76),(469,-573,142,1.086,.39),(473,-462,178,1.116,.36),(477,-160,151,.854,.67),(480,34,133,.755,.66),(484,181,145,.722,.51),(490,244,177,.686,.32),(494,248,191,.67,.31),(498,243,204,.653,.27),(502,254,214,.65,.27),(506,268,228,.65,.27),(511,278,245,.666,.27),(515,274,259,.735,.31),(520,266,257,.823,.31),(523,251,247,.944,.36),(526,248,230,1.154,.45),(529,249,212,1.412,.47),(533,249,184,1.92,.51)]
    rail=[(460,-.47,.809),(463,-.03,.884),(466,.498,1.017),(469,.762,1.037),(473,.779,1.086),(475,.609,1.129),(477,.358,1.126),(479,-.114,1.235),(481,-.429,1.384)]
    # Distant stars, built as small octahedra and revealed on the dolly out.
    rng=random.Random(92995)
    star=node('Stars')
    for layer,tone in enumerate((.15,.26,.42)):
        vs=[];fs=[]
        for k in range((56,41,17)[layer]):
            centre=Vector((-3-layer,rng.uniform(-1.95,.75),rng.uniform(.62,2.43)))
            r=rng.uniform(.002,.005)
            j=len(vs)
            vs.extend(centre+Vector(v)*r for v in ((1,0,0),(-1,0,0),(0,1,0),(0,0,1),(0,-1,0),(0,0,-1)))
            for b in range(4):
                fs.extend([(j,j+2+b,j+2+(b+1)%4),(j+1,j+2+(b+1)%4,j+2+b)])
        o=mesh('Stardust',star,vs,fs,tone)
        o.shape_key_add(name='Night')
        k=o.shape_key_add(name='Emerge')
        for c in range(0,len(vs),6):
            for v in o.data.shape_keys.key_blocks[0].data[c:c+6]:v.co=(vs[c]+vs[c+1])*.5
        setval(k,518,0);setval(k,531,1)
    for n in range(886,1065):
        f=1+n*.5
        lean,pitch,slope,wind=track(f,torso)
        w=.244*(max(458,f)-458)
        base=Vector((0,0,1));sp=rx(lean);pitch-=15*ramp(f,468,490)*(1-ramp(f,510,531))+9*ramp(f,510,531);R=rx(pitch)
        head=base+sp@Vector((0,0,.815))
        act(a.body,f,rot=(lean,0,0));trans(a.head,f,None,sp.transposed()@R)
        trans(a.hat,f,R.transposed()@Vector((0,.009,.064)),R.transposed()@rx(slope-4.1)@rz(3*sin(w)),(1,1,.855))
        act(a.loops,f,rot=(-13+35*cos(w*1.32),7,41*sin(w*1.1)),scale=(.882,.95,.70))
        act(a.hair,f,rot=(wind-pitch-26,3*cos(w),2*sin(w*.9)),scale=(.94,1.01,1.08))
        for i,tail in zip((-1,1),a.ties):act(tail,f,rot=(-lean+5+6*i+5*sin(w+i),0,5*i))
        jaw,press=track(f,mouth);expression(a,f,jaw*.37,press)
        lip=head+R@a.lip.location
        x,y,z,phi,tilt,spin=track(f,hand)
        j,k,l,d,e,g=track(f,carry)
        m=ramp(f,472,480)
        # Arc about the upper lip; the lower jaw closes as the cheek yields.
        contact=track(f,[(501,.114,.033),(503,.096,.03),(505,.081,.028),(506,.077,.027),(508,.070,.026),(510,.061,.0245),(513,.054,.0235),(520,.054,.023),(523,.059,.026),(526,.079,.033),(529,.106,.044)])
        adjust=ramp(f,498,504)*(1-ramp(f,524,531))
        shift=R@Vector((0,-contact[0],-contact[1]))
        y+=(shift.y-y)*adjust+(.00332-.00032*ramp(f,506,509)+.0014*ramp(f,510,514))*ramp(f,502,505)*(1-ramp(f,520,524))
        z+=(shift.z-z)*adjust-(.0017+.0024*ramp(f,506,513))*ramp(f,502,505)*(1-ramp(f,520,524))
        target=Vector((j,k,l)).lerp(lip+Vector((x,y,z)),m)
        act(a.arm[-1],f,(-.17,-.048*ramp(f,478,504),.518))
        solve(a,1,f,base,sp,Vector((.052,-.648,1.036)),Matrix.Identity(3),.28,-.37)
        centre,fore,elbow,err=pose_fruit(a,-1,f,base,sp,target,d+(phi-d)*m,e+(tilt-e)*m,g+(spin-g)*m,0,.37,-.39-1.59*(1-ramp(f,458,465)))
        setval(a.seal,f,ramp(f,507,512)*(1-ramp(f,521,524)))
        setval(a.bite,f,track(f,[(504,0),(505,.046),(506,.171),(508,.405),(510,.702),(513,.979),(520,.983),(526,1)])[0])
        u,v,h,blur=track(f,dolly)
        pan=centre+Vector((0,(256-u)*h/384,(v-192)*h/384))
        y,z=track(f,rail)
        pan=pan.lerp(Vector((0,y,z)),ramp(f,460,464)*(1-ramp(f,476,480)))
        focus(f,pan,(256,192),h,90,blur)
        if f in (445,463,474,480,484,495,504,505,508,514,521,529):
            print('Hold',f,round(err,4),tuple(round(x,3) for x in (centre-lip)),flush=True)
