"""Two open hands fold into the eyes of a turning seal.
Analytic joint arcs in the duet's local XZ plane, with elliptical cross-sections
and independent fan-out along Y. No images or image-derived meshes needed.
"""
import bpy, math
import numpy as np
from math import sin,cos,pi,tau,radians,sqrt
from mathutils import Vector
def sat(x):return min(1.,max(0.,x))
def ease(x,a,b):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
def curve(D,t):
    # nonuniform cubic Hermite, with a slope limiter on reversals
    keys=sorted(D)
    i=sum(k<t for k in keys)
    if not i or i==len(keys):return np.array(D[keys[min(i,len(keys)-1)]],float)
    j,k=keys[i-1],keys[i]; h=k-j; u=(t-j)/h
    a,b=np.array(D[j],float),np.array(D[k],float)
    m=(b-a)/h
    def slope(x,y):
        if x==y:return m
        n=(np.array(D[y])-np.array(D[x]))/(y-x)
        return np.where(n*m>0,np.sign(m)*np.minimum(np.minimum(abs(m),abs(n))*2,abs(m+n)*.5),0.)
    return mix(a,b,u*u*(3-2*u))+u*(1-u)*h*((1-u)*slope(keys[max(0,i-2)],j)-u*slope(k,keys[min(len(keys)-1,i+1)]))
def setval(ob,attr,val,t):
    setattr(ob,attr,val);ob.keyframe_insert(attr,frame=t)
def channels(ob):
    a=ob.animation_data
    return [c for layer in a.action.layers for strip in layer.strips for bag in strip.channelbags if bag.slot_handle==a.action_slot.handle for c in bag.fcurves]
def line(act):
    if act.animation_data:
        for c in channels(act):
            for k in c.keyframe_points:k.interpolation='LINEAR'
            c.update()
def remove(ob,attr,lo,hi):
    if not ob.animation_data:return
    for c in channels(ob):
        if c.data_path==attr:
            for p in list(c.keyframe_points)[::-1]:
                if lo<=p.co.x<=hi:c.keyframe_points.remove(p,fast=True)
            c.update()
def shapes(o,D,label):
    o.shape_key_add(name='Rest')
    times=sorted(D)
    for i,t in enumerate(times):
        k=o.shape_key_add(name=label+' %g'%t,from_mix=False)
        k.data.foreach_set('co',np.ascontiguousarray(D[t],np.float32).ravel())
        for a in ([times[i-1] if i else t-1,t]+([times[i+1]] if i<len(times)-1 else [])):
            setval(k,'value',int(a==t),a)
    line(o.data.shape_keys)
