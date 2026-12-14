"""Verify both frame sets plus selected re-renders from one file per shared stage."""
from pathlib import Path
import argparse, os, sys, importlib
sys.path.insert(0,os.path.abspath('src'))
from render import load_shot, shots, Image, np

# Use explicit ranges, independent of the manifests and the output folders.
HD=[(3481,5080),(7187,8400)]
LAB=[(3511,3684),(3937,4134),(4405,4608),(4705,4824),(7393,7584),(7975,8112)]
SAMPLES={
    1741:[3481,3498,3541,3627,3663,3675,3768,3832,3858,3963,3984,4042,4055,4133,4251,4442,4507,4633,4710],
    2356:[4711,4760,4798,4887,4960,5003,5079,5080],
    3594:[7187,7208,7284,7382,7451,7483,7496,7504,7505,7506,7529,7540,7546,7556,7614,7651,7776,7921,7947,8004,8035,8063,8101,8125,8171,8270,8372,8400]
}

def path(d,group='hd'):
    return Path('.cache')/group/f'{d:05d}.png'

def files(group,sections,size):
    total=0
    for low,high in sections:
        for d in range(low,high+1):
            with Image.open(path(d,group)) as image:
                if image.size!=size or image.format!='PNG':
                    raise RuntimeError(f'{group} {d}: {image.size} {image.format}')
                image.verify()
            total+=1
    print(group,total,'PNG signatures, checksums and dimensions correct',flush=True)

def skirts():
    """Check the two overlapping free hems on the boat in local 3D.
    Ignore the belt and end caps. Verify the trim seam separately."""
    import bpy
    from mathutils.bvhtree import BVHTree
    setup=next(i for i in shots(['scarlet']) if i['start']==1741)
    model=load_shot(setup,1,160,120)
    actor=model.s.objects['Komachi • Root']
    def child(name):
        return next(o for o in actor.children_recursive if o.name.startswith(name))
    g,s,p=child('Gust • overskirt'),child('Dress • pleats'),child('Petticoat')
    if not (g.parent==s.parent==p.parent):raise ValueError('Skirt pivots differ')
    def loops(ob,dg,n):
        m=ob.evaluated_get(dg)
        transform=m.matrix_local
        xyz=[transform@v.co for v in m.data.vertices]
        faces=[f.vertices[:] for f in m.data.polygons[:3*n]]
        return xyz,BVHTree.FromPolygons(xyz,faces)
    bad=[]
    gap=0
    for d in range(4251,4711):
        model.clock((d+1)/2)
        dg=bpy.context.evaluated_depsgraph_get()
        _,outer=loops(g,dg,184)
        hem,inner=loops(s,dg,168)
        trim=p.evaluated_get(dg)
        transform=trim.matrix_local
        gap=max(gap,max((hem[j]-transform@v.co).length for j,v in enumerate(trim.data.vertices[:168])))
        if outer.overlap(inner):bad.append(d)
    if bad or gap>1e-5:raise RuntimeError(f'Free hem intersections at {bad}. Trim seam error {gap}')
    print(f'Boat: all 460 poses clear at the two lower hems. Max trim seam error {gap:.6g} m',flush=True)

