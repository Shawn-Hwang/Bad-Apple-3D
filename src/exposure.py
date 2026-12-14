"""Discrete ink echoes from fully evaluated poses, independent of the playback clock."""
import importlib, importlib.util
from functools import lru_cache
from PIL import Image,ImageChops
import numpy as np

@lru_cache(None)
def department(family):
    module=family+'_fx'
    return importlib.import_module(module) if importlib.util.find_spec(module) else None

def engine(f):
    family=('apple' if 211<=f<367 or 445<=f<532 else
            'flights' if f<856 else 'scarlet' if 1091<=f<1741 else
            'middle' if 1741<=f<2541 or 3594<=f<4201 else
            'closing' if f>=4201 else 'reprise')
    return department(family)

def trace(f,exposure,fx):
    if hasattr(fx,'trail'):
        answer=fx.trail(f,exposure)
        if answer is not None:return answer
    if exposure<.10:return (0,)
    e=min(1.,exposure)
    if e<.25:return (.09+e*.19, .23)
    return (.065+.274*e, .275+.20*e, .105+.13*e)

def expose(m,f,fx):
    m.clock(f)
    raw=m.draw()
    if hasattr(fx,'layer'):raw=fx.layer(m,f,raw)
    return raw

def background(m):
    import bpy
    p=m.post.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return float(p['background']),float(p['split'])

def develop(m,f,shutter):
    # A solid leading silhouette and successively lighter, sharp, delayed exposures.
    # Never borrow poses across a reversal of the background or a cut.
    fx=engine(f)
    base=expose(m,f,fx)
    offsets=trace(f,shutter,fx)
    if len(offsets)<2 or offsets[0]==0:return base
    if 6272<=f<6286:
        # Two opposite silhouettes. Only the moving palmar edges leave
        # secondary exposures, never soften the still field or invert a hand.
        v=base.copy()
        for i,alpha in enumerate(offsets[1:],1):
            old=expose(m,f-i*offsets[0],fx)
            for mask,fg in [(np.s_[:m.h//2,:],False),(np.s_[m.h//2:,:],True)]:
                a=old[mask]
                if fg:
                    lut=np.rint(np.arange(256)*alpha).astype(np.uint8)
                    np.maximum(v[mask],lut[a],out=v[mask])
                else:
                    lut=np.rint(255-(255-np.arange(256))*alpha).astype(np.uint8)
                    np.minimum(v[mask],lut[a],out=v[mask])
        m.clock(f)
        return v
    bg,split=background(m)
    if .09<bg<.91:return base
    bright=bg<.5
    if hasattr(fx,'polarity'):bright=fx.polarity(f,bright)
    origin=next((n for n in (6106,4201,3594,3325,2960,2541,2356,1741,1091,856,802,532,445,367,211,1) if f>=n),1)
    for i,alpha in enumerate(offsets[1:],1):
        s=f-i*offsets[0]
        if s<origin:break
        if alpha<.001:continue
        under=expose(m,s,fx)
        old,border=background(m)
        if abs(bg-old)>.035 or abs(border-split)>.15:break
        if bright:
            lut=np.rint(np.arange(256)*alpha).astype(np.uint8)
            np.maximum(base,lut[under],out=base)
        else:
            lut=np.rint(255-(255-np.arange(256))*alpha).astype(np.uint8)
            np.minimum(base,lut[under],out=base)
    m.clock(f)
    return base

def defocus(f,blur):
    fx=engine(f)
    if hasattr(fx,'defocus'):return fx.defocus(f,blur)
    if 5580<=f<5656:return 0.
    # Preserve photographic focus pulls, openings and true washes to white.
    if blur>=9:return blur
    return min(blur,.34)+max(0,blur-1)*.13
