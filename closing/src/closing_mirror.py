"""Mirrored partners. The wind is in their own head/shoulder spaces.
The opening maiden keeps her original volume at the shrine; the same
tresses deploy when she comes back round the far side of the aperture.
"""
from stage import *
from cast import bow,flounce
from closing_motion import t,turn,travel,sample,finger_basis
from closing_tresses import remove_children
from lunar import articulated
from autumn_stage import portrait
from overlap import smooth
from finish_mesh import lock,turn as rounded
from autumn_motion import evaluate

def scale(o,*rows):
    for f,*xyz in rows:key(o,t(f),s=xyz if len(xyz)>1 else xyz[0])

def clear(o,path,lo,hi):
    if not o.animation_data:return
    for c in o.animation_data.action.fcurves:
        if c.data_path!=path:continue
        for q in list(c.keyframe_points)[::-1]:
            if lo<=q.co.x<=hi:c.keyframe_points.remove(q,fast=True)
        c.update()

def sorceress(a):
    # Broad flowing brim, the seam rolled underneath, a curved wadding
    # crown. A separately flexible tip takes a little longer to swing back.
    remove_children(a.hat,('Wide brim','Felt','Folded point','Butterfly'))
    remove_children(a.head,('Plait','Butterfly'))
    remove_children(a.body,('Butterfly',))
    import stage
    saved=stage.ink
    try:
        stage.ink=0
        portrait(a)
    finally:
        stage.ink=saved
    for o in a.arm[-1].children:
        if o.name.startswith(('Puff','Sleeve')):o.scale*=.725
    for o in a.arm[1].children:
        if o.name.startswith(('Puff','Sleeve')):o.scale*=.725
    # The edge undulates in three dimensions; a gathered lip reveals the
    # underside, even when the camera sees it almost straight on.
    brim=flounce('Leeward hem',a.hat,[(.015,.328,.347),(.035,.384,.397),
          (.068,.412,.437),(.099,.396,.408),(.123,.279,.306),(.129,.188,.191)],
            0,31,.014,.011)
    for v in brim.data.vertices:
        x,y,z=v.co
        v.co.z+=.045*(y/.44)**2-.023*x+.013*sin(9*x+5*y)
    rounded('Felt • round crown',a.hat,[(.047,.229,.24),(.109,.229,.216),
           (.202,.18,.183,0,.032),(.334,.147,.154,0,.078),
           (.41,.108,.136,0,.104),(.449,.052,.075,0,.124),(.454,.01,.012,0,.128)],0,56)
    tip=node('Felt • soft bend',a.hat,(0,.106,.338))
    tube('Hat point',tip,[(0,-.064,-.067),(.004,.002,-.003),(.012,.061,.003),
           (.009,.111,-.001),(.003,.171,-.022),(-.002,.204,-.054),
           (-.008,.257,-.085),(-.006,.301,-.101),(-.005,.352,-.112),(-.004,.397,-.11)],
           [.134,.113,.105,.096,.08,.063,.043,.029,.013,.0008],0,n=32)
    scale(tip,(6103,.99,.729,.917),(6136,.963,.76,.8),(6150,1,.904,.841),
          (6168,1,.837,.792),(6185,.98,.699,.756),(6207,.979,.683,.75),(6240,1,.701,.814))
    turn(tip,(6105,-4),(6126,7),(6138,-3,9),(6152,-9,-5),
         (6170,-3,2),(6187,5,0),(6198,7,-2),(6210,0,4),(6229,-4,1),(6250,8,-3))
    bow(a.hat,0,(.11,-.183,.111),.24,(4,-9,0))
    for i in (-1,1):
        # A short spiral plait, tucked behind the cheek.
        for j in range(3):
            pts=[];rs=[]
            for k in range(27):
                u=k/26
                phase=tau*(j/3+u*1.62)
                pts.append((i*(.148+.015*sin(phase)),.01+.019*cos(phase)+.028*u,-.05-.225*u+.004*sin(phase)))
                rs.append(.022-.009*u)
            tube('Temple braid',a.head,pts,rs,0,n=9)
    for o in a.body.children:
        if o.name.startswith('Bodice'):o.scale.y*=1.084
    # The crown and nape share a core so a narrow light leak cannot
    # appear when the wind lifts the top tier over the shoulder.
    rounded('Nape • tucked under',a.head,[
        (-.272,.061,.068,0,.089),(-.214,.116,.098,0,.095),
        (-.162,.155,.12,0,.093),(-.073,.185,.127,0,.099),
        (.022,.186,.119,0,.085),(.088,.141,.101,0,.075)],0,32)
    # Thickened neckline and elbow-length cuffs under the raised hand.
    rounded('Apron',a.body,[(-.068,.193,.16),(.056,.194,.164),(.224,.15,.124),
            (.371,.164,.142,0,-.02),(.434,.18,.159,0,-.019),(.532,.18,.118)],0,28)
    for i in (-1,1):
        rounded('Fitted sleeve',a.elbow[i],[(-.313,.043,.053),(-.292,.049,.055),
                (-.189,.051,.053),(-.075,.058,.061),(.019,.053,.056)],0,22)
    for o in a.skirt.children:
        if o.name.startswith(('Dress','Petticoat')):
            for v in o.data.vertices:
                x,y,z=v.co
                u=max(0,-z/.53)
                v.co.z-=.124*u
                v.co.y=.111*u+y*(1+.396*u)

