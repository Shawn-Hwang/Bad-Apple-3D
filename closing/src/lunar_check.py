"""Inspect extended shot handles and motion continuity on the actual 3D sets.
Invoke in Blender background mode from the project root. Review files only.
"""
import os,sys,hashlib
from pathlib import Path
sys.path[:0]=[os.path.abspath('src'),os.path.abspath('.tools/lib')]
from render import load_shot,shots
from PIL import Image,ImageDraw
import numpy as np
import json

def check():
    out=Path('review/lun5')
    out.mkdir(exist_ok=True,parents=True)
    takes=shots(['lunar'])
    first,last=takes[0],takes[-1]
    frames=list(range(2352,2358))+list(range(4195,4218))
    model=load_shot(first)
    contacts(model,out)
    records={}
    for f in frames:
        fr=model.frame(f)
        fr.save(out/f'handle_{f:04d}.png')
        data=np.asarray(fr)
        edge=np.zeros_like(data);edge[:,256:]=255
        stat=int(np.count_nonzero(data!=edge))
        records[f]=dict(sha256=hashlib.sha256(fr.tobytes()).hexdigest(),different_from_equal_split=stat)
    for f in range(2352,2357):print('Crescent nonmatching pixels',f,records[f]['different_from_equal_split'])
    # A scene loaded from the adjoining chapter is optional.
    for chapter,ids,gate in [('scarlet',range(2352,2356),-1),('autumn',range(4195,4218),0)]:
        if not Path('project',chapter+'.json').is_file():continue
        d=shots([chapter])[gate]
        model=load_shot(d)
        for f in ids:
            fr=model.frame(f)
            ref=Image.open(out/f'handle_{f:04d}.png')
            err=np.abs(np.asarray(fr,dtype='i2')-np.asarray(ref,dtype='i2'))
            records[f]['adjoining_pixel_differences']=int(np.count_nonzero(err))
            records[f]['adjoining_peak_difference']=int(err.max())
            print(chapter,f,records[f]['adjoining_pixel_differences'],int(err.max()))
    (out/'handles.json').write_text(json.dumps(records,indent=2))

def contacts(model,out):
    """Local-space contact checks for the editable objects. These only
    measure our own geometry and never alter a key, material or frame."""
    from mathutils import Vector
    from math import hypot,cos,sin
    s=model.s
    def select(prefix,pool):
        return next(o for o in pool if o.name.startswith(prefix))
    def find(prefix):return select(prefix,s.objects)
    def wrist(root,side):
        return select('Wrist.'+('L' if side==1 else 'R'),root.children_recursive)
    def span(t0,t1):
        for k in range(2*round(t0*30),2*round(t1*30)+1):
            f=1+k*.5
            s.frame_set(int(f),subframe=f%1)
            yield f,k/60
    report={}
    def add(check,f,value):
        report.setdefault(check,[]).append((f,round(1000*value,3)))
    hands=[[wrist(find(root),side) for side in (-1,1)] for root in ('Keine','Hakutaku')]
    for f,t in span(95.58,96.28):
        for pair in (-1,1):
            p,q=[hands[k][int(pair*(1-2*k)>0)].matrix_world@Vector((0,0,-.052)) for k in (0,1)]
            add('palm centre separation '+str(pair),f,(p-q).length)
    a=find('Attendant • Kanako')
    b=select('Broom',a.children_recursive)
    grips=[(i,wrist(a,i)) for i in (-1,1)]
    tuft=select('Flexible binding',b.children)
    tips=[r.matrix_basis@v.co for r in tuft.children if r.name.startswith('Bristle') for v in r.data.vertices[5:]]
    from mathutils.bvhtree import BVHTree
    pleats=select('Dress • pleats',a.children_recursive)
    skirt=BVHTree.FromPolygons([v.co for v in pleats.data.vertices],[p.vertices[:] for p in pleats.data.polygons])
    bamboo=select('Bamboo',b.children)
    checks=[bamboo,select('Broom head',tuft.children)]
    def collisions(o):
        basis=pleats.matrix_world.inverted()@o.matrix_world
        obj=BVHTree.FromPolygons([basis@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
        return len(obj.overlap(skirt))
    for f,t in span(127.5,131.6):
        hit=sum(collisions(o) for o in checks)
        report.setdefault('broom and dress triangle crossings',[]).append((f,hit))
        for i,w in grips:
            if t>130.32 and i>0:continue
            p=b.matrix_world.inverted()@w.matrix_world@Vector((-.04*i,0,-.088))
            add('bamboo axis miss '+str(i),f,hypot(p.x,p.y))
        m=a.matrix_world.inverted()@tuft.matrix_world
        add('lowest bristle',f,min((m@v).z for v in tips))
    a=find('Lunasa')
    bow=select('Bow',a.children_recursive)
    violin=select('Violin',a.children_recursive)
    w=wrist(a,-1);v=wrist(a,1)
    for f,t in span(111,117.86):
        p=bow.matrix_world.inverted()@w.matrix_world.translation
        d=violin.matrix_world.inverted()@v.matrix_world.translation
        add('bow grip target miss',f,(p-Vector((-.023,-.026,-.035))).length)
        add('violin grip target miss',f,(d-Vector((.363+.039*sin(7*t),-.049,-.081))).length)
    # The front rim of the boot, expressed in the unscaled actor space.
    for actor,t0,t1 in [('Eiki',78.81,83.37),('Kaguya',104.96,109.124),('Attendant • Kanako',133.55,139.14)]:
        root=find(actor)
        boots=[o for o in root.children_recursive if o.name.startswith('Boot')]
        toes=[min((v.co.copy() for v in o.data.vertices),key=lambda p:p.z+.01*p.y) for o in boots]
        base=None
        for f,t in span(t0,t1):
            inv=root.matrix_world.inverted()
            pos=[inv@o.matrix_world@p for o,p in zip(boots,toes)]
            if base is None:base=pos
            add('toe drift '+actor,f,max((p-q).length for p,q in zip(base,pos)))
    for name,r in report.items():
        vals=np.array([v for _,v in r]);peak=abs(vals).argmax()
        print(name,'min, median, max', '[counts]' if 'crossings' in name else '[mm]',*[round(float(x),3) for x in [vals.min(),np.median(vals),vals.max()]],'peak at',r[peak][0])
    (out/'contacts.json').write_text(json.dumps(report,indent=1))

if __name__=='__main__':check()
