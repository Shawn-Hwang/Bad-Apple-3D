"""A supported book carry. Coordinates below use the magician's rib cage.
+X points to anatomical left, -Y forwards and +Z towards the head.
"""
from stage import *
from gesture import hand_details

def build_volume(book):
    # Local X runs from binding to page edge, Y through the thickness.
    box('Fore edge',book,(.107,0,0),(.252,.018,.127))
    for side in (-1,1):
        board=box('Board',book,(.108,.021*side,0),(.258,.003,.133))
        bevel=board.modifiers.new('Bound corners','BEVEL')
        bevel.segments=2;bevel.width=.03
        # Bake bevel so the native triangle renderer can evaluate the mesh.
        bpy.context.view_layer.objects.active=board
        bpy.ops.object.modifier_apply(modifier=bevel.name)
    rod('Spine • round binding',book,(-.150,0,-.133),(-.150,0,.133),.024,n=56)
    for d in (-1,1):
        rod('Silk • end band',book,(-.150,0,d*.119),(-.150,0,d*.124),.026,n=40)
    tube('Silk • bookmark',book,[(.088,0,-.133),(.092,0,-.15),
         (.106,0,-.174),(.121,-.005,-.202)],[(.007,.002),(.008,.002),(.008,.002),(.005,.002)])

def curl_fingers(a,pads,spine,clearance):
    """Wind four articulated pads around a round binding. A straight proximal
    segment reaches the tangent; the middle and distal joints roll around it."""
    for j,bone in enumerate(a.finger[1]):
        digit=next(o for o in bone.children if o.name.startswith('Digit'))
        pads[j].value=0
        if not j:
            bone.rotation_euler=Euler(ang((-51,7.9,0)))
            continue
        bone.rotation_euler=Euler((0,0,0))
        L=(0,.094,.098,.090,.075)[j]
        advance=-bone.location.z
        base=Vector((clearance,advance-spine))
        radius=.024
        r=.01080
        offset=radius+r+.00023
        phi=atan2(base.y,base.x)+acos(offset/base.length)
        travel=sqrt(base.length_squared-offset**2)
        # Contact along the middle pad, then let the fingertip settle.
        coords=[]
        for u,thick in [(1,.02),(.992,.38),(.976,.59),(.94,.80),(.895,.931),
                    (.84,.96),(.77,.984),(.70,1),(.625,.998),(.56,1),
                    (.48,1.01),(.37,1.04),(.29,1.05),(.19,1.055),(.08,1.075),
                    (0,1.064),(-.09,1)]:
            s=u*L
            if s<travel:
                th=phi
                center=base+s*Vector((-sin(th),cos(th)))
            else:
                th=phi+(s-travel)/offset
                center=Vector((cos(th),sin(th)))*(radius+r*max(.72,thick)+.00024)
            x=center.x-clearance
            z=-(center.y+spine-advance)
            y=(j-2.54)*.0023*u
            for k in range(18):
                az=tau*k/18
                radial=r*thick*cos(az)
                coords.append((x+radial*cos(th),y+r*.968*thick*sin(az),z-radial*sin(th)))
        # Rings are authored directly in the phalanx's frame. Hold while
        # carrying, just as the left fingers would do under steady pressure.
        new=bridge('Bound finger • '+bone.name,bone,coords,18,None)
        bpy.data.objects.remove(digit,do_unlink=True)

