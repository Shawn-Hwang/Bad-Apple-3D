"""Moonrise. A self-contained cut of the lunar stage at F2960 to F3324."""
from stage import *
import stage
from cast import actor
from moon_hair import style, time
from lunar_bridge import dome
from bpy_extras.object_utils import world_to_camera_view

motion=[(98.65,99.24,.54),(99.4,99.99,.36),(100.88,101.42,.46),
        (103.5,104.03,.62),(104.22,105.93,.61),(108.71,109.44,.52),
        (109.44,109.82,.45),(109.82,110.05,.56),(110.21,110.81,.46)]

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


def pose(a,poses):
    for f,x,z,yaw,spine,nod in poses:
        t=time(f)
        key(a.root,t,p=(x,0,z),r=(0,0,yaw))
        key(a.body,t,r=(spine,0,0))
        key(a.head,t,r=(nod-spine,0,0))
        key(a.hair,t,r=(-nod,0,0))

def arms(a,i,keys):
    for f,x,e,o,w,twist,close in keys:
        swing(a,i,time(f),x,e,0,o,w,twist)
        grip(a,i,time(f),close,5)

def physician(terrace):
    a=actor('Eirin',skirt=.87,hairdresser=style)
    a.root.parent=terrace
    a.root.scale=(.875,.922,.959)
    next(o for o in a.skirt.children if o.name.startswith('Petticoat')).scale=(.86,.86,1)
    # The single arrival step is absorbed at the knee. No metrical bounce.
    pose(a,[
        (2960,1.42,.041,-87,3,15),(2967,.942,.041,-87,3,22),
        (2976,.715,.047,-87,3,22),(2989,.486,.047,-86,3,22),
        (3002,.311,.047,-85,2,15),(3015,.197,.049,-85,1,5),
        (3026,.149,.051,-82,1,2),(3034,.109,.051,-74,1,0),
        (3050,.079,.051,-72,1,-4),(3067,.079,.051,-72,1,-4),
        (3081,.079,.051,-73,1,-3),(3094,.081,.048,-78,1,6),
        (3105,.099,.042,-86,2,17),(3110,.125,.042,-108,3,12),
        (3114,.161,.047,-176,4,8),(3119,.234,.048,-253,5,17),
        (3125,.327,.05,-265,5,21),(3136,.912,.05,-270,5,14),(3150,1.08,.05,-270,3,11)])
    for side in (-1,1):
        for f,l,b in [(2970,-9,8),(2988,9,7),(3005,-7,8),(3027,2,5),
                    (3108,2,5),(3119,-7,6),(3134,6,6),(3149,0,4)]:
            key(a.leg[side],time(f),r=(side*l,0,0))
            key(a.knee[side],time(f),r=(b,0,0))
        a.arm[side].scale.z=1.038
        a.hand[side].scale=(.92,.903,.934)
        p=next(o for o in a.arm[side].children if o.name.startswith('Puffed silk'))
        for v in p.data.vertices:
            v.co.y*=.87
            if v.co.z<-.091:v.co.y*=1.21
        cuff=next(o for o in a.arm[side].children if o.name.startswith('Sleeve cuff'))
        cuff.scale=(1.12,1.16,1.51)
        cuff.location.z=.025
    # The puff sleeve is narrow at the shoulder and gathered at its seam.
    for o in a.body.children:
        if o.name.startswith("Bodice"):
            for v in o.data.vertices:
                u=exp(-((v.co.z-.41)/.074)**2)
                if v.co.y<0:v.co.y*=1+.22*u
    for f,tilt in [(2970,8),(2989,7),(3003,-3),(3022,1),(3108,1),(3116,5),(3126,6),(3136,6),(3151,1)]:
        key(a.skirt,time(f),r=(tilt,0,0),s=(1,1.09,1))
    arms(a,-1,[
        (2968,10,-6,3,0,42,31),(2989,-17,-10,2,9,55,41),(3007,8,-8,3,4,42,21),
        (3024,-7,-13,2,5,27,26),(3030,-42,-34,3,33,49,38),
        (3035,-71,-32,1,19,62,24),(3042,-84,-20,1,15,64,16),
        (3051,-94,-17,1,14,37,10),(3065,-94,-17,1,13,37,9),
        (3075,-92,-13,1,12,37,9),(3086,-94,-6,1,11,36,11),
        (3096,-81,-13,1,23,65,27),(3106,-59,-47,2,30,67,47),
        (3110,-42,-60,3,23,42,39),(3114,-12,-92,2,17,50,40),
        (3121,12,-72,2,18,51,43),(3133,7,-64,4,6,36,40)])
    arms(a,1,[
        (2971,5,-8,3,6,-24,23),(2988,25,-9,4,0,-25,23),
        (3004,4,-8,3,-5,-18,21),(3024,7,-10,3,2,-18,16),
        (3037,16,-8,4,1,-16,12),(3053,26,-15,4,4,-8,11),
        (3070,26,-15,4,4,-8,11),(3093,10,-8,3,2,-18,12),
        (3109,8,-10,7,0,-19,15),(3114,-7,-79,3,13,-16,27),
        (3120,12,-70,3,19,-15,22),(3130,8,-62,4,10,-17,38)])
    for side in (-1,1):
        for f,swivel in [(3109,0),(3114,-31*side),(3119,-38*side),(3120,-38*side),(3121,-38*side),(3127,-41*side),(3130,-41*side),(3133,-41*side)]:
            t=time(f)
            bpy.context.scene.frame_set(f)
            r=a.arm[side].rotation_euler
            key(a.arm[side],t,r=(degrees(r.x),degrees(r.y),swivel))
    knuckles(a,-1,[(time(f),m) for f,m in [(2985,.63),(3015,.51),(3030,.63),
        (3041,.26),(3052,.046),(3065,.046),(3086,.177),(3096,.59),(3116,.74)]])
    knuckles(a,1,[(time(f),m) for f,m in [(2986,.43),(3020,.22),(3047,.15),(3097,.15),(3117,.54)]])

