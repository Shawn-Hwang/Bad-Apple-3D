import os
"""Mirror duet, turning seal, and the reprise. The divider is a keyed surface."""
from overture import *
motion=[(203.5,203.9,.5),(204.31,204.81,.4),(205.37,206.43,.67),(208.15,209.82,.56),(210.27,213.31,.62),(213.62,214.15,.39),(214.92,215.44,.55),(215.45,215.74,.245),(215.75,216.43,.48),(216.79,217.3,.8)]

def divider(parent,y,keys):
    # A flexible partition with an S bend; the upper and lower arcs are semicircles.
    rows=[]
    for k in range(321):
        z=-1+2*k/320
        rows.append((z,.354*tanh(z/.13)))
    rows=[(-6,0)]+rows+[(6,0)]
    vs=[(x,y,z) for z,d in rows for x in (-6,0)]
    ob=mesh('Partition • S',parent,vs,[(j,j+1,j+3,j+2) for j in range(0,len(vs)-2,2)],1)
    ob.shape_key_add(name='Plane')
    arc=ob.shape_key_add(name='Curls')
    for j,(z,d) in enumerate(rows):arc.data[j*2+1].co.x=d
    for t,v in keys:
        arc.value=v;arc.keyframe_insert('value',frame=frame(t))
    return ob

