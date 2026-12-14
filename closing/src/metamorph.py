"""A turning core grows into the magician's dress. All coordinates are local 3D.
The same rig is generated on both sides of the chapter break. The skin is one
closed mesh from stem to rim. A weighted bend follows the emerging torso."""
from stage import *
from cast import actor
def T(f):return (f-1)/30
def k(o,f,p=None,r=None,s=None,lin=False):return key(o,T(f),p,r,s,lin)
def fold_curve(block,keys):
    for f,v in keys:
        block.value=v
        block.keyframe_insert('value',frame=f)

def seed_skin(a):
    # Columns are fruit altitude and radius, followed by garment altitude,
    # lateral and sagittal radii. The ends of the calyx become hem pleats.
    rows=[(.063,.016,.180,.032,.03),(.035,.228,.167,.19,.15),(.017,.417,.159,.26,.22),
      (.042,.605,.184,.284,.238),(.096,.603,.209,.282,.24),(.15,.534,.26,.273,.236),
      (.245,.407,.332,.266,.23),(.401,.382,.46,.246,.21),(.548,.341,.576,.227,.195),
      (.70,.33,.69,.202,.183),(.85,.298,.828,.188,.169),(1.01,.311,.971,.169,.149),
      (1.19,.319,1.087,.142,.116),(1.35,.34,1.23,.121,.082),(1.53,.384,1.354,.142,.101),
      (1.65,.464,1.454,.175,.095),(1.77,.536,1.509,.137,.067),(1.88,.535,1.55,.067,.06),
      (1.926,.431,1.582,.052,.05),(1.94,.276,1.60,.033,.031),(1.917,.132,1.61,.028,.027),
      (1.89,.061,1.62,.025,.022),(2.04,.057,1.64,.018,.018),(2.177,.048,1.67,.013,.013),(2.229,.031,1.68,.004,.004)]
    N=80;core=[];dress=[];arc=[]
    for j,(z,r,h,rx,ry) in enumerate(rows):
        for i in range(N):
            th=tau*i/N
            rim=exp(-((z-.08)/.20)**2)+exp(-((z-1.86)/.18)**2)
            rad=r*(1+(.041+.026*rim)*sin(5*th+z*1.4)+.024*cos(3*th+3*z))
            stem=max(0,z-1.94)
            core.append((rad*cos(th)+.024*cos(z*4),rad*sin(th)+.051*sin(z*3+.41)-stem*.43,z+rim*.032*sin(th*5+.63)+.019*cos(th+z)*rad))
            fl=max(0,1-h)
            ripple=1+.041*fl*sin(th*16)+.013*fl*cos(th*5)
            pt=Vector((rx*ripple*cos(th),ry*ripple*sin(th),h+fl**2*.009*sin(th*16)))
            dress.append(pt)
            bend=radians(-34)*min(1,max(0,(h-.83)/.60))
            out=Matrix.Rotation(bend,3,'X')@(pt-Vector((0,0,1)))+Vector((0,0,1))
            arc.append(out)
    skin=bridge('Pome • continuous skirt lining',a.root,core,N,0)
    basis=skin.shape_key_add(name='Seed')
    lining=skin.shape_key_add(name='Skirt lining')
    bend=skin.shape_key_add(name='Flex along spine')
    bend.relative_key=lining
    for v,p in zip(lining.data,dress):v.co=p
    for v,p in zip(bend.data,arc):v.co=p
    fold_curve(lining,[(849,0),(851,.062),(854,.297),(857,.774),(860,1)])
    fold_curve(bend,[(850,0),(854,.23),(858,.83),(861,1),(865,.71),(870,.18),(873,0)])
    # A separate transient bulge carries the volume of the calyx
    # through the shoulders as the underlying garment bends.
    soft=skin.shape_key_add(name='Unfurl • volume')
    soft.relative_key=lining
    for point,ref in zip(soft.data,lining.data):
        x,y,h=ref.co
        shoulder=exp(-((h-1.51)/.30)**2)
        apron=exp(-((h-.59)/.36)**2)
        point.co=(x*(1+.65*shoulder+.23*apron),y*(1+1.93*shoulder+.32*apron)+.099*shoulder-.057*apron,h+.046*shoulder+.16*max(0,1.-h/.76))
    fold_curve(soft,[(850,0),(853,.77),(857,1),(861,.84),(866,.395),(872,0)])
    return skin

