"""The opening movement. All gestural timing is in seconds on the shared clock."""
from stage import *
from cast import actor,flounce,bow
from types import SimpleNamespace
def turns(obj,*rows,linear=False):
    for t,x,y,z in rows:key(obj,t,r=(x,y,z),linear=linear)
def lens(*rows):
    for row in rows:cam(*row)
def focus(*rows):
    for row in rows:fx(*row)
def fruit(parent=None,c=None,core=False):
    obj=node('Calyx • core' if core else 'Orchard apple',parent)
    if not core:
        profile=[(-.059,0),(-.065,.017),(-.073,.029),(-.073,.038),(-.068,.049),(-.058,.059),(-.039,.069),(-.012,.079),(.013,.083),(.031,.082),(.049,.077),(.06,.068),(.067,.057),(.070,.046),(.069,.033),(.065,.023),(.058,.013),(.053,.007),(.052,0)]
    else:
        profile=[(-.076,0),(-.078,.021),(-.074,.037),(-.062,.056),(-.057,.051),(-.052,.037),(-.037,.029),(-.019,.025),(.008,.023),(.027,.025),(.045,.031),(.058,.047),(.064,.05),(.067,.037),(.066,.021),(.059,0)]
    vs=[];n=56
    for z,r in profile:
        for i in range(n):
            ang=i*tau/n;rib=sin(ang*5+z*4)
            rr=r*(1+.022*rib+.019*cos(ang+.62)+(.039*sin(3*ang+z*72) if core else 0))
            vs.append((rr*cos(ang)-.075*z,rr*sin(ang),z+rib*z*.038+sin(ang)*r*.041))
    bridge('Five-lobed pome',obj,vs,n,c)
    tube('Pedicel',obj,[(0,0,.046),(.003,0,.072),(.002,.002,.085),(-.003,.004,.101)],[.0062,.005,.004,.0047],c,14)
    return obj
def pose(a,i,t,u,e,w=0,spread=0,twist=0,swivel=0):
    key(a.arm[i],t,r=(u,-i*spread,swivel))
    key(a.elbow[i],t,r=(e,0,0))
    wrist=Euler((radians(w),0,0)).to_matrix()@Euler((0,0,radians(twist))).to_matrix()
    key(a.hand[i],t,r=tuple(degrees(v) for v in wrist.to_euler()))
def fingers(a,i,t,curl,spread=1):
    for j,f in enumerate(a.finger[i]):
        key(f,t,r=((-25*spread if j==0 else (j-2.3)*6*spread),i*curl*(.45 if j==0 else .81+.07*j),0))
def palm(a,i,c=None):
    grip=node('Palm contact',a.elbow[i],(0,0,-.30))
    apple=node("Orchard apple",grip);apple.location=(0,-.087,-.096);apple.rotation_euler=ang((91,-8,-7))
    return grip,apple
def hold(a,i,g,t,fwd,z,angle=-90,spread=0,swivel=0):
    # Solve flexion in sagittal plane. Wrist follows the changing pitch of the fruit.
    e=-acos(max(-1,min(1,(fwd*fwd+(1.53-z)**2-.33**2-.3**2)/(.66*.30))))
    u=degrees(-atan2(fwd,1.53-z)-atan2(.3*sin(e),.33+.3*cos(e)));e=degrees(e)
    w=angle-u-e
    key(g,t,r=(w,0,0));pose(a,i,t,u,e,w,spread,84*i,swivel)
def ribbon_sleeve(a,i,opening_fold=False):
    # A detached sleeve has a suspended fold. Pivot about forearm to keep fold hanging.
    e=a.elbow[i]
    hang=node('Gravity • sleeve',e,(0,0,-.173))
    for o in list(e.children):
        if o.name.startswith('Bell sleeve'):
            bpy.data.objects.remove(o,do_unlink=True)
    # cuff, narrower at elbow
    lathe('Detached silk',e,[(-.304,.078,.094),(-.286,.081,.095),(-.226,.08,.09),(-.121,.082,.085),(.03,.081,.086)],None,24)
    wide=[(-.364,.091,.126,.014),(-.338,.116,.147,.014),(-.295,.129,.151,.012),(-.092,.090,.149),(.01,.079,.138),(.037,.067,.116)]
    slim=[(-.364,.073,.126,.014),(-.348,.081,.147,.014),(-.265,.094,.151,.012),(-.092,.087,.149),(.01,.079,.138),(.037,.067,.116)]
    flounce('Hanging fold',hang,wide if opening_fold else slim,None,14,.021,.006)
    return hang
