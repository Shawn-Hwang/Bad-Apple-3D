"""V5 detail geometry. Smooth sections in the sculpt's own space.
Guide hairs and their loose tips share a transform and all shape keys."""
from stage import *
def inbetweens(rows,count=2):
    rings=[tuple(r)+(0,)*(5-len(r)) for r in rows]
    def tangent(i,k):
        if i<=0:return rings[1][k]-rings[0][k]
        if i+1>=len(rings):return rings[-1][k]-rings[-2][k]
        a=rings[i][k]-rings[i-1][k];b=rings[i+1][k]-rings[i][k]
        return 2*a*b/(a+b) if a*b>0 else 0
    out=[]
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        out.append(a)
        for j in range(1,count):
            t=j/count;u=t*t*(3-2*t)
            out.append(tuple(x+(y-x)*u+t*(1-t)*((1-t)*tangent(i,k)-t*tangent(i+1,k)) for k,(x,y) in enumerate(zip(a,b))))
    return out+[rings[-1]]
def turn(name,parent,rows,c,n):
    return lathe(name,parent,inbetweens(rows),c,n)
def lock(name,parent,rows,c,j,az,loose=False,front=False):
    # Thin closed locks leave the broad lock tangentially; first rings
    # buried in its body. Separate to different lengths at the nape.
    pts=[];faces=[]
    sections=inbetweens(rows)
    phase=j*2.39996
    def emit(path,n):
        base=len(pts)
        for k,(z,a,b,x,y) in enumerate(path):
            for r in range(n):
                t=tau*r/n
                pts.append((x+cos(t)*a,y+sin(t)*b,z))
            if k:
                p=base+n*(k-1)
                faces.extend((p+r,p+(r+1)%n,p+(r+1)%n+n,p+r+n) for r in range(n))
        faces.extend([tuple(reversed(range(base,base+n))),tuple(range(len(pts)-n,len(pts)))])
    emit(sections,12)
    for side in ((1 if j%2 else -1,) if front else (-1,1)):
        small=[]
        for k,(z,rx,ry,x,y) in enumerate(rows):
            a=1-k/(len(rows)-1)
            bias=1+.22*sin(phase+side)
            f=a**2
            tilt=side*(.015 if front else .029)*bias*(f+.31*sin(pi*a))
            lift=(.004 if front else .023 if loose else .014)*f*(.4+.8*cos(phase+side))
            r=(.010 if front else .014)*bias*(.82-.4*a+.23*sin(pi*a))
            if k==0:r=.00024
            h=(.016 if front else .034 if loose else .024)*f*(.23+.84*sin(phase*1.4+side))
            small.append((z-h,r,.77*r,x+cos(az)*tilt+sin(az)*lift,y+(-1 if front else 1)*(cos(az)*lift-sin(az)*tilt)))
        emit(small,7)
    ob=mesh(name,parent,pts,faces,c)
    ob['strand_count']=2 if front else 3
    return ob