def duet(existing=None):
    import stage
    stage.scene['long_take_start']=6106
    stage.scene['long_take_end']=6573
    if existing:
        a,b,pole,slot=existing
    else:
        a=actor('Marisa',c=0)
        b=actor('Reimu',c=1)
        pole=node('Inverted axis',None,(0,180,0),(0,180,0))
        a.root.parent=pole
        slot=box('Mirror opening',None,(0,3,0),(.408,.1,3))
    # One aperture is first narrow, then broad enough to show both arms.
    # Reuse its original local box coordinates through all earlier frames.
    rows=[-6]+[j/160 for j in range(-160,161)]+[6]
    vs=[(x,0,z/6) for z in rows for x in (-1,1)]
    me=bpy.data.meshes.new('Flexible iris')
    me.from_pydata(vs,[],[(j,j+1,j+3,j+2) for j in range(0,len(vs)-2,2)])
    me.update()
    me.materials.append(mat(1))
    slot.data=me
    slot.shape_key_add(name='Rectangle')
    arc=slot.shape_key_add(name='Curls')
    for j,z in enumerate(rows):arc.data[j*2+1].co.x+=.354*tanh(z/.092)/3.8
    tighten=slot.shape_key_add(name='Narrow waist')
    for j,z in enumerate(rows):
        tighten.data[j*2+1].co.x+=.354*(tanh(z/.041)-tanh(z/.092))/3.8
    for f,v in [(6276,0),(6280,.42),(6283,.62),(6287,.56),(6295,.29),(6306,0)]:
        tighten.value=v;tighten.keyframe_insert('value',frame=f)
    for t,v in [(203.5,0),(208.73,0),(209.03,.217),(209.26,.445),(209.3,.665),(209.433,.584),(209.61,.522),(209.84,.603),(210,.664),(210.83,.65),(211,0)]:
        arc.value=v;arc.keyframe_insert('value',frame=frame(t))
    for t,right,reach in [(203.5,.408,.408),(203.93,1.066,1.066),(204.5,1.56,1.62),(205.31,1.498,2.95),(205.96,.987,3.8),(206.55,.18,3.8),(207.06,0,3.8)]:
        if existing:
            key(slot,t,p=((right-reach)/3,2,1.71 if t==203.5 else 5.188/3),s=(reach/3,.1,1.101 if t==203.5 else 2))
        else:key(slot,t,p=(right-reach,3,0),s=(reach,.1,6))
    turns(a.root,(203.5,0,0,0),(204.13,0,0,-3),(204.71,0,0,60),(205.03,0,0,99),(205.48,0,0,96),(205.971,0,0,68),(206.87,0,0,97),(207.65,0,0,146),(208.19,0,0,228),(208.88,0,0,269),(209.48,0,0,270))
    turns(a.head,(203.5,-2,0,0),(204.44,-18,0,16),(205,12,3,16),(205.53,16,0,6),(206.18,1,-7,-18),(207.55,2,0,6),(208.24,8,0,14),(209.01,6,0,3),(209.44,-22,0,1))
    turns(a.hair,(203.5,0,0,0),(204.66,-11,12,6),(205.25,-14,6,-5),(206.23,-15,-11,16),(207.42,-5,10,-15),(208.68,16,0,9))
    turns(a.skirt,(203.5,0,0,0),(204.73,-13,12,-23),(205.6,11,-3,5),(206.43,1,5,11),(208.72,0,0,29))
    for t,x,z in [(203.5,0,2.09),(204.39,0,2.107),(205.02,.017,1.775),(205.43,.118,1.789),(205.64,.061,1.803),(205.98,-.695,2.301),(206.92,-1.604,2.641),(207.99,-1.652,2.58),(208.46,-1.321,2.284),(208.76,-1.026,1.963),(209.03,-.898,1.904),(209.22,-.646,1.865),(209.33,-.603,1.821),(209.45,-.559,1.780)]:key(pole,t,(x,.472, z))
    for i in (-1,1):
        for t,u,e,w,sp,tw in [(203.5,3,-4,-9,90,0),(204.29,-4,-6,0,90,7),(204.79,-108,-41,-5,14,51),(205.12,-126,-24,1,10,50),(205.36,-137,-21,2,7,56),(205.6,-143,-20,1,6,67),(205.78,-117,-45,4,11,62),(206.09,-24,-111,-42,10,21),(206.24,-5,-107,23,8,10),(207.08,6,-76,-25,5,8),(207.69,-46,-49,-3,12,23),(208.68,-79,-48,32,2,70),(209.03,-88,-35,33,1,84),(209.24,-88,-35,10,1,84),(209.45,-87,-33,15,1,84)]:
            if i==1 and 204.54<t<207.7:u,e,w,sp=23,-36,13,38
            if i==1 and t>207.7:u,e,w,sp=12,-14,-4,3
            pose(a,i,t,u,e,w,sp,i*tw)
        for t,k,s in [(203.5,2,.82),(204.56,28,.78),(205.23,0,2.97),(205.61,0,2.98),(205.98,65,.76),(207.06,18,1),(208.61,7,.87),(209.14,27,.55),(209.31,62,.38),(209.45,75,.33)]:fingers(a,i,t,k,s)
    # Pull the brim back on the turn so the reach reads in silhouette.
    turns(a.hat,(204.04,0,0,0),(204.81,-42,0,0),(205.72,-56,0,0),(206.71,0,0,0))
    for t,size in [(204.22,1),(204.93,.864),(205.73,.75),(206.91,.96)]:
        key(a.hat,t,s=(size,size,1))
    # Continue the outgoing shrine maiden, then re-enter on the opposite corner.
    for t,x,z,k in [(203.5,1.51,-5.188,3),(203.83,4.51,-4.37,2.56),(204.66,5,-2,1),(205.78,2.67,-2.91,1),(206.32,1.649,-2.817,1),(207.24,1.602,-2.66,1),(207.96,1.646,-2.614,1),(208.41,1.391,-2.359,1),(208.75,1.04,-2.008,1),(209.04,.911,-1.908,1),(209.22,.646,-1.865,1),(209.33,.603,-1.821,1),(209.45,.559,-1.780,1)]:key(b.root,t,(x,-.5,z),s=k)
    turns(b.root,(203.5,0,0,90),(206.1,0,0,52),(206.8,0,0,77),(207.34,0,0,97),(207.84,0,0,123),(208.51,0,0,235),(208.86,0,0,271),(209.45,0,0,270))
    turns(b.head,(203.5,-14,0,0),(206.34,7,0,12),(207,19,1,-11),(207.83,6,0,-3),(208.52,-10,0,8),(209.37,-26,0,0))
    turns(b.hair,(203.5,4,0,0),(206.7,14,6,4),(207.93,21,8,-16),(208.49,28,-19,11),(209.45,9,0,1))
    for i in (-1,1):
        for t,u,e,w,sp in [(203.5,5,-8,0,5),(205.78,6,-9,-4,7),(206.52,-12,-111,-12,5),(207.39,-4,-128,35,9),(208.18,-16,-98,0,6),(208.64,-68,-63,3,12),(209.05,-78,-43,22,3),(209.24,-88,-35,10,1),(209.45,-87,-33,15,1)]:
            if i<0 and t>206:u,e,w=13,-13,5
            pose(b,i,t,u,e,w,sp,74*i)
        for t,k in [(206.42,46),(207.75,13),(209.04,12),(209.31,65),(209.45,75)]:fingers(b,i,t,k,.37)
    for o in b.elbow[1].children:
        if o.name.startswith('Bell sleeve'):
            key(o,208.45,s=1)
            key(o,209.23,s=(.78,.56,.54))
    for w in (a.hand[-1],b.hand[1]):
        key(w,208.84,s=1)
        key(w,209.33,s=(1.45,1.53,1.11))
    from closing_mirror import arrange
    arrange(a,b,pole)
    # Broader, flexed fingers approach the waist of the twisting partition.
    from overlap import follow_through
    for actor_,side in [(a,-1),(b,1)]:
        follow_through(actor_,203.5,208.75,.78)
        for finger in actor_.finger[side]:
            for t,size in [(208.7,1),(209.2,1.36),(209.41,1.62)]:
                key(finger,t,s=(size,size,1))
    # Follow the two wrists upward and down, extending the optical curl
    # around the counter-rotating halves of the seal.
    for t,x,z in [(209.55,.542,1.774),(209.75,.50,1.781),(209.89,.508,1.826),(210.01,.72,2.381)]:
        key(pole,t,(-x,.472,z));key(b.root,t,(x,-.5,-z))
    lens((203.5,0,0,3.68),(203.84,0,0,3.33),(204.32,0,0,2.43),(204.84,0,0,1.632),(205.34,0,.047,1.509),(205.68,0,.106,1.547),(206.08,.132,0,2.5),(206.96,0,0,3.325),(207.89,0,0,3.267),(208.25,0,0,2.67),(208.71,0,0,1.27),(209.02,0,0,.693),(209.23,0,0,.462),(209.45,0,0,.304))
    focus((203.5,1.53),(203.79,.3),(204.37,.23),(204.71,.84),(205.06,.25),(205.56,1.17),(206.39,.32),(208.2,.23),(208.71,.85),(209.15,.37),(209.45,.84))
    interlock(a,b,pole)
    seal(a,b,pole)