def refine_ribbons(a,first=True):
    # The shide trail behind her in the pullback and settle against her back.
    for o in a.body.children:
        if o.name.startswith('Trailing cord'):
            for t,w in [(0,.66),(3.2,.97),(4.3,1.31),(4.95,1.17),(5.51,1.39),(6.3,1.19),(6.85,1.24),(7.47,.59),(8.33,.42),(10.1,.41),(11.36,.89),(11.88,.41)]:
                key(o,t,s=(1,w if first else .45,1))
    for i,o in enumerate([o for o in a.head.children if o.name.startswith('Temple ribbon')]):
        for t,v in [(6.4,-3),(7.38,1),(7.9,-6),(9.6,-8),(10.41,-10),(10.96,-29),(11.26,-45),(11.5,-41),(11.72,-12),(11.98,-2)]:
            key(o,t,r=((v+4*i) if first else -6,0,0))
    for j,o in enumerate([o for o in a.hair.children if o.name.startswith('Layered tress')]):
        for t,v in [(3.25,4),(4.08,-4),(4.9,4),(5.67,-6),(6.36,4),(7.35,8),(7.85,-3),(8.41,2),(9.79,-2),(10.52,-1),(11.33,8),(11.74,-7),(12.05,6)]:
            key(o,t+.045*sin(j*5.2),r=(v*(.51+.49*sin(j*3.5)),v*.34*cos(j*1.1),0))
    if first:
        for t,az in [(1.21,0),(4.1,2),(5.1,-3),(6.73,0),(7.44,11),(8.26,9),(10.31,7),(11.42,-3),(12.09,-9)]:
            key(a.hat,t,r=(6*cos(t*2),-3,az),s=(.78,.79,.93 if t<7.5 else .7))
    else:a.hat.scale=(.79,.65,.86)
    # Narrow pointed, irregular fine strands above the eyes.
    rng=random.Random(150)
    for j in range(17):
        u=(j-8)*.016;L=rng.uniform(.012,.073)
        y=-.206+.048*(abs(u)/.128)**2
        tube('Wisp',a.head,[(u,y+.04,.105),(u*.98,y,.057),(u*.98,y-.003,.011),(u+.008,y-rng.uniform(.006,.028),.005-L)],[.018,.014,.01,.0004],n=7)
    for o in a.head.children:
        if o.name.startswith('Crown') or o.name.startswith('Bangs'):
            o.scale.y=.977
    a.hair.scale=(.96,1.018,.885)
    # Round the profile under the bangs and down the occipital parting.
    ball('Hair • rosette',a.head,(0,.043,.046),(.185,.186,.184),n=52)
    ball('Hair • silhouette',a.head,(0,-.021,.048),(.173,.185,.177),n=56)
    ball('Collar inset',a.body,(0,.008,.645),(.071,.081,.115),n=18)
    for obj in a.head.children:
        if obj.name.startswith('Bangs') or obj.name.startswith('Wisp'):
            for v in obj.data.vertices:
                z,x,y=v.co.z,v.co.x,v.co.y
                v.co.y+=.014*exp(-((z-.072)/.031)**2)
                if z<0:v.co.y+=z*.178
        if obj.name.startswith('Nose'):obj.scale.y=.977