def transform(a,book):
    import stage
    gravity=node('Freefall • centre of mass')
    stage.pivot.parent=gravity
    pivot=node('Tumble • waist',gravity,(0,0,1))
    a.root.parent=pivot;a.root.location=(0,0,-1)
    skin=seed_skin(a)
    # Free flight under gravity. A tracking dolly descends faster, briefly
    # losing her at the top of the frame. The hip leads the turn, then brakes.
    for f,d in [(796,-14),(801,-25),(806,-89),(811,-187),(819,-307),(825,-377),(834,-540),(841,-693),(845,-793),(849,-900),(853,-961),(855,-994),(858,-1024),(862,-1050),(867,-1068),(873,-1081),(881,-1080)]:
        k(pivot,f,r=(0,d,0),lin=(806<=f<=841))
    def fall(f):
        dt=(f-861)/30
        # Gravity eases into suspension as the spell takes hold.
        return 1+(7.8*min(0,dt)**2)
    for f in [796,805,816,826,835,843,848,853,857,860,861,869]:k(gravity,f,p=(0,0,fall(f)-1))
    for f,y in [(796,-85),(849,-85),(855,-83),(862,-77),(868,-73),(875,-65),(884,-58),(898,-52),(909,-39),(914,-24)]:
        k(a.root,f,r=(0,0,y))
    for obj,spec in [(a.body,[(848,0),(851,-6),(855,-16),(859,-30),(862,-33),(865,-25),(868,-14),(872,-4),(876,3),(880,-1),(886,0)]),
                     (a.head,[(850,0),(856,3),(860,7),(864,1),(870,-5),(875,7),(881,1)]),
                     (a.hair,[(850,0),(855,-17),(860,-28),(865,-18),(871,-2),(878,-9),(885,1)])]:
        for f,x in spec:k(obj,f,r=(x,0,0))
    # All parts begin inside the solid. The same joints are animated throughout,
    # with the hair, shoes and sleeve emerging at slightly different times.
    for f,s in [(848,.001),(851,.36),(853,.8),(855,1),(858,1),(862,1)]:
        k(a.body,f,s=s)
    for f,s in [(850,.4),(853,1.08),(856,1.156),(862,1.056),(878,1)]:k(a.head,f,s=s)
    for f,s in [(850,.04),(853,.53),(856,.71),(860,.76),(866,.88),(874,1)]:k(a.hair,f,s=(s,s,.87*s))
    for f,s in [(850,.01),(855,.54),(858,.722),(862,.815),(867,.93),(871,1)]:k(a.skirt,f,s=(1.04*s,.97*s,.867*s))
    for f,mass in [(851,.72),(856,.952),(862,.92),(875,.936),(893,1)]:k(a.hat,f,s=(mass,mass,mass))
    for obj in a.hat.children:
        if obj.name.startswith('Crescent'):
            for f,sc in [(852,.59),(861,.68),(875,.82),(895,1)]:k(obj,f,s=sc)
    for f,s in [(853,.01),(858,.43),(862,.74),(868,1)]:k(book,f,s=(s,.78*s,s))
    for i in (-1,1):
        for f,s in [(850,.05),(853,.64),(855,.924),(857,1),(862,1)]:k(a.leg[i],f,s=s)
        for f,flex,bend in [(851,-3,2),(855,-5,9),(858,-13,37),(862,-8,26),(867,-6,16),(875,-3,7),(883,-3,5)]:
            k(a.leg[i],f,r=(flex+i*(10 if f in (858,862) else (7 if f==867 else 4)),-i*2,0));k(a.knee[i],f,r=(bend+i*3,0,0))
            k(a.foot[i],f,r=(12+i*4+(.48*bend),0,3*i))
        for f,s in [(851,.03),(856,.16),(861,.495),(864,.627),(868,.89),(872,1)]:k(a.arm[i],f,s=s)
        for f,u,e,w in [(853,4,12,13),(857,9,39,20),(861,14,45,24),(865,13,23,11),(868,24,25,6),(872,12,21,4),(877,-2,11,-4),(881,1,9,0)]:
            if i>0:u,e,w=10,112,0
            k(a.arm[i],f,r=(-u,-i*4,-49 if i>0 else 1))
            k(a.elbow[i],f,r=(-e,0,0))
            k(a.hand[i],f,r=(-w,0,0))
    for f,angl in [(849,0),(857,-5),(863,6),(868,4),(874,-5),(883,0)]:k(a.skirt,f,r=(angl,0,-angl*2))
    # The front strands stay against the chest during the unfurling.
    for j,ob in enumerate(a.hair.children):
        if ob.name.startswith('Layered'):
            for f,angle in [(852,-8),(861,-15),(868,-17),(875,-4),(891,0),(915,-2),(927,4),(936,0)]:
                k(ob,f+(j%4),r=(angle*(.8+.2*cos(j)),2.7*sin(.45*f+j),0))
    # Height, horizontal position and vertical position of the waist in the gate.
    for f,h,x,z in [(796,8.79,.46,.77),(799,8.47,.442,.82),(802,8.24,.473,.611),
       (806,8.12,.436,.506),(811,7.97,.404,.418),(817,7.68,.441,.332),
       (823,7.18,.49,.202),(828,7.03,.551,.131),(834,6.64,.578,.057),
       (839,5.92,.648,-.064),(842,4.98,.683,.05),(844,4.51,.688,.171),
       (846,4.03,.667,.624),(847,3.965,.649,.845),(849,3.914,.655,.647),
       (852,3.92,.658,.482),(855,3.56,.536,.427),(858,3.51,.439,.419),
       (861,3.47,.382,.442),(865,3.28,.326,.492),(870,3.13,.258,.559),(874,2.92,.236,.6),
       (880,2.68,.202,.621),(886,2.44,.218,.64),(895,2.129,.25,.664)]:
        cam(T(f),(.5-x)*h*4/3,1+(z-.5)*h,h)
    for f,b in [(796,1.19),(801,.52),(817,.44),(840,.47),(844,1.56),(847,2.12),(851,.74),(855,.91),(862,.39),(869,.13),(876,.0)]:
        fx(T(f),b)
    # Tilted moving line of inversion, synchronized to the tumbling fruit.
    import stage
    post=stage.post
    post['diagonal']=0.
    for f,position in [(818,1.6),(819,1.02),(820,.45),(821,-.014),(822,-.362),(823,-.65),(824,-.86)]:
        post['diagonal']=position
        keys(post,'["diagonal"]',T(f),True)
    return pivot