def interlock(a,b,pole):
    # Screen-space points here denote the wrist pins in metres on the seam.
    # Solve translations in the actor space after all other body rotations.
    # The hands remain attached to the elbow. Curl the index last.
    from metamorph import k
    s=bpy.context.scene
    k(a.hat,6251,s=1);k(a.hat,6262,s=(.68,.68,.78));k(a.hat,6274,s=(.44,.44,.62))
    for actor_,side,root in ((a,-1,pole),(b,1,b.root)):
        wrist=actor_.hand[side]
        for curve in root.animation_data.action.fcurves:
            if curve.data_path!='location':continue
            for q in list(curve.keyframe_points)[::-1]:
                if q.co.x>=6271:curve.keyframe_points.remove(q,fast=True)
            curve.update()
        for f,bend in [(6276,0),(6279,2),(6282,6),(6285,6),(6288,16),(6292,17),(6296,13)]:
            k(actor_.elbow[side],f,r=(-35-bend,0,0))
            pose(actor_,side,(f-1)/30,-88,-35-bend,10+bend,1,84*side)
        from closing_mirror import smooth_exit
        smooth_exit(actor_,side)
        for p in actor_.elbow[side].children:
            if p.name.startswith('Bell sleeve'):
                k(p,6275,s=(.77,.54,.52));k(p,6282,s=(.52,.39,.39))

        for f,x,z in [(6271,-.353,.225),(6274,-.253,.196),(6277,-.130,.210),(6279,-.070,.207),(6281,-.034,.181),(6283,-.011,.146),(6285,.001,.116),(6287,.004,.088),(6290,-.017,.065),(6294,-.007,.076),(6298,-.023,.166),(6301,-.48,.61)]:
            s.frame_set(f)
            v=wrist.matrix_world.translation
            if root.parent:v=root.parent.matrix_world.inverted()@v
            d=Vector((-x*side-v.x,0,-z*side-v.z))
            k(root,f,p=root.location+d)
        for f,v in [(6273,1.05),(6278,1.44),(6282,1.68),(6286,1.88),(6290,1.54),(6295,1.21)]:
            for part in actor_.elbow[side].children:
                if part.name.startswith('Forearm'):k(part,f,s=(v,v,1))
        # The carpal arch rounds the joint as the fingers fold under the
        # metacarpals, so the rolling extension has a continuous tangent.
        pad=ball('Carpal arch',wrist,(0,0,-.019),(.047,.048,.067),int(side>0),n=32)
        for f,w in [(6271,.001),(6277,.63),(6281,.83),(6284,1.01),(6288,1.04)]:
            k(pad,f,s=(.047*w,.048*w,.067*w))
        for j,finger in enumerate(actor_.finger[side]):
            for f,v in [(6273,.97),(6278,1.2),(6282,1.47),(6286,1.69)]:
                k(finger,f,s=(v,v,.86 if j else .94))
        for f,xx in [(6274,0),(6277,.008),(6281,.027),(6284,.061),(6287,.084)]:
            # Synchronous finger flexion across the palm with a three-frame roll.
            for j,finger in enumerate(actor_.finger[side][1:]):
                k(finger,f,r=((j-1.5)*4,side*(21+j*3+xx*936),0))