# Each path goes from the base of the bone through two flexion controls to
# its tip. Length, depth and thickness are independent through the whole roll.
palms={
6274:[(-.33,.248,.064),(-.27,.267,.074),(-.219,.277,.059),(-.16,.272,.05)],
6277:[(-.206,.278,.091),(-.149,.318,.082),(-.088,.347,.078),(-.031,.329,.065)],
6279:[(-.125,.314,.116),(-.054,.366,.094),(.012,.363,.082),(.086,.337,.082)],
6281:[(-.075,.344,.106),(-.007,.396,.12),(.079,.383,.11),(.167,.33,.102)],
6283:[(-.052,.327,.133),(.045,.329,.118),(.125,.329,.111),(.185,.278,.098)],
6284:[(-.058,.285,.129),(.032,.294,.108),(.123,.302,.109),(.178,.258,.10)],
6285:[(-.062,.263,.116),(.02,.282,.098),(.122,.287,.104),(.175,.238,.097)],
6286:[(-.08,.254,.112),(.001,.267,.098),(.079,.272,.102),(.146,.222,.097)],
6287:[(-.09,.236,.115),(-.014,.264,.094),(.078,.278,.119),(.161,.231,.096)]}
# Pad opposition. The carpometacarpal joint folds in depth. The distal
# pad aims at the end of the metacarpals, proximal to all four finger roots.
# The hidden space opens in profile as the thumb turns underneath the palm.
thumbs={
6273:[(-.304,.232,.029),(-.266,.204,.027),(-.227,.196,.022),(-.201,.201,.02),(-.185,.212,.019),(-.17,.224,.014)],
6275:[(-.257,.274,.034),(-.227,.226,.034),(-.176,.21,.028),(-.142,.207,.026),(-.123,.218,.021),(-.108,.238,.018)],
6277:[(-.181,.294,.04),(-.145,.262,.038),(-.111,.248,.031),(-.081,.246,.031),(-.066,.261,.026),(-.059,.288,.021)],
6278:[(-.145,.30,.053),(-.115,.258,.041),(-.068,.234,.034),(-.022,.222,.03),(-.003,.248,.028),(.005,.275,.023)],
6279:[(-.111,.316,.057),(-.064,.269,.045),(-.012,.237,.038),(.036,.226,.034),(.054,.254,.03),(.055,.275,.023)],
6281:[(-.067,.32,.066),(-.009,.264,.054),(.048,.228,.046),(.104,.209,.04),(.131,.229,.036),(.132,.259,.032)],
6283:[(-.063,.279,.074),(-.016,.219,.061),(.053,.185,.05),(.111,.152,.044),(.141,.167,.04),(.147,.222,.032)],
6284:[(-.064,.229,.072),(-.017,.178,.063),(.051,.146,.051),(.108,.122,.042),(.141,.136,.041),(.14,.197,.034)],
6285:[(-.061,.217,.065),(-.019,.146,.05),(.04,.109,.039),(.11,.086,.038),(.145,.125,.04),(.143,.193,.033)],
6286:[(-.071,.211,.069),(-.016,.139,.048),(.045,.074,.041),(.116,.059,.038),(.14,.101,.038),(.129,.192,.034)],
6287:[(-.07,.201,.066),(-.018,.12,.054),(.041,.056,.048),(.115,.018,.044),(.144,.079,.046),(.139,.19,.035)],
6289:[(-.064,.177,.07),(-.014,.083,.056),(.054,.018,.051),(.12,-.008,.047),(.143,.06,.045),(.136,.184,.044)]}
fingers={
6274:[(-.179,.277,.028),(-.116,.243,.025),(-.078,.22,.02),(-.07,.193,.014)],
6277:[(-.062,.336,.042),(.007,.301,.039),(.033,.244,.035),(.029,.195,.025)],
6279:[(.058,.346,.05),(.145,.286,.048),(.157,.206,.046),(.14,.14,.034)],
6281:[(.125,.35,.062),(.19,.259,.056),(.191,.151,.051),(.153,.083,.034)],
6283:[(.149,.309,.067),(.224,.207,.061),(.207,.113,.061),(.152,.036,.042)],
6284:[(.148,.279,.069),(.208,.189,.063),(.205,.096,.061),(.128,.022,.045)],
6285:[(.143,.261,.078),(.183,.17,.07),(.18,.058,.065),(.112,.001,.043)],
6286:[(.135,.255,.085),(.181,.159,.075),(.181,.056,.065),(.125,-.004,.046)],
6287:[(.135,.255,.086),(.192,.152,.076),(.182,.036,.075),(.109,-.018,.053)]}
arms={
6274:[(-.30,.24,.062),(-.398,.25,.071),(-.55,.21,.087),(-.69,.24,.1)],
6277:[(-.169,.282,.088),(-.289,.277,.118),(-.443,.289,.128),(-.658,.32,.106)],
6279:[(-.098,.32,.105),(-.278,.281,.131),(-.451,.32,.151),(-.61,.298,.15)],
6281:[(-.039,.359,.115),(-.271,.29,.138),(-.417,.342,.158),(-.586,.408,.152)],
6283:[(-.022,.321,.125),(-.22,.28,.137),(-.398,.389,.144),(-.608,.53,.16)],
6285:[(-.009,.282,.113),(-.157,.313,.132),(-.304,.434,.145),(-.486,.608,.16)],
6287:[(-.034,.266,.124),(-.154,.302,.131),(-.247,.459,.145),(-.412,.611,.165)],
6291:[(.03,.265,.145),(-.059,.328,.177),(-.081,.467,.176),(-.14,.634,.165)],
6295:[(.065,.232,.155),(.026,.311,.201),(.051,.464,.222),(.119,.698,.195)],
6299:[(.104,.195,.152),(.098,.25,.163),(.135,.409,.145),(.191,.627,.126)]}
def sweep(P,t,ph,d,off):
    P=np.asarray(P)
    x=np.clip((len(P)-1)*t,0.,len(P)-1.000001);a=x.astype(int);u=(x-a)[:,None]
    L=np.vstack((2*P[0]-P[1],P,2*P[-1]-P[-2]))
    A,B,C,D=L[a],L[a+1],L[a+2],L[a+3]
    m=(C-A)*.5;n=(D-B)*.5
    Q=B+u*(m+u*(3*(C-B)-2*m-n+u*(2*(B-C)+m+n)))
    V=m+u*(2*(3*(C-B)-2*m-n)+3*u*(2*(B-C)+m+n))
    R=Q[:,2]*np.cos(ph)/np.maximum(.00001,np.linalg.norm(V[:,:2],axis=1))
    return np.column_stack([Q[:,0]-V[:,1]*R,off+d*np.sin(ph),Q[:,1]+V[:,0]*R])
