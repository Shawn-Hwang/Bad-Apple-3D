"""Wind pressure along two cloth strips, linked to the passage of the broom.
The seam stays fixed. Two phase-shifted pairs of bend modes carry the gust
from the ribbon's stitched end to the fork, with a small independent twist."""
from stage import *
import stage as S
from inertia import track,ramp

def shape(obj,name,deform):
    if obj.data.shape_keys is None:obj.shape_key_add(name='Rest')
    k=obj.shape_key_add(name=name,from_mix=False)
    k.slider_min=-1;k.slider_max=1
    for i,v in enumerate(k.data):v.co=deform(i,v.co.copy())
    return k

def setkey(k,f,v):
    k.value=max(-1,min(1,v));k.keyframe_insert('value',frame=f)

def wave(obj,tip,freq,amplitude,phase,turn=0.):
    # Finite travel time relative to the knot. Store the two quadrature
    # components as ordinary, continuously editable relative shape keys.
    for u in range(2):
        def deform(i,p):
            t=tip(i,p)
            angle=.5*pi*u-4.52*t+phase
            p.z+=amplitude*(t**1.48)*sin(angle)
            p.x+=amplitude*(t**1.62)*.46*cos(angle+turn)
            p.y+=amplitude*t*t*.18*sin(angle-2)
            return p
        k=shape(obj,'Crosswind '+('I' if u==0 else 'Q'),deform)
        for f in range(531,773,2):
            w=(f-531)*freq+.48*sin(f*.168)+.27*sin(f*.391+phase)
            a=ramp(f,531,543)*(1-.43*ramp(f,644,677))*(1-ramp(f,747,769))
            setkey(k,f,a*cos(w-u*pi/2))

