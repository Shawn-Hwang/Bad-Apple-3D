"""Read the saved studio. Check selected animated mesh pairs in 3D,
measure the pirouette, and project the turn from three separate directions.
No image or reference input."""
import os,sys,math
from pathlib import Path
sys.path.insert(0,os.path.abspath('src'))
from render import bpy,shots,Model,Image,ImageDraw
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from angles import color,world,local

def sample(first,last,step=.5):
    return [first+i*step for i in range(1+round((last-first)/step))]

def clock(f):
    s.frame_set(int(f),subframe=f%1)

def pick(root,names):
    # Exact base name, so "Face" never selects "Facets".
    names=(names,) if isinstance(names,str) else names
    return [ob for ob in root.children_recursive if ob.type=='MESH'
        and ob.name.split('.')[0] in names]

def tree(o,dg):
    ev=o.evaluated_get(dg)
    w=ev.matrix_world
    points=[w@v.co for v in ev.data.vertices]
    return BVHTree.FromPolygons(points,[p.vertices[:] for p in ev.data.polygons])

def clearance(title,a,b,frames):
    assert a and b and not set(a).intersection(b)
    hits=[]
    for f in frames:
        clock(f)
        dg=bpy.context.evaluated_depsgraph_get()
        curves={ob:tree(ob,dg) for ob in a+b}
        for p in a:
            for q in b:
                n=len(curves[p].overlap(curves[q]))
                if n:hits.append((f,p.name,q.name,n))
    msg=(f'{title}  F{frames[0]:g}–F{frames[-1]:g}  '
         f'{len(a)} × {len(b)} meshes  {len(frames)} poses  '
         f'{len(hits)} overlapping mesh pairs (sum over poses)')
    report.append(msg)
    report.extend('   '+'   '.join(map(str,a)) for a in hits)
    return len(hits)

def joint(root,prefix):
    return next(o for o in root.children_recursive if o.name.startswith(prefix))

def swing(root):
    rig=[joint(root,n) for n in ('Spine','Shoulder.L','Wrist.L','Shoulder.R','Wrist.R')]
    rows=[]
    for f in sample(1324,1364):
        clock(f)
        m=rig[0].matrix_world.inverted()
        x,u,y,v=[(m@q.matrix_world).translation for q in rig[1:]]
        l=u-x
        r=v-y
        rows.append((math.degrees(l.angle(r)),l.y,r.y))
    values=list(zip(*rows))
    report.append('Pirouette F1324–1364   81 poses')
    report.append('  3D angle between shoulder-to-wrist vectors  %.3f–%.3f degrees' % (min(values[0]),max(values[0])))
    report.append('  Backward displacement of wrists in torso space  %.4f–%.4f' % (min(values[1]+values[2]),max(values[1]+values[2])))
    assert min(values[1]+values[2])>0

def mobile_contacts(title,groups,frames):
    # Test each pair of moving stones or digits, never a finger against
    # its own intentional palm attachment. Compare evaluated shape keys.
    from itertools import combinations
    hits=[]
    for f in frames:
        clock(f)
        dg=bpy.context.evaluated_depsgraph_get()
        for objects in groups:
            assert objects
            bounds={o:tree(o,dg) for o in objects}
            for x,y in combinations(objects,2):
                polygons=bounds[x].overlap(bounds[y])
                if polygons:hits.append((f,x.parent.name,y.parent.name,len(polygons)))
    report.append(f'{title}  F{frames[0]:g}–F{frames[-1]:g}  '
        f'{len(frames)} poses  {len(hits)} overlapping mesh pairs (sum over poses)')
    report.extend('   '+'   '.join(map(str,row)) for row in hits)