def transform(M,X):
    return X@np.array(M.to_3x3()).T+np.array(M.translation)
def animate_hands(s):
    O=s.objects;root=O['XI • Ink'];disk=O['Turning seal']
    for side,armID,base,pad in [(1,26,75,'Carpal arch'),(-1,25,70,'Carpal arch.001')]:
        rig=O[pad].parent
        for name in [pad,'Wrist.%03d'%armID]:
            o=O[name]
            o.shape_key_add(name='Rest');k=o.shape_key_add(name='Tuck inside palm')
            for v in k.data:v.co*=.0001
            for t,r in [(6272,0),(6276,.63),(6279,1)]:setval(k,'value',r,t)
        parts=[O['Forearm.%03d'%armID],O['Palm.%03d'%armID]]+[O['Digit.%03d'%(base+i)]for i in range(5)]
        springs={}
        for j,ob in enumerate(parts):
            # Subdivide along the bones while retaining the original bind surface.
            n=24 if j<2 else 14
            X=np.array([v.co[:]for v in ob.data.vertices]).reshape(-1,n,3)
            u=np.linspace(0,len(X)-1,(len(X)-1)*3+1)
            w=(u%1)[:,None,None];i=u.astype(int)
            X=mix(X[i],X[np.minimum(i+1,len(X)-1)],w).reshape(-1,3)
            N=len(X)//n
            faces=[(k*n+b,k*n+(b+1)%n,(k+1)*n+(b+1)%n,(k+1)*n+b)for k in range(N-1)for b in range(n)]
            faces += [tuple(reversed(range(n))),tuple(range(len(X)-n,len(X)))]
            data=bpy.data.meshes.new('Flexion • '+ob.name);data.from_pydata(X.tolist(),[],faces)
            if ob.data.shape_keys:
                for key in ob.data.shape_keys.key_blocks[1:]:
                    if not key.name.startswith('Spring'):continue
                    V=np.array([v.co[:] for v in key.data]).reshape(-1,n,3)
                    springs[ob,key.name]=mix(V[i],V[np.minimum(i+1,len(V)-1)],w).reshape(-1,3)
            data.materials.append(ob.active_material);data.update();ob.data=data
            ph=np.arange(len(X))*tau/n
            # Forearm is built distal to proximal. Hand bones run the other way.
            t=np.repeat(np.linspace(0,1,N),n)
            if j:t=1-t
            ob['fold8']='Forearm' if not j else ob.parent.name
            ob['fold_side']=side
        D=[{}for o in parts]
        for f in range(6271,6304):
            s.frame_set(f)
            inv=root.matrix_world.inverted_safe()
            gate=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.ortho_scale*inv.to_scale().x
            z0=(inv@rig.matrix_world).translation.y
            rot=disk.rotation_euler.y
            q=curve({6287:[.068,.13],6288:[.067,.108],6291:[.078,.084],6294:[.103,.064],6297:[.128,.024],6300:[.162,-.032],6302:[.18,-.106]},f)
            R=.25*disk.scale.x/gate
            q=mix(q,-.5*R*np.array([sin(rot),cos(rot)]),ease(f,6295,6302))
            for j,ob in enumerate(parts):
                M=inv@ob.matrix_world
                n=24 if j<2 else 14;N=len(ob.data.vertices)//n
                t=np.repeat(np.linspace(0,1,N),n)
                if j:t=1-t
                ph=np.arange(N*n)*tau/n
                # Align radial axes with the existing cross-section at the wrist.
                P=curve([arms,palms,thumbs,fingers][min(j,3)],f+.55*(1-ease(f,6276,6281)))
                if side>0:ph+=pi
                if j==0:ph=pi*.5-ph
                off=0.;d=[.11,.141,.044,.04][min(j,3)]
                if j>=3:
                    k=j-3
                    off=mix((1.5-k)*.072,(.010-k*.048),ease(f,6273,6278))
                    P[:,0]+=[-.047,.001,.031,.051][k]*np.array([.3,.95,1,1])
                    P[:,1]+=[.036,0,.011,.045][k]*np.array([0.,.04,.33,1])
                    P[:,2]*=[.91,1,.96,.87][k]
                elif j==2:off=.099;d=.038
                if j==0:
                    P[0,2]*=.964
                    P[1,0]-=.014
                    P[0,1]-=.015*ease(f,6277,6285)
                    P[0,0]+=.017*ease(f,6277,6284)
                    P[2:,0]+=.04*ease(f,6288,6293)*(1-ease(f,6294,6298))
                    P[1:,2]+=.024*ease(f,6288,6295)*(1-ease(f,6295,6299))
                    P[1,2]*=1.04
                if j==1:
                    P[-1,2]*=.949
                    P[0,2]*=.89
                    P[1,2]*=1.03
                    P[2,2]*=.987
                    # Track the pad in the same moving frame as the metacarpal.
                    target=sweep(P,np.array([.85]),np.array([pi-math.asin(.099/d)]),d,0)[0]
                    target[2]+=.005
                    target[0]+=.003
                if j==2:
                    lock=ease(f,6275,6278)
                    P[-1,:2]=mix(P[-1,:2],target[[0,2]],lock)
                    P[-2,0]=mix(P[-2,0],target[0]+.007,.81*lock)
                    P[-2,1]=min(P[-2,1],P[-1,1]-.014)
                    P[-3,0]=min(P[-3,0],P[-2,0]-.011)
                    # Unfold in depth first. The opening is seen almost
                    # edge-on before the camera passes the thumb mound.
                    early=ease(f,6276,6278)*(1.-ease(f,6283,6286))
                    P[1:5,1]-=early*np.array([.008,.017,.02,.014])
                    P[1:5,2]*=1-.103*early
                    press=ease(f,6279,6281)*(1-ease(f,6284,6286))
                    P[2:4,1]-=.018*press
                    P[2:4,0]-=.014*press
                    P[2:4,2]*=1-.132*press
                    P[1,1]-=.005*press
                    P[4,1]-=.014*press
                    P[-3,0]-=.01*early
                    P[-2,0]+=.014*ease(f,6281,6286)
                    ob['opposition']='Distal pad to the metacarpal arch'
                if j>=3:
                    P[:,0]+=(1-ease(f,6281,6286))*.035
                    P[:,2]*=mix(.7,1,ease(f,6280,6285))
                    P[:,0]+=.025*ease(f,6282,6286)
                if j>=3:
                    # Separate individual knuckles, bending the index at the tip.
                    P[:,0]-=.019*ease(f,6282,6286)
                    P[:,0]-=.014*(1-ease(f,6280,6284))
                    P[2:,1]-=.03*(1-ease(f,6281,6284))
                    P[3,0]-=.053*ease(f,6281,6284)*(1-ease(f,6285,6287))
                    P[1:3,0]+=.011*ease(f,6280,6284)*(1-ease(f,6284,6287))
                    P[3,1]-=.026*ease(f,6281,6284)*(1-ease(f,6285,6287))
                    P[1:,0]+=.013*ease(f,6283,6285)
                    P[:,0]-=np.array([.01,.025,.034,.013])*ease(f,6277,6283)
                    P[1,1]+=.009*ease(f,6280,6286)
                    P[2,1]-=.012*ease(f,6282,6285)
                    P[2,2]+=.007*ease(f,6283,6285)
                    P[2,0]+=.017*ease(f,6283,6286)
                    P[2,1]-=.021*ease(f,6283,6286)
                    P[3,1]-=.033*ease(f,6283,6286)
                    P[3,0]-=.078*ease(f,6283,6286)
                    P[3,1]+=.02*ease(f,6282,6286)
                    P[2,0]+=.013*ease(f,6283,6286)
                    P[0,2]*=.85
                    P[1:,2]*=.855
                    P[:,0]+=[-.012,0.,.004,.02][j-3]*(1-ease(f,6279,6282))
                if j>=3:
                    # All four digits hang OUTSIDE the aperture, then fan
                    # and curl back separately towards the other hand.
                    sign=[-.015,.003,.019,.028][j-3]
                    plant=target[0]+.046+sign
                    amt=ease(f,6274,6278)
                    for r,extra in enumerate([0.,.025,.023]):
                        P[r,0]=mix(P[r,0],max(P[r,0],plant+extra),amt)
                    P[3,0]=mix(P[3,0],max(P[3,0],plant-.005),amt*(1-ease(f,6281,6284)))
                    P[3,0]=mix(P[3,0],max(P[3,0],target[0]+sign-.025),ease(f,6281,6284))
                    P[3,1]-=.012*ease(f,6281,6285)
                    P[1:,2]*=1-.141*ease(f,6282,6286)
                    P[2:,0]-=.016*ease(f,6282,6285)
                    P[3,0]-=.053*ease(f,6281,6284)
                    P[2:,1]-=.013*ease(f,6279,6284)
                    P[3,1]+=.018*ease(f,6284,6287)
                    P[2,2]*=1-.09*ease(f,6281,6286)
                res=sweep(P,t,ph,d,off)
                if j==2:
                    # The proximal joint rolls out towards the thumb side.
                    # The tip comes back across the palm, away from index.
                    res[:,1]+=(.081-.051*ease(f,6281,6287))*np.sin(np.pi*t)**1.5
                    res[:,1]-=.049*(1-t)**4
                if j<=1:
                    # Rounded articulation, avoiding the flat cap of a swept wrist.
                    for end in ([0] if j==0 else [0,-1]):
                        u=t if end==0 else 1-t
                        e=np.sqrt(np.maximum(.0,1-np.maximum(0,(.231-u)/.231)**2))
                        X=np.array([P[end,0],off,P[end,1]])
                        tang=P[0,:2]-P[1,:2] if end==0 else P[-1,:2]-P[-2,:2]
                        tang/=np.linalg.norm(tang)
                        X[[0,2]]+=tang*P[end,2]*.59
                        res=mix(X,res,(.07+.93*e)[:,None])
                if j>=2:
                    cap=np.sqrt(np.maximum(.0,1-np.maximum(0,(t-.776)/.224)**2))
                    res=mix(np.array([P[-1,0],off,P[-1,1]]),res,(.065+.935*cap)[:,None])
                if j==2 and f<6285:
                    # Open opposition. Slide the thumb past the outer face of
                    # the hand, turning the distal joint in only at contact.
                    v=ease(f,6282.9,6285.15)
                    z=curve({6273:[-.31,.26,-.189,.22],6276:[-.214,.297,-.086,.278],6278:[-.137,.307,.011,.309],6280:[-.081,.34,.065,.338],6281:[-.06,.348,.122,.319],6283:[-.048,.305,.106,.254],6284:[-.055,.261,.135,.189]},f)
                    L=np.column_stack((mix(z[0],z[2],t),.058+.138*np.sin(t*pi*.55),mix(z[1],z[3],t)-.016*np.sin(t*pi)))
                    L[:,1]+=.025*np.sin(ph)*cap
                    L[:,2]+=(.031+.008*np.sin(t*pi))*np.cos(ph)*cap
                    res=mix(L,res,v)
                if j:
                    # Thumb, palm and four fingers curl around the same aperture.
                    # The thumb retains its seat on the metacarpals during the roll.
                    a,b=[(171,42),(164,410),(62,-60)][min(2,j-1)]
                    spin=ease(f,6287,6297)*(rot+radians(150))
                    alpha=np.deg2rad(mix(a,b,t))-spin
                    if j==2:ph+=pi
                    radius=mix(.182,R*.5,ease(f,6291,6301))
                    h=alpha+spin
                    nx=np.maximum.reduce([np.cos(h+.30-i*tau/3) for i in range(3)])
                    hole=mix(.049/(nx+.099),.121*R,ease(f,6291,6301))
                    inner=mix(hole,radius,.5+.5*np.cos(ph))
                    dr=np.column_stack([q[0]+inner*np.cos(alpha),off*.59+d*np.sin(ph)*.68,q[1]+inner*np.sin(alpha)])
                    res=mix(res,dr,ease(f,6286.7,6295.5))
                # Keep the joint attached before the paper absorbs the arm.
                if j==0:
                    # Bow the whole sleeve under the approaching outside arc.
                    rot0=ease(f,6294,6301)
                    disk_angle=np.deg2rad(1.-t*145.)-rot
                    dr=.493+.493*np.cos(ph)
                    cap=np.column_stack((R*dr*np.cos(disk_angle),.091*np.sin(ph),R*dr*np.sin(disk_angle)))
                    res=mix(res,cap,rot0)
                    res[:,0]+=ease(f,6290,6294)*(1-ease(f,6294,6299))*.008
                # The cuff end of each arm remains attached to the elbow.
                if j==0:
                    u=np.minimum(1.,np.maximum(0.,(t-.66)/.34))
                    rootpos=M.translation.copy()
                    pin=np.array([rootpos.x*side/gate,(rootpos.y-z0)/gate,rootpos.z*side/gate])
                    thick=np.column_stack([-.032*np.cos(ph),.060*np.sin(ph),.068*np.cos(ph)])
                    res=mix(res,pin+thick,(u*u*(3-2*u)*(1-ease(f,6288,6294)))[:,None])
                res*=np.array([side,1,side])*gate
                res[:,1]+=z0
                raw=np.array([v.co[:]for v in ob.data.vertices])
                mesh=transform(M.inverted_safe(),res)
                D[j][f]=mix(raw,mesh,ease(f,6270,6277)*(1-ease(f,6301,6303)))
        for ob,keys in zip(parts,D):shapes(ob,keys,'Roll')
        for (o,nm),coords in springs.items():
            key=o.shape_key_add(name=nm,from_mix=False)
            key.data.foreach_set('co',np.ascontiguousarray(coords,np.float32).ravel())
            for fr,val in ([(5968,1),(5971,.64),(5975,.22),(5977,0)] if nm.endswith('pool') else [(5968,0),(5971,.36),(5975,.78),(5977,1),(5980,1),(5989,0)]):
                setval(key,'value',val,fr)
            line(o.data.shape_keys)