def flowing(a,is_reimu):
    # Every ring is skinned in head space. Keep roots motionless and add
    # lift, lateral displacement and turning separately at the ends. The
    # denser underlayer fills out the profile in 3/4 view.
    c=int(is_reimu)
    rng=random.Random(433 if c else 717)
    strands=[o for o in a.hair.children if o.name.startswith(('Layered tress','Back • volume'))]
    for j in range(24):
        p=j/23-.5
        q=rng.uniform(-1,1)
        az=p*2.69
        x=.151*sin(az);y=.109+.066*cos(az)
        l=.414+.071*q if c else .374+.045*q
        k=lock('Wind layers',a.hair,[
                (-l,.0006,.0006,x*1.163+.021*q,y+.052+.014*q),
                (-l*.93,.012,.014,x*1.14,y+.04+.011*q),
                (-l*.79,.031,.032,x*1.03,y+.021+.004*q),
                (-l*.54,.042,.044,x*1.01,y+.012),
                (-l*.21,.047,.052,x,y),
                (.06,.041,.035,x*.82,.124)],c,j,az)
        if c:scale(k,(6119,0),(6162,1))
        strands.append(k)
    if not c:
        # Loose shoulder-length layer. It hangs clear of the longer waves
        # when the hand passes the brim and gathers again on the return.
        wake=node('Wind • upper tier',a.hair,(0,.079,-.011))
        for j in range(15):
            az=(j/14-.5)*2.94
            x=.161*sin(az)
            y=.033+.091*cos(az)
            l=.281+.032*sin(j*3.4)
            lock('Waved collar',wake,[
                (-l,.0008,.0008,x*.98,y+.077+.039*cos(j*2.1)),
                (-l*.89,.027,.038,x*1.075,y+.095),
                (-l*.62,.046,.057,x*1.065,y+.063),
                (-l*.3,.048,.053,x,y+.019),(.043,.033,.043,x*.923,y-.009)],0,j,az)
        turn(wake,(6110,0),(6131,9,-7),(6144,18,8),(6154,12,5),(6165,1,-2),(6178,15,4),
             (6186,4,-4),(6195,-5,0),(6206,4,-3),(6219,8,4),(6231,1,-6),(6246,-7,4))
        scale(wake,(6106,.91,.91,.87),(6141,.99,1.03,.93),(6156,1,1.113,.883),(6181,1,.92,.976))
    # Aerodynamic guide values: amount of deployment, wind load, crosswind,
    # then a separate whip of the tips. The two actors answer one another.
    if is_reimu:
        gust=[(6119,0,0,0,0),(6160,1,.07,0,.12),
              (6175,1,.41,-.23,.07),(6186,1,.77,-.3,.25),
              (6194,1,.63,-.21,.38),(6203,1,.12,.04,0),
              (6211,1,.22,.16,-.14),(6217,1,.52,.24,.36),
              (6224,1,.33,.15,-.07),(6231,1,.68,-.14,.32),
              (6240,1,.84,-.68,.54),(6248,1,.74,-.94,.29),
              (6255,1,.61,.87,.04),(6264,1,0,.12,-.05),(6271,1,0,0,0)]
    else:
        gust=[(6102,1,.02,.08,0),(6120,1,.08,.15,-.04),(6130,1,.12,-.36,.05),
              (6138,1,.52,-.48,.21),(6147,1,.413,-.31,.047),
              (6158,1,.312,.04,-.143),(6173,1,.1,.21,.08),
              (6183,1,.44,.17,.25),(6191,1,.71,.1,.38),
              (6199,1,.38,-.21,.14),(6209,1,.15,-.12,-.07),
              (6219,1,.17,.32,.03),(6228,1,.12,.438,-.16),
              (6235,1,.09,.583,.13),(6246,1,.074,.523,.04),(6256,1,.31,.5,.28),(6271,1,.15,.14,0)]
    for j,o in enumerate(strands):
        if not o.data.shape_keys:o.shape_key_add(name='Rooted')
        fall=o.shape_key_add(name='Long cut')
        fly=o.shape_key_add(name='Wind lift')
        cross=o.shape_key_add(name='Cross breeze');cross.slider_min=-1.
        flutter=o.shape_key_add(name='Tip wave');flutter.slider_min=-1.
        swing=rng.uniform(.92,1.09) if j else 1
        phase=.64*j+rng.uniform(-.38,.38)
        for n,v in enumerate(o.data.vertices):
            x,y,z=v.co
            k=max(0,min(1.14,(.078-z)/.516))
            u=min(1.,k)
            # Remove the backing shell's original baked trailing angle.
            dx=-x*(.073+.064*u)*u
            dy=-u*u*(.083 if c or j>=28 else .208)
            # Stack a few inner locks at the nape to keep the wind from
            # lifting every strand off the shoulder in exactly the same way.
            if j>=28:dy-=(.167 if c else .043)*u+.035*u*sin(phase)
            if j%4==1:dy-=.035*u
            dy+=.028*sin(phase)*u+.037*sin(pi*u)
            dz=-(.141 if c else .106)*k**1.3*swing+.053*k*sin(phase)
            if c and j>0:
                # Stroke groups with deliberately different section taper.
                # Move only radii about each ring's centre. All roots remain
                # attached to the same continuous volume at the nape.
                taper=.67+.6*(.5+.5*sin(j*1.45))**2
                main=12*11
                nside=12 if n<main else 7
                start=n-n%nside if n<main else n-((n-main)%nside)
                ring=o.data.vertices[start:start+nside]
                cx=sum(w.co.x for w in ring)/nside
                cy=sum(w.co.y for w in ring)/nside
                dx+=(x-cx)*(taper-1)*u
                dy+=(y-cy)*(taper-1)*u
            fall.data[n].co+=Vector((dx,dy,dz))
            q=k**1.72*swing*(.61 if j>=28 else 1.0)
            fly.data[n].co+=Vector((.006*sin(phase),(.346 if c else .235)*q,(.157 if c else .097)*q*k))
            cross.data[n].co+=Vector(((.323 if c else .446)*q,.024*q,.077*q*sin(phase)))
            flutter.data[n].co+=Vector((.063*q*sin(phase),.042*q*cos(phase),
                                            .127*q*k*(.91+.26*cos(phase))))
        for f,deployed,wind,lateral,wave in gust:
            for index,(part,v) in enumerate(((fall,deployed),(fly,wind),(cross,lateral),(flutter,wave))):
                part.value=v
                delay=0 if index==0 else ((j*7+index)%5-2)
                part.keyframe_insert('value',frame=f+delay)
    if c:
        # Broad independent guide locks among fine tips. The staggered
        # angular motion preserves their volume as the wind dies down.
        fringe=node('Ribbons • downwind locks',a.hair,(0,.107,.019))
        for j in range(11):
            az=(j-5)*.187
            x=.16*sin(az)
            y=.016+.043*cos(az)
            reach=.53+.071*sin(1.81*j)
            lock('Silkier edge',fringe,[(-reach,.001,.001,x*1.17+.011*sin(j),y+.103+.042*cos(j*2.3)),
                 (-reach*.891,.025,.029,x*1.23,y+.101),
                 (-reach*.779,.043,.059,x*1.17,y+.09),
                 (-reach*.507,.038,.041,x*1.2,y+.082),
                 (-reach*.236,.042,.051,x*1.09,y+.043),
                 (.048,.044,.048,x*.941,y)],1,j,az,loose=True)
        scale(fringe,(6117,0),(6161,1),(6241,1),(6257,.89))
        turn(fringe,(6169,0),(6183,17,4,-1),(6191,8,6,-4),(6205,-2,8,4),
             (6218,12,1,-5),(6225,1,-4,-9),(6235,18,-12,4),(6243,15,-19,5),
             (6254,8,-32,8),(6264,-4,11,4))
    # Reimu's side ribbons stay at their original length until she turns.
    if c:
        scale(a.hat,(6112,1),(6168,.644,.948,.716),(6202,.676,.972,.743),
             (6232,.665,1.024,.742),(6246,.66,1.045,.811),(6263,.71,.827,.731))
        turn(a.hat,(6106,0,0,0),(6172,19,3,-6),(6184,19,1,4),
             (6198,25,-7,3),(6215,26,6,-9),(6223,31,-7,-4),
             (6236,29,5,-14),(6254,23,-11,7),(6262,1,-3,2))
        bib=rounded('Fitted yoke',a.body,[(.08,.166,.123),(.201,.147,.118),
            (.351,.163,.164),(.438,.182,.164),(.51,.201,.123),(.571,.151,.096)],1,32)
        scale(bib,(6112,0),(6168,1),(6264,1),(6271,0))
        # Compress the bell at the elbow as the hands lift. A continuous
        # underlying rounded section connects the outer silk to the shoulder.
        for side in (-1,1):
            under=rounded('Windblown linen',a.elbow[side],[(-.319,.062,.074),
                  (-.273,.075,.09),(-.168,.091,.102),(-.087,.108,.109),
                  (.015,.087,.092),(.047,.047,.048)],1,36)
            scale(under,(6113,0),(6169,1),(6242,1),(6254,.859),(6261,.021),(6267,0))
        for j,o in enumerate(a.body.children):
            if o.name.startswith('Trailing cord'):
                wave=1 if j%2 else -1
                scale(o,(6112,1),(6160,1,.469,.514),(6254,1,.469,.518),(6266,1))
                travel(o,(6111,0,0,0),(6162,0,0,.285),(6259,0,0,.285),(6267,0,0,0))
                turn(o,(6111,0),(6174,3),(6187,8,-7*wave),(6202,-4,3),
                     (6218,6,4),(6230,-5,-2),(6240,6,19),(6252,-5,24),(6264,2,4))