def pulse(a,book):
    """From a hanging landing through the fingertip phrase. Transfer the
    mass between the feet, rolling over the toe on each upbeat. The shoe's
    forward sole is the pivot, so an ankle rises *and* swings forwards."""
    from overlap import sample_pose,smooth
    first,last=875,1038
    rest=Vector((0,0,1))
    hinge=node('Lilt • pelvis',a.root)
    skin=bpy.context.scene.objects['Pome • continuous skirt lining']
    for child in (a.body,a.skirt,skin):child.parent=hinge
    # After the core becomes the lining the lower pleats carry it.
    # Ease the lining slightly inwards as the visible skirt gains inertia.
    for f,s in ((873,1),(882,.869),(896,.781)):k(skin,f,s=(s,s,1))
    links=(a.body,a.skirt,a.head,a.hair)
    roots={f:sample_pose(a.root,f).to_matrix() for f in range(first,last+1)}
    rest_angles={f:[sample_pose(o,f) for o in links] for f in range(first,last+1)}
    for f in range(first,last+1):
        phase=tau*((f-1)/30-.026)/(60/138)
        ph=phase*.25
        amp=smooth((f-first)/21)*smooth((last-f)/30)
        # Lead the high point with the heel, compress just after the beat.
        down=(.5+.5*cos(phase-.35))**1.57
        spring=(.5-.5*cos(phase-.01))**1.27
        side=cos(ph-.18)
        dx=.038*side*amp
        dz=amp*(.018*spring-.035*down-.003)
        orient=roots[f].transposed()
        offset=orient@Vector((dx,0,dz))
        k(hinge,f,p=offset)
        vals=rest_angles[f]
        def tilt(o,r,u,v,w):
            d=orient@Vector((u,v,0))
            k(o,f,r=tuple(degrees(an)+amp*extra for an,extra in zip(r,(d.x,d.y,w))))
        tilt(a.body,vals[0],1.48*(down-.36),1.84*cos(ph-.55),2.6*sin(ph-.19))
        tilt(a.skirt,vals[1],.65*sin(phase-.66),-2.54*cos(ph-1.07),-3.38*sin(ph-.75))
        tilt(a.head,vals[2],1.19*sin(phase-.48),-2.16*cos(ph-1.02),-1.37*sin(ph-.81))
        tilt(a.hair,vals[3],1.45*cos(phase-.98),3.49*sin(ph-.69),1.7*cos(ph-.83))
        incoming=1-smooth((f-875)/13)
        for i in (-1,1):
            angle=radians((7.13-.86*i*side)*spring*amp+incoming*(13+i*4))
            point=Vector((0,-.206,-.088))
            toe=Matrix.Rotation(i*.046,3,'Z')
            roll=Matrix.Rotation(angle,3,'X')
            move=toe@(point-roll@point)
            ankle=Vector((i*.114,0,.09))+move
            # Both shoes hang briefly above their marks at the end of flight.
            ankle.y+=incoming*(.061*i+.035)
            ankle.z+=incoming*(.021-.008*i)
            hip=rest+offset+Vector((i*.103,0,0))
            d=ankle-hip
            flex=acos(max(-1,min(1,(d.length_squared-.47**2-.44**2)/(.94*.44))))
            b=atan2(-d.x,-d.z)
            u=atan2(d.y,hypot(d.x,d.z))-atan2(.44*sin(flex),.47+.44*cos(flex))
            k(a.leg[i],f,p=hip,r=(degrees(u),degrees(b),0))
            k(a.knee[i],f,r=(degrees(flex),0,0))
            k(a.foot[i],f,r=tuple(map(degrees,(Euler((u+flex,b,0)).to_matrix().transposed()@toe@roll).to_euler())))
    carry(a,book)
    open_cuffs(a)
    ease_pleats(a)