def partition(s):
    # Bend the old seam into two opposing hooks. Reparameterize both rails
    # to allow the bend to double back beneath the incoming index fingers.
    slot=s.objects['Mirror opening']
    keys=slot.data.shape_keys;N=len(slot.data.vertices)//2
    base=np.array([v.co[:] for v in keys.key_blocks[0].data])
    for key in keys.key_blocks[1:]:
        orig=next((c for c in channels(keys) if key.name in c.data_path),None)
        assert orig
        v=orig.evaluate(6272)
        remove(keys,orig.data_path,6272,6310)
        setval(key,'value',v,6272);setval(key,'value',0.,6274);setval(key,'value',0.,6312)
    D={6274:[.144,.116,.059,.105,.041],
       6277:[.165,.143,.061,.069,.024],
       6279:[.172,.165,.091,.045,.01],
       6281:[.167,.17,.084,.02,.003],
       6284:[.152,.158,.073,.021,-.004],
       6286:[.159,.161,.073,.006,-.02],
       6288:[.165,.169,.072,-.002,-.03],
       6292:[.193,.194,.084,-.03,-.06],
       6296:[.229,.225,.092,-.024,-.069],
       6299:[.241,.231,.106,-.034,-.086],6301:[.32,.28,.147,-.052,-.103]}
    times=sorted(D)
    x=np.linspace(-1,1,N);u=np.abs(x)
    for i,f in enumerate(times):
        a,b,c,d,e=D[f]
        # Curved spine through the local symmetry point and two circular shoulders.
        P=np.array([[0.,0.],[.51*c,e*.78],[c,e],[.64*b+.36*c,d],[b,max(.073,d+.061)],[a,max(.19,d+.16)],[a,.42],[a,1.]])
        L=np.vstack((2*P[0]-P[1],P,2*P[-1]-P[-2]))
        v=u*6.99999;j=v.astype(int);z=(v-j)[:,None]
        A,B,C,E=L[j],L[j+1],L[j+2],L[j+3]
        m=(C-A)*.5;n=(E-B)*.5
        Q=(B+z*(m+z*(3*(C-B)-2*m-n+z*(2*(B-C)+m+n))))*np.sign(x)[:,None]
        if f<=6279:
            soft=1.-ease(f,6277,6281)
            Q[:,0]=mix(Q[:,0],a*np.tanh(Q[:,1]/(.129 if f<6277 else .096)),soft)
        rail=base.copy()
        rail[1::2,0]=1+Q[:,0]/3.8;rail[1::2,2]=Q[:,1]/6
        # Fan the opposite edge toward the inside of the hook (no flipped faces).
        rail[::2,0]=rail[1::2,0]-1.6/3.8
        rail[::2,2]=rail[1::2,2]+1.6/6
        k=slot.shape_key_add(name='Undercurl %d'%f,from_mix=False)
        k.data.foreach_set('co',np.ascontiguousarray(rail,np.float32).ravel())
        for t in [times[i-1] if i else 6272,f]+([times[i+1]]if i<len(times)-1 else []):
            setval(k,'value',int(f==t),t)
    for fc in channels(keys):
        if 'Undercurl' in fc.data_path:
            for p in fc.keyframe_points:p.interpolation='LINEAR'
