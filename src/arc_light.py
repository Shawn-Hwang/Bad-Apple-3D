"""Glow only from the animated mesh of the white arc.
Make a second material-ID pass through the native 3D rasterizer.
This function runs before the dark/light switch in Model.frame.
"""
import numpy as np
from PIL import Image, ImageFilter

def halo(m, raw, amount=1.0, negative=False):
    if amount<=0:return raw
    saved=m.count[:,2].copy()
    try:
        m.count[:,2]=[255 if o.name.startswith('Light arc') else 0 for o in m.obs]
        matte=Image.fromarray(m.draw())
    finally:
        m.count[:,2]=saved
    glow=np.zeros_like(raw,dtype=np.float32)
    for sigma,energy in ((3.62,.773),(7.92,.646),(16.6,.083)):
        bloom=matte.filter(ImageFilter.GaussianBlur(sigma*m.w/512))
        glow+=np.asarray(bloom,dtype=np.float32)*(energy*amount/255.)
    val=raw.astype(np.float32)
    val+=(-val if negative else (255-val))*glow
    return np.clip(val+.5,0,255).astype('uint8')
