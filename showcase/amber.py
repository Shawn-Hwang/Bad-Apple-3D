"""Autumn • an independent camera for looking behind the silhouettes.

Guide-post coordinates are metres in each set's modelling space. Object
selections isolate the physical stage in play. No model or animation data
is changed. Optical centres for the two tiny, deforming objects come from
the live mesh in the authored file.
"""
from studio import *
from mathutils import Quaternion

ZE='I • Zenith'
TT='II • Turntable'
RA='III • Raven'
SU='IV • Over the shoulder'
AL='V • The strings'
NI='VI • Flight'
GA='VII • Garden'
HA='VIII • Harvest'
PO='IX • Pool'
SH='X • Shrine'
TIP='Spiral horn.001'
DOLL='Airborne centre'
WET='Waterline silhouette'
SPL='Impact origin'
NECTAR='Pearl • waist'
HERO='Reimu • Root'

def path(t,*knots):
    """Shape-preserving Hermite path with gentle acceleration at the ends."""
    if t<=knots[0][0]:return knots[0][1:]
    if t>=knots[-1][0]:return knots[-1][1:]
    i=next(j for j,p in enumerate(knots) if p[0]>t)-1
    a,b=knots[i:i+2]
    dt=b[0]-a[0]
    x=(t-a[0])/dt
    def speed(n,k):
        if n==0 or n+1==len(knots):return 0.
        l,c,r=knots[n-1:n+2]
        u=(c[k]-l[k])/(c[0]-l[0]);v=(r[k]-c[k])/(r[0]-c[0])
        return 2*u*v/(u+v) if u*v>0 else 0.
    return tuple(lerp(a[k],b[k],smooth(x))+x*(1-x)*dt*((1-x)*speed(i,k)-x*speed(i+1,k))
                 for k in range(1,len(a)))

def focus(m,stage,target):
    return obj(m,stage).matrix_world.inverted_safe()@pos(m,target)

def mass(m,name,stage=None):
    o=obj(m,name).evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=o.matrix_world@(sum((Vector(p) for p in o.bound_box),Vector())/8)
    return obj(m,stage).matrix_world.inverted_safe()@v if stage else v