def airborne():
    """Verify the exposed parts of the airborne gesture on both sides.
    Compare the faces of the outer shell, excluding non-fabric end caps."""
    import bpy
    from mathutils.bvhtree import BVHTree
    setup=next(i for i in shots(['lunar']) if i['start']==3594)
    model=load_shot(setup,1,160,120)
    from math import atan2,degrees
    from mathutils import Vector
    actor=model.s.objects['Wind • Root']
    def part(title):
        return next(o for o in actor.children_recursive if o.name.startswith(title))
    dress,body,head=[part(n) for n in ('Balloon','Bodice','Face')]
    elbows=[part('Elbow.'+side) for side in 'RL']
    arms=[o for e in elbows for o in e.children_recursive
        if o.type=='MESH' and o.name.startswith(('Digit','Hand','Silk','Forearm','Carpus','Metacarpal'))]
    legs=[o for o in actor.children_recursive
        if o.type=='MESH' and o.name.startswith(('Thigh','Patella','Calf','Boot'))]
    if len(legs)!=8 or len(arms)<10:raise RuntimeError('Check joint names')
    def shell(o,dg):
        m=o.evaluated_get(dg)
        transform=m.matrix_world
        xyz=[transform@v.co for v in m.data.vertices]
        faces=[f.vertices[:] for f in m.data.polygons if len(f.vertices)==4]
        return BVHTree.FromPolygons(xyz,faces)
    palm=part('Stroke • palm centre')
    if not palm.parent.name.startswith('Wrist.R'):raise RuntimeError('Wrong palm parent')
    right=part('Shoulder.R')
    left=part('Shoulder.L')
    spine=part('Spine.')
    trace=model.s.objects['Stroke • illuminated trace']
    release=model.s.objects['Stroke • released light']
    fur=[o for o in actor.children_recursive if o.name.startswith('Plume •')]
    pins=[o for o in actor.children_recursive if o.name.startswith(
        ('Silk • pin','Silk • blossom','Airstream • silk'))]
    waves=[model.s.objects['Light wave • '+s] for s in ('diagonal','afterflight')]
    if len(fur)<3 or len(pins)!=3:raise RuntimeError('Check accessory names')
    bad=[]
    hits=[]
    yaw=[]
    running={}
    for d in range(7493,7590):
        model.clock((d+1)/2)
        dg=bpy.context.evaluated_depsgraph_get()
        targets=[(o,shell(o,dg)) for o in (dress,body,head)]
        forearms=[(o,shell(o,dg)) for o in arms]
        for o,bvh in forearms+[(o,shell(o,dg)) for o in legs]:
            for item,other in targets[:1] if o in legs else targets:
                if other.overlap(bvh):bad.append((d,o.name,item.name))
        # Ribbons, hair pins, tail and the visible band of light. The
        # belt and the base of the tail are designed to overlap.
        for o in pins+fur+waves:
            bvh=shell(o,dg)
            test=targets if o in waves else forearms
            if o in fur and not o.name.startswith('Plume • root'):test=forearms+targets
            for item,other in test:
                if other.overlap(bvh):bad.append((d,o.name,item.name))
        if not 7529<=d<=7549:continue
        S=actor.parent.matrix_world.inverted()
        def stagepos(o):return S@o.matrix_world.translation
        across=stagepos(left)-stagepos(right)
        if 7531<=d<=7541:yaw.append(abs(degrees(atan2(across.y,across.x))))
        p=stagepos(palm)
        running[d]=(p,stagepos(part('Head.')),degrees(spine.rotation_euler.x))
        if 7534<=d<=7544:
            tip=S@trace.matrix_world@Vector((0,0,-1))
            out=stagepos(release)
            axis=abs(p.x+.227*(p.z-1.306))
            hits.append(max(axis,(tip-p).length,(out-p).length))
    if max(hits)>.0001 or max(yaw)>12:raise RuntimeError((hits,yaw))
    start,high,_=running[7533]
    finish,low,bend=running[7549]
    if start.z-high.z<.33 or not low.y<high.y-.48 or bend<49:
        raise RuntimeError('Check front lift or waist flexion')
    if not all(running[d][0].z>running[d+1][0].z for d in range(7535,7544)):
        raise RuntimeError('Palm reversed during downward acceleration')
    print(f'Flight: max shoulder yaw during drive {max(yaw):.2f} deg, '
          f'bow {bend:.2f} deg, head advance {high.y-low.y:.4f} m, '
          f'palm advance {start.y-running[7539][0].y:.4f} m, '
          f'light alignment error {max(hits)*1000:.5f} mm',flush=True)
    if bad:raise RuntimeError(f'Airborne intersections at {bad[:12]}')
    print('Airborne: clear for 97 poses, legs vs. overskirt and forearms vs. costume, face, trailing plume and accessories',flush=True)

def rerender(stages):
    setup={i['start']:i for i in shots(['scarlet','lunar'])}
    for first in stages:
        m=load_shot(setup[first],2,1440,1080)
        windows=getattr(importlib.import_module(m.s['chapter']),'motion',[])
        failures=[]
        for d in SAMPLES[first]:
            f=(d+1)/2
            shutter=max([v for l,r,v in windows if l<=(f-1)/30<=r]+[0])
            a=m.frame(f,0,shutter,True)
            with Image.open(path(d)) as b:
                if not np.array_equal(np.asarray(a),np.asarray(b)):failures.append(d)
        if failures:raise RuntimeError(f'From shared stage {first}, image differences at {failures}')
        print(f'From {first}: {len(SAMPLES[first])} matching shared-stage and individual-shot frames',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',nargs='*',type=int,choices=tuple(SAMPLES),default=list(SAMPLES))
    parser.add_argument('--samples-only',action='store_true')
    parser.add_argument('--cloth',action='store_true')
    parser.add_argument('--cloth-only',action='store_true')
    parser.add_argument('--flight',action='store_true',help='Inspect the airborne arc and hand alignment only')
    parser.add_argument('--from-d',type=int,default=0)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if args.flight:airborne()
    elif args.cloth_only:
        skirts()
        airborne()
    else:
        for key in SAMPLES:SAMPLES[key]=[d for d in SAMPLES[key] if d>=args.from_d]
        if not args.samples_only:
            files('hd',HD,(1440,1080))
            files('lab',LAB,(1440,540))
        if args.cloth:
            skirts()
            airborne()
        rerender(args.stage)
