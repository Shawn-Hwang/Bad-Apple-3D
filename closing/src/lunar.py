"""Moon suite — 78.5 to 140 seconds.
Shot-local FK choreography in metres. Source footage not loaded by this script.
"""
from stage import *
from cast import actor
import lunar_form as form
from autumn_seams import Set, export_take
import lunar_bridge as relay
import lunar_ears as leaps
import lunar_reisen as silk
import lunar_motion as live
import stage
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
import json

motion=[
    (78.53,79.72,.41),(80.61,81.45,.67),(82.44,83.17,.78),(83.26,83.84,.89),
    (84.17,84.64,.51),(85.4,86.31,.38),(87.79,88.42,.47),(89.76,90.23,.52),
    (94.97,95.85,.48),(96.24,96.71,.43),(97.4,98.32,.69),(98.67,99.32,.58),
    (103.61,104.46,.65),(104.72,105.61,.57),(108.73,109.58,.46),(110.24,110.71,.42),
    (111.65,112.59,.33),(113.72,114.91,.38),(115.49,115.96,.85),(116.81,117.4,.82),
    (117.71,118.17,.81),(119.21,119.584,.61),(119.593,119.82,.39),(120.28,120.7,.47),(121.14,121.59,.42),
    (121.61,121.89,.32),(122.08,122.39,.47),(122.46,122.83,.33),(123.64,124.31,.63),(124.79,125.04,.89),
    (125.08,126.22,.73),(127.24,127.84,.58),(128.28,129.37,.43),(131.23,132.0,.57),
    (132.09,133.36,.65),(135.6,136.16,.57),(136.94,137.25,.42),(138.22,138.71,.54),
    (139.36,139.78,.51),
]

def rot(o,*steps):
    for t,x,y,z in steps:key(o,t,r=(x,y,z))

def pitch(o,*steps):
    for t,x in steps:key(o,t,r=(x,0,0))

def aim(o,*steps):
    for t,z in steps:key(o,t,r=(0,0,z))

def handle(a,i,t,local_point,yaw_correction=0):
    """Solve two-bone FK with an elbow bend in the vertical plane through the prop."""
    x,y,z=Vector(local_point)-a.arm[i].location
    A=.33;B=.383
    d=min(A+B-.0001,max(B-A+.0001,sqrt(x*x+y*y+z*z)))
    hinge=degrees(acos((d*d-A*A-B*B)/(2*A*B)))
    swivel=degrees(atan2(x,-y))
    swing(a,i,t,degrees(acos((A*A+d*d-B*B)/(2*A*d))-atan2(hypot(x,y),-z)),-hinge,swivel+yaw_correction)

def hold(a,i,obj,waypoint,start,end,stride=4):
    scene=bpy.context.scene
    old=scene.frame_current
    targets=[]
    for f in range(frame(start),frame(end)+1,stride):
        scene.frame_set(f)
        targets.append(((f-1)/30,a.body.matrix_world.inverted() @ obj.matrix_world @ Vector(waypoint)))
    scene.frame_set(old)
    for t,p in targets:handle(a,i,t,p)

def swing(a,i,t,x,e,yaw=0,out=0,w=0,twist=0):
    key(a.arm[i],t,r=(x,-i*out,yaw))
    key(a.elbow[i],t,r=(e,0,0))
    key(a.hand[i],t,r=(w,0,twist))

def grip(a,i,t,amount,spread=0,point=False):
    for j,f in enumerate(a.finger[i]):
        v=(amount+(j-2)*amount*.07)*(0.57 if j==0 else 1)
        if point and j<=1:v=0
        key(f,t,r=((j-2.5)*spread,i*v,0))

def knuckles(a,side,phrases,phase=.011):
    """Curl the middle and terminal phalanges a fraction after each knuckle.
    A closing hand starts with the little finger, opening with the index.
    """
    from gesture import hand_details
    pads=hand_details(a,side)
    for j,pad in enumerate(pads):
        for k,(t,amount) in enumerate(phrases):
            u=amount[j] if isinstance(amount,tuple) else amount
            if j==0:u*=.31
            pad.value=min(1,max(0,u))
            pad.keyframe_insert('value',frame=frame(t+(j-2)*phase))

def choreo(o,*keys):
    for t,x,y,z in keys:key(o,t,p=(x,y,z))

def fxblur(*keys):
    for t,b in keys:fx(t,b)

def pan(*keys):
    for k in keys:Set.record(*k)

def scale(o,*keys):
    for t,s in keys:key(o,t,s=s)

def portrait(name,L=.34,K=.63,S='puff',c=None):
    return actor(name,hair=L,skirt=K,sleeve=S,c=c)

def drift(a,keys,amount=1):
    # Additional loose locks separate during accelerated head motion, then settle.
    strands=[o for o in a.hair.children if o.name.startswith('Layered tress')]
    for k,o in enumerate(strands):
        u=(k+1)*2.399963
        s=sin(u);v=cos(u)
        for t,m in keys:
            x=amount*m
            key(o,t+.022*v,r=(x*(s+.13),x*.39*v,x*.57*s))
            
def tracks(name,start,end,objects):
    """Project animated control points for the procedural compositing pass."""
    scene=bpy.context.scene
    oldframe=scene.frame_current
    out={}
    for k in range(2*round(start*30),2*round(end*30)+1):
        f=1+k//2
        scene.frame_set(f,subframe=.5*(k%2))
        arr=[]
        for ob,co,r in objects:
            x,y,_=world_to_camera_view(scene,scene.camera,ob.matrix_world @ Vector(co))
            arr.append([round(x*512,3),round((1-y)*384,3),round(r*512/scene.camera.data.ortho_scale,3)])
        out[str(f) if not k%2 else str(f+.5)]=arr if len(arr)>1 else arr[0]
    scene.frame_set(oldframe)
    Path('project/lunar_'+name+'.json').write_text(json.dumps(out))

def feather(o,x,y,z,s,angle,c=None):
    f=node('Silk',o,(x,y,z),(0,angle,0),s)
    lathe('Pleat',f,[(0,.012,.009),(.045,.045,.024),(.154,.069,.045),(.221,.05,.032),(.264,.024,.016),(.285,.002,.001)],c)
    return f

def scales():
    blocks=[(78.5,84.667,'Scales'),(84.667,92.4,'Phoenix'),
            (92.4,98.633,'Two Histories'),(98.633,110.8,'Moonrise')]
    shot(*blocks[0],0)
    relay.crescent()
    with Set('Court of judgement',1) as judgement:
        judge=verdict()
        stand=form.phoenix_stage()
        subject=ignition(stand)
        form.jade(judge,subject,stand)
    with Set('Lunar court',1) as orbit:
        encounter()
        orb=moon()
        relay.chamber(orb)
    # The illuminated frame is fully occupied during the reset.
    judgement.park(out_at=91.96667)
    orbit.park(in_at=91.93333,out_at=120.92)
    return blocks


def verdict():
    a=portrait('Eiki',.492,.56,'puff')
    a.root.parent=node('Judge • exit')
    form.gate(a.root.parent,(84.72,0),(85.18,3.13))
    live.sway(a,78.74,83.47,.733,.052)
    live.counterweight(a,78.74,83.47,.61,.052)
    live.instep(a,78.81,83.37,.03,.027,articulated)
    h=a.head
    ball('Cap',h,(0,.015,.124),(.195,.199,.134))
    for i in (-1,1):
        wing=feather(h,.125*i,-.131,.017,1.04,i*25)
        feather(h,.184*i,-.118,.012,.53,i*68)
        key(wing,79.21,r=(0,i*82,0))
        key(wing,79.71,r=(0,i*14,0))
        key(wing,80.05,r=(0,i*25,0))
        cord=node('Cord anchor',h,(.154*i,.03,.049))
        tube('Braided cord',cord,[(i*x,.07*sin(u*.39),z) for u,(x,z) in enumerate([(0,0),(.067,-.025),(.093,-.057),(.103,-.095),(.093,-.15),(.05,-.21),(-.056,-.25),(-.11,-.234)])],.016)
        rot(cord,(78.5,-42,-i*48,0),(79.23,-24,-i*60,0),(80.02,0,0,0),(80.8,-26,-i*39,0),(81.4,9,10,0),(82.7,9,0,0),(83.3,38,0,0))
        stream=node('Sash',a.body,(i*.113,.096,.502))
        tube('Sash end',stream,[(0,0,0),(.04*i,.072,-.25),(.03*i,.12,-.53),(.08*i,.169,-.74)],[.035,.016,.019,.03])
        rot(stream,(80,0,0,0),(80.9,20,14*i,0),(81.8,0,0,0),(82.87,20,9*i,0),(83.55,50,-9*i,0))
    feather(h,0,-.154,.161,.57,0)
    for t,x in [(78.5,.5),(81.5,.5),(82.84,.325),(83.11,.334),(83.38,.57),(83.68,1)]:invert(t,x)
    pan((78.5,0,2.817,1.45),(78.889,0,2.254,1.47),(79.43,0,1.88,1.531),(79.78,0,1.719,1.567),(80.53,0,1.719,1.584),
        (80.97,0,1.643,1.49),(81.46,.11,2.248,1.628),(82.36,.146,2.276,1.63),
        (82.72,.138,1.631,1.811),(82.937,.157,1.565,1.871),(83.225,.01,1.441,1.739),(83.343,-.097,1.48,1.462),(83.775,-1.73,1.47,1.22),
        (83.94,-1.77,1.49,1.11),(84.15,-1.473,1.573,.956),(84.34,-1.169,1.851,.646),(84.49,-.957,1.988,.488))
    aim(a.root,(78.5,0),(80.56,0),(80.96,48),(81.68,15),(82.31,-32),(82.79,-68),(83.04,-95),(83.68,-91))
    pitch(a.body,(79.3,8),(80.04,0),(80.88,8),(81.41,-10),(82.52,0),(82.87,10),(83.13,-8),(83.5,0))
    rot(a.head,(79.39,35,0,0),(80.03,0,0,0),(80.95,12,8,-9),(81.39,-32,0,0),(82.5,-29,0,0),(82.98,7,0,0))
    # Upper-body rotation launches the reverse swing. Eyes stay on the verdict.
    rot(a.body,(82.632,4,3,21),(82.767,6,5,48),(82.872,7,6,52),(82.966,4,-4,28))
    rot(a.head,(82.642,-22,-1,-16),(82.772,-12,-6,-44),(82.875,-2,-2,-45),(82.94,4,2,-22))
    drift(a,[(78.61,5),(79.43,1),(80.81,6),(81.36,9),(81.73,1),(82.66,8),(83.08,15),(83.51,2)])
    rot(a.hair,(79.17,-9,0,2),(80.24,-2,0,0),(81.04,18,-4,-17),(81.56,2,3,8),
        (82.26,6,-6,4),(82.76,31,-18,23),(83.15,39,19,8),(83.49,-16,-12,-21))
    grip(a,1,78.5,73)
    for t,x,e,z,o,w in [(78.5,9,-18,0,3,76),(80.52,6,-11,0,1,76),(80.76,13,-63,4,6,91),(80.991,-44,-42,1,18,118),(81.14,-103,-28,0,3,33),(81.41,-159,-17,-12,13,-12),(81.76,-161,-18,-4,8,-5),(82.25,-165,-16,6,11,2),(82.57,-142,-18,-10,6,-6),(82.633,-131,-16,33,8,8),(82.747,-101,-18,59,4,23),(82.82,-87,-13,63,3,15),(82.895,-83,-12,57,2,6),(82.966,-85,-22,43,4,17),(83.071,-84,-9,-4,1,0),(83.54,-85,-5,0,0,0),(84.15,-85,-4,0,0,-12),(84.667,-89,-1,0,0,-76)]:
        swing(a,1,t,x,e,z,o,w)
    for t,x,e,z,o in [(78.5,4,-4,0,2),(80.55,6,-5,0,2),(81.25,-12,-62,0,9),(82.4,0,-29,0,8),(82.95,48,-16,0,14),(83.17,-47,-119,-36,11),(83.357,-27,-142,0,15)]:
        swing(a,-1,t,x,e,z,o)
    live.reverse_hand(a,articulated)
    knuckles(a,1,[(78.5,.61),(80.67,.71),(81.33,.83),(82.58,.76),
        (83.16,.82),(84.451,.72),(84.72,.28)])
    fxblur((80.72,0),(81.21,2.4),(81.48,0),(82.53,0),(82.92,2.4),(83.11,.5),(83.49,2.3),(83.77,.45),(84.48,.6),(84.667,3))

    return a