def wrist_sheet(fla):
    hand=joint(fla,'Wrist.R')
    visible=set(hand.children_recursive)
    visible.update(pick(hand.parent,('Wrist','Forearm','Carpus')))
    for o in s.objects:
        if o.type=='MESH':o.hide_render=o not in visible
    m=Model(640,480,3)
    for i,o in enumerate(m.obs):m.count[i,2]=color(o)
    board=Image.new('RGB',(4*422,3*320),'#142332')
    for j,f in enumerate((1683,1687,1697)):
        m.clock(f)
        p=hand.matrix_world@Vector((0,0,-.092))
        for k,y in enumerate([(0,0),(79,25),(-98,36),(177,22)]):
            img=world(m,p,y+(.344,))
            board.paste(img.resize((420,315),Image.Resampling.LANCZOS),(k*422,j*320))
    board.save('review/Wrist.jpg',quality=95)

def turn_sheet(root,leader):
    targets=set(root.children_recursive)|{leader}
    for obj in s.objects:
        if obj.type=='MESH':obj.hide_render=obj not in targets
    model=Model(768,576,2)
    for i,o in enumerate(model.obs):model.count[i,2]=color(o)
    board=Image.new('RGB',(1240,5*298),'#121d30')
    for j,f in enumerate(range(1582,1587)):
        model.clock(f)
        front=world(model,Vector((-4,0,1.525)),(0,0,1.824))
        back=local(model,root,(145,13,2.56,0,.14,1.482))
        top=local(model,root,(190,72,2.63,0,.1,1.525))
        for i,q in enumerate([front,back,top]):
            board.paste(q.resize((392,294),Image.Resampling.LANCZOS),(44+i*398,j*298))
        ImageDraw.Draw(board).text((3,144+j*298),str(f),fill='#ffffff')
    board.save('review/Turn.jpg',quality=95)

def main():
    global s,report
    report=[]
    first=shots(['scarlet'])[0]['file']
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('project/'+first),load_ui=False)
    s=bpy.context.scene
    rem=s.objects['Remilia • Root']
    sak=s.objects['Sakuya • Root']
    fla=s.objects['Flandre • Root']
    lead=s.objects['Starlight • bending spar']
    arm=('Forearm','Palm','Elbow')
    swing(sak)
    clearance('Bat wing vs arms',pick(rem,'Velvet • scalloped sail'),
        pick(rem,arm+('Upper arm','Digit • tapered pad')),sample(1091,1109,1))
    clearance('Sleeve dancer vs torso and skirt',pick(sak,arm),
        pick(sak,('Face','Bodice','Neck','Dress • pleats')),sample(1368,1480))
    clearance('Left forearm vs right forearm',pick(joint(sak,'Shoulder.L'),arm),
        pick(joint(sak,'Shoulder.R'),arm),sample(1391,1479))
    clearance('Side queue vs face and torso',pick(fla,('Silk lock','Silk lock • outer flick')),
        pick(fla,('Face','Bodice','Neck')),sample(1541,1603,1))
    mobile=pick(fla,('Arc','Facets','Clasp • glass'))+[lead]
    body=pick(fla,('Bodice','Mantle','Sleeve • gathered silk','Sleeve • flutter',
        'Face','Upper arm','Forearm','Dress • pleats','Neck','Deltoid','Wrist','Palm'))
    clearance('Outer crystal wings vs body',mobile,body,sample(1570,1600))
    clearance('Pendulum return vs figure',mobile,body+pick(fla,'Digit • tapered pad'),sample(1585,1610))
    clearance('Open arms vs pendants',mobile,body+pick(fla,'Digit • tapered pad'),sample(1680,1718))
    mobile_contacts('Swinging stones',[pick(fla,'Facets')],sample(1587,1610))
    mobile_contacts('Finger pads in each hand',[pick(joint(fla,'Wrist.'+side),'Digit • tapered pad')
        for side in ('R','L')],sample(1680,1718))
    Path('review').mkdir(exist_ok=True)
    Path('review/clearance.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report),flush=True)
    turn_sheet(fla,lead)
    wrist_sheet(fla)

if __name__=='__main__':main()