def carry(a,book):
    pads=hand_details(a,1)
    upper,fore,wrist=a.arm[1],a.elbow[1],a.hand[1]
    shoulder=Vector((.229,.063,.560))
    # Take the elbow slightly behind the side seam, then bring the wrist
    # forwards past the chest. Lengths are the actual lengths of the skeleton.
    ex,ey=.302,.211
    elbow=Vector((ex,ey,shoulder.z-sqrt(.33**2-(ex-shoulder.x)**2-(ey-shoulder.y)**2)))
    wx,wz=.265,.379
    palm=Vector((wx,ey-sqrt(.30**2-(ex-wx)**2-(wz-elbow.z)**2),wz))
    down=Vector((0,0,-1))
    d1=(elbow-shoulder).normalized();d2=(palm-elbow).normalized()
    # Align the arm's local X axis with the elbow hinge. Anatomical flexion
    # remains a negative X rotation; pronation happens along the forearm.
    hinge=d2.cross(d1).normalized()
    m1=Matrix((hinge,hinge.cross(d1),-d1)).transposed()
    bend=d1.angle(d2)
    m2=m1@Matrix.Rotation(-bend,3,'X')
    tilt=radians(22)
    hand=Matrix.Rotation(-tilt-pi/2,3,'X')
    for joint,p,m in ((upper,shoulder,m1),(fore,Vector((0,0,-.33)),m1.transposed()@m2),
                      (wrist,Vector((0,0,-.30)),m2.transposed()@hand)):
        joint.animation_data_clear()
        joint.location=p
        joint.scale=(1,1,1)
        joint.rotation_euler=m.to_euler()
    fore['elbow_flex_degrees']=degrees(bend)
    wrist['wrist_deflection_degrees']=degrees(d2.angle(hand@down))
    print('BOOK',elbow,palm,fore['elbow_flex_degrees'],wrist['wrist_deflection_degrees'])
    # The reveal has ONE pivot and ONE scale, so the hand never grows out
    # of the book. No frame projected data is used, including the transition.
    cradle=node('Book • left shoulder group',a.body,shoulder)
    upper.parent=cradle;upper.location=(0,0,0)
    # The brachial seam arches from the side of the neck over the cover.
    ball('Sleeve • underarm seam',cradle,(-.028,-.020,-.002),(.105,.080,.052),n=36)
    book.animation_data_clear()
    book.parent=cradle;book.scale=(1,1,1)
    grip=.111
    gap=.055
    forward=hand@down
    edge=palm+forward*grip-Vector((gap,0,0))
    book.location=edge-forward*.150-shoulder+hand@Vector((0,-.060,0))
    book.rotation_euler=Euler((0,tilt,pi/2))
    for f,s in ((850,.003),(855,.08),(856,.16),(860,.42),(865,.72),(869,.95),(872,1)):
        key(cradle,(f-1)/30,s=s)
    for o in fore.children:
        if o.name.startswith('Bell sleeve'):
            o.animation_data_clear()
            o.scale=(1,1,1)
            gathered(o)
    for o in upper.children:
        if o.name.startswith(('Puffed silk','Sleeve cuff')):o.scale=(.75,.703,.968)
    curl_fingers(a,pads,grip,gap)

def gathered(o):
    # New cloth rings trace the outside of the elbow and widen a little
    # towards the hand. Inward opening and lip are built by open_cuffs().
    rows=[(-.284,.079,.094),(-.281,.082,.096),(-.274,.082,.096),(-.269,.078,.092),
          (-.24,.072,.085),(-.172,.065,.082),(-.131,.066,.08),(-.092,.069,.079),
          (-.048,.070,.075),(-.022,.067,.073),(.018,.061,.065),(.037,.052,.053),(.049,.04,.042),(.058,.024,.026),(.062,.005,.005)]
    n=96
    vs=[]
    for z,rx,ry in rows:
        w=abs(z/.284)**1.75
        for i in range(n):
            t=tau*i/n
            fold=1+.040*sin(t*10-1.2*z)+.022*w*sin(t*6-5*z)
            vs.append((rx*cos(t)*fold,ry*sin(t)*fold+.012*w,z+.003*w*sin(10*t)))
    faces=[(i,i-i%n+(i+1)%n,i-i%n+(i+1)%n+n,i+n) for i in range(len(vs)-n)]
    faces.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    g=o.data;g.clear_geometry();g.from_pydata(vs,[],faces);g.update()

def compression(a,book):
    # Model a pressure crease over the contact patch. The shoulder and elbow
    # stay rounded, while the fabric and soft tissue resting against the cover
    # follow its hard plane. All transformations are arm-local, prior to posing.
    upper=a.arm[1]
    def into_clasp(o):
        frame=o.matrix_basis.copy()
        while o.parent != upper.parent:
            o=o.parent
            frame=o.matrix_basis@frame
        return book.matrix_basis.inverted()@frame
    # A slight compression of the side seam supplies the opposite point of
    # support. The fabric over the ribs touches the inside cover.
    body=next(o for o in a.body.children if o.name.startswith('Bodice'))
    xmax=upper.parent.location.x+book.location.x-.02421
    for v in body.data.vertices:
        x,y,z=v.co
        if x<xmax-.021 or z<.28:continue
        dx=xmax-x
        v.co.x=xmax-.5*(dx+hypot(dx,.0014))
    body.data.update()
    for o in (*upper.children_recursive,*upper.parent.children):
        if o.name.startswith('Sleeve • underarm seam'):
            mat=into_clasp(o);back=mat.inverted()
            for v in o.data.vertices:
                p=mat@v.co
                p.z=max(.136,p.z)
                v.co=back@p
            o.data.update()
            continue
        if o.type!='MESH' or not o.name.startswith(('Bell sleeve','Puffed silk','Sleeve cuff','Upper arm','Deltoid','Forearm')):continue
        silk=o.name.startswith(('Bell sleeve','Puffed silk','Sleeve cuff'))
        mat=into_clasp(o);back=mat.inverted()
        g=o.data
        for v in g.vertices:
            p=mat@v.co
            free=max(0,abs(p.z)-.143)
            under=max(0,free-.010)**2
            pad=.00021 if silk else .00226
            target=.024+pad-min(.08,12*under)
            depth=-p.y-target
            if depth>.018:continue
            p.y=-(target+.5*(depth+hypot(depth,.0019 if silk else .0036)))
            v.co=back@p
        g.update()