def band(parent,origin,span,w,phase,kind):
    n=16
    vs=[];K=20
    for i in range(K+1):
        t=i/K
        x,y,z=origin
        side=1 if x>0 else -1
        if kind=='Bow':
            y+=t*span;x+=side*(.122*t+.025*sin(t*pi))
            z+=.033*sin(t*5+phase*.58)-.103*t*t
            tilt=.49+.34*sin(4*t+phase)
        else:
            y+=t*span;x+=side*(.008+.057*t)
            z-=.096*t+.117*sin(1.44*t)+.013*sin(2*pi*t+.49)*t
            tilt=1.27+.30*sin(6*t+phase)
        for j in range(n):
            u=j*tau/n;v=w*cos(u)*(.68+.31*t) if kind=="Bow" else w*cos(u)*(.28+.09*t)
            s=.006*sin(u)
            end=max(0,(t-.86)/.14)**2
            vs.append((x+v*cos(tilt)+s*sin(tilt),y-end*(1-abs(cos(u)))*.043,z+v*sin(tilt)-s*cos(tilt)))
    ob=bridge('Wind • '+kind,parent,vs,n,1)
    ob.location=origin
    for v in ob.data.vertices:v.co-=Vector(origin)
    wave(ob,lambda i,p:i//n/K,.495 if kind=='Bow' else .731,.097 if kind=='Bow' else .098,phase)
    return ob

def silks(root,shaft,spine,hat,hair,aprons):
    # Original knots and sleeves from the bite remain in the same hierarchy.
    ball('Apron • gathered',root,(0,.187,1.144),(.153,.177,.087),1,n=20)
    for j,o in enumerate(aprons):
        for f in range(531,771,2):
            t=ramp(f,531,545)
            side=-1 if j==0 else 1
            a=sin(.477*(f-534)+j)
            key(o,(f-1)/30,p=(.093*side,.26,1.125),r=(-18+8*side+t*(5*a+20),22*side+5*t*sin(.27*f),-7*t*side),s=(1,.9+.09*t*a,1+.12*t))
    for j,side in enumerate((-1,1)):
        o=band(root,(.076*side,.234,1.153),.708+.048*j,.078,2.8*j+.7,'Bow')
        o2=band(shaft,(.019*side,-1.39,.04),.349+.218*j,.074,2.4*j,'Stock')
        for f,a in [(531,.001),(536,.43),(545,1),(743,1),(762,.001)]:
            key(o,(f-1)/30,s=a)
            key(o2,(f-1)/30,s=a)
    ball('Cord • slip knot',shaft,(0,-1.39,.041),(.058,.06,.073),1,n=16)
    for j,ob in enumerate(o for o in hair.children if o.type=='MESH'):
        if not ob.name.startswith(('Layered','Wind','Tapered','Back')):continue
        # The roots are rigid. Individual locks bend with a phase offset.
        wave(ob,lambda i,p:ramp(-p.z+.17*p.y,.012,.49),.49+.026*sin(j*.98),.063+.043*(.5+.5*cos(j*2.3)),j*.89,j*.42)
    for j,ob in enumerate(o for o in shaft.children if o.name.startswith('Birch switch')):
        for v in ob.data.vertices:
            q=ramp(v.co.y,.65,1.79)
            v.co.z+=q*(.024*sin(j*1.7)+.019*sin(11*v.co.y))-.018*q
            v.co.y+=q*.082*sin(5.2*j)*(.72+.28*sin(.68*j))
            v.co.x*=1+.675*q
            v.co.z*=1+.286*q
        if j%8==0:
            wave(ob,lambda i,p:ramp(p.y,.67,1.76),.61,.038,j*.73)

def night(sky):
    # Each star carries a small, fading wake on the opposite side to its
    # velocity. Different layers traverse the lens at different distances.
    rng=random.Random(620)
    for o in list(sky.children):bpy.data.objects.remove(o,do_unlink=True)
    sky.animation_data_clear()
    # Star pressure increases during the fast pan, with asymmetric falloff.
    for layer in range(3):
        group=node('Sidereal • '+str(layer+1),sky)
        width= .0081+.0017*layer
        stars=[]
        for i in range(222):
            x=rng.uniform(-23,6)
            y=rng.uniform(7,10)+layer*2.7
            z=rng.uniform(-4.3,6.3)
            r=width*rng.uniform(.6,1.24)
            stars.append((x,y,z,r))
        for k in range(4):
            data=[];faces=[];n=6
            for x,y,z,r in stars:
                j=len(data)
                # Sealed lens-shaped ellipsoids. Each successive shell
                # sits farther from the camera, producing a luminous core.
                for tier in range(5):
                    u=(tier/4-.5)*pi
                    for a in range(n):
                        phase=tau*a/n
                        data.append((x+r*sin(u)*.92,y+k*.042+r*cos(u)*cos(phase),z+r*cos(u)*sin(phase)*(1+.31*k)))
                for tier in range(4):
                    for a in range(n):
                        q=j+tier*n
                        faces.append((q+a,q+(a+1)%n,q+n+(a+1)%n,q+n+a))
            ob=mesh('Night • '+('pin','flash','penumbra','tail')[k],group,data,faces,
                    [(.51,.40,.232,.089),(.72,.47,.22,.075),(.90,.51,.213,.10)][layer][k])
            def local(i,p):
                x,y,z,r=stars[i//30]
                return x,y,z,r
            def wake(i,p):
                x,y,z,r=local(i,p)
                u=sin(((i//6)%5/4-.5)*pi)
                dist=r*([4,9,14,17][k])*(1-u)
                p.x-=dist
                p.z+=dist*(.10+.03*sin(y*15))
                return p
            blur=shape(ob,'Shutter • drift',wake)
            for f,a in ((530,0),(625,0),(633,.074),(639,.38),(646,.83),(651,1),(659,.85),(666,.21),(672,.002)):
                setkey(blur,f,a)
        for f,x,z in [(531,-.1,.32),(570,.1,.32),(612,.38,.32),(629,.64,.32),(638,1.71,.2),(646,4.43,-.1),(656,8.45,-.53),(666,11.86,-.88),(672,12.39,-.96),(710,12.7,-.94),(750,13,-.96),(770,13.7,-1.02)]:
            gain=.81+.12*layer
            key(group,(f-1)/30,p=(x*gain,0,z*gain),linear=False)
    for f,a in ((531,1),(759,1),(769,1)):key(sky,(f-1)/30,s=a)
    # No sky can remain behind the inversion to the library.
    for f,y in [(759,0),(771,0),(776,45)]:key(sky,(f-1)/30,p=(0,0,y),linear=True)
