"""C1 timing for positional controls, with no overshoot at reversals."""
def track(t,keys):
    if t<=keys[0][0]:return keys[0][1:]
    if t>=keys[-1][0]:return keys[-1][1:]
    i=next(n-1 for n,k in enumerate(keys) if t<k[0])
    a,b=keys[i:i+2]
    dt=b[0]-a[0];u=(t-a[0])/dt
    def gradient(j,k):
        if j in (0,len(keys)-1):return 0.
        l,c,r=keys[j-1:j+2]
        h=(c[k]-l[k])/(c[0]-l[0]);q=(r[k]-c[k])/(r[0]-c[0])
        return 2*h*q/(h+q) if h*q>0 else 0.
    return tuple(x+(y-x)*u*u*(3-2*u)+u*(1-u)*dt*((1-u)*gradient(i,k)-u*gradient(i+1,k))
                 for k,(x,y) in enumerate(zip(a,b)) if k)
def ramp(f,a,b):
    t=min(1,max(0,(f-a)/(b-a)))
    return t*t*(3-2*t)