def ignition(stand):
    a=portrait('Mokou',.975,0,'puff')
    a.root.parent=stand
    live.sway(a,84.89,91.51,.794,.033)
    # Unfold from a lining held inside the tablet. Lock the centre of mass
    # during the extension so the head rises out of the point.
    for t,r,h,x in [(84.477,.0001,.0001,-.038),(84.525,.21,.522,-.024),
                     (84.593,.725,.867,.012),(84.699,1.073,1,.012),(84.94,1.079,1,0)]:
        key(a.root,t,p=(x,0,(1-h)*1.074),s=(r,r,h))
    for side in (-1,1):
        leg=a.leg[side]
        lathe('Loose hakama',leg,[(-.506,.126,.169),(-.36,.132,.166),(-.167,.118,.144),(.013,.098,.134)])
        lathe('Lower fold',a.knee[side],[(-.421,.071,.074),(-.281,.125,.161),(-.052,.129,.17),(.027,.128,.164)])
        for t,x,y in [(84.58,0,2),(87.46,0,3),(88.13,12,9),(88.46,5,7),(89.66,4,6),(90.04,12,13),(90.55,8,9)]:
            rot(leg,(t,x*side,-side*y,0))
        pitch(a.knee[side],(87.48,2),(88.11,14-8*side),(88.47,6),(89.8,5),(90.21,12-6*side))

    for i in (-1,1):rod('Cuff',a.elbow[i],(0,0,-.199),(0,0,-.275),.039,.056)
    for i in (-1,1):
        # Loops have a broad outer fold and pinch at the scalp.
        bow=node('Taffeta',a.head,(i*.03,0,.178),(0,57*i,0))
        lathe('Bow',bow,[(0,.061,.048),(.125,.097,.054),(.206,.119,.06),(.233,.118,.061),(.249,.102,.06),(.259,.082,.049),(.263,.009,.034)])
        rot(bow,(85,0,57*i,0),(87.95,-14,73*i,0),(88.29,7,50*i,0),(88.61,0,57*i,0),(90.5,-7,57*i,0))
        for z in (-.43,-.71):
            ball('Knot',a.hair,(.197*i,.183,z),(.044,.05,.032))
            rod('Ribbon',a.hair,(.19*i,.184,z),(.286*i,.196,z+.016),.018,.045)
        grip(a,i,84.667,26,1)
        feather(a.head,.017*i,-.136,.145,.407,i*39)
        for j in range(2):
            lead=feather(a.head,.023*i,-.103,.14,.522-.08*j,i*(11+j*23))
            key(lead,84.79,r=(29,i*(14+j*19),0))
            key(lead,85.39,r=(8,i*(8+j*24),0))

    form.phoenix_camera(stand,(84.667,-.037,1.24,2.08),(85.3,-.03,1.28,1.98),(86.94,-.065,1.27,1.96),(88.05,0,1.34,1.9),(89.8,0,1.34,1.9),
        (90.32,0,1.54,1.66),(90.8,0,1.715,1.23),(91.61,0,1.84,.78))
    aim(a.root,(84.667,-90),(87.65,-89),(88.25,22),(88.53,36),(89.63,34),(90.17,0))
    rot(a.head,(84.667,19,0,0),(85.79,16,0,-3),(86.7,10,0,0),(87.64,15,0,3),(88.23,8,0,18),(88.62,17,0,48),(89.85,16,0,52),(90.11,12,0,6),(90.55,-8,0,0))
    pitch(a.body,(85.1,4),(86.7,2),(87.6,8),(88.17,1),(89.7,0),(90.47,-6))
    rot(a.hair,(84.57,-19,0,0),(84.79,-26,0,0),(85.26,-18,0,0),(85.63,-26,0,0),(86.52,-16,0,0),(87.61,-26,0,0),(88.2,2,17,-37),(88.7,-13,6,13),(89.4,-19,0,0),(90.1,1,-15,20),(90.65,11,5,3))
    for t,x,e,z,o,w in [(85,11,-11,0,2,1),(85.42,0,-14,0,4,27),(85.73,-19,-37,1,4,47),(86.07,-27,-55,0,4,4),(86.42,-26,-69,0,4,5),(86.82,-26,-78,0,2,3),(87.25,-23,-85,0,4,4),(87.65,-26,-78,0,4,6),(88.16,-28,-79,-89,4,10),(88.51,-24,-79,-115,3,12),(88.86,-29,-75,-115,3,7),(89.39,-24,-79,-109,3,5),(89.67,-28,-76,-109,3,2),(90.06,-14,-109,-49,1,26),(90.35,-48,-92,-32,1,9),(90.88,-72,-59,-27,0,24)]:
        swing(a,-1,t,x,e,z,o,w,-70)
    for t,x,e,z,o,w in [(85.1,8,-13,0,1,0),(87.62,3,-19,0,1,5),(88.1,4,-22,53,23,21),(88.51,-26,-58,56,6,14),(88.94,-20,-78,53,3,-2),(89.22,-25,-73,55,5,7),(89.64,-28,-73,54,2,6),(90.06,-14,-109,49,1,26),(90.35,-48,-92,32,1,9),(90.88,-72,-59,27,0,24)]:
        swing(a,1,t,x,e,z,o,w,70)
    for i,t in [(-1,87.48),(1,89.35)]:
        for dt,amount in [(-1.6,6),(-.77,9),(-.4,52),(-.21,44),(-.12,73),(.04,9),(.35,22),(.76,12)]:
            grip(a,i,t+dt,amount,5)
    fxblur((84.667,3),(84.91,.2),(87.8,.2),(88.1,1),(88.29,.35),(90.2,.35),(91.3,2))
    drift(a,[(84.67,8),(85.49,3),(86.3,5),(87.58,2),(88.13,16),(88.78,4),(89.65,3),(90.03,11),(90.42,4)])
    for side,on in [(-1,87.48),(1,89.35)]:
        knuckles(a,side,[(on-1.03,.16),(on-.57,.29),(on-.24,.72),(on-.08,.9),
                        (on+.06,.026),(on+.34,.251),(on+.63,.11),(90.44,.22)])
        form.sleeve_flames(a,side,on)
    tracks('palms',87.4,91.68,[(a.hand[i],(0,0,-.086),.149*.192) for i in (-1,1)])
    return a

