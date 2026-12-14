"""A turning core grows into the magician's dress. All coordinates are local 3D.
The same rig is generated on both sides of the chapter break. The skin is one
closed mesh from stem to rim. A weighted bend follows the emerging torso."""
from stage import *
from cast import actor
def T(f):return (f-1)/30
def k(o,f,p=None,r=None,s=None,lin=False):return key(o,T(f),p,r,s,lin)