def lift(a,i,first,last,rows):
    """Pose the wrist in chest coordinates. Blend into the existing
    interlock at the shoulder, elbow and hand rather than sliding the grip.
    """
    top,middle,tip=a.arm[i],a.elbow[i],a.hand[i]
    trio=[top,middle,tip]
    # Cache the entry and exit end effectors. The different shoulder levels
    # of the two actors are already accounted for by their own transforms.
    old=[]
    for f in range(first,last+1):
        evaluate(t(f))
        b=a.body.matrix_world.inverted()
        d=b@tip.matrix_world
        arm=(b@middle.matrix_world).translation-top.location
        old.append((d.translation.copy(),d.to_quaternion(),arm.normalized(),top.location.copy()))
    endkeys=[]
    for o in trio:
        endkeys.append([ (round(q.co.x),Euler([c.evaluate(q.co.x) for c in o.animation_data.action.fcurves if c.data_path=='rotation_euler']).to_matrix())
                   for q in next(c for c in o.animation_data.action.fcurves if c.data_path=='rotation_euler' and c.array_index==0).keyframe_points if q.co.x>last])
        clear(o,'rotation_euler',first,last)
    evaluate(t(first-1))
    for f in range(first,last+1):
        v=sample(rows,f)
        w=smooth((last-f)/9)
        if first>6109:w*=smooth((f-first)/8)
        p,q,h,shoulder=old[f-first]
        point=p.lerp(Vector(v[:3]),w)-shoulder+top.location
        R=q.slerp(finger_basis(v[6:9],v[9:12]).to_quaternion(),w).to_matrix()
        pole=h.lerp(Vector(v[3:6]),w)
        articulated(t(f),top,middle,tip,point,pole,R)
    # Continue at the closest angular branch up to the interlock.
    for o,cache in zip(trio,endkeys):
        for f,m in cache:
            e=m.to_euler('XYZ',o.rotation_euler)
            key(o,t(f),r=tuple(map(degrees,e)))