def encounter():
    pair=[]
    pan((92.4,0,1.131,2.347),(94.89,0,1.169,2.36),(95.21,0,1.318,2.102),
        (95.55,0,1.588,1.468),(96.16,0,1.594,1.478),(96.48,0,1.571,1.594),
        (97.17,0,1.505,1.758),(97.59,0,1.591,1.456),(97.91,0,1.597,1.359),(98.46,0,1.59,1.231))
    for i in (-1,1):
        a=portrait('Keine' if i<0 else 'Hakutaku',1.057,.775,'puff')
        pair.append(a)
        live.sway(a,92.39 if i<0 else 94.17,97.1666,.52,.063*i)
        live.counterweight(a,92.39 if i<0 else 94.17,97.1666,.687,.056*i)
        if i<0:
            ball('Crown',a.head,(0,.012,.213),(.215,.191,.079))
            for j in range(-2,3):
                plume=feather(a.head,.02*j,0,.248,.89-.07*abs(j),j*27)
                plume.scale.x*=.57
                plume.scale.y*=.47
                rot(plume,(92.5,-25,25*j,0),(94.92,-26,25*j,0),(95.52,2,23*j,0),(95.9,12,20*j,0),(96.32,-7,26*j,0),(96.74,0,28*j,0))
        else:
            for j in (-1,1):
                tube('Crescent',a.head,[(j*x,y,z) for x,y,z in [(.15,-.088,.093),(.21,-.071,.209),(.25,-.046,.329),(.257,-.01,.448),(.245,.015,.496)]],[.037,.03,.022,.014,.001])
            for j in (-1,1):
                feather(a.head,-.249,-.032,.351,.54,57*j)
            # Support and fullness behind the hips, visible as the pair turn.
            pad=node('Bustle',a.skirt,(.021,.195,-.289),(21,0,0))
            pad.scale=(.94,.845,1.17)
            lathe('Bustle overskirt',pad,[(-.37,.24,.144),(-.225,.306,.186),(-.082,.319,.235),(.044,.312,.26),(.138,.271,.226),(.205,.213,.179),(.251,.122,.108),(.27,.067,.041)])
        drift(a,[(92.42,6),(93.1,9),(94.45,6),(95.47,17),(95.86,5),(96.39,8),(97.2,4),(97.71,3)])
        t0=92.4 if i<0 else 94.11
        choreo(a.root,(t0,.921*i,.062*i,-.047),(t0+.324,.893*i,.053*i,.009),(94.9,.894*i,.027*i,0),(95.205,.647*i,0,.01),
            (95.51,.443*i,0,.017),(95.698,.417*i,0,-.009),(96.07,.41*i,0,.01),(96.48,.331*i,.019*i,0),(97.17,.303*i,.028*i,0),(98.54,.313*i,0,0))
        aim(a.root,(t0,-i*73),(95.1,-i*81),(95.54,-i*87),(96.15,-i*91),(96.56,-i*143),(97.26,-i*151),(98.54,-i*160))
        pitch(a.body,(t0,-17),(t0+.418,-21),(94.94,-16),(95.45,13),(95.76,10),(96.2,9),(96.43,0),(97.46,-2))
        rot(a.head,(t0,-17,0,-i*10),(t0+.603,-12,0,-i*13),(94.91,-8,0,-i*11),(95.49,16,0,-i*9),(95.68,22,0,-i*8),(96.15,14,0,-i*8),(96.43,-6,0,-i*32),(97.38,-3,0,-i*31))
        # A short overshoot as the two dancers meet, followed by settling locks.
        pitch(a.hair,(t0,-17),(t0+.37,-3),(t0+.8,34),(t0+1.02,18),(94.97,33),(95.27,39),(95.5,26),(95.67,1),(95.86,-25),(96.16,-14),(96.54,-7),(96.87,-4),(97.71,0))
        # Heel lift and a trailing leg as the pair lean and leave the floor.
        for leg in (-1,1):
            pitch(a.leg[leg],(t0,8*leg-6),(t0+.42,13*leg-3),(94.87,9*leg),(95.2,17*leg),(95.57,0))
            pitch(a.knee[leg],(t0,7),(94.87,11),(95.24,17+7*leg),(95.57,5))
            pitch(a.foot[leg],(t0,43),(94.87,47),(95.28,22))
        pitch(a.skirt,(t0,2),(94.86,6),(95.42,24),(95.95,7),(96.3,5),(97.29,-4),(98.63,-4))
        scale(a.skirt,(t0,1.086),(95.37,(1.22,1.27,.961)),(96.14,(1.04,1.12,.983)),(96.74,1.067))
        if i>0:
            key(a.skirt,96.2,r=(5,0,0))
            key(a.skirt,96.65,r=(2,0,63))
            key(a.skirt,97.19,r=(-4,0,68))
        for j in (-1,1):
            top=1 if i*j==1 else 0
            for t,x,e,z,o,w in [(t0,29,-9,0,8,4),(95.01,23,-7,0,6,3),
                (95.224,4,-54,0,7,1),(95.314,3,-126,-j*29,3,24)]:
                swing(a,j,t,x,e,z,o,w)
            grip(a,j,95.31,19,6);grip(a,j,95.52,1,2);grip(a,j,95.67,-1,0);grip(a,j,96.39,2,1);grip(a,j,96.98,13,0)
            # Symmetrical joined palms. Bake each wrist to the shared central plane.
            sc=bpy.context.scene
            targets=[]
            for f in range(frame(95.395),frame(97.23)):
                sc.frame_set(f)
                t=(f-1)/30
                fade=form.ramp(t,96.22,96.97)
                q=form.ramp(t,95.395,95.579)
                goal=Vector((i*(.025+.051*(1-q)),i*j*(.14-.047*fade),
                             1.287+.132*top+.019*sin((t-95.47)*5)-.164*fade))
                # Contact surfaces point towards each other. Both long axes
                # remain nearly upright while the shoulders turn away.
                flip=i*j
                hand=Matrix(((flip,0,0),(0,-flip,0),(0,0,-1)))
                m=a.body.matrix_world.inverted()
                targets.append((t,m@goal,m.to_3x3()@hand))
            for t,p,basis in targets:
                articulated(t,a.arm[j],a.elbow[j],a.hand[j],p,(j*.33,.25,-1),basis)
    form.constellation(pair)
    fxblur((95.1,.04),(95.32,1.14),(95.49,.12),(96.19,.1),(96.36,.89),(96.52,.05),(97.22,0),(97.38,4.5),(97.71,4.1),(98.02,2.4),(98.3,1.9))

def moon():
    # The lunar surface takes over while both figures still turn. The origin
    # of the later passage is translated once, without a change of camera.
    orb=relay.dome()
    form.orbit_place(orb,(98.225,.0001),(98.334,.076),(98.47,.342),(98.596,.68))
    moon_stage=node('Palace terrace',None,(1.48,0,-.68))
    def moon_camera(*angles):
        for t,x,z,h in angles:cam(t,x+1.48,z-.68,h)
    moon_camera((98.633,-1.48,2.27,1.24),(99.27,-.298,1.462,1.952),(100.47,-.298,1.462,1.952),(104.22,-.298,1.462,1.952),
        (104.87,-1.479,1.432,1.956),(105.92,-2.75,1.484,1.945),(106.77,-2.65,1.473,1.92),(107.37,-2.695,1.492,1.71),
        (108.32,-2.695,1.746,.961),(108.74,-2.695,1.782,.795),
        (109.12,-2.627,1.73,.679),(109.46,-2.412,1.789,.691),(109.74,-2.338,2.038,.501),(109.96,-2.287,1.962,.439),(110.31,-2.216,1.988,.452),(110.483,-2.021,2.044,.477),(110.8,-1.68,2.237,.452))
    a=portrait('Eirin',.498,.87,'puff')
    live.plait(a)
    a.root.parent=moon_stage
    live.sway(a,98.84,104.66,.667,.047)
    live.counterweight(a,98.84,104.66,.744,.067)
    a.root.scale=(.925,.949,.972)
    cap=node('Nurse cap',a.head,(-.017,-.005,.206),(9,-12,0),.857)
    ball('Fold',cap,(0,-.033,-.018),(.212,.217,.06))
    rod('Brim',cap,(-.195,-.245,.028),(.195,-.245,.028),.02)
    box('Ridge',cap,(0,-.147,.017),(.195,.102,.019))
    choreo(a.root,(98.73,1.237,0,0),(99.21,.78,.018,.012),(99.528,.536,-.014,-.024),(99.708,.479,0,.013),(99.962,.32,.017,-.01),(100.33,.164,.002,.017),(100.86,.099,0,0),(103.71,.079,0,0),(104.22,.314,0,0),(104.8,1.45,0,.02))
    aim(a.root,(99,-87),(101,-82),(103.23,-77),(103.81,-154),(104.25,-263))
    pitch(a.head,(99,19),(100.47,13),(101.51,-9),(102.1,-11),(103.46,6),(103.74,13),(104.12,7))
    rot(a.body,(99,2,4,3),(99.4,4,-4,-5),(99.89,1,3,6),(100.37,4,-4,-4),
        (100.81,3,0,1),(101.24,7,3,6),(102.45,9,-4,3),(103.63,3,4,21),
        (103.82,-2,-5,-14),(104.32,8,4,-4))
    for side in (-1,1):
        for j in range(6):
            t=98.824+j*.328
            stride=(-1)**j*side
            pitch(a.leg[side],(t,-3+stride*16))
            pitch(a.knee[side],(t,13+stride*6),(t+.142,17+stride*15))
            pitch(a.foot[side],(t,8+stride*6),(t+.186,12+stride*9))
        pitch(a.leg[side],(100.83,4*side),(103.52,6*side),(104.18,-4+13*side))
        pitch(a.knee[side],(100.86,6),(103.52,14),(104.18,13+8*side))
    pitch(a.hair,(99.22,-6),(99.63,-3),(100.06,-19),(100.49,-9),(101.18,-11),(102.3,3),(103.65,-4),(104.14,19),(104.34,1))
    pitch(a.skirt,(99.13,5),(99.57,-6),(99.96,4),(100.41,-3),(100.9,1),(103.49,1),(104.01,8),(104.35,1))
    for i in (-1,1):
        for n in range(6):
            swing(a,i,99+n*.33,i*16*(-1)**n,-14,0,4)
    for t,x,e,w in [(100.75,3,-17,4),(101.062,-58,-48,32),(101.34,-94,-18,9),(101.93,-106,-8,-3),(102.87,-98,-5,8),(103.45,-79,-21,12),(103.62,-25,-106,17),(103.8,-28,-121,7),(104.07,-24,-95,11),(104.23,4,-26,1)]:
        swing(a,-1,t,x,e,0,2,w,57)
        grip(a,-1,t,max(4,w),5)
    knuckles(a,-1,[(100.58,.37),(100.978,.58),(101.321,.15),
        (101.837,(.15,.03,.18,.23,.3)),(102.156,.06),(103.28,.13),(103.655,.58),(104.132,.42)])
    swing(a,1,101.87,9,-7,0,7)
    swing(a,1,103.53,12,-34,0,8)
    swing(a,1,103.788,1,-118,-18,4)
    swing(a,1,104.27,19,-28,0,14)
    k=portrait('Kaguya',1.31,.89,'long')
    k.root.parent=moon_stage
    live.sway(k,104.67,109.48,.752,-.07)
    live.counterweight(k,104.67,109.43,.641,-.03)
    live.instep(k,104.96,109.124,.026,.08,articulated)
    k.root.scale=(.965,.932,.971)
    choreo(k.root,(98.7,-3.96,0,0),(104.74,-3.96,0,0),(105.41,-3.116,0,-.065),(105.87,-2.63,0,-.076),(107.3,-2.65,0,-.098),(108.53,-2.65,0,0),(109.49,-2.791,0,-.114))
    aim(k.root,(105.2,-91),(108.51,-90),(108.94,39),(109.163,79),(109.54,90))
    pitch(k.head,(105,24),(106.64,25),(108.52,8),(109.12,-21),(109.38,-32),(109.738,-49),(110.194,-52))
    pitch(k.body,(106.12,5),(108.69,2),(109.22,13),(109.61,7))
    rot(k.hair,(106.5,-28,0,0),(108.61,-10,0,0),(109.04,27,43,-33),(109.39,48,22,7),(109.88,-16,0,0))
    # A slightly gathered sleeve, ending just behind the heel of the hand.
    cuff=next(ob for ob in k.elbow[1].children if ob.name.startswith('Bell sleeve'))
    cuff.scale=(1.04,.927,.906)
    swing(k,-1,108.7,2,-8,0,3)
    swing(k,-1,109.3,35,-22,0,13)
    for t,x,e,o,w in [(108.54,5,-14,1,9),(108.91,-19,-20,10,11),(109.26,-69,-11,7,6),(109.53,-109,-11,1,8),(109.786,-138,-13,1,7),(109.986,-138,-17,0,-9),(110.183,-142,-16,0,-6),(110.45,-136,-11,1,-21)]:
        swing(k,1,t,x,e,0,o,w,38 if t<109.84 else -4)
    grip(k,1,109.1,34,3);grip(k,1,109.821,82,3);grip(k,1,109.938,69,4);grip(k,1,110.034,8,19);grip(k,1,110.22,3,18)
    for t,x,y in [(109.803,-31,30),(109.994,-40,11),(110.159,-55,8),(110.424,-47,14)]:
        key(k.finger[1][0],t,r=(x,y,19))
    choreo(orb,(98.633,0,8,1.59),(108.66,0,8,1.59),(109.46,.206,8,1.709),
        (110.104,.195,8,1.771),(110.378,.117,8,1.811),(110.8,0,8,1.59))
    fxblur((98.633,4),(99.4,1),(99.72,.28),(103.56,.16),(103.84,1.22),(104.15,.33),(104.85,1.9),(105.63,.52),(106.2,0),(108.63,0),(109.02,2.26),(109.82,.35),(110.43,.66),(110.8,2))
    drift(a,[(99.34,7),(99.79,13),(100.25,7),(101.21,3),(103.61,5),(103.99,11),(104.41,8)])
    drift(k,[(105,1),(108.81,2),(109.17,21),(109.47,9)])
    knuckles(k,1,[(108.56,.24),(109.24,.48),(109.51,.53),(109.78,.72),
        (109.913,.94),(109.983,(.12,.02,.06,.14,.21)),(110.16,.03),(110.52,.13)])
    tracks('moon',98.6,110.85,[(orb,(0,0,0),.68)])
    return orb

