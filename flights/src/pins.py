"""Measure 60 Hz socket attachment in world space and the projected stem axis."""
import sys, os, math
sys.path.insert(0,os.path.abspath('src'))
from render import *
from mathutils import Vector
data={}
for group,i,a,b,target in [('overture',0,1,359,'In the palm'),('overture',2,445,507,'Catch'),('finale',-1,6473,6516,'Catching socket')]:
 m=load_shot(shots([group])[i],1)
 apple=m.s.objects['Orchard apple']
 receiver=next(c.target for c in apple.constraints if c.name.startswith(target) or c.target.name==target)
 errors=[]
 for tick in range(2*a,2*b+1):
    m.clock(tick/2)
    errors.append((receiver.matrix_world.translation-apple.matrix_world.translation).length)
 data[target]={'first_F':a,'last_F':b,'poses':len(errors),'max_position_gap_mm':max(errors)*1000}
 assert max(errors)<.00005
 if i==0:
    angles=[]
    for tick in range(2*367,2*445+1):
        m.clock(tick/2)
        axis=apple.matrix_world.to_3x3()@Vector((0,0,1))
        angles.append(math.atan2(axis.x,axis.z))
    d=np.degrees(np.diff(np.unwrap(angles)))
    data['angle_degrees_per_60Hz_frame']={'min':float(min(d)),'max':float(max(d)),'direction_reversals_over_0.1_degrees':int((d>.1).sum())}
print(data)
Path('review/pins_validation.json').write_text(json.dumps(data,indent=2)+'\n')
