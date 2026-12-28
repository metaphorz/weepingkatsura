import numpy as np
_r=np.random.default_rng(5); _p=np.concatenate([_r.permutation(256)]*3)
_g=_r.normal(size=(256,3)); _g/=np.linalg.norm(_g,axis=1)[:,None]; _g=_g.astype(np.float32)
def perlin(q):
    q=np.asarray(q,np.float32); i=np.floor(q).astype(np.int64); f=q-i; i&=255; u=f*f*f*(f*(f*6-15)+10); out=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                h=_p[_p[_p[i[:,0]+a]+i[:,1]+b]+i[:,2]+c]&255
                w=(u[:,0] if a else 1-u[:,0])*(u[:,1] if b else 1-u[:,1])*(u[:,2] if c else 1-u[:,2])
                out=out+w*((f[:,0]-a)*_g[h,0]+(f[:,1]-b)*_g[h,1]+(f[:,2]-c)*_g[h,2])
    return out*1.6
def fbm(q,o=4,g=.5):
    q=np.asarray(q,np.float32); s=0;a=1;t=0
    for k in range(o): s=s+a*perlin(q*2**k+17.3*k); t+=a; a*=g
    return s/t
