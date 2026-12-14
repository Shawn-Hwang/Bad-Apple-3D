"""Overlapping action for the garment, locks, fingers and an articulated walk.
The damped response is baked into ordinary F-curves and relative shape keys."""
from stage import *
def lerp(a,b,t):return a+(b-a)*t
def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def sample_pose(obj,f):
    if not obj.animation_data:return obj.rotation_euler.copy()
    val=obj.rotation_euler.copy()
    for curve in obj.animation_data.action.fcurves:
        if curve.data_path=='rotation_euler':val[curve.array_index]=curve.evaluate(f)
    return val

def follow_through(a,start,end,strength=1):
    """The turning head supplies angular momentum to three differently
    weighted bundles of hair. No idle oscillator. Locks settle at rest."""
    first=frame(start);last=frame(end)
    drives=[]
    for f in range(first,last+1):
        waist=sample_pose(a.root,f)
        if a.root.parent:waist=Vector(waist)+Vector(sample_pose(a.root.parent,f))
        spine=sample_pose(a.body,f)
        head=sample_pose(a.head,f)
        drives.append(Vector(waist)+Vector(spine)+Vector(head))
    def response(rate,damp):
        pos=Vector((0,0,0));speed=pos.copy()
        for i,drive in enumerate(drives):
            delta=(drive-drives[max(0,i-1)])
            for a0 in range(3):delta[a0]=atan2(sin(delta[a0]),cos(delta[a0]))
            pos-=delta
            for _ in range(3):
                speed-= (pos*rate**2+speed*(2*damp*rate))/90
                pos+=speed/90
            yield pos.copy()
    groups=[]
    for j in range(3):
        hinge=node('Follow through • %d'%j,a.hair)
        groups.append(hinge)
        for n,r in enumerate(response(11.15+2.1*j,.51+.041*j)):
            if n%2 and n!=last-first:continue
            gain=strength*(.45+.09*j)
            x=8*tanh(gain*(degrees(r.x)+.071*degrees(r.z))/8)
            y=7*tanh(gain*(degrees(r.y)-.24*degrees(r.z))/7)
            z=14*tanh(gain*degrees(r.z)/14)
            key(hinge,(first+n-1)/30,r=(x,y,z))
    for j,obj in enumerate(list(a.hair.children)):
        if obj.name.startswith('Layered tress'):obj.parent=groups[j%3]
    if not a.skirt: return
    # The waist is fixed while the lower pleats twist progressively. A pair
    # of shapes, one per direction, avoids a signed twist shrinking the hem.
    resp=list(response(8.6,.56))
    for o in list(a.skirt.children):
        if o.type!='MESH' or not o.name.startswith(('Dress','Petticoat','Flying hem')):continue
        if not o.data.shape_keys:o.shape_key_add(name='Rest pleats')
        bottom=min(v.co.z for v in o.data.vertices)
        if bottom>=0:continue
        for sign in (-1,1):
            twist=o.shape_key_add(name='Bias • '+('left' if sign<0 else 'right'))
            for pt in twist.data:
                t=max(0,min(1,pt.co.z/bottom))
                q=t*t
                pt.co=Matrix.Rotation(radians(21)*sign*q,3,'Z')@pt.co
                pt.co.xy*=1+.103*q
                pt.co.z+=.029*q*(1+.52*sin(5*atan2(pt.co.y,pt.co.x)+sign))
            for n,r in enumerate(resp):
                if n%2 and n!=last-first:continue
                twist.value=max(0,tanh(sign*strength*1.19*r.z))
                twist.keyframe_insert('value',frame=first+n)
