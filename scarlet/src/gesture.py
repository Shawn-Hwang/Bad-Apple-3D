"""Shared pointing gesture, elbow arc, bat-wing reveal and teacup contact."""
from stage import *
from overlap import follow_through
def hand_details(a,i):
    # Divide each existing closed digit into three articulated sections by
    # bending the distal rings. Preserve the artist's proximal rotations.
    pads=[]
    # The heel lies just under the lower forearm, even at full flexion.
    # Both adjacent performers use this same articulated hand in close-up.
    grip=a.hand[i]
    ball('Thenar',grip,(-.005*i,-.023,-.041),(.025,.024,.044),n=28)
    ball('Heel',grip,(0,.009,-.022),(.028,.031,.047),n=28)
    ball('Carpus',a.elbow[i],(0,0,-.295),(.031,.035,.041),n=28)
    for o in grip.children:
        if o.name.startswith('Palm'):
            for v in o.data.vertices:
                v.co.y*=1.04

    for j,bone in enumerate(a.finger[i]):
        o=next(p for p in bone.children if p.name.startswith('Digit'))
        reach=max(-v.co.z for v in o.data.vertices)
        # Rebuild rounded distal pads as part of each closed skin. Keep
        # the same vertices throughout the change from pointing to cupping.
        profile=[(1,.043),(.995,.29),(.981,.53),(.948,.69),(.90,.765),
                 (.74,.83),(.68,.86),(.59,.884),(.49,.92),(.39,.97),
                 (.27,.996),(.12,1.),(.02,.983),(-.06,.933)]
        rad=.0147 if not j else .0122
        rings=[(-reach*u,w*rad,.945*w*rad,-i*.0088*max(0,u)**2,
                -.0023*max(0,u)**4) for u,w in profile]
        shaft=lathe('Digit • tapered pad',bone,rings,n=16)
        bpy.data.objects.remove(o,do_unlink=True)
        o=shaft
        o.shape_key_add(name='Open')
        rolled=o.shape_key_add(name='Distal flexion')
        for v in rolled.data:
            p=v.co.copy()
            for length,angle in ((.70,36),(.39,62)):
                base=Vector((0,0,-length*reach))
                if p.z<base.z:p=Matrix.Rotation(i*radians(angle),3,'Y')@(p-base)+base
            v.co=p
        pads.append(rolled)
        if j:
            ball('Knuckle pad',bone,(0,0,-.006),(.0134,.0134,.014),n=20)
        if j==0:
            ball('Thumb • root',bone,(0,.004,-.007),(.021,.019,.034),n=20)
    return pads
def pose(a,i,f,u,e,w,twist=0,splay=0,bank=0):
    t=(f-1)/30
    key(a.arm[i],t,r=(-u,-i*splay,bank))
    key(a.elbow[i],t,r=(-e,0,0))
    key(a.hand[i],t,r=(-w,0,twist))