def shot(m,f):
    t=(f-1)/30
    def dolly(ref,cast,*knots,skip=None):
        x,y,z,l,h,v=path(t,*knots)
        return look(m,ref,(x,y,z),l,h,v,include=cast,exclude=skip,local=True)
    if t<140.64:
        return dolly('Eyelid cradle',['Lid','Pupil'],
            (140,0,4,0,6.5,63,24),(140.32,0,4,-.18,7.5,35,16),
            (140.63,0,2.48,0,7.18,14,10))
    if t<147.37:
        return dolly(ZE,'Yukari • Root',
            (140.60,0,0,1.72,2.44,-29,64),(141.46,0,0,1.42,3.64,-52,41),
            (143.56,0,0,1.15,3.87,-111,15),(145.36,-.076,0,1.39,3.21,-127,8),
            (146.18,-.294,.068,1.54,2.76,-75,13),(147.4,-.536,.088,1.552,1.92,-29,13))
    if t<154.949:
        cast=['Tenshi • Root','Iku • Root','Tenshi • Root.001','Iku • Root.001']
        return dolly(TT,cast if t>151.78 else cast[:1],
            (147.36,0,0,1.14,3.57,38,23),(149,0,0,1.07,3.42,-8,12),
            (149.84,0,0,1.22,3.41,-51,35),(151.33,-.036,0,1.54,2.54,-127,15),
            (151.86,-.083,0,1.48,2.93,-141,12),(152.195,.61,0,1.36,4.18,-145,13),(152.346,2,0,1.206,5.64,-156,16),
            (152.6,3.95,0,1.176,3.58,-193,24),(152.918,4.119,0,1.29,3.76,-210,20),(153.2,6,0,1.19,5.07,-222,16),
            (153.496,8.361,0,1.32,3.17,-225,21),(153.93,8.53,0,1.518,2.45,-202,17),
            (154.576,8.565,0,1.684,1.835,-148,14),(154.983,8.565,0,1.78,1.39,-132,10))
    if t<159.69:
        return dolly(RA,[RA,TIP],
            (154.94,.61,0,1.427,2.87,43,33),(155.88,.34,0,1.174,3.47,19,23),
            (156.74,.263,0,1.26,3.14,-9,19),(158.01,-.209,0,1.45,1.96,-43,24),
            (158.96,-.216,-.058,1.564,1.631,-97,13),(159.69,-.215,-.082,1.721,1.292,-132,8))
    if f<4832:
        # The physical quill has become the nearest horn by release.
        target=next(o for o in obj(m,TIP).children if o.name.startswith('Spiral'))
        ctr=mass(m,target,RA)
        l,h,v=path(t,(159.69,1.247,-132,8),(160.17,.755,-159,18),(160.755,.549,-185,11),(161.02,.718,-193,7))
        return look(m,RA,ctr,l,h,v,[RA,TIP] if t<160.62 else [TIP],local=True)
    if 4930.5<=f<5054:
        who='Suika • Root'
        lip=pos(m,'Landing point • lower lip')
        rim=pos(m,'Pour line • lip')
        bead=pos(m,'Nectar',(0,0,.026))
        rel=obj(m,who).matrix_world.inverted_safe()
        aim=pos(m,who,(0,-.156,1.38)).lerp(rim.lerp(lip,.46),ease(f,4930,4995))
        aim=aim.lerp(rim,ease(f,4996,5022)).lerp(bead,ease(f,5024,5036))
        width,yaw,pitch=path(f,(4931,2.93,46,12),(4965,2.51,13,9),(4996,1.356,-48,2),
          (5017,.314,-65,-5),(5026,.096,-72,-8),(5031,.071,-76,-8),
          (5038,.067,-83,-7),(5044,.083,-89,3),(5049,.073,-94,8),(5054,.0561,-98,8))

        return look(m,who,rel@aim,width,yaw,pitch,([who,'Nectar'] if f<5040 else ['Nectar']),local=True)
    if t<167.87:
        return dolly(SU,[SU,NECTAR],
            (161.033,-.008,-.045,2.159,1.752,-18,28),(161.85,-.105,0,1.404,3.92,-43,21),
            (163.34,-.234,0,1.327,3.942,9,18),(164.87,-.236,0,1.561,2.91,41,12),
            (166.13,-.187,0,1.79,2.846,21,14),(167.23,-.216,-.034,1.938,1.617,-9,17),
            (167.86,-.248,-.027,1.97,.79,-25,13))
    if t<169.48:
        u=ease(t,168.47,169.38)
        ctr=mass(m,'Nectar').lerp(Vector((0,0,1.18)),u)
        ctr.z+=.062*ease(t,168.57,168.817)*(1-ease(t,168.911,169.188))
        l,h,v=path(t,(167.852,2.534,-27,13),(168.21,1.816,-44,24),(168.658,2.345,-64,31),(168.97,2.985,-66,29),(169.52,3.4,-69,23))
        return look(m,None,ctr,l,h,v,[NECTAR,AL,DOLL])
    if t<173.62:
        return dolly(AL,[NECTAR,AL,DOLL],
            (169.48,0,0,1.18,3.4,-69,23),(170.89,-.182,0,1.341,2.527,-137,14),
            (172.23,-.193,0,1.427,1.989,-65,27),(173.14,-.329,0,1.234,1.61,-36,27),
            (173.65,-.649,0,.922,1.282,1,16))
    if t<180.346:
        ctr=focus(m,NI,DOLL)
        dx,dz,l,h,v=path(t,(173.61,0,.092,3.284,1,16),(174.48,0,.019,3.305,22,37),
            (175.46,.058,.041,3.484,54,25),(176.589,.069,.106,3.41,119,17),
            (177.19,-.1,.058,3.31,157,13),(177.95,-.189,.15,3.13,202,13),(178.74,-.175,.133,3.017,250,19),
            (179.48,0,-.051,3.68,325,18),(180.36,0,-.058,3.6,379,18))
        sel=[DOLL,AL] if t<174.165 else [DOLL]
        return look(m,NI,ctr+Vector((dx,0,dz)),l,h,v,sel,local=True)
    if t<182.258:
        # The diagrammatic waterline and its colour-inverted double
        # are separate from the volumetric spray and individually made petals.
        return dolly(SPL,[SPL],(180.33,0,-3.51,.703,1.146,46,17),
            (180.76,0,-3.507,.77,1.86,7,31),(181.31,0,-3.47,.853,2.842,-38,36),
            (181.815,0,-1.671,1.39,3.79,-87,21),(182.28,0,-.06,1.53,4.586,-129,12),skip=['Impact swell'])
    if t<188.43:
        return dolly(GA,[GA,SPL],
            (182.236,-2.723,0,1.26,3.896,21,19),(182.843,-1.15,0,1.237,3.9,42,16),(183.85,-.509,0,1.23,3.57,67,12),
            (184.934,-.114,0,1.35,3.54,108,20),(185.855,.156,0,1.486,2.898,141,36),
            (186.885,0,0,1.555,4.663,184,18),(187.693,-.377,0,1.486,3.191,211,18),
            (188.43,-.887,-.17,1.537,1.905,192,32),skip=['Impact swell'])
    if t<195.82:
        # Move from the hand-off to the hat and cheek in an arc, then
        # widen for the following descent. Target the animated head pivot.
        x,y,z,l,h,v=path(t,
            (188.42,.793,0,.494,4.32,-14,17),(189.335,.98,0,.487,4.43,-45,28),
            (189.939,.513,0,.609,4.31,-91,29),
            (190.308,.19,0,.933,3.854,-119,28),(191.494,-.17,0,1.077,3.671,-176,17),
            (193.228,-.08,0,1.155,3.714,-232,16),(194.039,-.28,0,1.266,3.183,-209,21),
            (195.099,-1.103,0,.845,2.294,-145,12),(195.84,-1.018,0,.144,.545,-124,16))
        anchor=obj(m,'Elly • Root')
        head=next(o for o in anchor.children_recursive if o.name.startswith('Head.'))
        target=obj(m,HA).matrix_world.inverted_safe()@pos(m,head,(0,-.035,-.023))
        u=ease(f,5701,5742)*(1-ease(f,5801,5844))
        center=Vector((x,y,z)).lerp(target,u)
        tilt=lerp(v,1,u)
        width=lerp(l,.773+.16*cos(pi*ease(f,5734,5795)),u)
        yaw=lerp(h,-176-72*ease(f,5709,5808),u)
        if f>=5860:
            rot=obj(m,HA).matrix_world.to_quaternion().slerp(Quaternion(),ease(f,5864,5875.5))
            goal=obj(m,HA).matrix_world@center
            gate=Matrix.Translation(goal)@rot.to_matrix().to_4x4()
            m.show &= subtree(m,[HA,'Fold']+([PO] if t>=195.5 else []))
            return view((0,0,0),yaw,tilt,max(20,width*2.8))@gate.inverted_safe(),width
        return look(m,HA,center,width,yaw,tilt,include=[HA,'Fold']+([PO] if t>=195.5 else []),local=True)
    if t<198.01:
        pearl=focus(m,PO,'Falling pearl')
        z=pearl.z
        l,h,v=path(t,(195.82,.558,-124,16),(196.033,.237,-118,16.8),(196.191,.121,-107,17.3),(196.408,.151,-91,18),(197.46,.476,37,32),(198,1.213,95,38))
        return look(m,PO,(pearl.x,pearl.y,max(-20.055,z-.16*l*sin(pi*ease(t,196.03,196.88))+.17*l*sin(pi*ease(t,196.92,197.858)))),l,h,v,[PO,'Long arc','Fold'],local=True)
    if t<200.426:
        return dolly('Milk crown',['Milk crown',HERO],(197.99,0,0,.145,1.213,95,38),
            (198.616,0,0,.102,1.726,135,43),(199.145,0,0,.298,1.422,191,28),
            (199.713,0,0,.301,1.158,230,18),(200.47,0,0,.216,1.154,243,10),skip=['Pool'] if t>199.56 else None)
    return dolly(SH,[HERO,'Reversal'],
        (200.42,0,0,1.155,3.351,-117,10),(201.88,0,0,1.349,2.96,-43,18),
        (202.779,0,0,1.534,2.14,17,16),(203.466,0,.16,1.77,2.14,55,10))