def carry(a,book):
    """Rest the forearm across the cover, thumb higher than the fingers.
    Solve in torso space so the book and hand travel with the shoulders."""
    from gesture import hand_details
    pads=hand_details(a,1)
    root=Vector((.204,0,.53))
    shoulder,elbow,wrist=a.arm[1],a.elbow[1],a.hand[1]
    # Rotate the cover onto the outside of the left ribcage.
    book.location=(.235,.164,.244)
    book.rotation_euler=Euler((0,radians(34),pi/2))
    target=Vector((.31414,.115,.271))
    d=target-root
    u=d.normalized()
    along=(.33**2+d.length_squared-.30**2)/(2*d.length)
    pole=Vector((.203,-1,0))
    elbow_pos=root+u*along+(pole-u*u.dot(pole)).normalized()*sqrt(.33**2-along**2)
    down=Vector((0,0,-1))
    upper=down.rotation_difference(elbow_pos-root).to_matrix()
    lower=down.rotation_difference(target-elbow_pos).to_matrix()
    palm=Matrix.Rotation(radians(2.2),3,'Z')@Matrix.Rotation(radians(88),3,'X')
    for o,m in ((shoulder,upper),(elbow,upper.transposed()@lower),(wrist,lower.transposed()@palm)):
        channels=o.animation_data.action.fcurves
        # The other arm, the lower body and the original reveal scales
        # keep their own timing. This arm stays wrapped through the turn.
        for fc in list(channels):
            if fc.data_path=='rotation_euler':channels.remove(fc)
        o.rotation_euler=m.to_euler()
    shoulder.location=root
    for o in elbow.children:
        if o.name.startswith('Bell sleeve'):
            o.animation_data_clear()
            o.scale=(.249,.317,.56)
    for o in shoulder.children:
        if o.name.startswith(('Puffed silk','Sleeve cuff')):o.scale=(.85,.73,.87)
    for j,bone in enumerate(a.finger[1]):
        # Spread the pads across the outer board.
        bone.rotation_euler=Euler(tuple(radians(v) for v in ((19,1.7,0) if not j else ((j-2)*5,(0,4.70,4.15,4.99,7.03)[j],0))))
        pads[j].value=.047