def finger_arc(a,first):
    i=-1
    pads=hand_details(a,i)
    a.curls={i:pads}
    # The wrist follows the elbow, while the index continues for another
    # two frames at the turnarounds. All angles stay relative to the parent.
    beats=[
        (1020,43,92,34, 8),(1022,36,110,42,14),
        (1024,29,123,50,18),(1026,30,123,46,18),
        (1030,29,117,  7, 4),(1032,30,117, -2, 1),
        (1037,30,121,48,15),(1043,30,117, -3, 1),
        (1049,30,121,48,15),(1055,30,116, -3, 1),
        (1061,29,111,49,16),(1063,31,109,49,16),
        (1069,32, 96, 4, 0),(1070,32,96,4,0),
        (1074,32, 97,56,17),(1075,32,97,55,17),
        (1080,32, 95,18,1),(1084,32,95,8,0),
        (1086,32,95,6,0),(1088,32,95,6,0),
        (1090,32,95,6,0),(1092,32,95,6,0),
        (1094,34,92,11,2),(1096,34,86,18,6),(1099,25,82,14,0),(1101,20,84,8,0)]
    for f,u,e,angle,tip in beats:
        if not first and f<1084:continue
        if first and f>1092:continue
        pose(a,i,f,u,e,angle,-4 if f<=1092 else 3,0,0 if f<=1092 else 3 if f<=1094 else 9)
        for j,part in enumerate(a.finger[i]):
            fold=max(0,min(1,(f-1018)/5,(1102-f)/7))
            if j==0:
                x,y,z=(-26,-9,-5) if f>=1086 else (16,-69,-2)
                if f>=1088:x,y,z=-45,-7,-2
                key(part,(f-1)/30,r=(x,y,z))
            else:
                extend=j==1 and f<1096
                bend=0 if extend else (44 if j==1 else 53+2*j)*fold
                key(part,(f-1)/30,r=((-tip if extend else (2.7-j)*5),-bend,0))
            pads[j].value=(.17 if j==0 else (0 if f<1096 else .89) if j==1 else .961)*fold
            pads[j].keyframe_insert('value',frame=f)
    if first:
        for v in pads:v.value=0;v.keyframe_insert('value',frame=1016)
    if not first:
        for f in (1091,1094,1099):
            pose(a,1,f,7,102,1,2,0,-76)
    # Compose around the first knuckle and follow the change of scale.
    # Identical poses and camera samples on both sides of the hand-off.
    for f,x,z,h in [
        (1061,-.345,1.562,.361),(1064,-.377,1.552,.282),
        (1067,-.459,1.537,.258),(1070,-.476,1.523,.265),
        (1074,-.463,1.532,.274),(1077,-.453,1.536,.272),
        (1082,-.483,1.523,.262),(1086,-.489,1.518,.265),
        (1088,-.488,1.518,.268),(1089,-.486,1.52,.269),
        (1090,-.483,1.522,.271),(1091,-.48,1.525,.274),
        (1092,-.467,1.531,.302),(1094,-.451,1.563,.456),
        (1097,-.389,1.576,.731),(1100,-.329,1.592,.946),
        (1104,-.161,1.587,1.114),(1110,-.02,1.562,1.266)]:
        if first and f>1092:continue
        if not first and f<1086:continue
        cam((f-1)/30,x,z,h)
    for obj in a.elbow[-1].children:
        if obj.name.startswith('Bell sleeve'):
            for f,s in [(1049,1),(1057,.91),(1064,.34),(1084,.13),(1089,.04)]:
                key(obj,(f-1)/30,s=(.44*s,.333*s,.378*s))
def library(a):
    for t in (35.54,36.30):key(a.body,t,r=(0,0,0))
    for t,x in [(34.03,2),(34.22,-3),(34.68,1),(35.21,3),(35.66,0),(36.32,0)]:key(a.head,t,r=(x,0,0))
    finger_arc(a,True)
    # Forward curls frame the fingertip until the camera clears the face.
    for side in (-1,1):
        curl=node('Temple • silk',a.head,(side*.148,-.117,.018))
        for j in range(5):
            x=side*(j-2)*.009
            tube('Temple lock',curl,[(x,.018,.055),(x,-.005,-.073),
              (x,-.032,-.184),(x*.85,-.036,-.326),(x*.91,-.064,-.451),
              (x,-.079,-.562+.01*j)],[.022,.024,.019,.017,.011,.0003],n=12)
        for f,angle in [(854,0),(869,-15),(880,2),(919,6),(958,-1),(971,6),(985,9),(997,5),
                        (1017,11),(1023,3),(1037,1),(1051,1),(1062,14),(1077,16)]:
            key(curl,(f-1)/30,r=(angle,side*3,side*1.4))
        for f,w in [(849,.002),(869,.62),(882,1)]:key(curl,(f-1)/30,s=w)

    for i in (-1,1):
        for ob in a.elbow[i].children:
            if ob.name.startswith('Bell sleeve'):
                for t,g in [(29.44,.8),(30.32,.77),(31.14,.75),(31.39,.83),(32.0,.79),(32.64,.67),(33.13,.69),(33.68,.762),(34.08,.425),(34.38,.398),(34.74,.382)]:
                    key(ob,t,s=(g,g*.73,g+.105))
def solve_cup(a,i,f,target,tilt):
    # The elbow follows the sphere intersection with the pole below and out.
    from overlap import smooth
    settle=smooth((f-1171)/23)*(1-smooth((f-1212)/6))
    origin=Vector((i*(.20-.012*smooth((f-1103)/17)),.006*settle,.53-.05*settle))
    a.arm[i].location=origin
    a.arm[i].keyframe_insert('location',frame=f)
    ray=target-origin
    length=min(.628,ray.length)
    unit=ray.normalized()
    along=(.33**2+length**2-.30**2)/(2*length)
    flare=smooth((f-1100)/15)*smooth((1187-f)/16)
    pulse=1 if i==1 else .30
    pole=Vector((i*(-.18+.169*settle+.154*flare*pulse),-.34,-1))
    elbow=origin+along*unit+(pole-unit*unit.dot(pole)).normalized()*sqrt(max(0,.33**2-along**2))
    base=Vector((0,0,-1))
    upper=base.rotation_difference(elbow-origin).to_matrix()
    lower=base.rotation_difference(target-elbow).to_matrix()
    palm=Euler((radians(tilt-90),0,0)).to_matrix()
    for o,m in [(a.arm[i],upper),(a.elbow[i],upper.transposed()@lower),(a.hand[i],lower.transposed()@palm)]:
        e=m.to_euler('XYZ',o.rotation_euler)
        o.rotation_euler=e
        o.keyframe_insert(data_path='rotation_euler',frame=f)