def princess(terrace):
    k=actor('Kaguya',skirt=.89,sleeve='long',hairdresser=style)
    k.root.parent=terrace
    k.root.scale=(.921,.918,.971)
    for i in (-1,1):
        cuff=next(o for o in k.arm[i].children if o.name.startswith("Sleeve cuff"))
        cuff.scale=(.795,.772,.704)
    pose(k,[
        (3151,-3.973,-.041,-90,1,31),(3161,-3.376,-.041,-90,1,31),
        (3178,-2.673,-.041,-90,3,31),(3207,-2.673,-.041,-90,3,31),
        (3227,-2.658,-.041,-90,3,21),(3247,-2.634,-.041,-90,2,17),
        (3258,-2.634,-.041,-91,2,17),(3264,-2.616,-.045,-115,2,14),
        (3267,-2.604,-.054,-144,5,12),(3270,-2.596,-.069,-192,8,11),
        (3273,-2.638,-.082,-252,7,-9),(3275,-2.664,-.082,-267,5,-24),
        (3278,-2.688,-.079,-270,4,-28),(3284,-2.669,-.074,-270,2,-30),
        (3290,-2.666,-.072,-270,1,-36),(3298,-2.666,-.071,-270,1,-36),
        (3309,-2.666,-.071,-270,1,-37)])
    # A narrow lower skirt with ease at the hips for the turning leg.
    for o in k.skirt.children:
        for v in o.data.vertices:
            amount=max(0,min(1,(-v.co.z-.10)/.59))
            v.co.y*=1.08-.34*amount
            v.co.x*=1.107-.064*amount
        if o.name.startswith("Petticoat"):o.scale=(.84,.84,1)
    k.hand[1].scale=(1.29,1.19,1.22)
    # A smooth hand closure occupies the space between the curled finger
    # roots. Keep the contact in palm space, even as the sleeve rotates.
    pads=ball('Metacarpals • bridge',k.hand[1],(-.018,0,-.083),(.032,.043,.019),n=30)
    for f,z in [(3281,.019),(3286,.042),(3297,.042),(3300,.016)]:
        key(pads,time(f),s=(.038 if f<3300 else .03,.043,z))
    for f,angle in [(3258,0),(3264,18),(3267,24),(3269,13),(3271,-22),(3274,0)]:
        bpy.context.scene.frame_set(f)
        key(k.head,time(f),r=(degrees(k.head.rotation_euler.x),0,angle))
    for i in (-1,1):
        cuff=next(o for o in k.elbow[i].children if o.name.startswith('Bell sleeve'))
        cuff.scale=(1.04,1.062,.991)
        # The outer sleeve opens out at the hand and rounds into a soft hem.
        for v in cuff.data.vertices:
            if v.co.z<-.3:v.co.z+=.024*min(1.,(v.co.y/.125)**2)
    arms(k,-1,[(3180,4,-7,13,2,12,18),(3257,4,-7,13,2,12,18),
               (3267,34,-14,28,2,13,20),(3274,26,-12,12,1,12,20),(3289,9,-11,4,2,12,22)])
    arms(k,1,[
        (3180,-2,-11,13,2,13,22),(3258,-2,-11,13,2,13,22),(3267,-11,-18,12,5,20,35),
        (3275,-38,-13,14,4,32,46),(3280,-45,-9,7,5,29,59),
        (3286,-88,-12,1,1,10,67),(3292,-120,-16,1,27,10,86),
        (3297,-127,-16,1,17,12,86),(3300,-131,-16,0,-6,-7,8),
        (3305,-131,-16,0,-6,-7,4),(3311,-131,-16,0,-7,-7,4)])
    for f,x,y in [(3286,-9,93),(3292,-5,96),(3295,-4,94),(3297,-8,94),(3298,-16,81),(3300,-39,30),(3305,-39,30),(3311,-39,30)]:
        key(k.finger[1][0],time(f),r=(x,y,19))
    for f,amount in [(3296,8),(3298,10),(3299,15),(3300,18),(3302,19),(3305,19),(3311,19),(3312,19)]:
        for i,finger in enumerate(k.finger[1][1:],1):
            key(finger,time(f),r=((i-2.5)*amount,77 if f<3299 else 4,0))
    knuckles(k,1,[(time(f),m) for f,m in [(3174,.43),(3250,.43),(3278,.62),
        (3292,.89),(3297,.99),(3299,(.2,.05,.36,.56,.81)),(3301,.04),(3310,.07)]])