def animate_seal(s):
    O=s.objects;disc=O['Turning seal'];s.frame_set(6304)
    field=O['Second turn'];outside=O['Counterfield']
    for ob,attr in [(field,'scale'),(outside,'scale'),(disc,'scale'),(disc,'rotation_euler')]:
        remove(ob,attr,6260,6320)
    # Set the acceleration before the first full turn, preserving the long spin.
    heading={6280:-156,6287:-151,6290:-144,6293:-132,6296:-110,6298:-98,6300:-80,6302:-57,6304:-48,6306:-34,6308:-17,6310:1,6314:39,6317:70,6320:106}
    radius={6285:.606,6288:.665,6291:.745,6294:.807,6297:.861,6300:.907,6302:.944,6305:.945,6310:.941,6315:.962,6320:1.0}
    for f in range(6280,6321):
        rot=float(curve(heading,f))
        setval(disc,'rotation_euler',(0,radians(rot),0),f)
        v=float(curve(radius,f))
        setval(disc,'scale',(v,1.,v),f)
    for c in channels(disc):
        for p in c.keyframe_points:
            if 6280<=p.co.x<=6320:p.interpolation='LINEAR'
        c.update()
    # Thicken both counterfields into solid bent segments. A tangent at each
    # pole continues the circular rim. The outside score is NOT a diameter.
    # In polar coordinates the unspooled angle is atan(distance along tangent).
    for light in (0,1):
        o=O['Counterfield • '+('light'if light else'dark')]
        data=bpy.data.meshes.new('Tangent • '+str(light))
        verts=[];faces=[];N=128;M=22
        for layer in range(2):
            for i in range(M+1):
                d=1.84*i/M
                for j in range(N+1):
                    a=pi*(j/N+1-light)
                    verts.append((.992*sin(a)-d*cos(a),1.04+.05*layer+.09*d*d-.002*light,.992*cos(a)+d*sin(a)))
        L=N+1;B=L*(M+1)
        for i in range(M):
            for j in range(N):
                k=i*L+j;faces.append((k,k+1,k+L+1,k+L));faces.append((B+k+L,B+k+L+1,B+k+1,B+k))
        edges=[*range(N),*[i*L+N for i in range(M)],*[M*L+j for j in range(N,0,-1)],*[i*L for i in range(M,0,-1)]]
        for j,k in zip(edges,edges[1:]+edges[:1]):faces.append((k,j,j+B,k+B))
        data.from_pydata(verts,[],faces)
        data.materials.append(o.active_material);data.update();o.data=data
        o['cut']='Curved tangent, solid reverse'
        # Roll open from just under the rim. Keep the aperture in the centre.
        base=np.array(verts);wrapped=base.copy()
        for layer in range(2):
            for i in range(M+1):wrapped[layer*B+i*L:layer*B+(i+1)*L]=base[layer*B:layer*B+L]
        o.shape_key_add(name='Unfurled')
        k=o.shape_key_add(name='Furled',from_mix=False)
        k.data.foreach_set('co',np.ascontiguousarray(wrapped,np.float32).ravel())
        for f,w in [(6298,1),(6299,.977),(6300,.465),(6301,.33),(6302,.188),(6304,0)]:setval(k,'value',w,f)
    for f,u,v in [(6287.8,.00001,.00001),(6289,.321,.205),(6292,.648,.462),(6295,.87,.795),(6298,.982,.904),(6299,.993,.94),(6300,.997,.971),(6302,1,1)]:
        setval(field,'scale',(u,1,v),f)
        setval(outside,'scale',(.93*u,1,.91*v) if f<=6298 else (u,1,v),f)
    for sign in (1,-1):
        ring=O['Dark curl'if sign==1 else 'Light curl']
        parent=ring.parent
        remove(parent,'location',6260,6312);remove(parent,'scale',6260,6312)
        pupil=O['Seed' if sign==1 else 'Seed.001']
        remove(pupil,'location',6260,6312);remove(pupil,'scale',6260,6312)
        eye=pupil.children[0]
        iris=eye.data.shape_keys
        k=iris.key_blocks[1]
        for base,v in zip(iris.key_blocks[0].data,k.data):
            a=math.atan2(base.co.z*sign,base.co.x*sign)+radians(150)
            w=max(cos(a+.25+tau*l/3) for l in range(3))
            v.co=base.co*(1.04/(w+.26))
        remove(iris,k.path_from_id('value'),6260,6312)
        for f,v in [(6287,1),(6291,.77),(6296,.43),(6299,.15),(6302,0)]:setval(k,'value',v,f)
        # Close the relief into an annulus. The inner wall is a real hole.
        verts=[];faces=[];N=176;M=20
        for i in range(N):
            a=i*tau/N
            for j in range(M):
                b=j*tau/M
                r=.251+.24955*cos(b)
                verts.append((r*cos(a),.32+.103*sin(b),r*sin(a)))
                p=i*M+j;q=((i+1)%N)*M+j;d=(j+1)%M-j
                faces.append((p,q,q+d,p+d))
        data=bpy.data.meshes.new('Open collar • '+ring.name)
        data.from_pydata(verts,[],faces);data.materials.append(ring.active_material)
        data.update();ring.data=data
        ring.shape_key_add(name='Thumb contact')
        opening=ring.shape_key_add(name='Recess',from_mix=False)
        for j,v in enumerate(opening.data):
            a=tau*(j//M)/N;b=tau*(j%M)/M
            r=.3002+.20035*cos(b)
            v.co.x=r*cos(a);v.co.z=r*sin(a)
        for f,v in [(6299,0),(6301,.58),(6303,1)]:setval(opening,'value',v,f)
        for f in range(6286,6305):
            s.frame_set(f)
            ang=disc.rotation_euler.y
            root=O['XI • Ink']
            gate=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.ortho_scale*root.matrix_world.inverted_safe().to_scale().x
            R=.25*disc.scale.x/gate
            q=curve({6287:[.068,.13],6288:[.067,.108],6291:[.078,.084],6294:[.103,.064],6297:[.128,.024],6300:[.162,-.032],6302:[.18,-.106]},f)
            q=mix(q,-.5*R*np.array([sin(ang),cos(ang)]),ease(f,6295,6302))
            x,z=sign*q/R
            x,z=cos(ang)*x-sin(ang)*z,sin(ang)*x+cos(ang)*z
            w=float(curve({6287:.00001,6288:.62,6290:.724,6293:.781,6297:.856,6301:1.0},f))
            v=float(curve({6286:.859,6287:1.028,6288:1.038,6291:.919,6296:.94,6302:1.0},f))
            step=ease(f,6288,6292)
            setval(parent,'location',(x*(1-step),0,mix(z,-sign*w*.4985,step)),f)
            setval(parent,'scale',(w,1,w),f)
            # Register the emerging core to the existing negative space,
            # with its centre sliding towards the axis as the pad rolls in.
            cent=curve({6285:[.062,.171],6286:[.069,.157],6287:[.068,.14],6288:[.066,.121],6291:[.078,.084]},f)
            cx,cz=sign*mix(cent,q,ease(f,6288,6291))/R
            setval(pupil,'location',(cos(ang)*cx-sin(ang)*cz,.115,sin(ang)*cx+cos(ang)*cz),f)
            setval(pupil,'scale',(v,)*3,f)
        for f,y in [(6380,.115),(6390,-.41),(6393,-.41)]:
            setval(pupil,'location',(0,y,-.5*sign),f)
        s.frame_set(6286)
        q=pupil.location.copy()
        q.z-=sign*.023
        setval(pupil,'location',q,6285)
        setval(pupil,'scale',(.588,)*3,6285)
        setval(pupil,'scale',(.0000001,)*3,6284)
    # Keep the mechanism fully closed before the thumbs make contact.
    for ob in [field,outside,O['Moving knuckle'],O['Moving knuckle.001']]:
        setval(ob,'scale',(.0000001,)*3,6285)
def apply(s):
    if s.get('interlace8'):return
    old=s.frame_current
    # Retract the bell cuff along the sleeve rather than letting its hem
    # peek back through the corner while the forearm bends into the rim.
    cuff=s.objects['Bell sleeve.001']
    cuff.shape_key_add(name='Rest')
    tuck=cuff.shape_key_add(name='Cuff gathers',from_mix=False)
    for v in tuck.data:v.co*=.08
    for f,v in [(6283,0),(6288,.88),(6290,1)]:setval(tuck,'value',v,f)
    animate_seal(s)
    animate_hands(s)
    partition(s)
    s['interlace8']='Palmar flexion, negative space, tangent counterfields'
    s.frame_set(old)