def ground_shadow(roots,length=.66,c=.22,azimuth=0):
    """Geometric projection of the moving objects along (0,-length,-1)."""
    shadow_mat=mat(c)
    sink=node('Shadow receiver',p=(0,0,-.046),s=(1,1,.0001))
    adjust=node('Ray compensation',node('Yaw',sink,r=(0,0,azimuth)),s=(1,hypot(1,length),1))
    light=node('Key light angle',adjust,r=(degrees(atan(length)),0,0))
    light=node("Unrotate",light,r=(0,0,-azimuth))
    children={}
    for ob in bpy.context.scene.objects:
        if ob.parent:children.setdefault(ob.parent,[]).append(ob)
    col=bpy.data.collections.new('Shadow casters • linked copies')
    bpy.context.scene.collection.children.link(col)
    def linked(ob,parent):
        clone=ob.copy();clone.parent=parent
        col.objects.link(clone)
        if clone.type=='MESH':
            clone.material_slots[0].link='OBJECT'
            clone.material_slots[0].material=shadow_mat
        for sub in children.get(ob,[]):linked(sub,clone)
    for ob in roots:linked(ob,light)
    return sink

def hats(a,i):
    hat=node('Beret',a.head,(0,.016,.153),(0,10*i,0))
    lathe('Braid',hat,[(-.056,.21,.21),(-.013,.222,.224),(0,.26,.26),(.027,.236,.24),(.114,.141,.141),(.153,.013,.013)])
    if i<1:
        star=node('Star',hat,(0,0,.219),r=(0,0,70 if i<0 else 0))
        for j in range(5):
            lathe('Star point',node('Point',star,r=(0,72*j,0)),[(-.031,.042,.02),(.033,.034,.019),(.107,.002,.002)])
    if i==0:
        for j in range(8):feather(hat,0,0,.181,.374,j*45)
    elif i<0:
        for j in range(5):feather(hat,0,0,.193,.332,j*72)
        tube('Tassel',hat,[(0,0,.191),(.061,0,.203),(.13,0,.18),(.147,0,.153)],[.021,.031,.044,.036])
    else:
        tube('Crescent',hat,[(-.029,0,.149),(.003,0,.181),(.03,0,.215),(.032,0,.249),(.015,0,.289),(-.02,0,.316)],[.001,.034,.039,.037,.024,.001])

def trumpet(a):
    horn=node('Trumpet',a.head,(0,-.17,-.088))
    tube('Bell',horn,[(0,-y,0) for y in [0,.044,.056,.093,.41,.479,.523,.56,.598,.62]],[.024,.011,.018,.016,.022,.032,.042,.062,.103,.135],n=24)
    tube('Return',horn,[(0,-.405,0),(0,-.442,-.013),(0,-.459,-.054),(0,-.442,-.094),(0,-.405,-.107),(0,-.096,-.107),(0,-.068,-.093),(0,-.062,-.064),(0,-.072,-.046),(0,-.099,-.037),(0,-.215,-.037)],.014)
    for j in range(3):
        rod('Valve',horn,(0,-.229-j*.047,.066),(0,-.229-j*.047,-.154),.019)
        rod('Button',horn,(0,-.229-j*.047,.078),(0,-.229-j*.047,.066),.024)
    for i in (-1,1):
        accompany(a,i,horn,111,118.74,lambda t:((i*.073,-.249-i*.037,-.064),(-i*.41,-.089,1),(0,-1,.02)),(i*.7,.14,-1))
        for n in range(73):
            for j,f in enumerate(a.finger[i]):
                key(f,111+n*.108,r=((j-2)*3,i*(65+16*cos(n*2.41+j)),0))

def violin(a):
    v=node('Violin',a.body,(.037,-.195,.617),(0,1,-27))
    lathe('Soundbox',node('Fiddle',v,r=(0,90,0)),[(-.141,.02,.02),(-.128,.042,.082),(-.08,.05,.114),(-.025,.048,.111),(.022,.046,.064),(.05,.046,.067),(.077,.044,.097),(.121,.036,.09),(.153,.035,.029)])
    rod('Neck',v,(.122,0,0),(.596,0,0),.034,.021)
    ball('Scroll',v,(.622,0,0),(.039,.033,.033))
    for y in [-.016,-.007,.007,.016]:
        rod('Gut string',v,(-.13,y,.048),(.58,y,.03),.0016)
        rod('Peg',v,(.526+y*2,y,-.031),(.526+y*2,y,.049),.012)
    # The hair of the bow stays over the bridge throughout each stroke.
    bridge_frame=node('Contact on G–E',v,(.014,0,.047))
    bow=node('Bow',bridge_frame)
    rod('Bowed stick',bow,(-.046,0,.032),(.868,0,.028),.011,.007)
    rod('Horsehair',bow,(.008,0,0),(.868,0,0),.0048)
    rod('Bow head',bow,(.868,0,.029),(.87,0,0),.009)
    box('Frog',bow,(.022,0,.016),(.038,.014,.016))
    rot(a.body,(111,1,0,17),(112.49,-7,-6,38),(113.13,10,5,-16),(113.58,-7,-2,26),
        (114.17,8,-6,46),(114.46,2,7,59),(114.92,-6,5,-29),(115.34,8,-4,-15),
        (115.78,3,4,-34),(115.995,-7,-4,-24),(116.19,-9,-6,16),(116.34,-2,-4,20),(116.57,6,8,32),
        (116.86,-5,-5,-22),(117.26,-8,5,-29),(117.78,4,-5,30))
    rot(a.head,(111,11,5,21),(113.24,3,-3,7),(114.18,13,7,23),(114.91,5,8,12),
        (115.6,11,2,27),(116.04,3,8,5),(116.29,6,5,19),(116.56,14,3,24),(117.,5,9,17),(117.4,12,6,8))
    rot(v,(111,1,-3,-31),(114.59,0,-1,-28),(115.78,3,-3,-34),
        (116.17,2,-12,-33),(116.46,2,1,-34),(116.67,-1,4,-32),(117.13,2,-4,-38))
    strokes=[(110.896+n*live.PERIOD*.5,.297+.135*(-1)**n) for n in range(22)]
    strokes.extend([(115.6,.164),(115.87,.438),(116.02,.426),(116.18,.395),(116.28,.194),
                    (116.47,.395),(116.59,.237),(116.86,.427),(117.03,.316),
                    (117.28,.485),(117.42,.24),(117.71,.432),(118,.173)])
    for n,(t,draw) in enumerate(strokes):
        key(bow,t,p=(-draw,0,0))
        key(bridge_frame,t+.041,r=(0,-9+6*cos(n*2.8),89+3*sin(n*2.1)))
        grip(a,-1,t,74+8*sin(n),2)
        for j,f in enumerate(a.finger[1]):
            key(f,t,r=(4*(j-2),50+27*cos(j*1.7+n*3),0))
    accompany(a,-1,bow,111,117.94,lambda t:((-.023,-.026,-.035),(1,.13,.676),(.47,0,-1)),(-.98,.45,-1.49))
    accompany(a,1,v,111,117.94,lambda t:((.363+.039*sin(7*t),-.049,-.081),(.42,.46,1),(-.13,1,-.16)),(.49,-.17,-1))

def articulated(t,top,middle,tip,point,pole,basis=None,leg=False):
    """Bake a constrained two-link solution. Preserve local Euler continuity across poles."""
    A,B=(.47,.44) if leg else (.33,.3)
    sign=1 if leg else -1
    v=point-top.location
    d=min(A+B-.0002,max(abs(A-B)+.0002,v.length))
    v.normalize()
    q=Vector(pole)
    p=(q-v*q.dot(v)).normalized()
    alpha=acos((A*A+d*d-B*B)/(2*A*d))
    hinge=sign*acos((d*d-A*A-B*B)/(2*A*B))
    z=-(v*cos(alpha)+p*sin(alpha))
    y=sign*(v*sin(alpha)-p*cos(alpha))
    upper=Matrix((y.cross(z),y,z)).transposed()
    lower=Matrix.Rotation(hinge,3,'X')
    def bake(o,m):
        o.rotation_euler=m.to_euler('XYZ',o.rotation_euler)
        o.keyframe_insert(data_path='rotation_euler',frame=1+t*30)
    bake(top,upper)
    bake(middle,lower)
    if basis is not None:bake(tip,(upper@lower).transposed()@basis)