def vampire(a,cup,bats):
    finger_arc(a,False)
    a.curls[1]=hand_details(a,1)
    for f,s in [(1100,.971),(1114,.964),(1133,.973),(1150,.985),(1179,1)]:
        key(a.head,(f-1)/30,s=(s,1.044,s))
    for f,yaw in [(1086,-90),(1092,-90),(1094,-85),(1097,-76),(1100,-66),(1104,-50),(1112,-8),(1121,4),(1132,1),(1155,1),(1167,-3),(1175,-25),(1181,-53),(1187,-85),(1198,-92),(1214,-90),(1230,-90)]:
        key(a.root,(f-1)/30,r=(0,0,yaw))
    for f,x in [(1090,5),(1099,3),(1116,-4),(1133,3),(1148,1),(1162,-4),(1170,6),(1184,16),(1197,20),(1215,19),(1228,18)]:
        key(a.head,(f-1)/30,r=(x,2*cos(f/9),-.1*x))
    from nocturne import flutter
    flutter(bats)
    transfer(a,True)
    # The cup and both wrists are posed from the same evolving contact points.
    grips=[(1097,-.348,.393,.0001,0),(1100,-.314,.353,.071,0),(1103,-.312,.331,.083,0),(1110,-.415,.303,.096,2),(1121,-.516,.261,.098,4),
           (1136,-.491,.237,.10,8),(1158,-.475,.245,.10,5),(1166,-.468,.21,.10,4),
           (1175,-.558,.301,.096,9),(1180,-.537,.362,.097,12),(1188,-.527,.436,.09,5),
           (1198,-.626,.56,.091,6),(1206,-.635,.59,.09,8),(1212,-.622,.585,.09,10),
           (1216,-.584,.547,.091,12),(1218,-.597,.497,.093,12),(1221,-.602,.271,.096,12),
           (1224,-.652,.037,.105,10),(1227,-.716,-.168,.115,7),(1231,-.772,-.565,.121,1)]
    from overlap import smooth
    for f,y,z,size,r in grips:
        t=(f-1)/30
        # Keep the loop between the palms during contact, then turn it
        # into view in free fall.
        handle=r+75*(1-smooth((f-1216)/14))
        key(cup,t,p=(0,y,z),r=(0,0,handle),s=size)
    # Re-evaluate the target on intermediate frames. The rim and the palm
    # remain in one coordinate system through the shoulder and hip motion.
    # Match each sample of the 60 Hz presentation, including the first
    # half-step in contact, where automatic tangents can overshoot.
    for sample_index in range(2206,2463):
        f=sample_index*.5
        t=(f-1)/30
        channels=cup.animation_data.action.fcurves
        def sample(name,k):
            return next(v for v in channels if v.data_path==name and v.array_index==k).evaluate(f)
        y,z=sample('location',1),sample('location',2)
        size=sample('scale',0)
        release=smooth((f-1215)/6)
        for i in (-1,1):
            # Palm heel against the lower shoulder of the vessel. After
            # release the fingers uncurl before the wrists spread apart.
            rx=size*.965+.01364+.105*release
            reach=.118-.044*release
            wrist=Vector((i*rx,y+reach,z-.013+.154*release))
            wrist.z+=(.438-wrist.z)*smooth((f-1217)/4)
            if f>=1220:
                wrist.y=max(-.541,wrist.y)
            solve_cup(a,i,f,wrist,3-10*release)
            for j,b in enumerate(a.finger[i]):
                # Match the tangent of each fingertip to the widening bowl.
                # The little finger closes first under the lower shoulder.
                u=max(0,min(1,(size-.081)/.019))
                small=(-12.04,-1.0,7.,13.2,35.2)
                full=(-12.47,-1.5,5.,11.55,35.6)
                bend=((1-u)*small[j]+u*full[j]+(3.83*u*(1-u) if j==4 else 0))*(1-release)
                curl=(-12 if not j else (2-j)*2.6)-release*(16 if not j else 4-j*2)
                b.rotation_euler=ang((curl,i*bend,0))
                b.keyframe_insert(data_path='rotation_euler',frame=f)
                pad=a.curls[i][j]
                pad.value=(.04 if not j else .281+.043*j)*(1-release)+.022*release
                pad.keyframe_insert('value',frame=f)
    for f,x,z,h in [(1117,.008,1.561,1.312),(1129,.008,1.589,1.337),(1139,.019,1.595,1.334),(1150,.026,1.596,1.325),(1165,-.049,1.583,1.298),(1172,-.097,1.544,1.211),(1178,-.185,1.487,1.063),(1186,-.332,1.559,.94),(1196,-.421,1.635,.861),(1207,-.465,1.621,.828),(1216,-.477,1.531,.684),(1220,-.481,1.406,.621),(1224,-.577,1.314,.643),(1227,-.602,1.112,.668),(1231,-.716,.729,.685)]:
        cam((f-1)/30,x,z,h)
    follow_through(a,36.32,41,.92)