def opening(arc=False):
    if arc==2:sc=shot(14.8,26.7,'03   Night flight',0)
    elif arc:sc=shot(12.2,14.8,'02   Updraft',0)
    else:sc=shot(0,12.20,'01   Offering',0)
    invert(0,0);invert(443/30,0);invert(444/30,1)
    sc['long_take_start']=1;sc['long_take_end']=801
    a=actor('Reimu')
    refine_ribbons(a)
    g,apple=palm(a,1);drape=ribbon_sleeve(a,1,True)
    leftfold=ribbon_sleeve(a,-1,True)
    for j in range(16):
        t=60/138*j+.027
        key(leftfold,t,r=(6-24*cos((t-1.332)*tau/(240/138)-.73),6.9*cos((t-1.332)*tau/(240/138)-1),0))
    key(leftfold,7.35,r=(11,0,0));key(leftfold,11.41,r=(9,-5,0));key(leftfold,12.07,r=(-7,4,0))
    # Stay squared up to the lens. A single orbit starts after the last step.
    for t in [0,1.27,1.68,2.1,2.8,3.5,4.2,5,5.9,6.34,6.72,6.81]:
        cam(t,0,1.505+.028*exp(-((t-1.95)/.48)**2)-.109*min(1,max(0,(t-2.99)*1.29))*(1-min(1,max(0,(t-6.24)*1.93))),scale_at(t),yaw=-90)
    cam(6.97,-.009,1.494,1.197,-87)
    cam(7.13,-.098,1.503,1.146,-47)
    key(a.root,7.29,p=(0,0,0),r=(0,0,-90))
    for i in (-1,1):
        key(a.leg[i],7.29,r=(i*4,0,0));key(a.knee[i],7.29,r=(3,0,0))
    turns(a.body,(7.3,1,0,-4),(8,0,0,0),(10.4,0,0,0),(11.27,6,0,2),(11.53,7,0,1),(11.97,-6,0,0),(12.18,-4,0,-3))
    turns(a.head,(7.43,11,0,0),(8.63,12,-1,2),(9.69,7,0,1),(10.27,9,0,0),(10.71,11,1,-8),(11.19,16,1,-11),(11.43,15,0,-6),(11.73,-7,0,0),(11.93,-22,-2,2),(12.2,-25,0,3))
    turns(a.hair,(7.45,-7,2,-4),(8,-13,0,1),(9.8,-7,0,0),(10.6,-11,0,0),(11.2,-6,0,14),(11.55,-21,0,-2),(11.86,17,0,0),(12.15,10,0,0))
    for t,j in [(7.43,4),(7.6,-1),(8,3),(10,0),(11.5,9),(12,-6)]:
        key(a.skirt,t,r=(0,j*.35,j*2))

    for t,u,e,x in [(7.64,-5,-20,4),(9.93,-2,-16,5),(11.27,6,-10,7),(11.98,28,-10,11)]:
        pose(a,-1,t,u,e,0,x);fingers(a,-1,t,14,1)
    for t,f,z,phi,sp in [(6.69,.045,.912,-34,7),(7.04,.116,.936,-48,5),(7.31,.255,.978,-71,3),(7.61,.433,1.227,-84,0),(8.09,.431,1.245,-87,0),(8.56,.395,1.315,-88,0),(9.04,.339,1.392,-92,0),(9.57,.265,1.478,-94,0),(9.77,.236,1.504,-95,0),(10.06,.236,1.506,-93,0),(10.43,.244,1.488,-91,0),(10.62,.273,1.466,-91,0),(10.87,.334,1.363,-87,1),(11.07,.406,1.224,-85,0),(11.31,.348,1.051,-78,2),(11.53,.24,.982,-61,3),(11.65,.39,1.085,-73,1),(11.793,.583,1.415,-83,0),(11.89,.613,1.591,-105,0),(12.07,.408,1.985,-146,0),(12.2,.327,2.051,-153,0)]:
        hold(a,1,g,t,f-(.049 if 7.4<t<11 else 0),z+(.055-.038*exp(-((t-9.83)/.71)**2) if 7.4<t<11 else 0),phi,sp)
        e=a.elbow[1].rotation_euler.x;u=a.arm[1].rotation_euler.x
        key(drape,t,r=(-degrees(u+e)+(8 if t>11.7 else 0),0,0))
    for t,c,sp in [(0,35,.5),(7.61,45,.5),(9.3,51,.42),(11.65,46,.45),(11.95,17,.79),(12.08,-9,1.7)]:
        fingers(a,1,t,c,sp)
    for t in (0,6.88,7.32,9.75,11.68,11.91):
        key(apple,t,r=(91 if t<11 else 87,-9+4*sin(t*3),-6-(9 if t>9 else 0)))
    key(apple,11.933,p=(0,-.087,-.096))
    for t,x,z,h,y in [(7.29,-.203,1.521,1.135,-7),(7.57,-.25,1.609,1.134,0),(7.97,-.247,1.61,1.075,0),(8.77,-.231,1.651,.956,0),(9.8,-.204,1.672,.823,0),(10.41,-.204,1.672,.812,0),(10.88,-.209,1.674,.842,0),(11.27,-.163,1.756,.904,0),(11.59,-.23,1.718,.849,0),(11.82,-.531,1.663,.796,0),(11.946,-.495,1.765,.789,0),(12.033,-.48,1.927,.775,0)]:
        cam(t,x,z,h,y)
    focus((0,0),(1.38,.5),(2.07,2.2),(3.42,.85),(5.55,.45),(7.15,1.86),(7.61,.25),(10.67,.25),(11.12,1.13),(11.58,2.3),(11.947,4.34),(12.067,6.1),(12.2,.8))
    from overlap import walk,follow_through
    walk(a,g,drape)
    from grasp import cradle
    cradle(a,1)
    # Roll into the profile with a soft recoil. The centre of the body
    # keeps moving underneath the head while she examines the fruit.
    key(a.hat,6.85,p=(0,0,0))
    for t,x,y,h,soft in [(7.24,1.,0,0,.885),(7.54,2.2,.62,-4,.80),(7.86,1.,-.8,3,.79),(8.29,2.7,.34,-2,.796),(8.74,2.1,-.25,2,.80),(9.17,2.6,.78,-2,.784),(9.63,3.1,-.65,1,.789),(10.11,3,.48,-2,.79),(10.45,3.5,-.26,1,.78),(10.87,5,.51,-3,.82),(11.3,6,0,1,.885)]:
        key(a.body,t,r=(x,y,0))
        key(a.hair,t,s=(.96,.98,soft),r=(-12+h,y*4,0))
        key(a.hat,t,p=(0,-.073,.027),r=(14,-2,8+2*h))
    for j,o in enumerate(a.hair.children):
        if o.name.startswith('Layered tress'):
            for v in o.data.vertices:
                r=min(1,max(0,-v.co.z/.44))**3
                v.co.y+=r*(-.024+.051*cos(3.82*j))
                v.co.z+=r*(.027*sin(1.72*j))
    key(a.hat,11.92,p=(0,0,0))
    for t in (7.62,8.05,8.56,9.33,9.82,10.63,11.34):
        key(a.arm[-1],t,r=(14+4*cos(t*7),5,0))
        key(a.elbow[-1],t,r=(-24-4*cos(t*7),0,0))
        key(a.hand[-1],t,r=(24,0,-74))
    follow_through(a,0,12.27,.78)
    from procession import launch
    launch(a,g,apple)
    key(a.root,13.4,s=1);key(a.root,14.1,s=.00001)
    flight(apple)