def walk(a,grip,fold):
    """Heel plant, weight transfer, toe lift and passing, followed by the stop."""
    import stage
    travel=node('Walk • tracking path')
    stage.pivot.parent=travel
    a.root.parent=travel
    # The lower ends of the two silk strips trail the head. Bend each
    # strip from its root, keeping the opposite side of the bow at rest.
    cords=[]
    for o in list(a.body.children):
        if not o.name.startswith('Trailing cord'):continue
        side=1 if o.data.vertices[0].co.x>0 else -1
        # Curved fabric along the back with a flared, ridged edge.
        vs=[]
        for j in range(25):
            d=j/24
            for k in range(16):
                theta=tau*k/16
                w=.030+.014*sin(pi*d)+.005*d
                vs.append((side*(.06+.032*d)+w*cos(theta),
                           .096+.285*(1-(1-d)**1.75)+.017*sin(theta),
                           .53-.73*d+.016*d**11*sin(3*theta)))
        o.data.clear_geometry()
        faces=[(16*j+k,16*j+(k+1)%16,16*(j+1)+(k+1)%16,16*(j+1)+k) for j in range(24) for k in range(16)]
        faces+=[tuple(reversed(range(16))),tuple(range(384,400))]
        o.data.from_pydata(vs,[],faces)
        o.data.update()
        o.shape_key_add(name='Bias cut')
        drape=o.shape_key_add(name='Billow')
        for k,v in enumerate(drape.data):
            d=(k//16)/24
            v.co.x+=side*(.205*d+.166*sin(d*2.71))
            v.co.z+=.132*d**2
        cords.append((side,drape))
    for i in (-1,1):
        arm=a.arm[i]
        key(arm,0,p=(.181*i,0,.53));key(arm,6.62,p=(.181*i,0,.53));key(arm,7.24,p=(.2*i,0,.53))
        for o in list(a.elbow[i].children):
            if o.name.startswith('Detached silk') or o.name.startswith('Gravity'):
                key(o,0,s=(.935,1,.771));key(o,6.59,s=(.935,1,.771));key(o,7.22,s=1)
        for o in arm.children:
            if o.name.startswith('Detached sleeve'):
                key(o,0,s=(.97,1,1));key(o,6.59,s=(.97,1,1));key(o,7.22,s=1)
    # Separate the flyaway hairs from the heavy mass at the nape.
    for i in (-1,1):
        for j in range(5):
            z=.334+.071*cos(2.23*j+.35*i)
            def ring(d,w):
                return (.035-d*z,w,.76*w,i*(.205+.012*cos(j*1.41)+.017*sin(3.5*d)-.051*d*d+.088*d**5*sin(j*3.85+.1)),.039+.02*j+.025*d*d)
            strand=lathe('Tapered nape',a.hair,[ring(1,.00048),ring(.84,.007),ring(.61,.013),ring(.38,.017),ring(0,.021)],None,10)
            for f in range(1,224,4):
                ph=tau*((f-1)/30-1.332)/(240/138)
                d=1-smooth((f-193)/27)
                key(strand,(f-1)/30,r=(0,d*(4.2+1.23*j)*sin(ph-.86-.17*j),0),s=1-.21*(1-d))
    for o in a.head.children:
        if o.name.startswith('Temple ribbon'):
            for v in o.data.vertices:
                v.co.x*=.855
    for o in a.body.children:
        if o.name.startswith('Butterfly') and o.location.z<.3:
            key(o,0,s=.446);key(o,6.56,s=.446);key(o,7.2,s=.64)
    for o in a.hat.children:
        if o.name.startswith('Butterfly'):
            for loop in o.children:
                if loop.name.startswith('Gathered loop'):
                    for v in loop.data.vertices:
                        v.co.z-=.029*abs(v.co.x)/.34
                        v.co.x+=.018*(-1 if v.co.x<0 else 1)*max(0,(.17-v.co.z))*max(0,(abs(v.co.x)-.15))*32
                if loop.name.startswith('Ribbon tail'):
                    for v in loop.data.vertices:
                        v.co.x*=1.25
                        v.co.z*=.811
            key(o,0,r=(0,0,0),s=(1.083,1.65,.829))
            key(o,6.58,r=(0,0,0),s=(1.083,1.65,.829))
            key(o,7.26,r=(0,-3,0),s=(1.14,1.65,.91))
    def path(t):
        # A walking stride is 0.92 m. Brake to rest on the last footfall.
        brake=max(0,t-6.44)
        return (.92*138/240)*(6.83-t+brake*brake/(2*.78))
    for f in list(range(1,218,2))+[218]:
        t=(f-1)/30
        ph=(t-1.332)/(240/138)
        a0=tau*ph
        weight=1-smooth((t-6.36)/.865)
        load=cos(2*a0)
        fall=(-.030-.016*load)*weight
        # At 138 BPM a weight change takes two beats. Shoulders and
        # hips counterbalance, with head and fabric lagging behind.
        wave=cos(a0-.11)
        carry=cos(a0-.55)
        incline=cos(a0-.91)
        amplitude=1+.13*smooth((t-2.45)/1.80)
        shift=.122*cos(a0-.54)*weight*amplitude
        for side,drape in cords:
            drape.value=weight*(.5+.5*side*cos(a0+.07))**1.76
            drape.keyframe_insert('value',frame=f)
        key(a.hair,t,s=(.96-.219*weight,1.018,.885))
        key(a.head,t,s=(.917,1,1))
        key(travel,t,p=(path(t),0,0))
        key(a.root,t,p=(0,shift,fall),r=(0,1.1*weight*wave,-90))
        key(a.body,t,r=(1.6+.87*load*weight,(5.45+1.75*smooth((t-2.22)/1.57))*cos(a0-.06)*weight,-3*(1-weight)))
        key(a.head,t,r=(2.4-.98*load*weight,2.16*cos(a0-.23)*weight,0))
        key(a.skirt,t,r=(.65*load,-3.2*weight*incline,2.64*sin(a0-.35)*weight))
        key(a.hair,t,r=(-5+2.7*sin(2*a0-.62),11.4*cos(a0-1.31)*weight,1.5*sin(a0)*weight))
        for i in [-1,1]:
            phase=(ph+(.5 if i>0 else 0))%1
            lift=0
            if phase<=.526:
                y=(phase-.263)*.92
            else:
                u=(phase-.526)/.474
                y=.242*cos(pi*u)+.060*sin(tau*u)
                lift=.131*sin(pi*u)**1.6*(1+.26*cos(pi*u))
            y*=weight
            ankle=.088+weight*lift
            height=1+fall-ankle
            knee=acos(min(1,max(-1,(height*height+y*y-.47**2-.44**2)/(.94*.44))))
            hip=atan2(y,height)-atan2(.44*sin(knee),.47+.44*cos(knee))
            toe=weight*(16*exp(-((phase-.69)/.124)**2)-8*exp(-((phase-.94)/.071)**2))
            # Counteract the lateral hip shift at plant. The other foot
            # can still cross under the moving centre.
            drift=shift*(1-smooth((phase-.526)/.145)+smooth((phase-.854)/.146))
            balance=-degrees(atan2(drift,height)) - 1.1*weight*wave
            key(a.leg[i],t,r=(degrees(hip),balance-i*.7,-1.1*i))
            key(a.knee[i],t,r=(degrees(knee),0,0))
            key(a.foot[i],t,r=(toe-degrees(hip+knee),-balance-1.1*weight*wave,3*i))
        # Allow the free arm to lead the shoulder. Keep the fruit steady.
        key(a.arm[-1],t,r=(-1+27.4*weight*cos(a0-.22),10.3-7.24*cos(a0+.45)*weight,1))
        key(a.elbow[-1],t,r=(-13-7*weight*cos(a0-.41),0,0))
        if f<197:
            u=-4-25.4*cos(a0-.28)
            e=-10.6+5.4*cos(a0-.49)
            key(a.arm[1],t,r=(u,-10.3-7.24*cos(a0+.45)*weight,0))
            key(a.elbow[1],t,r=(e,0,0))
            key(a.hand[1],t,r=(-24-u-e,0,84))
            key(grip,t,r=(-24-u-e,0,0));key(fold,t,r=(-u-e+7.1*cos(a0-.64),-5*cos(a0-1.02),0))
    key(travel,7.24,p=(0,0,0))
    key(a.head,7.30,r=(7,0,0))
