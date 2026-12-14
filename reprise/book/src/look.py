from stage import *
from cast import actor
def build():
 shot(0,1,'Wardrobe',1)
 for i,n in enumerate(('Reimu','Marisa','Patchouli','Youmu')):
    a=actor(n);key(a.root,0,p=(i*1.21-1.81,0,0),r=(0,0,i*-45))
    key(a.arm[-1],0,r=(-31,20,0));key(a.elbow[-1],0,r=(-99,0,0))
    key(a.arm[1],0,r=(0,-19,0))
 cam(0,0,1.22,3.64)
