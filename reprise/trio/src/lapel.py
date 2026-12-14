"""The two lower collars carry the opening down to the shoulders.
Stay behind the visible profile, in front of the folded wing."""
import stage
from stage import *
def fall(stage_root):
    for side in [-1,1]:
        lines=[(-.36,.16,.15),(-.30,.20,.16),(-.19,.221,.185),(-.12,.203,.16),(-.062,.181,.139),(-.013,.135,.111),(.045,.084,.082),(.074,.013,.021),(.076,.001,.001)]
        o=lathe('Lapel • turn beneath chin',stage_root,lines,1,64)
        for f,dx,z,scale in [(4618,.75,1,0),(4623,.651,1.26,.85),(4637,.488,1.459,1),(4642,.425,1.557,1),(4645,.373,1.621,1),(4649,.304,1.664,1),(4651,.278,1.681,1),(4653,.314,1.669,1),(4656,.494,1.61,1),(4663,.836,1.26,.791),(4667,.89,1.,0)]:
            key(o,(f-1)/30,p=(8.565+side*dx,.52,z),s=scale)

def opening(z,side):
    """Half span of the folded mantle at a height above the chest.
    Both sides of the opening and the dark inner lining use this curve."""
    bell=lambda loc,w:exp(-((z-loc)/w)**2)
    if side<0:
        return .146-.042*bell(.088,.046)-.031*bell(.014,.034)-.018*bell(-.026,.022)+.025*bell(-.087,.041)-.045*bell(-.193,.08)
    return .131-.047*bell(.071,.057)+.029*bell(-.010,.052)-.024*bell(-.053,.027)+.017*bell(-.109,.053)-.024*bell(-.224,.082)

def fold(stage_root):
    """The outer fold rises from the lapel. Two small travelling waves
    start at the brim and chin, and meet at the middle of each edge."""
    from autumn_seams import shape
    for side in [-1,1]:
        rings=[]
        for i in range(47):
            z=-.32+.64*i/46
            r=opening(z,side)-.009
            rings.append((z,.24,.111,side*(r+.24),.024*sin(13*z)))
        panel=lathe('Turn of the collar',stage_root,rings,1,48)
        opening_fold=shape(panel,'Bias • throat to brim',[(154.6,1),(154.733,.88),(154.833,.53),(154.933,.17),(155,0)])
        for v in opening_fold.data:
            x,y,z=v.co
            v.co.x+=side*(.093*sin(17*z-1.82*side)+.036*side)
            v.co.z-=.204
            v.co.y+=.135*sin(9*z)
        for f,x in [(4636,.51),(4641,.344),(4644,.214),(4647,.113),(4649,.037),(4650,.006),
                    (4651,0),(4652,.009),(4654,.065),(4658,.254),(4664,.573),(4673,1.64)]:
            key(panel,(f-1)/30,p=(8.565+side*x,-.469,1.745))
        for f,s in [(4634,.00001),(4637,1),(4665,1),(4673,.00001)]:
            key(panel,(f-1)/30,s=s)