def arms(a,b):
    from overture import fingers,pose
    # Both wrists turn up first; the near hand then passes across the body
    # into the high reach, cools on the chest, and slowly opens to the seam.
    travel(a.arm[-1],(6129,-.2,0,.53),(6141,-.209,0,.551),
           (6153,-.207,-.068,.647),(6169,-.196,-.046,.671),
           (6178,-.196,-.02,.593),(6185,-.2,0,.53))
    for i in (-1,1):
        scale(a.hand[i],(6118,1),(6132,1.052),(6146,1.158,1.093,1.121),(6164,1.159,1.092,1.128),(6182,1.027),(6221,1))
        for digit in a.finger[i]:clear(digit,'rotation_euler',6104,6256)
        rows=[
         (6104,.714*i,-.292,.533, .341*i,.179,0, .44*i,.02,.901, .81,-.12*i,-.3*i),
         (6118,.697*i,-.299,.531, .341*i,.179,0, .456*i,-.07,.887, .82,-.11*i,-.43*i),
         (6125,.654*i,-.368,.535, .34*i,.173,0, .55*i,-.12,.827, .82,-.18*i,-.43*i),
         (6130,.656*i,-.387,.53, .34*i,.188,0, .49*i,-.19,.84, .81,-.18*i,-.44*i)]
        if i==-1:
            rows += [
             (6132,-.58,-.392,.53, -.44,.149,-.22, -.12,-.833,.525, .91,-.19,.22),
             (6134,-.432,-.383,.609, -.56,.147,-.34, .431,-.90,.04, .762,.315,-.27),
             (6136,-.287,-.431,.794, -.45,.24,-.44, .35,-.878,-.312, .778,.52,-.3),
             (6139,-.193,-.457,.894, -.29,.19,-.64, .079,-.997,.028, .59,.04,-.81),
             (6144,-.174,-.459,1.016, -.22,-.02,-.79, .034,-.863,.502, .98,-.13,-.05),
             (6151,-.175,-.472,1.128, -.17,-.08,-.79, .017,-.532,.851, .98,-.13,-.05),
             (6158,-.179,-.433,1.155, -.127,-.11,-.77, .079,-.26,.96, .98,-.13,-.05),
             (6166,-.165,-.347,1.185, -.119,-.063,-.886, .058,-.133,.989, .98,-.13,-.05),
             (6171,-.152,-.288,1.147, -.207,-.37,-.791, -.031,.081,.991, .98,-.13,-.05),
             (6175,-.148,-.303,.973, -.196,-.74,-.53, .059,.238,.948, .98,-.13,-.05),
             (6179,-.165,-.277,.631, -.107,-.482,-.71, .153,.537,.819, .68,-.66,.42),
             (6183,-.14,-.302,.443, -.31,.1,-.89, .117,.54,.819, .77,-.517,.42),
             (6190,-.14,-.287,.417, -.223,.093,-.89, .115,.496,.86, .773,-.505,.432),
             (6205,-.143,-.279,.403, -.281,.139,-.93, .055,.37,.921, .698,-.57,.456),
             (6220,-.129,-.271,.389, -.161,.168,-.928, .044,.26,.964, .759,-.58,.26),
             (6226,.093,-.331,.49, -.193,.071,-.973, .45,-.37,.8, .686,-.552,.316),
             (6230,.181,-.392,.564, -.253,.021,-.944, .593,-.712,.366, .533,-.456,.69),
             (6238,.098,-.433,.574, -.223,.143,-.87, .12,-.924,.234, .53,.111,-.83),
             (6246,-.039,-.539,.596, -.179,.09,-.917, .003,-.901,.427, .4,.16,-.899),
             (6256,-.167,-.593,.658, -.181,.069,-.93, -.033,-.962,.222, .28,.201,-.905),
             (6263,-.209,-.569,.558, -.071,.088,-.951, -.058,-.994,.008, .147,.117,-.96)]
        else:
            rows += [
             (6133,.434,-.23,.499, .374,.241,-.171, .42,-.76,.38, .74,.44,-.33),
             (6137,.189,.058,.198, .29,.279,-.618, -.02,-.6,-.79, .91,.3,-.19),
             (6141,.206,.085,.035, .38,.237,-.771, -.092,.09,-.991, .94,.152,-.06),
             (6153,.208,-.057,-.029, .282,.317,-.716, -.173,.045,-.982, .94,.222,-.205),
             (6182,.243,.021,-.045, .31,.327,-.71, -.171,.087,-.974, .949,.153,-.22),
             (6215,.108,-.064,-.032, -.076,.085,-.937, -.123,.18,-.963, .981,.137,-.213),
             (6240,.142,-.024,-.04, -.06,.121,-.91, -.14,.175,-.973, .945,.204,-.211)]
        lift(a,i,6104,6263,rows)
        for f,q,s in [(6104,5,.37),(6128,2,.51),(6135,7,.42),(6143,7,.77),(6149,0,1.06),(6154,0,2.32),(6159,0,2.21),(6165,0,1.98),(6171,9,.91),(6177,39,.62),(6183,17,.78),(6196,13,.76),(6216,21,.69),(6234,39,.48),(6246,42,.39),(6255,24,.41)]:
            fingers(a,i,t(f),q,s)
    for i in (-1,1):
        if i==-1:
            lift(b,i,6157,6267,[
              (6157,-.172,-.117,.11, -.137,.05,-.9, -.07,-.237,.9, .8,.043,.193),
              (6176,-.117,-.184,.334, -.197,.13,-.88, .21,.362,.893, .79,-.41,.156),
              (6195,-.122,-.176,.301, -.177,.11,-.89, .074,.28,.951, .8,-.43,.138),
              (6225,-.116,-.183,.325, -.188,.152,-.921, .182,.27,.941, .81,-.34,.152),
              (6241,-.132,-.203,.372, -.139,.141,-.916, .15,.18,.962, .758,-.46,.013),
              (6251,-.113,-.154,.322, -.116,.239,-.879, .117,.206,.938, .782,-.471,.12),
              (6257,-.135,-.121,.179, -.14,.269,-.937, .183,-.526,.82, .81,-.46,.111),
              (6260,-.161,-.11,.046, -.126,.221,-.93, .02,-.985,.073, .918,-.16,.028),
              (6263,-.172,-.05,-.014, -.127,.209,-.929, -.03,-.47,-.876, .905,-.235,.108),
              (6265,-.145,.019,-.02, -.113,.2,-.939, -.06,.21,-.951, .9,-.19,.017)])
        else:
            lift(b,i,6159,6267,[
              (6162,.15,-.19,.192, .471,.059,-.89, -.036,.31,.936, .751,-.59,.247),
              (6178,.169,-.296,.399, .204,.149,-.872, -.068,.45,.89, .726,-.594,.338),
              (6186,.152,-.302,.42, .16,.119,-.871, .02,.52,.851, .749,-.562,.303),
              (6202,.159,-.298,.42, .181,.105,-.87, -.075,.449,.897, .752,-.54,.318),
              (6226,.147,-.272,.425, .158,.172,-.882, -.064,.377,.919, .774,-.528,.303),
              (6240,.134,-.287,.474, .24,.128,-.89, .07,.14,.984, .734,-.64,.23),
              (6250,.15,-.298,.437, .233,.069,-.88, .05,.19,.979, .79,-.58,.192),
              (6257,.171,-.458,.427, .206,.109,-.871, .145,.64,.745, .743,-.607,-.283),
              (6263,.18,-.497,.47, .17,.115,-.877, .047,.135,.988, .71,-.41,-.21)])
        for o in b.elbow[i].children:
            if o.name.startswith('Bell sleeve'):
                clear(o,'scale',6110,6265)
                # Gather the broad free sleeve while she clasps her hands.
                if not o.data.shape_keys:o.shape_key_add(name='Bell rest')
                bell=o.shape_key_add(name='Cuff • under tension',from_mix=False)
                for v in bell.data:
                    r=max(0,min(1.,-v.co.z/.332))
                    v.co.y=v.co.y*(1.03-.258*r)-.034*r
                    v.co.z+=.022*r*(v.co.y/.23)**2
                for f,k in [(6119,0),(6172,1),(6248,1),(6266,0)]:
                    bell.value=k
                    bell.keyframe_insert('value',frame=f)
                scale(o,(6110,1),(6177,.669,.612,.836),(6225,.664,.589,.847),
                         (6254,.677,.662,.83),(6263,.804,.697,.81))

