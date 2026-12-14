import numpy as np
import bpy
def apply(s):
    if s.get('tight8'):return
    old=s.frame_current
    rate=2 if s.render.fps==60 else 1
    from mathutils import Vector
    for f in range(6274,6285):
        s.frame_set(rate*(f-1)+1)
        for side in (-1,1):
            obs=[o for o in s.objects if o.get('fold_side')==side and o.get('fold8','').split('.')[0] in ('Index','Middle','Ring','Little')]
            assert len(obs)==4
            obs.sort(key=lambda o:['Index','Middle','Ring','Little'].index(o['fold8'].split('.')[0]))
            def mat(o):
                m=o.matrix_world.copy()
                return np.array(m)
            v=[];maps=[]
            for o in obs:
                k=o.data.shape_keys.key_blocks['Roll %d'%f]
                M=mat(o);maps.append((k,M))
                raw=np.array([p.co[:] for p in k.data])
                v.append((raw@M[:3,:3].T+M[:3,3]).reshape(-1,14,3))
            c=np.array(v).mean(axis=2)
            t=np.linspace(1,0,c.shape[1])[:,None]
            squeeze=[.13,.43,.81,.95,1,.96,.86,.81,.63,.36,.11][f-6274]
            curl=[0,0,0,0,.05,.28,.65,1,.87,.5,.14][f-6274]
            span=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.ortho_scale
            for i,(k,M) in enumerate(maps):
                new=v[i].copy()
                goal=c.mean(axis=0)
                for ax in (0,2):
                    new[:,:,ax]+=((goal[:,ax]-c[i,:,ax])[:,None]*squeeze*(.59+.16*t))
                new[:,:,0]-=side*span*curl*(.069+.009*(1.5-i))*t**3
                new[:,:,2]-=side*span*curl*.026*np.sin(t*2.57)
                new[:,:,0]+=side*span*curl*.023*np.sin(t*3.14)
                J=np.linalg.inv(M)
                raw=new.reshape(-1,3)@J[:3,:3].T+J[:3,3]
                k.data.foreach_set('co',np.ascontiguousarray(raw,np.float32).ravel())
    s['tight8']=1
    s.frame_set(old)
