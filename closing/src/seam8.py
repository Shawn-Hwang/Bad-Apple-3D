import numpy as np
def apply(s):
    o=next(o for o in s.objects if o.name.startswith('Mirror opening') and o.data.shape_keys and o.data.shape_keys.key_blocks.get('Undercurl 6281'))
    k=o.data.shape_keys.key_blocks['Undercurl 6281']
    n=len(k.data)//2
    # Long flat tangent through the centre, then a smooth quarter turn.
    u=np.linspace(-1,1,n)
    t=np.abs(u)
    P=np.array([[0,0],[.055,.002],[.103,.007],[.133,.023],[.161,.053],[.176,.091],[.179,.144],[.177,.205],[.166,.37],[.166,1.0]])
    X=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    v=t*8.999999;i=v.astype(int);w=(v-i)[:,None]
    a,b,c,d=X[i],X[i+1],X[i+2],X[i+3]
    Q=(b+.5*w*((c-a)+w*(2*a-5*b+4*c-d+w*(-a+3*b-3*c+d))))*np.sign(u)[:,None]
    for j,(x,z) in enumerate(Q):
        k.data[j*2+1].co=(1+x/3.8,0,z/6)
        k.data[j*2].co=(1+(x-1.6)/3.8,0,(z+1.6)/6)
