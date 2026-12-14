"""Re-fold the last band and its ribs together. Leave the hand placement and
the final shape key of the fabric-to-arc transition untouched."""
from math import tau,cos,sin
def finish(cloth):
    if cloth.get('hem_fold_v6'):return
    rib=0
    for item in cloth.children:
        if item.name.startswith('Scalloped silk'):pitch=144
        elif item.name.startswith('Spoke'):pitch=10
        else:continue
        gathered=item.data.shape_keys.key_blocks['Gather']
        for j,v in enumerate(gathered.data):
            row,k=divmod(j,pitch)
            u=row/18
            a=k*tau/pitch if pitch==144 else rib*tau/12
            # Pull the pleat valleys down towards the ends of their ribs.
            v.co.z+=u**5*(.047*cos(12*a)-.049-.0088*cos(5*a+.54))
            v.co.x*=1+u**6*(-.132-.065*cos(12*a))+.19*sin(u*3.14159)
            v.co.y*=1+u**6*(-.132-.065*cos(12*a))+.19*sin(u*3.14159)
        if pitch==10:rib+=1
    if rib!=12:raise ValueError(('ribs',rib))
    cloth['hem_fold_v6']=True