def scale_at(t):
    for left,right in zip(_scale,_scale[1:]):
        if t<=right[0]:return left[1]+(right[1]-left[1])*(t-left[0])/(right[0]-left[0])
    return _scale[-1][1]
_scale=[(0,.07),(1.27,.11),(1.68,.273),(2.1,.412),(2.8,.675),(3.5,1.005),(4.2,1.386),(5,1.485),(6.34,1.45),(6.94,1.216),(7.57,1.096)]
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
    return broom
def rider(c=None):
    rig=node('Flight rig')
    a=actor('Marisa',c=c,hair=.55);a.root.parent=rig
    a.root.rotation_euler.z=-pi/2
    stick=broom(a.root)
    a.skirt.rotation_euler.x=radians(12)
    a.skirt.scale=(1.17,1.36,.678)
    a.body.rotation_euler.x=radians(16)
    a.hair.rotation_euler.x=radians(42)
    a.hat.scale=(1.09,1.12,1.18)
    # The upstream brim lifts around the embroidered bow.
    for o in a.hat.children:
        if o.name.startswith('Wide brim'):
            for v in o.data.vertices:
                v.co.z+=.126*max(0,-v.co.y/.52)**3
        if o.name.startswith('Butterfly'):
            o.location.y=-.341;o.location.z=.228
            o.rotation_euler.y=radians(18);o.rotation_euler.z=radians(43);o.scale=(.431,.52,.415)
    for i in (-1,1):
        a.leg[i].rotation_euler=ang((-59,-24*i,0))
        a.knee[i].rotation_euler=ang((76,0,0))
        a.foot[i].rotation_euler=ang((18,0,0))
        fingers(a,i,0,54)
    pose(a,1,0,-9,-13,42,0)
    pose(a,-1,0,-35,-65,10)
    # A braided cuff and voluminous gauze trailing over the broom.
    flounce('Flying hem',a.skirt,[(-.54,.39,.37),(-.5,.41,.34),(-.46,.38,.338),(-.29,.273,.241)],c,19,.073,.012)
    # Windblown waist ties
    ties=[]
    for j in [-1,1]:
        tail=node('Silk • wind',a.body,(.088*j,.126,.157))
        tube('Waist streamers',tail,[(0,0,0),(j*.07,.135,-.027),(j*.09,.33,-.091),(j*.13,.52,-.17),(j*.24,.68,-.16)],[.037,.034,.027,.021,.006])
        ties.append(tail)
    return a,rig,stick,ties