def drape(a):
    """The pleats open ahead of a flexed knee. The hanging locks are
    redirected behind the left shoulder, with the crown pinned at the root."""
    from overlap import smooth,sample_pose
    for ob in a.skirt.children:
        if not ob.name.startswith(('Dress','Petticoat')):continue
        bias=ob.shape_key_add(name='Over bent knees')
        for pt in bias.data:
            z=-pt.co.z
            d=smooth((z-.10)/.25)*smooth((.96-z)/.31)
            pt.co.x*=1+.140*d
            pt.co.y*=1+.405*d
        for f in range(870,1039):
            bend=max(sample_pose(a.knee[side],f).x for side in (-1,1))
            bias.value=.065+.935*smooth((bend-.056)/.52)
            bias.keyframe_insert('value',frame=f)
    # The neck drives the upper locks. The lower third is redirected
    # behind the book, including while the head turns away from it.
    # Shared inertial driver, sampled before applying individual lock keys.
    sweep=[]
    for f in range(851,1039,2):
        tilt=sample_pose(a.head,f)
        locks=sample_pose(a.hair,f)
        q=.33-.89*(tilt.y+locks.y)-.39*tilt.z
        sweep.append((f,max(.20,min(.88,q))*smooth((f-852)/9)))
    for item in a.hair.children_recursive:
        if not item.name.startswith(('Layered tress','Back • volume')):continue
        item.shape_key_add(name='Loose')
        tuck=item.shape_key_add(name='Behind the shoulder')
        for pt in tuck.data:
            x,y,z=pt.co
            w=smooth((.01-z)/.387)
            pt.co.x-=w*(.304+.54*x)
            pt.co.y+=w*.034
        for f,value in sweep:
            tuck.value=value
            tuck.keyframe_insert('value',frame=f)

def open_cuffs(a):
    """Turn the hem back on itself to leave an actual wrist opening."""
    for elbow in a.elbow.values():
        for ob in elbow.children:
            if not ob.name.startswith('Bell sleeve'):continue
            g=ob.data
            # The original flounce consists of latitude rings and two caps.
            n=len(g.polygons[-1].vertices)
            outer=[p.co.copy() for p in g.vertices]
            inner=[Vector((p.x*.942,p.y*.942,p.z)) for p in outer]
            sheet=outer+inner
            count=len(outer)
            q=[]
            for j in range(0,count-n,n):
                for i in range(n):
                    k=(i+1)%n
                    face=(j+i,j+k,j+k+n,j+i+n)
                    q.extend((face,tuple(count+h for h in reversed(face))))
            for i in range(n):
                k=(i+1)%n
                j=count-n
                q.extend([(i,i+count,k+count,k),(j+k,j+k+count,j+i+count,j+i)])
            g.clear_geometry()
            g.from_pydata(sheet,[],q)
            g.update()

def ease_pleats(a):
    """Additional rings below the hip spread the compressed knee over
    several folds, without altering the fitted waist or the lower hem."""
    from finish_mesh import inbetweens
    for ob in a.skirt.children:
        if not ob.name.startswith('Dress • pleats'):continue
        g=ob.data
        width=len(g.polygons[-1].vertices)
        rows=len(g.vertices)//width
        lines=[inbetweens([tuple(g.vertices[r*width+i].co) for r in range(rows)],4)
               for i in range(width)]
        pts=[v[:3] for ring in zip(*lines) for v in ring]
        faces=[]
        for k in range(0,len(pts)-width,width):
            for i in range(width):
                j=(i+1)%width
                faces.append((k+i,k+j,k+j+width,k+i+width))
        faces.extend((tuple(reversed(range(width))),tuple(range(len(pts)-width,len(pts)))))
        g.clear_geometry()
        g.from_pydata(pts,[],faces)
        g.update()
