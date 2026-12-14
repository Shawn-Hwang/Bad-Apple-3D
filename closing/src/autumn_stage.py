"""Carry independent modelling coordinates through one camera move."""
from stage import *
import stage
from autumn_motion import evaluate

def place(court,anchor,origin,scale,angle):
    q=Matrix.Rotation(radians(angle),4,'Y')
    court.location=Vector(anchor)-q@(Vector(origin)*scale)
    court.scale=(scale,)*3
    court.rotation_euler=(0,radians(angle),0)

def convey(fourth,fifth,sixth,third):
    """Bring the tip of the horn to the nib at exactly the last location
    of the free quill, then let both ranges of action return to human
    scale. Move the impact point to the garden origin before immersion.
    Camera, stage, and actors ride the same frame, preserving parallax."""
    court=node('Trolley • bottle and pool')
    for piece in (fourth,fifth,sixth):piece.o.parent=court
    mouth=fourth.basis@Vector((.107,0,2.433))
    nib=third.basis@Vector((-.352,0,2.204))
    contact=sixth.basis@Vector((-2.282,0,-5.195))
    factor=third.scale*.227/(fourth.scale*.349)
    def ease(a,b,t):
        u=max(0,min(1,(t-a)/(b-a)))
        return u*u*(3-2*u)
    places=[]
    for n in [*range(4832,4856),*range(5365,5418)]:
        t=(n-1)/30
        evaluate(t)
        cam=stage.camera
        pivot=stage.pivot
        if n<4856:
            w=1-ease(161.034,161.77,t)
            s=factor**w
            a=-69*w
            start=mouth
            end=mouth.lerp(nib,w)
        else:
            w=ease(178.93,180.45,t)
            s=sixth.scale**(-w)
            a=0
            start=contact
            end=(1-w)*contact+w*Vector((1.85,.179,-.754))
        place(court,end,start,s,a)
        # A change of attitude of the stage is conjugated into the
        # camera pivot. Keep lens bank on the optical axis.
        m=Matrix.Rotation(radians(a),3,'Y')
        p=(m@pivot.location)*s+court.location
        att=(m@pivot.rotation_euler.to_matrix()@m.transposed()).to_euler()
        places.append((t,p,tuple(map(degrees,att)),degrees(cam.rotation_euler.y)+a,
                       cam.data.ortho_scale*s, court.location.copy(),a,s))
    for t,p,r,b,h,tr,a,s in places:
        key(court,t,p=tr,r=(0,a,0),s=s)
        key(stage.pivot,t,p=p,r=r)
        key(stage.camera,t,r=(90,b,0))
        stage.camera.data.ortho_scale=h
        keys(stage.camera.data,'ortho_scale',t)
    return court

