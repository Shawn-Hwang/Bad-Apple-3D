"""Audition a body-relative orbit and measure the physical grip in millimetres."""
import sys,os
sys.path.insert(0,os.path.abspath('src'))
from proof import *
import json
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
s0=Path('../../v5/project' if tag=='base' else 'project')/'0856_scarlet_Grimoire.blend'
bpy.ops.wm.open_mainfile(filepath=str(s0.resolve()),load_ui=False)
s=bpy.context.scene
root=s.objects['Patchouli • Root']
book=s.objects['Grimoire • clasp']
torso=next(o for o in root.children_recursive if o.name.startswith('Spine'))
arm=next(o for o in root.children_recursive if o.name.startswith('Shoulder.L'))
for o in s.objects:
    if o not in root.children_recursive and o.type=='MESH':o.hide_render=True
def review():
    m=Model(456,342,2)
    page=Image.new('RGB',(3*462,3*352),'#1b2535')
    for i,(f,yaw,pitch,ctr,span) in enumerate([(875,52,13,(.04,0,.32),1.53),(900,90,0,(.04,0,.37),1.78),(942,143,8,(.04,0,.37),1.61),(890,24,22,(.18,0,.326),.906),(896,110,16,(.167,0,.30),.901),(951,58,-8,(.195,0,.25),1.04),(951,49,12,(.227,-.162,.403),.405),(959,96,-16,(.235,-.148,.397),.413),(953,111,68,(.24,-.066,.29),.70)]):
        m.clock(f)
        m.local=torso.matrix_world.inverted()
        im=camera_panel(m,ctr,yaw,pitch,span)
        page.paste(im,((i%3)*462,(i//3)*352))
    page.save('review/'+tag+'angle0.jpg',quality=96)
def points(o,dg):
    e=o.evaluated_get(dg)
    data=e.data
    v=np.empty(len(data.vertices)*3,np.float32)
    data.vertices.foreach_get('co',v)
    mat=book.matrix_world.inverted()@o.matrix_world
    return v.reshape(-1,3) @ np.array(mat.to_3x3()).T + np.array(mat.translation)
def check(r):
    x,y,z=r.T
    a=np.stack([np.abs(x-.108)-.258,np.abs(y)-.024,np.abs(z)-.133],axis=1)
    b=np.stack([np.sqrt((x+.150)**2+y*y)-.024,np.abs(z)-.133],axis=1)
    def dist(array):return np.linalg.norm(np.maximum(array,0),axis=1)+np.minimum(0,array.max(axis=1))
    return np.minimum(dist(a),dist(b))*1000
def measure():
    grab=[o for o in arm.children_recursive if o.type=='MESH']
    other=[o for o in root.children_recursive if o.type=='MESH' and o not in grab and o not in book.children_recursive]
    if 'sleeve' in args:
        grab=[]
        other=[o for o in other if o.name.startswith('Bell sleeve')]
    mins={o.name:1e9 for o in other+grab};maxs={o.name:-1e9 for o in other+grab};where={}
    for f in ([n/2 for n in range(1812,1890)] if 'sleeve' in args else [n/2 for n in range(1744,2182)] if 'all' in args else [872,875,888,900,908,919,932,944,951,973,996,1006,1023,1061]):
        s.frame_set(int(f),subframe=f-int(f))
        dg=bpy.context.evaluated_depsgraph_get()
        for o in grab+other:
            p=points(o,dg)
            d=check(p)
            v=d.min()
            if v<mins[o.name]:mins[o.name]=v;where[o.name]=(f,*list(p[d.argmin()]))
            maxs[o.name]=max(maxs[o.name],v)
    for o in [*grab,*other]:
        k=o.name
        if mins[k]<2 or o in grab:
            print(k,round(mins[k],3),round(maxs[k],3),[round(float(q),4) for q in where[k]])
    Path('review/'+tag+'contact.json').write_text(json.dumps({k:[mins[k],maxs[k],where[k]] for k in mins if mins[k]<5},indent=2,ensure_ascii=False))
review()
if tag!='base' and 'views' not in args:measure()
