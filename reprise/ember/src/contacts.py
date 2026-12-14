"""QA only. Inspect the editable scenes at their playback instants.
Cup contact is the signed clearance of the closest vertex to the
piecewise surface of revolution. Neither metric is a global collision test.
"""
import os,sys
sys.path.insert(0,os.path.abspath('src'))
from render import load_shot,shots,bpy,np,Path,json
from mathutils import Vector
s=load_shot(shots(['scarlet'])[1]).s
cup=s.objects["A drop of tea"]
body=cup.parent
hands=[s.objects[n] for n in ['Wrist.R','Wrist.L']]
knuckles=[]
for w in hands:
 knuckles.append([b for b in w.children_recursive if b.name.startswith('Digit')]+[b for b in w.children if b.name.startswith(('Palm','Heel','Thenar'))])
rsp=[[.003,-.78],[.54,-.71],[.49,-.57],[.54,-.47],[.63,-.38],[.73,-.30],[.82,-.18],[.91,-.04],[.966,.11],[.994,.25],[1,.39],[.992,.48],[.97,.51]]
rv,rz=np.array(rsp).T
report={"cup_mm":{},"ankles_mm":{}}

measure={}
for tick in range(2206,2431):
 f=tick/2
 s.frame_set(int(f),subframe=f%1)
 for group in knuckles:
  for b in group:
   if not b.name.startswith(('Digit','Palm')):continue
   o=b.evaluated_get(bpy.context.evaluated_depsgraph_get())
   mat=cup.matrix_world.inverted()@o.matrix_world
   x,y,z=np.array([mat@v.co for v in o.data.vertices]).T
   radii=np.interp(z,rz,rv)
   dist=np.maximum(np.maximum(z-.51,-.78-z),np.hypot(x,y)-radii)
   name=b.parent.name if b.name.startswith("Digit") else b.name
   measure.setdefault(name,[]).append(round(float(dist.min()*1000*cup.scale.x),3))
for name,series in measure.items():
 report['cup_mm'][name]=[min(series),max(series)]
for i in (1,8):
 if i>1:s=load_shot(shots(['scarlet'])[i]).s
 a=s.objects['Remilia • Root' if i==1 else 'Yuyuko • Root']
 for leg in [c for c in a.children if 'Hip' in c.name]:
  toe=next(c for c in leg.children_recursive if 'Ankle' in c.name)
  dif=[]
  for f in (range(1102,1215) if i==1 else range(1741,2105)):
   s.frame_set(f)
   p=a.matrix_world.inverted()@toe.matrix_world.translation
   dif.append((p-Vector((.112 if 'L' in leg.name else -.112,0,.09))).length)
  report['ankles_mm'][a.name+' / '+toe.name]=round(max(dif)*1000,5)
# Check the background under the two faces by rendering a unique midtone,
# disabling the background animation in memory. The scene is never saved.
m=load_shot(shots(['autumn'])[3],2)
m.post.animation_data_clear()
m.post['background']=.55
report['exposed_subpixels_2x']={}
for tick in range(9288,9313):
    f=tick/2
    m.clock(f)
    m.draw()
    report['exposed_subpixels_2x'][f]=int(np.sum(m.color==140))
# A clean margin at the end of the pullback and the upper left closing grip.
m=load_shot(shots(['finale'])[-1],2)
report['white_clearance']={}
for tick in range(12968,13010):
    f=tick/2
    im=np.asarray(m.frame(f))
    report['white_clearance'][f]=int(im[:,0:6].min())
print(json.dumps(report,indent=2))
Path('review/contacts_validation.json').write_text(json.dumps(report,indent=2)+'\n')
