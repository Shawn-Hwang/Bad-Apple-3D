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

