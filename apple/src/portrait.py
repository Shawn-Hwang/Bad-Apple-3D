"""Parametric head section in mm. Forward -Y. Each section carries a soft-tissue
ridge and a jaw influence independent of the rear cranium. Modelled in 3D,
including the underside of the chin, cheek pads, alae and an inset oral cleft."""
from math import cos,sin,tau,exp,pi
from mathutils import Vector,Matrix
from finish_mesh import inbetweens
from stage import bridge
from inertia import ramp

# Altitude, temporal breadth, cheek depth, occiput, ridge projection,
# ridge radius, amount coupled to the mandible.
FORM=[
 (-166,  3,127,-121, 0,20,1),
 (-165, 12,129,-119,  1,21,1),
 (-162, 30,131,-106,  3,22,1),
 (-157, 48,134,-79,  4,23,1),
 (-148, 75,138,-45,  5,23,1),
 (-137, 98,142,-10,  6,23,1),
 (-127,116,145, 11,  6,21,1),
 (-119,127,147, 23,  6.5,20,1),
 (-115,131,148, 29,  7.2,20,1),
 (-112,134,149, 34,  8.5,21,1),
 (-108,137,149, 39, 10.1,21,1),
 (-105,139,150, 42,  9.9,21,1),
 (-103.6,140,150, 44, 8.1,21,.98),
 (-102.7,141,150, 45, 7.25,22,.53),
 (-101.8,141,150, 46, 10.0,21,.03),
 (-100,142,150.5,48,10.7,21,0),
 (-97,143,151,51,11.5,22,0),
 (-94,144,151.5,54,11.1,23,0),
 (-89,146,152,60,10.8,24,0),
 (-84,148,153,67,10.8,24,0),
 (-80,149,154,72,11.1,23,0),
 (-75,151,154.5,78,13.1,22,0),
 (-70,153,155,85,20.7,22,0),
 (-65,154,155.5,92,28.5,22,0),
 (-61,156,156,98,30.7,22,0),
 (-57,157,156,101,30.9,22,0),
 (-51,159,156,111,26.7,22,0),
 (-42,161,155,119,15.7,23,0),
 (-32,163,154,125,8.8,24,0),
 (-18,165,154,135,7.8,28,0),
 ( -2,166,157,149,4.6,31,0),
 ( 14,167,162,161,3.2,32,0),
 ( 70,166,165,170,0,32,0),
 (120,148,145,154,0,32,0),
 (170,114,113,117,0,32,0),
 (204, 22, 25, 27,0,22,0)]

def sculpt(a,is_witch):
    pts=[];opening=[];pursing=[];seal=[]
    pivot=Vector((0,18,-26))
    rot=Matrix.Rotation(5.6*pi/180,3,'X')
    n=160
    for z,w,d,rear,h,r,j in inbetweens(FORM,4):
        for i in range(n):
            az=i*tau/n
            c=cos(az);x=w*sin(az);cheek=max(c,0)**3
            ridge=cheek*exp(-abs(x/r)**2.25)
            arch=exp(-((z+97)/6)**2)
            ala=exp(-((abs(x)-11)/4.4)**2)*exp(-((z+66)/5.5)**2)
            curve=(rear-d)*.5-(rear+d)*.5*c
            y=curve-h*ridge-cheek*(1.5*ala+.65*arch*exp(-((abs(x)-5)/3)**2))
            # Shape the mentolabial fold with an oval pad under the lower lip.
            y+=cheek*(1.1*exp(-((z+123)/8)**2)-.32*exp(-((z+146)/11.5)**2))*exp(-(x/33)**2)
            if is_witch:
                y+=ridge*6.3*exp(-((z+62)/13)**2)+cheek*exp(-(x/54)**2)*19.4*exp(-((z+35)/11.4)**2)
                y-=cheek*exp(-(x/35)**2)*(7.05*exp(-((z+98)/8.5)**2)-.46*exp(-((z+137)/18)**2)+5.68*exp(-((z+109)/6.2)**2))
                y-=cheek*exp(-(x/34)**2)*(1.25*exp(-((z+118)/9.5)**2)+2.24*exp(-((z+140)/14)**2))
                y+=ridge*1.14*exp(-((z+104)/2.4)**2)
            else:
                y+=cheek*exp(-(x/50)**2)*2.8*exp(-((z+33)/16)**2)
                y-=ridge*(.48*exp(-((z+64)/12)**2)+6.55*exp(-((z+95.5)/8.5)**2)-3.95*exp(-((z+135)/14)**2)-.8*exp(-((z+108)/4.5)**2))
                y-=cheek*exp(-(x/26)**2)*(5.42*exp(-((z+110)/6.1)**2)+3.53*exp(-((z+126)/11.5)**2)+3.46*exp(-((z+138)/11.5)**2))
                y+=ridge*1.74*exp(-((z+95.2)/7.1)**2)
                y+=cheek*exp(-(x/37)**2)*1.71*exp(-((z+164)/10.5)**2)
            # Follow the small changes in height across the cupid's bow.
            iz=z+(.52*arch*exp(-((abs(x)-5)/4.3)**2)-.47*arch*exp(-(x/3)**2))*cheek
            if is_witch:iz+=3.25*ramp(-z,131,166)*(.35+.65*cheek)
            neutral=Vector((x,y,iz))
            gape=cheek*exp(-(x/14.6)**4)
            oral=exp(-((z+102.7)/2.8)**2)
            # The jaw turns around the head of the mandible, with a little
            # forward translation. The cheeks stretch less than the chin.
            sweep=(rot@(neutral-pivot)+pivot-neutral)*j*(.29+.71*cheek)
            sweep.y-=j*cheek*(3.2+2.9*exp(-((z+109)/10)**2))
            sweep.y+=4.5*oral*gape
            sweep.z+=gape*(1-j)*exp(-((z+100)/5)**2)*0.8
            # Press and seal are separate from articulation.
            ring=cheek*exp(-(x/22)**2)
            press=Vector((0,-2.2*exp(-((z+101)/11.4)**2),.95*(2*j-1)*exp(-((z+103)/9)**2)))*ring
            close=Vector((0,-2.1*oral-.8*arch-2.2*exp(-((z+104)/13.6)**2),.4*(2*j-1)*oral))*ring
            pts.append(neutral*.001);opening.append((neutral+sweep)*.001)
            pursing.append((neutral+press)*.001);seal.append((neutral+close)*.001)
    skin=bridge('Profile • lips, bridge and jaw',a.head,pts,n)
    skin.shape_key_add(name='Closed')
    def key(label,coords):
        k=skin.shape_key_add(name=label)
        for p,q in zip(k.data,coords):p.co=q
        return k
    a.open=key('Hinge • open',opening)
    a.pout=key('Lip press',pursing)
    if is_witch:a.seal=key('Seal • bite',seal)
    skin['profile_u']=n