def seal(a,b,pole):
    paper=node('Printing plane',None,(0,-5,0),s=.25)
    # Park all print elements outside the frustum before the curl.
    key(paper,208.9,p=(0,-320,0),linear=True)
    key(paper,208.94,p=(0,-5,0))
    disk=node('Turning seal',paper)
    for t,sz in [(209.30,.00001),(209.40,.305),(209.5,.538),(209.61,.671),(209.765,.747),(210.10,1)]:
        key(disk,t,s=(sz,1,sz))
    # Outer reversed field. Inner black ground masks the outside, then two
    # half-disks circularly complete the bent seam.
    # Behind the advancing seal an expanding mask displaces the two actors.
    # Carry the outer negative back onto the orbit only after the fingers
    # have left the circle. The moving straight seam remains underneath.
    surround=node('Counterfield',disk)
    for f,r in [(6288,.00001),(6291,.473),(6294,.899),(6297,.994),(6302,1.03),(6306,1.24),(6312,1.61)]:
        key(surround,(f-1)/30,s=(r,1,r))
    rod('Counterfield • dark',surround,(0,1.14,0),(0,1.04,0),1,c=0,n=216)
    vx=[(0,1.,0)]+[(sin(pi*j/128),1.,cos(pi*j/128)) for j in range(129)]
    mesh('Counterfield • light',surround,vx,[(0,j,j+1) for j in range(1,129)],1)
    field=node('Second turn',disk)
    for f,u,v in [(6286,.00001,.00001),(6288,.43,.247),(6289,.92,.44),(6291,1.10,.55),(6293,1.31,.741),(6296,1.158,.907),(6300,1,1)]:
        key(field,(f-1)/30,s=(u,1,v))
    rod('Obsidian',field,(0,.82,0),(0,.73,0),1,c=0,n=220)
    vs=[(0,.5,0)]+[(-sin(pi*j/128),.5,cos(pi*j/128)) for j in range(129)]
    sector=mesh('Ivory',field,vs,[(0,j,j+1) for j in range(1,129)],1)
    for side in (-1,1):
        bend=node('Moving knuckle',disk)
        # The rolls continue the bent index finger. Sweep a closed,
        # tapering section around a knuckle, gradually filling the lumen.
        def flesh(progress):
            vs=[]
            for j in range(81):
                u=j/80
                t=.64-u*(.35+5.99*progress)
                v=progress**.85
                fat=.082+.175*v
                r=.5006-fat
                for l in range(12):
                    phi=l*tau/12
                    taper=1-(1-v)*(.97*u**5+.45*(1-u)**5)
                    R=r+fat*taper*cos(phi)
                    vs.append((-side*R*cos(t),.39+.079*sin(phi),-side*R*sin(t)))
            return vs
        roll=bridge('Light curl' if side>0 else 'Dark curl',bend,flesh(0),12,int(side>0))
        roll.shape_key_add(name='Contact')
        phases=[(6280,0),(6282,.26),(6283,.41),(6284,.56),(6285,.70),(6286,.82),(6287,.93),(6288,.975),(6289,1)]
        for i,(f,u) in enumerate(phases[1:],1):
            shape=roll.shape_key_add(name='Knuckle %.2f'%u)
            for v,pos in zip(shape.data,flesh(u)):v.co=pos
            for t in range(i-1,min(i+2,len(phases))):
                shape.value=int(i==t);shape.keyframe_insert('value',frame=phases[t][0])
        for f,x,z,w,d in [(6280,.4,1.84,.6,.46),(6282,-.13,.84,.821,1.02),(6284,-.085,.684,.93,1.12),(6286,.012,.59,1.,1.105),(6289,.011,.517,1.,1.045),(6292,0,.5,1,1)]:
            key(bend,(f-1)/30,p=(side*x,0,side*z),s=(w,1,d))
    for side in [-1,1]:
        p=node('Seed',disk,(0,-.41,.5*side))
        # A rounded triangular gap between thumb and knuckle relaxes into
        # each rotating pearl. Animate its curvature as the fingertips meet.
        pearl=rod('Pearl',p,(0,0,0),(0,-.03,0),.121,c=0 if side==1 else 1,n=104)
        pearl.shape_key_add(name='Bead')
        hole=pearl.shape_key_add(name='Aperture between fingertips')
        for v in hole.data:
            phase=atan2(v.co.z*side,v.co.x*side)
            v.co*=1+.29*cos(3*phase-5.64)+.116*cos(6*phase-11.28)
        for t,v in [(209.30,1),(209.79,.93),(209.97,.25),(210.04,0)]:
            hole.value=v;hole.keyframe_insert('value',frame=frame(t))
        for t,k,dist in [(209.435,.01,.81),(209.55,1.06,.54),(209.6,1.055,.542),(209.81,.98,.482),(209.97,.965,.488),(210.18,1,.5),(213.49,1.04,.5)]:key(p,t,p=(0,-.41,dist*side),s=k)
    # Acceleration derived from the phase of the two beads, then a long brake.
    for t,r in [(209.37,-125),(209.55,-134),(209.7,-123),(209.85,-103),(209.966,-77),(210.23,-21),(210.367,16),(210.63,106),(210.90,201),(211.30,349),(211.70,523),(212.23,746),(212.50,852),(212.767,928),(213.033,967),(213.30,990)]:
        key(disk,t,r=(0,r,0),linear=209.966<=t<=212.50)
    for t,h in [(209.45,1.195),(209.7,1.31),(209.97,1.606),(210.46,1.574),(211.567,1.493),(212.63,1.247),(213.34,1.146),(213.7,1.162)]:cam(t,0,0,h*.25)
    # The opposite semicircles open into a straight partition as their centres recede.
    settle=node('Release',paper,(0,-1,0))
    key(settle,213.067,s=.000001);key(settle,213.1,s=1)
    box('Night',settle,(0,.3,0),(8,.03,6),0)
    blank=box('Reprise • white cyclorama',settle,(0,.234,0),(9,.01,6),1)
    key(blank,215.73,s=(0,.01,0));key(blank,215.77,s=(9,.01,6))
    # The split is parameterised along X at first. On release the lobes
    # rotate into the vertical centreline and their curvature disappears.
    vs=[];final=[]
    for k in range(281):
        u=k/140-1
        for edge in (0,1):
            x=2.27*u
            z=copysign(sqrt(max(0,.25-(abs(x)-.5)**2)) if abs(x)<.5 else .5-.51*(abs(x)-.5)**2,-x)
            vs.append((x,.2,z if edge else -3))
            final.append((0 if edge else -8,.2,-u*4.8))
    surf=mesh("Unfolding • positive",settle,vs,[(j,j+1,j+3,j+2) for j in range(0,len(vs)-2,2)],1)
    surf.shape_key_add(name='Arc')
    stretch=surf.shape_key_add(name='Unwind')
    for v,p in zip(stretch.data,final):v.co=p
    for f,w in [(6393,0),(6395,.40),(6398,1)]:
        stretch.value=w;stretch.keyframe_insert('value',frame=f)
    # Ease out of the S curve, letting the middle of the divider lead.
    residual=surf.shape_key_add(name='Residual flex')
    residual.relative_key=stretch
    for v,(x,y,z) in zip(residual.data,final):
        v.co=(x-.060*tanh(z/.21)+.081*z,y,z)
    for f,w in [(6393,0),(6396,.62),(6398,1),(6401,.44),(6405,0)]:
        residual.value=w;residual.keyframe_insert('value',frame=f)

    for t,y,r in [(213.067,6,-18),(213.1,-1,-14),(213.24,-1,-2),(213.32,-1,0)]:key(settle,t,p=(0,y,0),r=(0,r,0))
    # Keep the flexible partition as a real moving backdrop for the two
    # beads, growing rider and final hand. All subsequent work stays in
    # the print's local coordinate space. Neither bead is replaced at 6412.
    for t,x in [(213.39,0),(213.54,-.101),(213.7,-.212),(213.98,-.398),(214.21,-.48),(214.75,-.553),(215.066,-.429),(215.3,.086),(215.5,.548),(215.59,.68),(216.09,1.12)]:
        key(surf,t,p=(x,0,0))
    focus((209.45,.84),(209.8,.39),(210.29,.23),(211.25,1.39),(212.24,1.77),(213.23,.56),(213.7,.18))
    reprise(settle)

