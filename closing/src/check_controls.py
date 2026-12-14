"""Measurements from the saved, editable closing scene, in authoring units.

Run with:  PROBE=src/check_controls.py ./study.sh disk verify 320
This samples saved transforms only and never writes a .blend. Positions
follow the currently evaluated, moving scene. Results are in Blender units.
Palm-to-pole results use the centreline of the authored curved grip.
"""
from math import cos, sin, pi, exp
from mathutils import Vector
from statistics import median
import bpy
obs=bpy.context.scene.objects
def center(o,x=0,y=0,z=0):return o.matrix_world@Vector((x,y,z))
def extent(label,array):
    d,f=max(array)
    print('%-38s median %.7f    max %.7f    at F%g'%(label,median(r[0] for r in array),d,f))
def pick(actor,name):return next(o for o in obs[actor+' • Root'].children_recursive if o.name.startswith(name))
def sample_set(start,end):
    for i in range(2*start,2*end+1):
        f=i/2
        model.clock(f)
        yield f
def report():
    assert bpy.context.scene.get('closing_fit') and obs['Fold'].get('hem_fold_v6')
    print('Clearance shapes',sum(k.name.startswith('Clearance • ') for o in obs
          if o.type=='MESH' and o.data.shape_keys for k in o.data.shape_keys.key_blocks))
    from check_lastdrop import check
    check(model)
    palm=[pick('Alice','Wrist.'+side) for side in ('R','L')]
    doll=obs['Shanghai • Nitori • Root']
    holds=[[],[]]
    for f in sample_set(5090,5202):
        for j,i in enumerate((-1,1)):
            diff=center(palm[j],0,0,-.09)-center(doll,-.163*i,.015,.99)
            holds[j].append((diff.length,f))
    for j in (0,1):extent('Alice palm to doll, '+'RL'[j],holds[j])
    para=obs['Parasol hinge']
    first=None
    poses=[]
    for f in sample_set(5612,5648):
        pos=(center(para),center(para,0,0,1))
        if first is None:first=pos
        poses.append((max((p-q).length for p,q in zip(first,pos)),f))
    extent('Parasol pivot and axis drift',poses)
    palms=[pick('Elly','Wrist.'+side) for side in ('R','L')]
    arc=obs['Long arc']
    grips=[[],[]]
    for f in sample_set(5671,5847):
        M=arc.matrix_world.inverted()
        for j,hand in enumerate(palms):
            x=M@center(hand,0,0,-.087)
            u=(x.x+1.322)/2.183
            desired=Vector((x.x,.016*cos(pi*u),.132*sin(pi*u)-.197*u-.782*u**4+.19*u**10-.037*exp(-((u-.161)/.068)**2)))
            grips[j].append(((x-desired).length,f))
    for j in (0,1):extent('Elly palm to grip axis, '+'RL'[j],grips[j])
report()