def accompany(a,side,target,start,end,gesture,pole):
    scene=bpy.context.scene
    samples=[]
    for k in range(2*frame(start),2*frame(end)+1):
        t=(k-2)/60
        scene.frame_set(k//2,subframe=.5*(k%2))
        offset,direction,normal=gesture(t)
        m=a.body.matrix_world.inverted()@target.matrix_world
        z=-(m.to_3x3()@Vector(direction)).normalized()
        y=z.cross(m.to_3x3()@Vector(normal)).normalized()
        samples.append((t,m@Vector(offset),Matrix((y.cross(z),y,z)).transposed()))
    for t,point,basis in samples:
        articulated(t,a.arm[side],a.elbow[side],a.hand[side],point,pole,basis)

def tempo(a,i,x,y,yaw):
    # Supporting ankles are in stage space. Pulse transfers the pelvis from one
    # leg to the other ahead of a delayed hem, fringe and cap recovery.
    phase=.374*i
    R=Matrix.Rotation(radians(yaw),3,'Z')
    for n in range(138):
        t=110.93+n/15
        beat=live.phase(t)+phase
        bounce=.5+.5*cos(2*beat+.33*sin(beat))
        shift=(.086 if i else .093)*sin(beat-.32)
        dz=-.019-(.077 if i==-1 else .058)*bounce
        step=Vector((shift,.026*sin(beat+.86),dz))
        key(a.root,t,Vector((x,y,0))+R@step,(0,0,yaw))
        for s in (-1,1):
            articulated(t,a.leg[s],a.knee[s],a.foot[s],Vector((s*.169,s*.078,.093))-step,
                        (.28*s,-1,0),Matrix.Rotation(radians(8*s),3,'Z'),True)
        key(a.skirt,t,r=(4*sin(beat+1),6*sin(beat-.91),8*cos(beat)))
        key(a.hair,t,r=(6*sin(beat*2-1.5),5*sin(beat-.86),5*cos(beat+.84)))

def keys_player(a,x,y,yaw):
    R=Matrix.Rotation(radians(yaw),3,'Z')
    k=node('Suspended clavier',None,Vector((x,y,1.079))+R@Vector((0,-.52,0)),(0,0,yaw+7))
    box('Case',k,(0,0,0),(.936,.185,.054))
    for j in range(43):
        note=node('Key pivot',k,((j-21)*.042,-.161,.068))
        box('Natural',note,(0,.157,0),(.020,.16,.011))
        if j%7 not in (2,6):
            box('Accidental',k,((j-20.5)*.042,-.049,.095),(.011,.108,.018))
        if 12<j<31:
            for n in range(41):
                u=111+n*.208
                if abs(j-21)==round(5.3+2.05*sin(6*u+.6*(j>21))):
                    pitch(note,(u-.068,0),(u,-2),(u+.106,0))
    rot(a.body,(111,8,0,-6),(112.32,2,3,-4),(113.1,13,-4,4),(113.6,5,7,-3),
        (114.24,10,4,9),(114.6,-2,-4,2),(115.22,14,-5,-8),(117.48,8,2,5),
        (118,2,-3,-5),(118.48,12,4,3),(118.83,5,-3,-8),(119.035,-5,5,-17),(119.36,1,-6,-19),(119.77,7,0,-13))
    for n in range(19):
        t=111+n*live.PERIOD
        rot(a.head,(t,8+6*cos(n*2.1),6*sin(n),-5*cos(n)))
    rot(a.head,(118.62,18,3,9),(118.94,4,-7,4),(119.13,-6,5,-18),(119.39,2,3,-3))
    for s in [-1,1]:
        def play(t):
            return ((s*(.216+.084*sin(6*t+.6*(s>0))),.189,.162+.023*sin(t*30+s)),
                    (s*.11,-1,-.333),(.14,-.32*s,s))
        accompany(a,s,k,111,118.67 if s==1 else 119.77,play,(s*.48,.2,-1))
        for n in range(79 if s==1 else 88):
            t=110.83+n*.1
            if s==1 and t>118.69:break
            for j,f in enumerate(a.finger[s]):
                key(f,t,r=((j-2)*6,s*(29+18*sin(15*t+s+j*2.2)),0))
    # Right wrist winds up, flicks over and hangs, palm skyward.
    scene=bpy.context.scene
    for t,point,direction,amount in [
        (118.7667,(.21,-.438,.234),(0,-1,-.8),38),
        (118.9,(.117,-.443,.463),(.09,-.56,.81),63),
        (119.033,(.137,-.391,.682),(.17,.72,.687),69),
        (119.133,(.138,-.436,.679),(-.1,-1,.64),42),
        (119.2667,(.135,-.494,.605),(0,-1,.19),12),
        (119.4,(.131,-.471,.595),(0,-1,-.064),4),
        (119.6667,(.107,-.466,.576),(0,-1,.015),7)]:
        z=-Vector(direction).normalized()
        y=z.cross(Vector((0,-.15,-1))).normalized()
        articulated(t,a.arm[1],a.elbow[1],a.hand[1],Vector(point),(.09,-.642,-1),Matrix((y.cross(z),y,z)).transposed())
        grip(a,1,t,amount,3)
        key(a.finger[1][0],t,r=(-33,54,0))
    return k

def ensemble():
    relay.band_approach()
    for t,x,z,h,yaw,pitch_,roll,d in [
        (111.54,0,4.035,3.523,0,2,0,7),(112.3,0,2.952,3.64,0,4,0,7.58),
        (112.8,0,2.793,3.59,0,8,0,7.58),(113.73,-.018,1.411,3.61,1,18,0,7.9),(114.38,-.058,1.236,3.559,1,19,0,8.05),
        (114.94,-.008,1.177,3.46,2,22,0,7.93),(115.32,.308,1.178,2.98,5,21,-1,6.44),
        (115.83,1.391,1.381,1.627,8,6,1,4.31),(116.11,1.651,1.41,1.306,2,3,0,3.9),
        (116.51,1.577,1.434,1.31,-5,1,-2,3.86),(116.926,1.074,1.548,1.33,-9,3,0,4),
        (117.53,-.163,1.557,1.358,-3,2,1,4.2),(118.18,-1.116,1.536,1.512,-6,4,0,4.43),
        (118.67,-1.483,1.542,1.357,-5,3,0,4.1),(119.026,-1.479,1.557,1.251,-3,3,0,3.71),
        (119.34,-1.902,1.627,1.018,1,1,0,3.5),(119.62,-2.494,1.697,.791,0,0,0,3.37),
        (119.7667,-3.168,1.631,.881,0,0,0,3.4)]:
        relay.band_view(t,x,z,h,yaw,pitch_,roll,d)
    for i,x,y,yaw in [(-1,-1.292,-.084,-71),(0,.044,.724,0),(1,1.423,.096,-12)]:
        a=portrait(['Merlin','Lunasa','Lyrica'][i],.31,.465,'puff')
        hats(a,i)
        a.head.scale=(.949,.97,.957)
        tempo(a,i,x,y,yaw)
        casters=[a.root]
        if i==0:
            rot(a.body,(111,6,0,-18),(112.34,-6,3,46),(112.74,-2,5,41),(113.26,13,-8,-56),
                (113.59,2,-6,-51),(114.1,-12,4,54),(114.36,-6,4,49),(114.86,9,-5,-61),
                (115.32,15,-8,-47),(115.74,-7,5,-69),(116.51,-12,5,-47),(117.04,14,-9,-26),
                (117.38,3,5,57),(117.63,-13,6,65),(117.92,14,3,53),(118.4,5,-6,-42))
            rot(a.head,(111,1,2,3),(112.54,2,-2,21),(113.12,5,4,-23),(113.68,-3,-4,-9),
                (114.17,2,5,24),(114.49,5,0,8),(114.78,-6,-9,-22),(115.54,-1,9,-13),
                (116.51,-5,10,-19),(117.03,0,-7,3),(117.24,4,-4,19),(117.53,-6,4,19),
                (117.93,6,-5,6),(118.48,4,0,-16))
            trumpet(a)
        elif i==1:violin(a)
        else:casters.append(keys_player(a,x,y,yaw))
        for side in (-1,1):
            if i==0:
                phrases=[(111+n*.108,tuple(.276+.12*cos(n*2.41+j) for j in range(5))) for n in range(73)]
            elif i>0:
                phrases=[(111+n*.115,tuple(.341+.18*cos(j*1.7+n*1.8) for j in range(5))) for n in range(60)]
            else:
                phrases=[(111+n*.125,tuple(.212+.146*sin(1.42*n+j*2.1) for j in range(5))) for n in range(61)]
                phrases.extend([(118.88,.36),(119.06,.56),(119.19,.37),(119.36,.063),(119.6,.03)])
            knuckles(a,side,phrases)
        ground_shadow(casters,.548,.353,46*i)
    fxblur((111,.1),(111.92,1.23),(112.36,.12),(115.41,.2),(115.72,1.2),(116.04,0),(116.83,.21),(117.2,1.31),(117.44,.2),(117.96,1.34),(118.23,.3),(119.11,.3),(119.39,.43),(119.61,1.28),(119.74,.57))

def earrelay():
    pan((119.7667,0,1.99,.674),(121.54,0,1.99,.674),(122.58,0,1.99,.695),
        (122.9,.005,1.976,.713),(123.217,.008,1.873,.732),(123.37,.00,1.816,.847),
        (123.548,.008,1.723,1.268),(123.755,.007,1.568,1.856),(123.942,-.033,1.423,2.249),
        (124.085,-.119,1.394,2.28),(124.25,-.441,1.419,2.23),(124.399,-.614,1.427,2.18),
        (124.706,-.615,1.435,2.174),(124.78,-.619,1.439,2.155))
    layers=[]
    for j,(name,c) in enumerate([('Chen',0),('Ran',1),('Tewi',0),('Reisen',1)]):
        a=portrait(name,[.36,.46,.43,1.24][j],.344,'puff' if j!=3 else 'suit',c)
        y=(3-j)*3.36
        if j<3:
            layers.append(a.root)
            leaps.rebound(a,j,y)
        else:
            # Remove earlier layers only when completely occulted by Tewi.
            bg(122.633,1);bg(122.6667,0)
            for prior in layers[:2]:scale(prior,(122.7,4.21),(122.8,.0001))
            scale(layers[2],(122.87,4.21),(123.14,.0001))
            silk.turn(a,y,knuckles)
        if j==0:leaps.cat(a,c)
        elif j==1:leaps.fox(a,c)
        else:
            for i in (-1,1):silk.ear(a,i,j==2,c)
    # The pulse originates at the animated index. The shutter follows it
    # into the dancer's space without either a cut or a second dancer.
    sc=bpy.context.scene
    sc.frame_set(frame(124.7333))
    tip=a.finger[1][1].matrix_world@Vector((-.011,0,-.094))
    beam=node('Beam',None,tip)
    rod('Spark',beam,(0,0,0),(-1,0,0),.018,c=1)
    key(beam,124.61,p=tip,s=.00001)
    key(beam,124.7333,p=tip,s=(.001,1,1))
    key(beam,124.8167,p=tip,s=(1.214,1,1))
    key(beam,125.003,p=(-.726,tip.y,1.468),s=(4.33,1,1))
    key(beam,125.0667,p=(-.87,tip.y,1.427),s=(6,1,1))
    key(beam,125.17,p=(-.87,tip.y,1.427),s=(6,.001,.001))
    fxblur((119.77,.32),(119.98,.2),(120.33,0),(120.56,.62),(120.71,.43),(120.94,.11),(121.34,.77),(121.51,.55),(121.9,.03),(122.39,.81),(122.7,.18),(123.62,.29),(123.99,1.21),(124.36,0),(124.76,0),(125.02,2.3))

def airborne(stage,c):
    a=portrait('Wind',.758,.631,'puff',c)
    a.root.parent=stage
    from cast import bow
    bow(a.head,c,(0,0,.174),.703,tails=True)
    from cast import flounce
    flounce('Balloon overskirt',a.skirt,[(-.649,.271,.291),(-.612,.397,.393),(-.551,.467,.429),(-.397,.488,.467),(-.281,.449,.411),(-.092,.31,.289),(.012,.141,.128)],c,13,.036,.043)
    scale(a.skirt,(124.9,(1.47,1.47,.77)),(125.33,(1.37,1.37,.77)),
          (125.7,(1.14,1.14,.862)),(125.96,(1.45,1.45,.694)),(126.36,(1.39,1.39,.907)))
    rot(a.skirt,(124.91,14,7,-32),(125.24,8,18,-54),(125.61,-8,-10,-39),
        (125.86,-23,5,-23),(126.24,-7,-13,-21))
    drift(a,[(125.01,14),(125.54,9),(126.31,15)])
    aim(a.root,(124.91,-37),(125.21,61),(125.38,178),(125.66,331),(126.06,470),(126.36,552))
    choreo(a.root,(124.86,-.177,-1.86,.196),(125.14,-.096,-1.86,.419),
           (125.47,-.034,-1.86,.114),(125.67,0,-1.86,.19),(125.88,0,-1.86,-.284),
           (126.29,.489,-1.86,-.996),(126.7,.827,-1.86,-1.833))
    rot(a.body,(125.03,-14,6,-2),(125.33,-12,-18,12),(125.64,7,4,6),
        (125.82,11,8,5),(125.99,24,11,9),(126.27,41,3,14))
    rot(a.hair,(124.95,39,13,11),(125.31,56,23,14),(125.61,24,2,9),
        (125.86,62,-26,9),(126.19,31,17,4),(126.56,63,5,0))
    for i in (-1,1):
        pitch(a.leg[i],(125.07,5+i*29),(125.37,-23+12*i),(125.68,-14-8*i),(126.1,-29*i))
        pitch(a.knee[i],(125.14,61-16*i),(125.41,46+i*8),(125.62,38-i*16),(126.28,26+13*i))
        pitch(a.foot[i],(125.1,24),(125.68,15),(126.13,29))
        for t,x,e,o in [(125.03,-34,-82,23),(125.31,-73,-45,32),(125.44,-56,-41,17),
                      (125.61,-119,-38,11),(125.78,-137,-25,13),(126.1,-136,-12,4)]:
            swing(a,i,t,x+8*i,e+i*11,i*11,o)
    # A pair of long, elastic ribbons floats behind the leap.
    for i in (-1,1):
        train=node('Wind ribbon',a.head,(i*.087,.036,.132))
        tube('Silk',train,[(i*x,y,z) for x,y,z in [(0,0,0),(.087,.218,.037),(.156,.576,-.054),(.203,.956,-.202),
                             (.223,1.319,-.48),(.196,1.536,-.821),(.14,1.591,-1.12)]],
             [.021,.029,.046,.071,.063,.037,.002],c)
        rot(train,(124.95,-26,11,-82),(125.09,-31,17,-122),(125.26,-23,17,-202),
            (125.51,16,8,-326),(125.77,37,-9,-398),(126.,36,12,-417))
        scale(train,(124.9,1),(125.21,.97),(125.43,.91),(125.71,.324),(126.16,.177))
    return a

def leaves(p,s=1,c=None):
    plant=node('Maple',p,s=s)
    for i,L in enumerate([.82,.93,1.28,.92,.8]):
        f=node('Lobe',plant,r=(0,(i-2)*43,0),s=L)
        lathe('Petal',f,[(-.031,.014,.012),(.11,.1,.023),(.28,.129,.031),(.433,.089,.024),(.627,.007,.004)],c)
    rod('Petiole',plant,(0,0,-.259),(0,0,.176),.014,c=c)
    return plant

def seasonal_form(i,j,parent,sealed):
    """Four solid quarter fields converge into a single cross, then unfurl
    in place. Each vertex travels continuously from the seam to a leaf tip.
    No world-colour changes, raster wipes, outlines or image inputs.
    """
    x0=.719*i;z0=.639*j
    p=node('Quadrant to leaf %d %d'%(i,j),parent)
    N=256
    forms=[]
    def shape(theta):
        # The leaf profile and ridge height come from polar basis functions.
        def gap(a):return abs((a+pi)%tau-pi)
        if i<0 and j<0:
            phi=theta-radians(43)
            r=max(.122,max(L*exp(-((gap(phi-k*radians(43))/.435)**1.22)) for k,L in zip(range(-2,3),(.556,.655,.766,.602,.565))),
                  .34*exp(-(gap(phi-pi)/.077)**2))
        elif i>0 and j>0:
            phi=theta-radians(192)
            a=gap(phi)
            r=max(.023,.426*exp(-(gap(phi-pi)/.105)**2),
                  (.661-.184*exp(-(a/.075)**1.12))*(1-.013*abs(sin(a*14))**3)/
                    (1+exp(24*(a-1.166))))
        else:
            count=11 if j>0 else 8
            phi=theta+.067
            u=abs((phi*count/tau+.5)%1-.5)*2
            r=(.617 if j>0 else .589)*(.74+.26*abs(cos(u*pi*.51))**1.33)*(1+.053*sin(3*phi))
        return r
    # Negative-space blade tilts 13 degrees. Feed it a staggered wave on
    # the downbeat before the surface pulls into the creases of each leaf.
    params=[(125.,-.033,.019,0,0,5.4),
            (125.52,-.02,.019,0,0,4.2),(125.609,.026,.019,0,0,3.1),
            (125.89,.023,.019,0,.003,2.05),(126.02,.038,.036,0,.022,1.54),
            (126.11,.067,.065,.142,.021,1.24),(126.22,.098,.088,.578,.018,.954),
            (126.33,.117,.109,.981,.009,.84),(126.417,.141,.106,1,0,.81)]
    for t,gap_x,gap_z,mix,wave,limit in (params if sealed else params[-1:]):
        profile=[]
        for k in range(N):
            theta=k*tau/N
            x=sin(theta); z=cos(theta)
            dx=i*(x+.227*z);dz=j*z
            cut=min(limit,(abs(z0)-gap_z)/(-dz) if dz<0 else limit,
                           (i*(x0+.227*z0)-gap_x)/(-dx) if dx<0 else limit)
            cut+=wave*(sin(13*theta+3*t)+.46*cos(31*theta-5*t))
            R=(1-mix)*cut+mix*shape(theta)
            profile.append((R*x,R*z,.058*mix*cos(theta*4)*R))
        points=[]
        for shrink,depth in [(.002,-.047),(.57,-.028),(.952,-.011),(1,0),(.952,.011),(.57,.028),(.002,.047)]:
            points.extend((x*shrink,y*shrink+depth,z*shrink) for x,z,y in profile)
        forms.append((t,points))
    leaf=bridge('Autumn • living seam',p,forms[0][1],N,0)
    if sealed:form.key_cloud(leaf,[t for t,_ in forms],(p for _,p in forms),'Fold')
    key(p,126.06,p=(x0,.134,1.306+z0))
    # The lower pair passes the lens first. The upper pair banks away as
    # the stem of the ginkgo describes a counterclockwise arc in silhouette.
    if j<0:
        choreo(p,(126.38,x0,.134,1.25+z0),(126.84,.729*i,-.09,.585),
            (127.13,.747*i,-.358,.523),(127.32,.766*i,-.642,.344),
            (127.53,.808*i,-.96,.004),(127.71,.981*i,-1.32,-.187),
            (127.91,1.1*i,-1.57,-.692))
        rot(p,(126.38,0,0,0),(126.86,4*i,-3*i,4),(127.2,7*i,-23*i,3*i),
            (127.48,18*i,-37*i,-19*i),(127.76,37*i,-52*i,-42*i))
        scale(p,(126.38,1),(127.17,1.051),(127.49,1.167),(127.86,1.38))
    elif i>0:
        choreo(p,(126.38,.527,.134,2.026),(126.86,.589,.079,1.986),
            (127.13,.696,-.16,1.947),(127.32,.797,-.421,1.681),
            (127.51,.877,-.604,1.385),(127.77,1.094,-.863,.877),(128.12,1.873,-1.45,.202))
        rot(p,(126.38,0,0,0),(126.9,4,-6,5),(127.17,2,-33,2),
            (127.48,9,-79,6),(127.78,15,-129,12),(128.12,31,-174,32))
        scale(p,(126.38,1),(127.19,1.03),(127.62,1.157),(128.12,1.38))
    else:
        choreo(p,(126.38,-.778,.134,1.958),(126.86,-.827,.07,1.938),
            (127.13,-.963,-.098,1.851),(127.34,-1.127,-.234,1.6),
            (127.52,-1.253,-.436,1.274),(127.84,-1.514,-.705,.892),(128.21,-2,-1.213,.074))
        rot(p,(126.38,0,0,0),(126.86,-4,-6,-2),(127.24,2,17,-7),
            (127.61,15,52,18),(128.06,29,105,35))
        scale(p,(126.38,1),(127.17,1.02),(127.67,1.146),(128.09,1.235))
    return p

def wind():
    bg(125.033,0);bg(125.0667,1)
    airborne(None,1)
    # Follow the trailing edge of the horizontal pulse past the splice.
    tail=box('Pulse terminus',None,(0,0,0),(1.81,.037,.129),0)
    choreo(tail,(125.03,4.452,0,1.306),(125.067,4.4,0,1.306),
           (125.3667,3.584,0,1.306),(125.572,4.106,0,1.306))
    pan((124.97,2.07,1.294,2.379),(125.0667,1.817,1.27,2.68),
        (125.34,.629,1.245,2.612),(125.6,.079,1.266,2.594),(125.81,0,1.265,2.26),
        (126.17,0,1.218,1.751),(126.74,0,1.209,1.62),(127.5,0,1.217,1.399))
    for i in (-1,1):
        for j in (-1,1):seasonal_form(i,j,None,True)
    fxblur((125.07,2.1),(125.61,1.37),(125.84,.67),(126.48,.27),(126.95,.61),(127.5,1.92))


def attendant():
    a=portrait('Shrine attendant',1.176,.792,'long')
    a.skirt.scale=(.794,.794,1)
    a.head.scale=(.896,.879,.913)
    live.sway(a,127.51,139.35,.535,-.019)
    live.counterweight(a,127.51,139.35,.802,-.019)
    live.instep(a,133.55,139.14,.029,.052,articulated)
    scale(a.root,(127.24,.897),(128.34,.896),(129.32,.928),(130.1,.987))

    aim(a.root,(127.5,-90))
    pitch(a.head,(127.5,15),(128.58,11),(129.01,15),(129.55,8),(130.28,-1),(130.87,5),(131.46,13))
    pitch(a.hair,(127.5,-9),(129.52,-7),(130.36,2),(131.48,-7))

    broom=node('Broom',a.body,(0,-.476,.376))
    rod('Bamboo',broom,(0,0,-.995),(0,0,.621),.021,.022)
    ball('Bamboo cap',broom,(0,0,.617),.028)
    bristles=node('Flexible binding',broom,(0,0,-.942))
    rod('Broom head',bristles,(0,0,0),(0,0,-.422),.041,.136)
    rng=random.Random(128)
    for j in range(60):
        phase=j*2.3999
        u=cos(phase);v=sin(phase)
        R=rng.uniform(.137,.183)
        rod('Bristle',bristles,(.025*u,.025*v,-.022),(R*u,R*v,-rng.uniform(.402,.485)),.008,.002,n=5)
    # Counterbalance the brush stroke. The head follows the passing leaf
    # after the shoulders have come to rest, then the hand opens to catch it.
    rot(a.body,(127.5,12,3,-10),(128.15,5,0,-3),(128.45,8,-2,12),(128.81,11,4,-9),
        (129.13,3,1,-4),(129.63,1,0,3),(130.46,-2,0,4),(131.33,3,0,0),(131.99,0,0,0))
    rot(a.skirt,(127.5,2,3,0),(128.23,-2,4,7),(128.56,3,-2,-14),(128.99,0,3,7),(129.53,0,0,0))
    drift(a,[(127.55,6),(128.49,9),(129.,6),(129.46,1),(130.68,2),(131.46,3)])
    live.sweeping(a,broom,bristles)
    for side in (-1,1):
        accompany(a,side,broom,127.5,130.34 if side>0 else 131.636,
            lambda t:live.brush_pose(side,t),(.36*side,.24,-1))
    for i in (-1,1):
        grip(a,i,127.5,56)
        key(a.finger[i][0],127.5,r=(-49,58*i,4))
        if i>0:
            knuckles(a,i,[(127.5,.51),(130.39,.529),(130.67,.63),(130.88,.455),
                          (131.22,(.21,.22,.28,.32,.49)),(131.36,.51),(131.7,.33),(132.19,.17)])
        else:
            knuckles(a,i,[(127.5,.52),(131.52,.47),(131.88,.12)])
        for sleeve in a.elbow[i].children:
            if sleeve.name.startswith('Bell sleeve'):
                scale(sleeve,(127.5,(.83,1.05,.96)),(130.31,(.783,.83,.939)),
                      (130.76,(.79,1.03,.902)),(131.37,(.847,1.04,.887)),(132.1,(.6,.63,.56)))

    for t,x,y,z,tilt,g in [(130.43,.214,-.329,.424,.71,58),
                        (130.57,.228,-.439,.514,.74,47),(130.78,.201,-.53,.502,.46,38),
                        (131.02,.203,-.55,.531,.26,15),(131.26,.194,-.546,.564,.074,11),
                        (131.35,.186,-.557,.543,.05,14),(131.51,.168,-.594,.483,.13,34),
                        (131.77,.192,-.274,.306,-.61,29),(132.,.19,-.083,-.095,-4,13)]:
        Z=-Vector((0,-1,tilt)).normalized()
        Y=Z.cross(Vector((0,0,-1))).normalized()
        articulated(t,a.arm[1],a.elbow[1],a.hand[1],Vector((x,y,z)),(.292,.213,-1),
                    Matrix((Y.cross(Z),Y,Z)).transposed())
        grip(a,1,t,g,6)
        key(a.finger[1][0],t,r=(-33,67,0))
    swing(a,-1,131.86,-11,-39)
    swing(a,-1,132.,2,-9)
    # The attendant recedes to match Kanako underneath the passing skirt.
    scale(broom,(131.82,1),(132.028,.0001))
    for t,x,y,z,size in [(131.54,0,0,0,1),(131.733,-.047,.24,.079,.941),
                          (131.859,-.217,.571,.57,.603),(131.936,-.193,.767,1.049,.271),(132.,-.16,.833,1.29,.179),
                          (132.033,.019,.939,1.301,.176)]:
        key(a.root,t,(x,y,z),s=size)
    return a

def courtyard():
    pan((127.683,0,2.46,3.093,3,46),(127.84,-.013,1.879,3.093,6,44),(128.25,-.093,.901,3.075,7,38),(128.75,-.107,.931,2.859,-13,34),
        (129.27,-.139,1.256,2.164,-14,18),(129.96,-.283,1.718,1.065,-9,4),(130.56,-.263,1.727,1.021,-4,2),(131.39,-.282,1.717,1.037,-1,1),(132.033,-.421,1.606,1.062))
    a=attendant()
    ground=ground_shadow([a.root],.086,.347,-66)
    choreo(ground,(131.12,0,0,-.046),(131.53,0,0,-5))
    l=leaves(None,.089)
    scale(l,(130.03,.000001),(130.27,.089))
    choreo(l,(129.997,-.51,-.21,2.297),(130.36,-.72,-.21,2.082),(130.63,-.627,-.21,1.973),(130.94,-.723,-.216,1.846),(131.32,-.664,-.22,1.674),(131.44,-.687,-.219,1.583),(131.66,-.702,-.218,1.488))
    rot(l,(130.04,0,0,0),(130.71,36,259,4),(131.63,-26,692,0))
    live.touch(l,a)
    d=dancer()
    # The leaf caught between two open hands becomes Hina's sash clasp.
    # The original leaf and every petal stay attached to the animated belt.
    clasp=node('Maple • fastening',d.body,(.097,-.146,.12))
    follow=l.constraints.new('COPY_LOCATION')
    follow.target=clasp
    for t,w in [(131.31,0),(131.41,.249),(131.55,.89),(131.64,1)]:
        follow.influence=w
        follow.keyframe_insert('influence',frame=frame(t))
    scale(l,(131.37,.089),(131.58,.11),(131.76,.081))
    for t,r in [(131.56,679),(131.98,790),(132.63,860),(133.46,999)]:key(l,t,r=(-11,r,0))
    cradle=mountain(a)
    fxblur((127.5,1.92),(128.06,.5),(129.57,.13),(131.32,.15),(131.58,1.36),(131.873,1.75),(132.033,1.42))
    return cradle

def dancer():
    from cast import bow
    d=portrait('Hina',.633,.737,'puff')
    d.root.scale=(.702,.702,.702)
    bow(d.head,None,(0,-.05,.186),.897,tails=True)
    aim(d.root,(131.18,0),(131.66,310),(132.042,600),(132.63,890),(133.47,1218))
    rot(d.body,(131.29,-9,4,6),(131.82,4,3,-11),(132.35,6,-6,7),(132.97,9,4,-6))
    rot(d.hair,(131.31,18,-2,-13),(131.97,32,9,-32),(132.84,27,-13,-15))
    rot(d.skirt,(131.27,9,4,-15),(131.69,8,-2,-49),(132.12,-6,11,-69),
        (132.67,5,5,-78),(133.31,9,-3,-71))
    from cast import flounce
    flounce('Overdress',d.skirt,[(-.749,.366,.36),(-.722,.458,.421),(-.687,.481,.439),
            (-.578,.448,.424),(-.498,.393,.379),(-.26,.259,.248),(.01,.131,.136)],None,14,.052,.033)
    drift(d,[(131.32,9),(131.82,17),(132.32,11),(132.96,7)])
    for i in (-1,1):
        ribbon=node('Streamer',d.body,(i*.131,.107,.122))
        tube('Trailing silk',ribbon,[(0,0,0),(.167*i,.11,-.167),(.23*i,.36,-.185),(.354*i,.92,-.099)],[.03,.017,.021,.004])
        rot(ribbon,(131.13,-22,7,-8*i),(131.72,1,4*i,-56),
                   (132.24,-32,21*i,-31),(132.96,-13,-21,-42))
        pitch(d.leg[i],(131.27,-2+i*8),(131.86,-7-4*i),(132.53,-4+13*i),(133.19,7*i))
        pitch(d.knee[i],(131.27,17),(131.91,8+3*i),(132.51,14-10*i),(133.19,12))
        pitch(d.foot[i],(131.32,24),(132.01,21),(132.7,33))
        swing(d,i,131.14,-16,-14,14*i,29)
        swing(d,i,132.1,-26,-9,6*i,15)
        swing(d,i,132.37,-25,-12,0,43)
        swing(d,i,132.58,-11,-8,0,82)
        swing(d,i,132.88,-16,-27,0,58)
        swing(d,i,133.31,-32,-11,0,21)
        for t,g in [(131.13,41),(131.49,22),(131.95,12),(132.54,4),(132.94,21)]:
            grip(d,i,t,g,5)
    scale(d.skirt,(131.27,(1.18,1.18,.85)),(131.98,(1.54,1.54,.744)),(132.63,(1.39,1.39,.855)),(133.29,(1.31,1.31,.89)))
    choreo(d.root,(130.12,-6.83,-1.67,.271),(131.07,-2.1,-1.67,.593),(131.225,-1.346,-1.67,.732),(131.29,-1.132,-1.67,.753),
        (131.54,-.748,-1.67,.841),(131.934,-.404,-1.67,.976),(132.033,-.398,-1.67,.989),
        (132.51,-.206,-1.67,1.004),(132.87,.476,-1.67,.703),(133.32,1.674,-1.67,.089),(133.65,2.874,-1.67,.01))
    return d

def mountain(a):
    pan((132.033,-.421,1.606,1.062),(132.4,-.138,1.53,1.153),(132.98,0,1.313,1.351),(133.47,0,1.062,1.376,0,6),
        (134.43,.224,1.338,1.941),(135.44,.503,1.322,1.949),(137.95,.493,1.322,1.949),(138.74,.265,1.462,1.366),(139.31,.283,1.457,1.291))
    # One continuous rig. As Hina passes, the attendant's tresses curl
    # under, the train lengthens and the headdress opens like a flower.
    a.root.name='Attendant • Kanako'
    scale(a.hair,(127.25,(1,.952,.65)),(129.93,(1,.95,.821)),(131.78,(1,.95,.816)),
          (131.99,(1.042,1.048,.337)),(132.36,(1.021,1.03,.313)))
    for bulb in a.body.children:
        if bulb.name.startswith('Bodice'):scale(bulb,(131.54,1),(132.15,(1.029,1.144,1)))
    scale(a.skirt,(131.81,(.794,.794,1)),(132.19,(.763,.776,1.069)),(134.36,(.97,.963,1.082)))
    rot(a.body,(133.49,0,0,-1),(134.27,-3,2,2),(135.39,3,-2,-3),(135.69,0,0,3),
        (136.21,-5,2,-6),(136.72,-1,0,-1),(137.49,1,-1,3),(138.14,-4,2,-4),
        (138.54,-2,-4,-6),(138.85,-4,-1,-2),(139.34,-3,1,0))
    rot(a.hair,(132.2,6,-1,4),(134.77,-1,4,2),(135.6,2,-2,-2),(136.4,9,4,-3),
        (137.4,-2,1,2),(138.28,4,0,3),(138.72,13,2,17),(139.2,5,1,-1))
    for side in (-1,1):
        for t,g in [(132.2,18),(134.4,23),(135.41,9),(136.24,36),(137.39,21),(138.56,31),(139.33,15)]:
            grip(a,side,t+.03*side,g,4)

    l=portrait('Suwako',.487,.579,'long')
    live.sway(l,134.46,139.37,.846,.127)
    live.counterweight(l,134.51,139.38,.918,.127)
    drift(a,[(134.3,3),(135.55,2),(136.03,12),(136.67,5),(137.98,4),(138.33,9),(138.74,4)])
    for i in (-1,1):
        blade=feather(a.head,.104+i*.022,-.149,.15-i*.028,.391,16+i*9)
        scale(blade,(131.85,.001),(132.26,.412),(132.74,.382))
        rot(blade,(132.21,0,17+i*9,0),(134.24,4,19+i*12,5),(136.31,-4,14+i*9,-4),
            (138.33,2,19+i*10,3),(138.77,12,17+i*18,-6),(139.37,4,15+i*11,0))
    # Cropped silhouette at first appears distant, then fills the frame.
    scale(a.root,(132.033,.166),(133.26,.232),(133.61,.319),(134.4,.946),(137.64,.951),(138.41,.978),(139.34,1.011))
    choreo(a.root,(132.033,-.136,.939,1.292),(132.46,-.116,.94,1.183),(132.97,0,.94,1.082),(133.44,0,.94,.677),(133.81,0,.94,.376),(134.46,0,.94,.012))
    contact=ball('Pedestal',None,(0,0,.73),(.05,.025,.012),.176)
    choreo(contact,(132.033,-.136,.939,1.292),(132.46,-.116,.94,1.183),(132.97,0,.94,1.082),(133.44,0,.94,.677),(133.81,0,.94,.376),(134.46,0,.94,.012))
    scale(contact,(131.91,.0001),(132.033,(.043,.029,.005)),(133.44,(.091,.115,.007)),(134.15,(.188,.214,.021)),(134.38,.0001))

    aim(a.root,(132.033,-91),(138.24,-91),(138.72,-121))
    pitch(a.head,(133.44,9),(134.8,-3),(135.8,2),(136.4,5),(137.12,-1),(138.29,-6),(138.6,14),(139.1,7))
    for i in (-1,1):
        swing(a,i,133.71,6,-18,0,2)
        swing(a,i,134.59,21,-56,0,2)
        swing(a,i,135.34,-1,-3,1,3)
        swing(a,i,136.28,7,-14,0,3)
        swing(a,i,137.81,-7,-6,0,2)
        swing(a,i,138.17,47,-96,0,3)
        swing(a,i,138.43,54,-107,0,1)
        swing(a,i,138.79,51,-105,0,3)
        swing(a,i,139.36,43,-86,0,1)
    h=node('Frog hat',l.head,(0,0,.126))
    lathe('Sunhat',h,[(-.09,.519,.502),(-.054,.512,.498),(-.011,.349,.342),(.024,.226,.22),(.26,.23,.215),(.306,.193,.183)])
    for i in (-1,1):ball('Eye',h,(.133*i,-.133,.269),.104)
    scale(l.root,(129.1,.0001),(133.18,.0001),(134.56,.634))
    scale(h,(134.4,1),(135.6,(.886,.907,1)),(136.39,(.923,.912,.891)),
          (137.54,(.862,.859,.971)),(138.61,(.932,.943,1)))
    rot(h,(135.21,0,2,-8),(135.63,6,-6,2),(135.98,-7,12,-8),
        (136.33,1,-12,9),(136.64,6,4,-2),(136.94,-4,-1,2),(137.39,4,-6,2),
        (138.39,-1,3,-7),(138.92,5,4,11),(139.29,0,0,0))
    rot(l.body,(135.47,15,-8,-5),(135.87,-6,5,4),(136.12,-11,-6,6),(136.38,8,4,-8),
        (136.69,-2,0,3),(137.27,1,-3,7),(138.34,-4,7,3),(138.72,4,-6,-2),(139.35,1,1,2))
    rot(l.skirt,(135.45,2,-3,5),(136.19,8,7,-14),(136.48,-12,-7,16),(136.78,3,3,-5),
        (137.21,2,5,18),(137.75,0,0,2),(138.66,3,-7,39),(139.24,1,2,3))
    drift(l,[(135.65,4),(136.23,15),(136.6,7),(137.1,4),(138.6,12),(139.16,3)])

    choreo(l.root,(134.43,1.22,0,-1.412),(134.63,1.22,0,-.785),(134.81,1.22,0,-1.345),(135.18,1.216,0,-.831),(135.42,1.214,0,-1.142),(135.81,1.157,0,-.184),(136.187,1.086,0,.221),(136.57,1.089,0,.135),(137.07,1.074,0,.134),(138.06,1.064,0,.152),(138.68,.476,0,.343),(139.21,.423,0,.328))
    aim(l.root,(135.54,-5),(135.93,-50),(136.29,0),(136.92,-7),(137.28,-27),(138.21,-34),(138.76,-233))
    pitch(l.head,(135,-2),(136.27,11),(137.12,9),(137.44,-25),(138.32,-22),(138.87,8))
    rot(l.head,(137.438,-25,-7,-31),(138.306,-22,3,-31),(138.653,5,6,12))
    for i in (-1,1):
        for t,x,e,z,y in [(135.27,9,-14,0,2),(135.78,22,-28,0,3),(135.99,9,-18,0,67),(136.16,-8,-12,0,106),(136.43,-11,-9,0,117),(136.75,2,-6,0,102),(136.91,-4,-29,0,31),(137.037,19,-48,0,18),(138.31,21,-34,0,5),(138.65,10,-19,0,8)]:
            swing(l,i,t,x,e,i*z,y)
        # Elbows to the sides at the crest of the jump. Solved in the
        # waist frame so the wrists follow the short jacket on landing.
        for t,y,z in [(137.128,-.12,.158),(137.236,-.081,.098),(137.472,-.089,.095),
                      (137.86,-.072,.101),(138.143,-.079,.112)]:
            articulated(t,l.arm[i],l.elbow[i],l.hand[i],Vector((i*.190,y,z)),(i,.34,.3))
        for t,g in [(135.7,34),(136.18,4),(136.69,6),(137.21,31),(138.24,19),(138.79,32)]:
            grip(l,i,t,g,7)
        pitch(l.leg[i],(135.46,9+i*7),(135.99,-18+i*4),(136.32,-8+i*9),(136.69,3+i*3),
              (137.04,-6+i*8),(138.16,2+i*6),(138.61,-9+i*21),(139.01,3+i*9))
        pitch(l.knee[i],(135.74,31-i*13),(136.16,27+i*14),(136.62,12),(137.23,7+i*5),(138.57,26-i*13))
        pitch(l.foot[i],(135.61,42),(136.25,29),(136.87,12),(138.69,21))

    cradle=relay.aperture(form.converge((a,l)))
    fxblur((132.033,1.4),(132.48,1),(132.91,2.1),(133.53,.35),(134.41,.11),(135.42,.15),(135.95,2.4),(136.18,.16),(138.36,.64),(138.63,.06),(139.19,.24),(139.377,8.3),(139.489,13.6),(139.544,12.1),(139.603,4.9),(139.72,1.2),(139.86,.22),(140,.24),(140.5,.24))
    return cradle

def autumn_run():
    blocks=[(119.7667,125.0667,'Rabbit Relay'),(125.0667,127.5,'Autumn Cascade'),
            (127.5,132.0333,'Sweeping Leaves'),(132.0333,140,'Mountain gods')]
    with Set('Relay',0) as ears:
        earrelay()
    with Set('Wind',1,1,(0,0,0),(-3.46,2,.121)) as gale:
        wind()
    with Set('Courtyard',0) as court:
        cradle=courtyard()
    ears.park(in_at=119.24,out_at=125.2)
    gale.park(in_at=124.7)
    ears.camera()
    relay.rack()
    gale.camera()
    # Cross through the quadrants into a courtyard tilted 47 degrees
    # towards the camera. Follow the same leaf meshes into the new basis.
    shift=Vector((-3.46,2,1.338))
    bank=Vector((0,2.06,0))
    R=Matrix.Rotation(radians(47),3,'X')
    S=1.399/3.093
    court.o.rotation_euler=(radians(47),0,0)
    court.o.scale=(S,)*3
    key(court.o,124.864,p=(210,0,-24))
    for t,z in [(124.9,14),(125.47,10),(127.13,6.12),(127.3,4.016),(127.5,3.073)]:
        key(court.o,t,p=shift+bank+S*(R@Vector((0,0,-z))))
    key(gale.o,127.5,p=gale.p,r=(0,0,0))
    for t,x,z,h,yaw,pitch,roll in court.moves:
        stage.cam(t,0,0,h*S,0,0,roll)
        m=R@Euler(ang((-pitch,0,yaw))).to_matrix()
        rot_degree=tuple(map(degrees,m.to_euler()))
        p=shift+bank+S*(R@Vector((x,0,z-3.073)))
        key(stage.pivot,t,p=p,r=rot_degree)
        # Leave the flyers at their natural exits. Moving the whole assembly
        # sideways after the reveal used to bring a leaf back across the gate.
        key(gale.o,t,p=p+m@Vector((0,-2.06,-1.217)),r=rot_degree)
    relay.leave_court(court,gale,cradle,S,p)
    return blocks

def build():
    blocks=scales()
    with relay.theatre() as band:
        ensemble()
    band.park(in_at=110.98,out_at=120.81)
    blocks.append((110.8,119.7667,'Prismriver'))
    blocks.extend(autumn_run())
    export_take(blocks,'One lens. Crescent, tablet, fire, orbit, moon, trio, ears, leaves and eyelid.')