def transfer(a,tea):
    """Hips travel between two planted ankles. Four beats per full weight
    cycle with a smaller knee compression on each downbeat, at 138 bpm.
    The hip landmark stays in rig coordinates even during the turns.
    """
    from overlap import sample_pose,smooth
    first,last=(1102,1214) if tea else (1741,2104)
    cue=1131.2 if tea else 1931.1
    period=30*60/138
    # Compute the offsets before keying, so the previous frame's extra
    # weight is not fed back through the interpolated rotation curves.
    links=(a.root,a.body,a.head,a.hair,a.skirt)
    poses={f:[sample_pose(obj,f) for obj in links] for f in range(first,last+1)}
    for f,(waist,chest,head,hair,dress) in poses.items():
        t=(f-1)/30
        phase=(f-cue)*tau/(period*4)
        knee_phase=(f-1123.5)*tau/(period*4) if tea else phase
        down=(.5+.5*cos(4*(knee_phase+.106)))**1.4
        # Lead the shoulders with the pelvis. A sharper spring on the
        # tea tray gives way to a longer transfer under the flowering tree.
        if tea:
            envelope=smooth((f-1102)/14)*smooth((1214-f)/22)
            side=.058*envelope
            drop=.050*down+.0025
            lead=-cos(phase+.241)
            lean=2.21*cos(phase-.30)+.64*sin(phase*2-.56)
            yaw=.061
            turn=2.47
            tilt=2.85
        else:
            # The preceding shot sees the far bank across the foreground
            # performer's shoulder. As the orbit crosses, move continuously
            # from this transverse direction to the far bank's local one.
            amount=smooth((f-1882)/34)
            envelope=1-.57*smooth((f-2011)/32)
            envelope*=smooth((2104-f)/32)
            side=(.078+.012*amount)*envelope
            drop=.021*down+.007
            lead=-cos(phase+.18)
            lean=-1.64*cos(phase-.26)-.64*sin(phase*2-.31)
            yaw=radians(-54.5*(1-amount))
            turn=3.9
            tilt=3.1
        shift=side*lead
        delta=Matrix.Rotation(yaw-waist.z,3,'Z')
        hip=delta@Vector((shift,0,-drop*envelope))
        offset=Vector((0,0,1))+hip
        def bend(obj,at,rest,x,y,z):
            axis=delta@Vector((x,y,0))
            q=Vector(tuple(map(degrees,rest)))+Vector((axis.x,axis.y,z))*envelope
            key(obj,t,p=at,r=q)
        bend(a.body,offset,chest,1.14*(down-.43),lean,turn*sin(phase+.33))
        bend(a.head,None,head,-1.65*sin(4*phase-.44),-tilt*cos(phase-.58),-turn*.51*sin(phase-.79))
        bend(a.hair,None,hair,2.14*cos(2*phase-.64),5.61*cos(phase-1.05),-2.49*sin(phase-.95))
        bend(a.skirt,offset,dress,.84*sin(4*phase-.69),-5.36*cos(phase-.64),-6.18*sin(phase-.88))
        for i in (-1,1):
            # Ball of the foot remains at its mark as the supporting knee
            # straightens. Leave the ankle orientation level under the heel.
            d=Vector((.009*i,0,-.91))-hip
            k=acos(max(-1,min(1,(d.length_squared-.47**2-.44**2)/(.94*.44))))
            b=atan2(-d.x,-d.z)
            u=atan2(d.y,hypot(d.x,d.z))-atan2(.44*sin(k),.47+.44*cos(k))
            key(a.leg[i],t,p=offset+Vector((.103*i,0,0)),r=(degrees(u),degrees(b),0))
            key(a.knee[i],t,r=(degrees(k),0,0))
            ankle=Euler((u+k,b,0)).to_matrix().transposed()@Matrix.Rotation(i*.042,3,'Z')
            key(a.foot[i],t,r=tuple(map(degrees,ankle.to_euler())))