def reprise(settle):
    a,rig,stick,ties=rider();sit(a,rig,ties,213.7,215.54)
    # Anchor flight assembly about rider rather than the soles.
    pivot=node('Departure',settle);rig.parent=pivot
    # Unfold the actual birch switches inside the shrinking white pearl.
    for f,x,size in [(6403,.5,.00001),(6406,.478,.081),(6409,.397,.14),(6411,.311,.176)]:
        key(pivot,(f-1)/30,(x,0,-.959*size),s=size)
    for t,k,hx,hz,roll in [(213.7,.188,.295,0,0),(213.79,.237,.296,0,0),(213.99,.247,.285,-.012,0),(214.26,.272,.243,-.023,0),(214.58,.226,.244,-.014,1),(214.93,.237,.264,-.018,10),(215.19,.321,.469,.223,17),(215.34,.456,1.231,.655,19),(215.5,.507,1.61,.799,24)]:
        key(pivot,t,(hx,0,hz-k*1.16),r=(0,roll,0),s=k)
    # The waist, hat and broom fold outward on staggered hinges.
    for t,h in [(213.42,.08),(213.7,.205),(213.78,.356),(213.9,.586),(214.01,.822),(214.14,.93),(214.3,1)]:
        key(a.body,t,s=(h,h,h))
        key(a.hat,t,s=(1.08*h,1.12*h,.94*h))
        for i in (-1,1):key(a.leg[i],t,s=(h,h,h))
    for t,j in [(213.7,5),(214.51,-7),(214.86,6),(215.18,43),(215.45,58)]:key(a.hair,t,r=(j,0,0))
    turns(a.head,(213.7,11,0,0),(214.35,14,0,0),(214.93,-17,0,0),(215.27,-22,0,0))
    turns(a.body,(213.7,33,0,0),(214.08,25,0,0),(214.58,22,0,0),(215.19,1,0,0))
    for t,u,e in [(213.7,-14,-16),(214.42,-14,-19),(214.82,-63,-70),(215.12,-94,-78),(215.45,-142,-30)]:pose(a,-1,t,u,e,-5,9)
    for t,h in [(214.4,.93),(214.81,.92),(215.18,1)]:
        key(a.body,t,s=(h,h,h*.95))
    for f,x in [(6414,-13),(6419,-24),(6424,-21),(6431,-23),(6440,-17),(6449,-10),(6456,-6)]:
        key(a.hat,(f-1)/30,r=(x,-2,0))
    for t,u,e in [(213.7,-30,-49),(214.3,-33,-36),(214.7,-27,-39),(215.2,-41,-19)]:
        pose(a,1,t,u,e,4,6)
    for t,u,e in [(213.75,-56,-15),(214.51,-52,-12),(214.84,-61,-38)]:
        pose(a,-1,t,u,e,10,7)
    bead=ball('Seed of light',settle,(.298,0,0),.136,1,n=52)
    bead.shape_key_add(name='Circular')
    shape=bead.shape_key_add(name='Wind in the hat')
    for v in shape.data:
        x,y,z=v.co
        v.co=(x-.38*z+.16*z*z,y*.81,z*.65-.16*x-.12*x*x)
    for f,x,h,w,z in [(6402,.5,.136,0,0),(6407,.433,.136,.23,0),(6411,.308,.134,.613,.006),(6415,.259,.153,.574,.018),(6419,.205,.127,.84,.084),(6422,.178,.071,1,.132),(6425,.158,.00001,1,.132)]:
        key(bead,(f-1)/30,p=(x,-.15,z),s=h)
        shape.value=w;shape.keyframe_insert('value',frame=f)
    apple=fruit(settle,c=0)
    pome,stem=list(apple.children)
    if pome.name.startswith('Pedicel'):pome,stem=stem,pome
    pome.shape_key_add(name='Five lobes')
    sphere=pome.shape_key_add(name='Dark bead')
    for j,v in enumerate(sphere.data):
        lat=(j//56/18-.5)*pi
        lon=tau*(j%56)/56
        v.co=(.0817*cos(lat)*cos(lon),.0817*cos(lat)*sin(lon),.0817*sin(lat))
    for t,b in [(213.69,1),(215.13,1),(215.34,.27),(215.45,0)]:
        sphere.value=b;sphere.keyframe_insert('value',frame=frame(t))
        key(stem,t,s=max(.00001,1-b))
    for t,x,angle in [(213.32,-.50,0),(213.39,-.50,0),(213.54,-.601,-34),(213.7,-.724,-61),(214.1,-.764,12),(214.55,-.914,52),(214.95,-.82,12),(215.26,-.509,-54),(215.5,.025,-11)]:
        key(apple,t,p=(x,-.193,0),r=(0,angle,11),s=1.66)
    lens((213.7,0,0,1.162*.25),(214.68,0,0,1.148*.25),(215.50,0,0,1.061*.25))
    focus((213.7,.5),(214.05,.49),(214.8,.35),(215.28,1.71),(215.51,.26))
    catch(settle,apple)
def catch(settle,fruit_mesh):
    import stage
    stage.ink=0
    a=actor('Reimu');refine_ribbons(a,False)
    g=node('Palm • last contact',a.elbow[-1],(0,0,-.30))
    apple=node('Catching socket',g)
    k=1.786
    x0=.025-k*.715;z0=-k*1.594
    exit_stage=node('Final catch',settle,(x0,-.91,z0),s=k)
    a.root.parent=exit_stage
    # The incoming arm rises through the lower image edge.
    for f,d in [(6452,-2.4),(6459,-1.28),(6463,-.46),(6465,-.19),(6467,0)]:
        key(a.root,(f-1)/30,p=(0,0,d))
    drape=ribbon_sleeve(a,-1)
    # A look back before the move in. Hips follow the thorax, the sleeve
    # keeps hanging and the palm stays out on the camera-right side.
    a.hair.scale=(.95,.96,.68)
    a.head.scale=(.925,.925,.932)
    for part in a.body.children:
        if part.name.startswith('Butterfly') and part.location.y>0:
            part.scale=(.35,.48,.34)
            part.location.y=.109
    turns(a.root,(215.51,0,0,90),(216.38,0,0,90),(216.59,0,0,83),(216.86,0,0,64),(217.01,0,0,57),(217.33,0,0,12))
    turns(a.body,(215.51,2,0,0),(216.07,4,0,0),(216.31,2,0,0),(216.47,0,-1,-5),(216.72,0,-2,-24),(216.89,-2,-1,-29),(217.17,0,0,-25))
    turns(a.head,(215.51,6,0,0),(216.10,12,0,0),(216.39,8,0,-1),(216.59,6,1,-11),(216.78,-4,4,-29),(216.945,-2,2,-24),(217.17,-2,0,-9))
    turns(a.hair,(215.51,-1,0,0),(216.22,-24,0,0),(216.48,-19,0,0),(216.78,2,11,7),(217.01,0,6,8),(217.31,0,0,0))
    for t,pitch,az in [(215.51,-8,0),(216.35,-10,0),(216.68,5,12),(216.855,11,0),(217.05,4,-4)]:
        key(a.hat,t,r=(pitch,-5,az),s=(.77,.67,.86))
    for t,f,z,phi,side in [(215.51,.484,1.067,-98,0),(215.59,.487,1.106,-96,0),(215.632,.548,1.289,-104,0),(215.665,.58,1.411,-99,0),(215.71,.572,1.407,-98,0),(215.81,.518,1.35,-97,0),(216,.492,1.336,-93,0),(216.32,.457,1.378,-94,0),(216.52,.446,1.392,-97,9),(216.74,.446,1.374,-96,29),(216.935,.450,1.35,-94,45),(217.14,.332,1.396,-91,61)]:
        hold(a,-1,g,t,f,z,phi,swivel=side)
        key(drape,t,r=(-degrees(a.elbow[-1].rotation_euler.x+a.arm[-1].rotation_euler.x),0,0))
        pose(a,1,t,-5,-19,-5,1)
    for t,curl in [(215.5,-4),(215.615,0),(215.70,21),(215.89,36),(216.68,47),(217.14,55)]:fingers(a,-1,t,curl)
    key(apple,215.51,p=(0,-.403,-.079),r=(80,0,0))
    key(apple,215.71,p=(0,-.104,-.092),r=(94,-8,0))
    key(apple,215.84,p=(0,-.095,-.081),r=(83,9,3))
    key(apple,216.19,p=(0,-.098,-.081),r=(89,3,0))
    for t,x,z,h in [(215.54,.706,1.594,.584),(215.60,.678,1.568,.555),(215.665,.626,1.517,.539),(215.72,.58,1.473,.562),(215.857,.481,1.427,.671),(216.149,.318,1.553,1.14),(216.38,.172,1.623,1.369),(216.78,.070,1.614,1.387),(216.935,.042,1.597,1.356),(217.035,.018,1.559,.906),(217.137,.009,1.538,.428),(217.267,0,1.51,.056),(219.1,0,1.51,.054)]:
        cam(t,(x0+k*x)*.25,(z0+k*z)*.25,h*k*.25)
    # The former dark pearl physically becomes the apple in the last hand.
    driver=fruit_mesh.constraints.new('COPY_TRANSFORMS')
    driver.target=apple;driver.name='Black pearl • caught'
    driver.influence=0;driver.keyframe_insert('influence',frame=6465)
    driver.influence=1;driver.keyframe_insert('influence',frame=6466)
    sequence=[(6466,.715,1.594,-9),(6467,.711,1.603,-5),(6468,.7,1.589,-2),(6469,.688,1.562,1),(6470,.668,1.549,6),(6471,.653,1.502,12),(6472,.644,1.483,16)]
    for f,x,z,pitch in sequence:
        t=(f-1)/30
        bpy.context.scene.frame_set(f)
        goal=Euler((.03,radians(pitch),.18)).to_matrix().to_4x4()
        goal.translation=exit_stage.matrix_world@Vector((x,0,z));goal.translation.y=g.matrix_world.translation.y
        target=g.matrix_world.inverted()@goal
        key(apple,t,p=target.translation,r=tuple(degrees(v) for v in target.to_euler('XYZ',apple.rotation_euler)))
    # Compensation between frames keeps the trajectory inertial while the
    # wrist accelerates up into the apple. After contact, use only the grip.
    for (f,x,z,q),(_,x2,z2,q2) in zip(sequence,sequence[1:]):
        for sub in (.25,.5,.75):
            bpy.context.scene.frame_set(f,subframe=sub)
            goal=Euler((.03,radians(q+(q2-q)*sub),.18)).to_matrix().to_4x4()
            goal.translation=exit_stage.matrix_world@Vector((x+(x2-x)*sub,0,z+(z2-z)*sub));goal.translation.y=g.matrix_world.translation.y
            target=g.matrix_world.inverted()@goal
            apple.location=target.translation
            apple.rotation_euler=target.to_euler('XYZ',apple.rotation_euler)
            for channel in ('location','rotation_euler'):
                apple.keyframe_insert(channel,frame=f+sub)
    focus((215.51,.26),(215.72,1.12),(215.84,1.66),(216.27,.29),(216.72,.26),(217.06,2.33),(217.28,1.65))
    from overlap import follow_through
    from grasp import cradle
    cradle(a,-1,True)
    follow_through(a,215.51,217.54,.94)
FINAL=[(203.5,209.45,'37   Mirror'),(209.45,213.7,'38   Circulation'),(213.7,215.51,'39   Return flight'),(215.51,219.1,'40   Reprise')]
def build():
    import stage,autumn
    if os.environ.get('SOLO_PRINT'):
        import autumn_seams
        shot(*FINAL[0],0)
        duet()
        autumn_seams.export_take(FINAL,'Duet motion study')
        return
    stage.with_mirror=True
    export=autumn.export_take
    def final_ranges(group,description):
        export(FINAL,'The same two actors emerge from the shrine and interlock.')
    try:
        autumn.export_take=final_ranges
        autumn.build()
    finally:
        autumn.export_take=export
