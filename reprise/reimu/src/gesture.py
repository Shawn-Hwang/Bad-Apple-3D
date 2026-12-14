"""Shared pointing gesture, elbow arc, bat-wing reveal and teacup contact."""
from stage import *
from overlap import follow_through
def hand_details(a,i):
    # Divide each existing closed digit into three articulated sections by
    # bending the distal rings. Preserve the artist's proximal rotations.
    pads=[]
    # The heel lies just under the lower forearm, even at full flexion.
    # Both adjacent performers use this same articulated hand in close-up.
    grip=a.hand[i]
    ball('Thenar',grip,(-.005*i,-.023,-.041),(.025,.024,.044),n=28)
    ball('Heel',grip,(0,.009,-.022),(.028,.031,.047),n=28)
    ball('Carpus',a.elbow[i],(0,0,-.295),(.031,.035,.041),n=28)
    for o in grip.children:
        if o.name.startswith('Palm'):
            for v in o.data.vertices:
                v.co.y*=1.04

    for j,bone in enumerate(a.finger[i]):
        o=next(p for p in bone.children if p.name.startswith('Digit'))
        reach=max(-v.co.z for v in o.data.vertices)
        # Rebuild rounded distal pads as part of each closed skin. Keep
        # the same vertices throughout the change from pointing to cupping.
        profile=[(1,.043),(.995,.29),(.981,.53),(.948,.69),(.90,.765),
                 (.74,.83),(.68,.86),(.59,.884),(.49,.92),(.39,.97),
                 (.27,.996),(.12,1.),(.02,.983),(-.06,.933)]
        rad=.0147 if not j else .0122
        rings=[(-reach*u,w*rad,.945*w*rad,-i*.0088*max(0,u)**2,
                -.0023*max(0,u)**4) for u,w in profile]
        shaft=lathe('Digit • tapered pad',bone,rings,n=16)
        bpy.data.objects.remove(o,do_unlink=True)
        o=shaft
        o.shape_key_add(name='Open')
        rolled=o.shape_key_add(name='Distal flexion')
        for v in rolled.data:
            p=v.co.copy()
            for length,angle in ((.70,36),(.39,62)):
                base=Vector((0,0,-length*reach))
                if p.z<base.z:p=Matrix.Rotation(i*radians(angle),3,'Y')@(p-base)+base
            v.co=p
        pads.append(rolled)
        if j:
            ball('Knuckle pad',bone,(0,0,-.006),(.0134,.0134,.014),n=20)
        if j==0:
            ball('Thumb • root',bone,(0,.004,-.007),(.021,.019,.034),n=20)
    return pads