def arrange(a,b,pole):
    sorceress(a)
    flowing(a,False)
    flowing(b,True)
    for o in [a.root,a.hat,a.head,a.hair,b.root,b.head,b.hair]:
        clear(o,'rotation_euler',6107,6265)
    clear(a.hat,'scale',6107,6263)
    clear(b.root,'location',6154,6267)
    clear(pole,'location',6107,6265)
    turn(a.root,(6106,0,0,0),(6126,0,0,2),(6130,0,0,9),(6135,0,0,52),
         (6141,0,0,81),(6149,0,0,89),(6165,0,0,93),(6176,0,0,97),
         (6184,0,0,84),(6193,0,0,74),(6207,0,0,83),(6215,0,0,114),
         (6223,0,0,164),(6230,0,0,201),(6238,0,0,223),
         (6249,0,0,251),(6259,0,0,267),(6267,0,0,268))
    turn(a.head,(6106,-2),(6120,-3,-2,-1),(6135,-11,3,23),(6144,-18,2,11),
         (6154,-18,2,4),(6168,-14,0,3),(6177,-5,-3,-1),
         (6184,-2,-1,4),(6192,-6,1,8),(6207,-3,2,6),(6225,-2,-1,5),
         (6236,6,0,3),(6252,-2,1,4),(6266,5,1,1))
    travel(a.head,(6110,0,0,.815),(6135,0,.009,.82),(6149,0,.039,.786),
           (6167,0,.042,.785),(6181,0,0,.815),(6222,0,.005,.815),(6244,0,.011,.81))
    turn(a.hair,(6106,0),(6127,-2,2,-5),(6138,14,6,-8),
         (6152,21,8,-5),(6166,17,3,2),(6178,5,-8,3),(6188,7,-8,1),
         (6203,-1,3,-5),(6214,1,9,1),(6229,2,-6,-17),(6238,4,-5,-32),(6248,1,-8,-43),(6259,1,-7,-23),(6267,7))
    turn(a.hat,(6106,-3),(6127,3,2,2),(6136,-7,0,-2),(6149,-21,-6,5),
         (6165,-21,-4,6),(6179,-3,-1,8),(6188,-3,-15,2),(6203,-6,-15,4),
         (6217,-5,-8,-2),(6233,-21,19,-4),(6244,-11,20,2),(6254,-5,17,3),(6264,1,6,0))
    scale(a.hat,(6106,.91,.918,.931),(6128,.926,.957,.982),
          (6147,.863,.841,.859),(6160,.842,.797,.814),
          (6177,.894,.887,.869),(6198,.895,.846,.871),(6240,.908,.857,.885),(6256,.864,.83,.89))
    for f,x,z in [(6106,0,2.09),(6125,0,2.128),(6137,-.014,2.003),
          (6146,-.032,1.95),(6158,-.052,1.984),(6168,.077,2.036),
          (6175,.356,2.146),(6180,.696,2.235),(6186,1.149,2.322),
          (6194,1.38,2.307),(6204,1.489,2.329),(6215,1.537,2.36),
          (6230,1.529,2.353),(6241,1.424,2.281),(6249,1.327,2.21),
          (6258,1.171,2.011),(6266,.938,1.859)]:
        key(pole,t(f),(-x,.472,z))
    turn(b.root,(6106,0,0,90),(6168,0,0,68),(6184,0,0,77),(6203,0,0,82),
         (6222,0,0,94),(6239,0,0,106),(6248,0,0,119),(6252,0,0,161),(6256,0,0,232),
         (6261,0,0,258),(6268,0,0,271))
    turn(b.head,(6106,-14),(6160,5),(6178,8,1,4),(6187,9,1,6),
         (6208,11,0,7),(6230,7,0,-2),(6244,-4,0,-3),(6255,-9,0,7),(6269,-19,0,1))
    turn(b.hair,(6106,4),(6178,3,-2,8),(6189,4,6,3),
         (6202,-1,-5,4),(6215,6,3,-7),(6227,2,7,-11),
         (6240,11,0,-12),(6249,17,4,-7),(6262,18,-11,-2),(6269,11,0,1))
    for f,x,z in [(6157,3.27,3.21),(6173,2.22,2.852),(6181,1.763,2.462),
         (6190,1.566,2.357),(6203,1.538,2.34),(6221,1.584,2.345),
         (6235,1.584,2.347),(6245,1.547,2.283),(6254,1.223,2.079),
         (6260,.972,1.974),(6267,.826,1.877)]:
        key(b.root,t(f),(x,-.5,-z))
    scale(a.skirt,(6106,1,.94,.741),(6120,.99,.982,.768),(6140,1),
        (6182,.93,.949,.939),(6207,.879,.963,.924),(6232,.883,.947,.932),(6254,1))
    turn(a.skirt,(6119,1),(6137,13,6,-7),(6156,-7,7,2),(6176,11,-5,1),(6187,23,4,-5),
        (6207,24,6,0),(6222,12,-15,4),(6238,-9,-19,10),(6249,-14,-13,1),(6266,2,1,0))
    arms(a,b)


def smooth_exit(actor,side):
    # The interlock sets fresh wrist and elbow rotations. Preserve the
    # preceding continuous Euler branch while retaining all keyed poses.
    for o in (actor.arm[side],actor.elbow[side],actor.hand[side]):
        curves=sorted([c for c in o.animation_data.action.fcurves if c.data_path=='rotation_euler'],key=lambda c:c.array_index)
        read=lambda f:Euler([c.evaluate(f) for c in curves])
        previous=read(6265)
        for f,raw in [(round(q.co.x),read(q.co.x)) for q in curves[0].keyframe_points if q.co.x>6265]:
            e=raw.to_matrix().to_euler('XYZ',previous)
            key(o,t(f),r=tuple(map(degrees,e)))
            previous=e