def quill_to_horn(free,local,seat):
    """The right horn itself rides the pen and unrolls. Its rest mesh
    and the transform of the horn socket determine the last frame."""
    evaluate(161.033)
    mount=node('Pen • spiral seat',free)
    mount.matrix_basis=free.matrix_world.inverted()@seat.matrix_world
    follow=seat.constraints.new('COPY_TRANSFORMS')
    follow.target=mount
    # The same radial rings run through all three phases of motion.
    for ob in seat.children:
        if ob.type != "MESH":continue
        ob.shape_key_add(name='Spiral')
        thin=ob.shape_key_add(name='Nib')
        to_pen=mount.matrix_basis@ob.matrix_basis
        to_horn=to_pen.inverted()
        # The twelve radial stations of the pen are the horn itself.
        rings=[(-.143,.0012),(-.135,.003),(-.124,.005),(-.107,.011),
               (-.082,.012),(-.03,.012),(.053,.011),(.105,.011),
               (.147,.011),(.164,.012),(.195,.008),(.219,.0004)]
        for j,v in enumerate(thin.data):
            if ob.name.startswith('Spiral'):
                x,r=rings[j//16]
                th=(j%16)*tau/16
                q=Vector((x,r*cos(th),r*sin(th)))
            else:
                # Retain each spiral ridge on its own shaft station.
                q=Vector((.157 if ob.location.x>.48 else -.06,0,0))+.00002*v.co
            v.co=to_horn@q
        for t,k in [(160.786,1),(160.867,.68),(160.933,.248),(161.029,0)]:
            thin.value=k
            thin.keyframe_insert('value',frame=frame(t))
    for t,k in [(161.0,1),(161.032,0)]:
        follow.influence=k
        follow.keyframe_insert('influence',frame=frame(t))
    # Keep world-space authority with the quill up to the exact socket
    # coincidence. Blending two differently scaled parents can shear
    # the intermediate subframes even when both final matrices agree.
    for curve in seat.animation_data.action.fcurves:
        if 'influence' in curve.data_path:
            for knot in curve.keyframe_points:knot.interpolation='CONSTANT'

    # Solve the trajectory of the evolving physical tip, not the
    # undeformed centre line. Lock its screen velocity before the wrist
    # rig takes over, including the subframes used for motion sampling.
    primary=next(o for o in seat.children if o.name.startswith('Spiral'))
    for n in range(4824,4832):
        t=n/30
        evaluate(t)
        m=stage.camera.matrix_world
        w=stage.camera.data.ortho_scale
        u=(n-4824)/7
        dg=bpy.context.evaluated_depsgraph_get()
        tip=primary.matrix_world@primary.evaluated_get(dg).data.vertices[-1].co
        aim=m@Vector((w*(-.167-.0607*u),w*(.112+.058*u),-104))
        delta=aim-tip
        delta.y=0
        key(local,t,p=local.location+local.parent.matrix_world.to_3x3().inverted()@delta)
        key(stage.pivot,t,p=stage.pivot.location.copy())
        keys(stage.camera.data,'ortho_scale',t)
    for ob in (local,stage.pivot,stage.camera.data):
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                if 4825<=k.co.x<4832:k.interpolation='LINEAR'

def portrait(a,smile=False):
    """A continuous mandibular curve, lips and the plane under the chin.
    Each ring has a fixed front point, which also defines the smile."""
    face=next(o for o in a.head.children if o.name.startswith('Face'))
    nose=next(o for o in a.head.children if o.name.startswith('Nose'))
    # Half-width, front, back. At the lowest ring the chin rolls into a
    # shallow curve from the jaw to the throat, rather than a flat plate.
    rings=[(-.175,.012,.116,-.094),(-.173,.033,.128,-.073),
           (-.169,.054,.139,-.042),(-.16,.073,.143,-.023),
           (-.148,.094,.145,.008),(-.14,.108,.149,.027),
           (-.134,.114,.156,.043),(-.129,.118,.160,.048),
           (-.123,.122,.160,.060),(-.118,.125,.156,.070),
           (-.115,.128,.165,.076),(-.11,.131,.166,.084),
           (-.102,.136,.158,.094),(-.093,.141,.157,.107),
           (-.08,.147,.165,.122),(-.066,.153,.168,.132),
           (-.04,.160,.162,.147),(-.018,.163,.163,.159),
           (.021,.164,.174,.174),(.086,.158,.166,.166),
           (.139,.126,.14,.14),(.18,.061,.084,.084)]
    from finish_mesh import inbetweens
    jaw=lathe('Cheek • lips • jaw',a.head,inbetweens([(z,r,(f+b)*.5,0,(b-f)*.5) for z,r,f,b in rings],
           5 if a.root.name.startswith('Suika') else 1),n=64)
    for v in jaw.data.vertices:
        x,y,z=v.co
        v.co.z+=min(1,max(0,(-.07-z)/.09))*min(.053,max(0,(y+.103)*.273))
    bpy.data.objects.remove(face,do_unlink=True)
    bpy.data.objects.remove(nose,do_unlink=True)
    lathe('Nasal bridge',a.head,inbetweens([(-.09,.005,.008,0,-.16),(-.081,.019,.014,0,-.166),
           (-.073,.023,.017,0,-.171),(-.066,.021,.017,0,-.172),(-.06,.018,.017,0,-.171),
           (-.047,.018,.016,0,-.158),(-.014,.012,.015,0,-.159),(.009,.023,.014,0,-.163)],4 if a.root.name.startswith('Suika') else 1),n=30)
    # Taper front wisps above the eyebrows. Keep a few longer flyaways near the ears.
    for o in a.head.children:
        if o.name.startswith('Bangs'):
            for v in o.data.vertices:
                x,y,z=v.co
                k=max(0,min(1,(.126-z)/.118))**1.55
                v.co.y+=k*max(0,-.121-y)*.146
                v.co.z+=k*.018
    if smile:
        pts=[]
        for j in range(19):
            x=(j-9)*.0042
            pts.append((x,-.1667+.119*(1-sqrt(1-(x/.13)**2)),-.1145+.006*(x/.0378)**2))
        s=tube('Lip crease',a.head,pts,[.0046*sin(pi*k/18)**.76+.0001 for k in range(19)],0)
        # Fold the crease into her lip before the shoulder starts to turn.
        for t,y in [(153.546,.02),(153.73,0),(153.935,0),(154.04,.009),(154.18,.063)]:
            key(s,t,p=(0,y,0))
        return s

def contour_to_plumes(wings):
    """Each mantle unrolls from the void between two faces. Move the
    intact feather sections on parallel frames to avoid crushing them
    as their axes pivot from the throat toward the trailing edge."""
    from autumn_seams import shape
    evaluate(155.14)
    from lapel import opening
    for i,w in enumerate(wings):
        for ob in w.children:
            world=ob.matrix_world.copy()
            inv=world.inverted()
            mantle=ob.name.startswith('Mantle')
            if not mantle:
                t=(int(ob.name.split('.')[0].split(' ')[1])+.39)/33
                pts=[world@v.co for v in ob.data.vertices]
                centres=[sum(pts[k:k+8],Vector((0,0,0)))/8 for k in range(0,32,8)]
            for alt in (0,1):
                onset=[(154.84,1),(154.986,1),(155.11,.72),(155.244,.298),(155.37,.033),(155.44,0)]
                spread=[(154.84,0),(154.986,0),(155.11,.28),(155.244,.702),(155.37,.935),
                        (155.48,.78),(155.63,.51),(155.788,.23),(155.93,0)]
                sh=shape(ob,'Opening primaries' if alt else 'Two profiles',spread if alt else onset)
                origin=Vector((8.565,1.173+.102*i,1.745))
                if mantle:
                    for j,v in enumerate(sh.data):
                        u=(j//16)/38
                        angle=tau*(j%16)/16
                        x,depth=cos(angle),sin(angle)
                        z=.278-.557*u
                        if not alt:
                            sx=x*opening(z,1 if x>0 else -1)
                        else:
                            sx=-.021+.029*u+(.049 if i else -.087)*u*u
                            sx+=x*(.109-.052*u)*(1-u**7)
                            z=.257-.412*u-.018*x*u-(.098 if not i else -.009)*u*u
                        v.co=inv@(origin+Vector((sx,.037*depth,z)))
                else:
                    target=[]
                    for j in range(4):
                        u=j/3
                        z=.227-.413*t
                        x=-.047-.031*u
                        if alt:
                            wiggle=.024*sin(113*t)+.015*cos(89*t)
                            if i:
                                x=.006+.088*t*(1-t)+.038*t*t+u*(.026*t+wiggle*.36)
                                z+=.083*t*t-u*(.045+.093*t+.137*sin(pi*t)**1.316+wiggle+.018*sin(72*t))
                            else:
                                x=-.074+.012*t+u*(-.094+.072*t+wiggle*.65)
                                z-=u*(.051+.073*t+wiggle)
                        else:
                            z-=.036*u
                        target.append(origin+Vector((x,.021*sin(7*t),z)))
                    for j,v in enumerate(sh.data):
                        k=j//8
                        axis=lambda p:(p[min(k+1,3)]-p[max(k-1,0)]).normalized()
                        rotate=axis(centres).rotation_difference(axis(target))
                        scale=(.962 if alt else .55)
                        v.co=inv@(target[k]+scale*(rotate@(pts[j]-centres[k])))

def backpack(a):
    """A single articulated carrier. The pocket and shoulder straps grow
    with the frame, initially folded into the back of the dress."""
    tie=node('Yoke • spine',a.body,(0,.071,.31))
    pouch=node('Satchel',tie)
    ball('Canvas roll',pouch,(0,.136,-.011),(.215,.178,.342),r=(17,0,0),n=30)
    ball('Pocket',pouch,(0,.265,-.079),(.152,.071,.135),r=(17,0,0),n=24)
    for i in (-1,1):
        tube('Strap',tie,[(.089*i,.032,-.146),(.151*i,-.009,-.093),(.147*i,-.16,.043),
               (.149*i,-.177,.18),(.123*i,-.083,.286),(.113*i,.039,.254),(.097*i,.09,.133)],
               [(.032,.014)]*7)
    for t,s in [(173.36,.001),(173.72,.146),(174.03,.361),(174.36,.63),(174.97,.81),(175.53,.837),(176.39,.878),(176.91,1.065),(177.51,1.112)]:
        key(tie,t,s=s)
    for t,p in [(173.36,.276),(175.13,.341),(176.45,.353),(177.37,.412),(178.43,.358)]:
        key(tie,t,p=(0,.07,p))
    for t,d in [(173.56,0),(174.24,2),(174.76,8),(175.08,-4),(175.49,3),
              (175.91,7),(176.22,-7),(176.41,5),(176.71,-3),(177.04,5),(177.46,-3),
              (178.16,2),(178.76,6),(179.17,-7),(179.68,3)]:
        key(pouch,t,r=(d,0,.31*d))

def atlas(a):
    """Drive the neck between the moving underside of the jaw and the
    fixed points over the two clavicles. Pivot the head about the atlas."""
    from autumn_seams import shape
    old=next(o for o in a.body.children if o.name.startswith('Neck'))
    bpy.data.objects.remove(old,do_unlink=True)
    for i in [-1,1]:
        for p in [a.arm[i],a.elbow[i]]:
            for o in p.children:
                if o.type=='MESH':o.scale.xy*=.92
    times=[161.02,161.75,162.02,162.6,163.39,164,164.5,165.11,165.29,165.45,
           165.57,165.69,165.86,166.1,166.32,166.76,167.15,167.28,167.57,167.7,167.96,168.11]
    coords=[]
    for t in times:
        evaluate(t)
        rot=a.head.rotation_euler.to_matrix()
        # Blend the movement in as the head begins to tilt away from
        # the lip. Keep the original drinking contact keys untouched.
        w=min(1,max(0,1.3*(t-165.11)))*max(0,min(1,(167.92-t)/.73))
        root=Vector((0,-.023,.783))+rot@Vector((0,-.019,.046))-Vector((0,-.019,.046))
        loc=Vector((0,0,.815)).lerp(root,w)
        key(a.head,t,p=loc)
        rows=[]
        for r in range(15):
            u=r/14
            rad=.064+.021*exp(-u*13)+.011*u*u
            for k in range(32):
                th=k*tau/32
                start=Vector((rad*cos(th),.006+.97*rad*sin(th),.562))
                end=loc+rot@Vector((rad*cos(th),.018+.96*rad*sin(th),-.073))
                side=start.lerp(end,u)
                front=max(0,-sin(th))**1.8
                side.y-=w*front*(.027+.034*u+.013*exp(-((u-.66)/.23)**2))
                side.y-=.003*sin(pi*u)
                side.y+=.004*max(0,-sin(th))*sin(pi*u)
                rows.append(side)
        coords.append((t,rows))
    o=bridge('Sternum to nape',a.body,coords[0][1],32,None)
    for n,(t,rows) in enumerate(coords[1:],1):
        blend=[(times[n-1],0),(t,1)]+([(times[n+1],0)] if n<len(times)-1 else [])
        k=shape(o,'Atlas • %04d'%frame(t),blend)
        for p,q in zip(k.data,rows):p.co=q
    for c in o.data.shape_keys.animation_data.action.fcurves:
        for k in c.keyframe_points:k.interpolation='LINEAR'

def gourd_cord(palm,bottle):
    """Bend a loop from the gripping palm to the tied waist of the
    vessel. Both ends follow their own sockets throughout the pour."""
    from autumn_seams import shape
    times=[161,162,162.29,162.56,162.76,163.5,164.8,165.11,165.26,
           165.49,165.71,165.84,166.23,166.68,167.31,167.61,167.90,168.26]
    times=sorted(set([t for t in times if t<165.1]+[(f-1)/30 for f in range(4954,5055,2)]))
    rows=[]
    for t in times:
        evaluate(t)
        local=palm.matrix_world.inverted()@bottle.matrix_world
        raised=min(1,max(0,(t-165.3)/1.2))
        end=local@Vector((0,0,.152+.089*raised))
        taut=min(1,end.length/.242)
        pts=[Vector((0,-.005,-.025)),Vector((0,.005,.049)),
             Vector((.007,0,.135-.029*raised))*taut+end*(.21*(1-taut)),
             .57*end+Vector((.017,.008,.078-.026*raised)),
             end]
        verts=[]
        for k,c in enumerate(pts):
            tangent=(pts[min(k+1,4)]-pts[max(0,k-1)]).normalized()
            v=tangent.cross(Vector((-.05,1,.066))).normalized()
            u=tangent.cross(v).normalized()
            for j in range(12):
                a=tau*j/12
                verts.append(c+(.021-.0012*k)*(cos(a)*u+sin(a)*v))
        rows.append(verts)
    loop=bridge('Braided loop',palm,rows[0],12,None)
    for k,t in enumerate(times[1:],1):
        seq=[(times[k-1],0),(t,1)]+([(times[k+1],0)] if k+1<len(times) else [])
        link=shape(loop,'Weave • %04d'%frame(t),seq)
        for v,p in zip(link.data,rows[k]):v.co=p
    for c in loop.data.shape_keys.animation_data.action.fcurves:
        for k in c.keyframe_points:k.interpolation='LINEAR'
    tube('Lashing',bottle,[(.128*cos(tau*j/32),.128*sin(tau*j/32),.152) for j in range(33)],.013)