def build():
    s=shot(time(2960),time(3325),'Moonrise',0)
    for f,name in [(2967,'Brim'),(2989,'Swing'),(3002,'Return'),(3026,'Reach'),(3052,'Stillness'),
                   (3114,'Turn'),(3146,'Arc'),(3178,'Waiting'),(3211,'Lift'),(3264,'Turn'),
                   (3272,'Wind'),(3287,'Fist'),(3299,'Open'),(3323,'Moon')]:
        s.timeline_markers.new(name,frame=f)
    s.render.resolution_x=1440;s.render.resolution_y=1080
    s['take_notes']='Still hands beneath the moon. Reuse the lunar sphere at each end.'
    cam(98.46,0,1.59,1.231)
    for f,x,z,h in [
        (2960,-1.48,2.27,1.24),(2968,-.773,1.764,1.779),(2979,-.338,1.405,1.975),
        (3117,-.338,1.405,1.975),(3126,-.382,1.405,1.975),(3146,-1.34,1.405,1.975),
        (3163,-2.41,1.49,1.975),(3179,-2.716,1.527,1.91),(3208,-2.716,1.527,1.91),
        (3225,-2.706,1.537,1.456),(3246,-2.693,1.605,.923),(3259,-2.693,1.609,.879),
        (3267,-2.665,1.641,.755),(3272,-2.682,1.628,.628),(3276,-2.616,1.657,.608),
        (3286,-2.311,1.818,.559),(3295,-2.213,1.988,.408),(3303,-2.192,1.96,.447),
        (3310,-2.136,2.03,.446),(3316,-2.004,2.085,.453),(3325,-1.68,2.237,.452)]:
        cam(time(f),x+1.48,z-.68,h)
    terrace=node('Palace terrace',None,(1.48,0,-.68))
    physician(terrace)
    princess(terrace)
    orb=dome()
    for f,x,z in [(2960,0,1.59),(3126,0,1.59),(3179,-.015,1.714),(3210,.012,1.727),(3245,.244,1.794),(3275,.13,1.766),(3286,.186,1.822),
                    (3295,.202,1.796),(3303,.152,1.788),(3307,.143,1.807),(3311,.113,1.782),(3316,.084,1.776),(3325,0,1.59)]:
        key(orb,time(f),p=(x,8,z),s=.68)
    for f,blur in [(2960,4),(2974,.71),(2983,.18),(3107,.16),(3114,.65),(3118,.11),
                   (3148,1.53),(3177,.21),(3214,.02),(3266,.12),(3271,.56),(3279,.22),
                   (3294,.34),(3303,.16),(3313,.52),(3325,2)]:
        fx(time(f),blur)
    tracks('moon',98.6,110.85,[(orb,(0,0,0),.68)])
