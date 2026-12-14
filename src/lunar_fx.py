"""Native-resolution light for the luminous moons and both moving palms.

The coordinate system uses a virtual 512 by 384 gate, independent of image
size. Each actual output sample is evaluated in that gate, including noise,
the antialiased edge of the halo and the distance from each animated palm.
Only a 3D frame, the scene's projected locators and the noise seed are read.
"""
import json
from pathlib import Path
from functools import lru_cache
import numpy as np

@lru_cache(4)
def axes(w,h):
    # Use pixel centres so that an odd scale factor samples the exact
    # original positions on the middle sample of every block.
    return ((np.arange(w,dtype='f')+.5)*(512./w))[None,:], ((np.arange(h,dtype='f')+.5)*(384./h))[:,None]

@lru_cache(1)
def texture():
    return np.random.default_rng(807).uniform(-1,1,(256,256)).astype('f')

@lru_cache(2)
def tracks(name):
    path=Path(__file__).resolve().parents[1]/'project'/f'lunar_{name}.json'
    data=json.loads(path.read_text())
    points=sorted((float(k),v) for k,v in data.items())
    return np.array([k for k,_ in points]),np.array([v for _,v in points])

def locate(name,t):
    # Preserve native Blender half-frame projection samples. Interpolate
    # between them for a fractional shutter or a different output rate.
    ids,values=tracks(name)
    f=1+30.*t
    k=min(len(ids)-1,max(1,int(np.searchsorted(ids,f))))
    u=min(1.,max(0.,(f-ids[k-1])/(ids[k]-ids[k-1])))
    return (1-u)*values[k-1]+u*values[k]

def ramp(t,a,b):
    u=min(max((t-a)/(b-a),0.),1.)
    return u*u*(3-2*u)

def sample(x,y):
    noise=texture()
    a,b=np.floor(x).astype('i'),np.floor(y).astype('i')
    u,v=x-a.astype('f'),y-b.astype('f')
    x0,x1=a&255,(a+1)&255
    y0,y1=b&255,(b+1)&255
    return (noise[y0,x0]*(1-u)+noise[y0,x1]*u)*(1-v)+(noise[y1,x0]*(1-u)+noise[y1,x1]*u)*v

def fire(img,t,center,radius,phase):
    h,w=img.shape
    if radius < .21*512/w:return
    x,y=axes(w,h)
    cx,cy=center
    y0=max(int((cy-6*radius)*h/384),0)
    y1=min(int((cy+.62*radius)*h/384)+1,h)
    x0=max(int((cx-2.1*radius)*w/512),0)
    x1=min(int((cx+2.1*radius)*w/512)+1,w)
    if y0>=y1 or x0>=x1:return
    nt=phase+t*3.27
    # Split the largest tongues into strips to keep the rasterizer's
    # working set bounded even when both flames cover the sensor.
    raw=(x[:,x0:x1]-float(cx))/float(radius)
    raw=raw.astype('f',copy=False)
    edge=2.1-np.abs(raw)
    strength=.39*(1.-.61*ramp(t,91.27,92.29)+.06*ramp(t,92.41,93.01))
    for start in range(y0,y1,144):
        stop=min(start+144,y1)
        v=(float(cy)-y[start:stop])/float(radius)
        u=raw+.14*sample(raw+phase+nt*.42,v-nt)*v
        d=(u*1.12)**2+((v-1.22)*.57)**2
        turb=sample(u*2+nt*.19,v*1.2-nt*1.3)
        turb+=.58*sample(u*4-nt*.51,v*2.1-nt*2.86)
        turb+=.32*sample(u*11+nt*.35,v*5-nt*6.5)
        # Hot core, pale rim, weakening wisps on the opposite side.
        energy=1.12-d*.77+turb*(1.+.359*v)*strength
        base=1.13-u*u-(np.minimum(v-.74,0)*1.52)**2
        energy=np.maximum(energy,base*np.clip(2.08-1.38*v,0,1))
        lower=v+.059-.311*u*u+turb*.18
        opacity=np.clip(energy*1.48,0,1)*np.clip(lower*(3.3-1.7*ramp(t,90,91)),0,1)
        opacity*=np.clip(edge*2.31,0,1)
        halo=np.exp(-d*.84)*.34*np.clip((lower+.60)*1.55,0,1)*np.clip(edge*1.3,0,1)
        target=img[start:stop,x0:x1]
        np.maximum(target,(opacity+(1-opacity)*halo)*255,out=target)

def composite(t,img):
    if 87.45<=t<94.65:
        white=255*ramp(t,91.26,91.83)*(1-ramp(t,92.57,92.99))
        if white>=255:return np.full_like(img,255)
        out=img.astype('f')
        if t<91.6:palms=locate('palms',t)
        for i,side in enumerate((-1,1)):
            ignition=(87.48,89.35)[i]
            if t<ignition:continue
            if t<91.6:
                cx,cy,rad=palms[i]
                radius=rad*(.21*ramp(t,ignition,ignition+.15)+.79*ramp(t,ignition+.08,ignition+.49))
                radius*=1+1.1*ramp(t,90.24,90.96)+2.9*ramp(t,90.87,91.58)
                cy+=max(0,radius-rad)*1.06
                cx+=(256+side*155-cx)*ramp(t,91.,91.6)
            else:
                q=ramp(t,92.44,93.16) if i==0 else ramp(t,94.07,94.62)
                radius=312*(1-q*.56)
                cx=256+side*(181-19*ramp(t,92.41,92.81)+427*q)
                cy=632-141*q
            fire(out,t,(cx,cy),radius,i*144)
        return np.maximum(out,white).astype('uint8')
    if 98.315<=t<110.8:
        h,w=img.shape
        x,y=axes(w,h)
        # The winding skirt's radius and the approaching globe share one
        # halo. Change bases continuously as the sphere finishes inflating.
        cx,cy,r=256.,192.,210.
        if t>=98.6:
            weight=ramp(t,98.6,98.67)
            u,v,z=locate('moon',t)
            cx+=weight*(u-cx)
            cy+=weight*(v-cy)
            r+=weight*(z-r)
        d=np.maximum(0,np.sqrt((x-float(cx))**2+(y-float(cy))**2)-float(r))
        glow=np.exp(-d/99)*46+np.exp(-d/17)*112+np.exp(-d/3)*93
        # Soft scatter from the bright rim as the camera follows the hand.
        fill=ramp(t,109.05,109.86)*(1-ramp(t,110.38,110.8))
        if fill:
            glow+=fill*(np.exp(-d/188)*78+np.exp(-d/42)*48)
        return np.maximum(img,np.minimum(255,glow)*ramp(t,98.315,98.635)).astype('uint8')
    return img