def sit(a,rig,ties,t0,end,basez=0):
    for j in range(ceil((end-t0)*3)+1):
        t=t0+j/3;w=sin(j*1.37)
        key(rig,t,p=(0,0,basez+.036*w),r=(1.8*cos(j*.87),1.55*sin(j*.83),0))
        key(a.hair,t,r=(14+8*w,3*sin(j),5*w))
        key(a.hat,t,r=(-9+5*cos(j),2*w,-6+7*w))
        for i in (-1,1):
            key(ties[(i+1)//2],t,r=(w*8*i-7+7*i,0,8*w),s=(1,.79,1))
            key(a.knee[i],t,r=(98+8*i*w+5*cos(j*.83)+i*9,0,0))
            key(a.foot[i],t,r=(16+w*10,0,0))
    for i in [-1,1]:
        key(a.leg[i],t0,r=(-59,-24*i,0))
        key(a.leg[i],end,r=(-63,-24*i,0))
def stars(start,end,seed=631,density=380):
    rng=random.Random(seed)
    sky=node('Parallax • night')
    for j in range(density):
        p=(rng.uniform(-9,7),rng.uniform(6,12),rng.uniform(-4.1,6.2))
        rad=rng.uniform(.003,.012)
        dot=ball('Star',sky,p,rad,rng.uniform(.27,.93),n=6)
        for t,l in [(start,1),(21.18,2),(21.82,14),(22.22,3),(22.64,1),(end,1)]:
            key(dot,t,s=(rad*l,rad,rad))
    key(sky,start,p=(-1,0,0));key(sky,21.18,p=(0,0,0));key(sky,22.24,p=(1.9,0,.16));key(sky,end,p=(2.34,0,.42))
def castle():
    c=node('Scarlet mansion',None,(0,4,0))
    box('Hall',c,(0,0,-.448),(1.046,.29,.79))
    for j,(x,height,r) in enumerate([(-1.012,.62,.109),(-.42,.812,.234),(0,.49,.134),(.981,.461,.112)]):
        rod('Turret',c,(x,0,-.38),(x,0,height),r,r,n=8)
        rod('Cornice',c,(x,0,height-.031),(x,0,height),r*1.09,n=8)
        rod('Roof',c,(x,0,height),(x,0,height+.207),r*1.08,.008,n=8)
        if j==1:
            ball('Dome',c,(x,0,height),(.211,.211,.187))
            rod('Finial',c,(x,0,height+.16),(x,0,height+.315),.018)
            rod('Cross',c,(x-.061,0,height+.26),(x+.061,0,height+.26),.015)
    for t,x,z,k in [(21.56,-4,-2.2,.54),(22.05,-2.34,-.657,.83),(22.88,-2.188,-.435,1),(24,-2.154,-.437,1.02),(24.8,-1.93,-.46,1.24),(25.16,-2.54,-1.88,1.41)]:
        key(c,t,p=(x,4,z),s=k)
def flight(original):
    # The rider and the night sky arrive on the same dolly as the first
    # actor. The same five-lobed fruit stays in free flight until contact.
    from procession import receive
    prior=set(bpy.context.scene.objects)
    a,rig,stick,ties=rider();sit(a,rig,ties,14.8,26.5)
    stars(14.8,25.35);castle()
    sky=bpy.context.scene.objects['Parallax • night']
    key(sky,25.28,p=(2.32,0,.39))
    key(sky,25.75,p=(2.29,0,.433),s=1)
    key(sky,26.30,p=(2.31,0,.447),s=1)
    for o in sky.children:
        key(o,25.38,s=o.scale)
        key(o,25.65,s=0)
    for t,r,az in [(24.5,0,0),(25.3,17,20),(25.68,27,53),(26.35,31,69),(26.73,22,84)]:
        key(stick,t,r=(-3+r,0,-az))
    for t,bx,hx,hz in [(14.8,47,15,9),(15.28,47,15,9),(15.8,14,6,3),(16.14,10,4,-2),(16.92,13,19,-6),(17.35,12,6,2),(18.05,17,-18,3),(19.4,21,-25,0),(20.83,19,-22,3),(21.34,21,-21,11),(21.96,9,-8,46),(22.52,4,-4,10),(23.73,6,-5,-7),(24.8,4,3,1),(25.56,3,13,1),(26.5,2,14,0)]:
        key(a.body,t,r=(bx,0,0))
        key(a.head,t,r=(hx,0,hz))
        pose(a,1,t,7 if t>25 else -33-bx if t>18 else -15 if t>15.3 else -8,-13,32+bx,-9,-27)
    g=node('Night flight • palm',a.elbow[-1],(0,0,-.30))
    apple=node('Catch • hold • drop',g)
    for t,u,e,w in [(14.8,-78,22,2),(15.27,-78,22,2),(15.63,-14,-33,-19),(16.09,-16,-113,-12),(16.37,-25,-116,-4),(16.79,-43,-121,1),(16.97,-49,-127,2),(17.25,-47,-125,3),(17.59,-36,-123,0),(17.82,-29,-127,1),(18.29,-9,-125,-7),(19.62,-9,-122,-6),(20.91,-6,-120,-8),(21.91,-10,-94,7),(22.45,-8,-79,1),(23.82,-12,-82,12),(24.6,-8,-63,34),(25.15,-25,-74,34),(25.48,-57,-68,56),(25.77,-65,-56,49),(26.1,-67,-52,48),(26.277,-66,-54,50),(26.45,-78,-38,35),(26.7,-82,-33,34)]:
        pose(a,-1,t,u,e,w,0,(48 if t>25.16 else -61));key(g,t,r=(w,0,0))
    for t,c,s in [(14.8,69,.56),(16.1,52,.6),(16.91,58,.5),(17.93,43,.56),(24.68,71,.61),(25.31,56,.77)]:
        fingers(a,-1,t,c,s)
    apple.location=(0,-.017,-.104)
    turns(apple,(14.8,9,4,19),(15.28,9,4,19),(16.12,115,0,0),(16.9,124,-9,19))
    for t,k in [(14.8,1.02),(16.92,1.05)]:key(apple,t,s=k,p=(0,-.017,-.104))
    core=apple
    for t,k in [(17.11,.88),(24.8,.88),(25.27,1)]:
        key(core,t,s=k,p=(0,-.031,-.101),r=(128 if t<24 else 26,0,0))
    # As the rider rolls into the turn her legs swing behind the grip,
    # leaving the fruit's downward path clear.
    for i in (-1,1):
        for t,rot in [(24.72,-61),(25.24,-51),(25.61,-35),(26.14,-23),(26.42,-11),(26.61,-3),(26.73,-2)]:
            key(a.leg[i],t,r=(rot,-26*i,0))
    for o in a.elbow[-1].children:
        if o.name.startswith('Forearm'):
            for v in o.data.vertices:
                v.co.x*=1.08;v.co.y*=1.105
    ball('Carpal • transition',a.hand[-1],(0,0,-.019),(.034,.039,.046))
    for o in a.elbow[-1].children:
        if o.name.startswith('Forearm'):
            for v in o.data.vertices:
                if v.co.z<-.289:
                    v.co.z+=.017
                    v.co.y*=.876
    # At the pinch the thumb opposes the index. The fingers extend one
    # after another. A separate ballistic transform takes over after release.
    from gesture import hand_details
    pads=hand_details(a,-1)
    for bone in a.finger[-1]:
        for part in bone.children:
            if part.name.startswith('Digit'):part.scale=(.922,.926,1.)
    for pad in pads:
        pad.value=.21;pad.keyframe_insert('value',frame=frame(24.63))
    # Pinch with opposing thumb and index. The ring and little fingers
    # hang clear of the fruit, followed by an offset knuckle extension.
    for t,bend,tw in [(25.5,48,54),(25.72,54,61),(26.1,53,59),(26.27,55,57),(26.4,56,58),(26.56,59,60),(26.7,61,58)]:
        wrist=Euler((radians(bend),0,0)).to_matrix()@Euler((0,0,radians(tw))).to_matrix()
        key(a.hand[-1],t,r=tuple(degrees(v) for v in wrist.to_euler('XYZ',a.hand[-1].rotation_euler)))
    for j,bone in enumerate(a.finger[-1]):
        for t,b in [(24.92,1),(25.65,1.26 if j==0 else 1.12),(26.5,1.26 if j==0 else 1.12)]:key(bone,t,s=(1,1,b))
    for t,x,z in [(14.8,0,0),(21.23,0,0),(21.91,1.07,-.04),(22.62,1.24,.021),(23.71,1.26,.021),(24.77,1.34,.021),(25.4,1.58,.021),(26.5,1.58,.021)]:
        key(a.root,t,p=(x,0,z))
    turns(a.root,(14.8,0,0,-90),(15.35,0,0,-90),(15.75,0,0,-97),(16.34,0,0,-92),(21.08,0,0,-90),(21.55,0,0,-117),(22.01,0,0,-146),(22.45,0,0,-157),(24.66,0,0,-163),(25.21,0,0,-161),(25.42,0,0,-131),(25.68,0,0,-93),(26.34,0,0,-93),(26.73,0,0,-90))
    # Solve an opposition pinch in space, keeping the suspended fingers
    # on slightly different planes. Uncurl the index before the outer fingers.
    tip=Vector((0,0,-1))
    for f in [766,769,774,779,784,788,790,792,794,797,799,802]:
        bpy.context.scene.frame_set(f)
        palmw=a.hand[-1].matrix_world.to_3x3().normalized().transposed()
        for j,bone in enumerate(a.finger[-1]):
            folded=Vector([(-.46,-.03,-1),(.33,.22,-1),(-.47,.03,-1),(-.99,-.09,-.895),(-1.32,-.11,-.69)][j])
            opened=Vector([(.17,-.11,-1),(-.15,.25,-1),(-.49,-.14,-1),(-.97,-.2,-.87),(-1.41,-.08,-.52)][j])
            motion=min(1,max(0,(f-788-j*.45)/6))
            aim=palmw@folded.lerp(opened,motion).normalized()
            orient=tip.rotation_difference(aim).to_euler('XYZ',bone.rotation_euler)
            key(bone,(f-1)/30,r=tuple(degrees(o) for o in orient))
            pads[j].value=[.26,.47,.12,.13,.16][j]*(1-.73*motion)
            pads[j].keyframe_insert('value',frame=f)
    # Dolly from stalk, across bristles, to the fruit. Points are evaluated in the rig hierarchy.
    def follow(t,o,h,x=.0,z=.0):
        bpy.context.scene.frame_set(frame(t));p=o.matrix_world.translation
        cam(t,p.x+x,p.z+z,h)
    for t in [14.8,15.12,15.3]:follow(t,apple,.429,-.015,.019)
    lens((15.46,-.04,.918,.631),(15.67,1.046,.983,1.176),(15.84,.55,.995,.915))
    for t,h,x,z in [(16.08,.749,.082,-.046),(16.35,.701,.061,-.011),(16.86,.642,-.001,.059),(17.054,.663,.014,.087),(17.37,.864,.079,.132)]:
        follow(t,apple,h,x,z)
    lens((17.64,-.285,1.465,1.402),(18.02,-.102,1.139,2.939),(18.56,-.05,1.007,4.892),(19.3,0,.987,5.36),(20.08,0,1.017,5.331),(21.143,0,1.057,5.37),(21.929,.033,1.206,5.08),(22.492,.031,1.13,4.938),(24.06,.03,1.138,4.843),(24.74,.075,1.148,4.42),(25.038,.024,1.189,3.48),(25.27,.476,1.14,1.864))
    # A real world path keeps the core steady under the moving wrist.
    start=None
    for f in [766,769,774,779,784,788,790,791,792,793,794,795,796,797,798,799,800,801,802]:
        t=(f-1)/30
        bpy.context.scene.frame_set(f)
        if f<=790:
            start=g.matrix_world.translation+Vector((-.057,-.026,-.187))

        sec=max(0,(f-790)/30)
        desired=start+Vector((-.13*sec,.03*sec,-1.89*sec*sec-.135*sec))
        orient=Euler((.047,radians(1.4*cos(f*.29)-sec*76),.09)).to_matrix().to_4x4()
        orient.translation=desired
        local=g.matrix_world.inverted()@orient
        key(core,t,p=local.translation,r=tuple(degrees(i) for i in local.to_euler('XYZ',core.rotation_euler)))
        if f==766:cam(t,desired.x+.024,desired.z+.08,1.22)
        if f==769:cam(t,desired.x-.059,desired.z+.091,.894)
        if f in (774,779,784,788,790):cam(t,desired.x-.098,desired.z+.11,.702)
        if f>=791:
            byf=[.62,.64,.687,.73,.774,.8,.831,.857,.845,.791,.714,.606]
            h=.702-(f-791)*.006
            cam(t,desired.x-.094+.1*((f-791)/11)**1.79,desired.z+(byf[f-791]-.5)*h,h)
    focus((14.8,.57),(15.29,.31),(15.45,3.13),(15.64,.36),(15.85,1.92),(16.08,.65),(16.34,.26),(17.39,.44),(18.29,.31),(21.239,.31),(21.813,.92),(22.37,.2),(24.805,.24),(25.33,1.96),(25.613,.37),(26.27,.34),(26.51,1.2),(26.68,.8))
    from overlap import follow_through
    follow_through(a,14.8,26.69,.81)
    receive(original,apple,rig,prior)
def falling():
    from scarlet import library
    library(seed=True)
motion=[(1.45,3.7,.63),(6.89,7.66,.7),(10.79,12.32,.91),(12.34,14.8,.45),(15.29,16.31,.71),(17.2,18.11,.46),(21.26,22.01,.45),(24.91,25.53,.58),(26.28,27.29,.57),(27.43,28.11,.46),(28.12,28.21,.89),(28.21,28.5,.53)]
def build():
    import orchard
    orchard.build([(0,12.2,'01   Offering'),(12.2,14.8,'02   Updraft'),(14.8,26.7,'03   Night flight'),(26.7,28.5,'04   A seed')])
