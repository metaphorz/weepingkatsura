"""Fuse trunk, limbs and surface roots into one bark mesh with modelled fissures, collars and pruning scar."""
import numpy as np,bpy,math
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from .pn import *
from .cam import unproj
def frames(P):
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    N=np.zeros_like(P); n=np.cross(T[0],[0,1,.01]); n/=np.linalg.norm(n); N[0]=n
    for i in range(1,len(P)):
        n=N[i-1]-T[i]*(N[i-1]@T[i]); N[i]=n/np.linalg.norm(n)
    return T,N,np.cross(T,N)
def tube(P,q,sides,mod=None):
    T,N,B=frames(P); th=np.linspace(0,2*np.pi,sides,endpoint=False); n=len(P)
    rr=q[:,None]*(1 if mod is None else mod(P,th))
    V=(P[:,None]+rr[...,None]*(N[:,None]*np.cos(th)[None,:,None]+B[:,None]*np.sin(th)[None,:,None])).reshape(-1,3)
    i=np.arange(n-1)[:,None]*sides; j=np.arange(sides)[None]; k=(j+1)%sides
    Fq=np.stack([i+j,i+k,i+sides+k,i+sides+j],-1).reshape(-1,4)
    V=np.vstack([V,P[0],P[-1]]); c0,c1=len(V)-2,len(V)-1; j=np.arange(sides);k=(j+1)%sides
    F=[tuple(f) for f in Fq]+[(c0,int(b),int(a)) for a,b in zip(j,k)]+[(c1,int(a),int(b)) for a,b in zip(j+(n-1)*sides,k+(n-1)*sides)]
    return V,F
RMIN=.0085
def make(Z,voxel):
    o=np.r_[0,np.cumsum(Z['ln'])]; Vs=[];Fs=[];nv=0; S=[];tails=[]
    def add(V,F):
        nonlocal nv; Vs.append(V); Fs.extend([tuple(int(x)+nv for x in f) for f in F]); nv+=len(V)
    def samp(P,q,kind):
        T,N,B=frames(P); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        S.append(np.c_[P,q,T,N,B,s,np.full(len(P),kind)])
    for i,nm in enumerate(Z['names']):
        P=Z['lp'][o[i]:o[i+1]].astype(float); q=Z['lr'][o[i]:o[i+1]].astype(float); s=np.arange(len(P))*.03
        cut=np.argmax(q<RMIN) if (q<RMIN).any() else len(P)
        if cut<len(P) and nm!='hook':
            a=max(0,cut-3); tails.append((P[a:],np.minimum(q[a:],RMIN*1.04)))
        P,q,s=P[:cut],q[:cut],s[:cut]
        if len(P)<4: continue
        if nm=='trunk':
            z=P[:,2]; q=q*(1+.55*np.exp(-np.clip(z+.02,0,9)/.13))
            def mod(P,th):
                w=np.exp(-np.clip(P[:,2],0,9)/.34)[:,None]; w2=np.exp(-np.clip(P[:,2],0,9)/1.3)[:,None]
                return 1+w*(.20*np.cos(5*th+.6)[None]+.13*np.cos(3*th+2)[None]+.08*np.cos(8*th+1)[None])+w2*(.045*np.cos(4*th+1.7)[None]+.03*np.cos(7*th+P[:,2:3]*1.2))
            V,F=tube(P,q,64,mod); add(V,F); samp(P,q,0); tr=(P,q)
        else:
            q=q*(1+.6*np.exp(-s/(2.0*q[0]+.02))); V,F=tube(P,q,int(np.clip(q.max()*420,10,28))); add(V,F); samp(P,q,1)
    rs=np.random.default_rng(3)                      # surface roots
    for a in np.linspace(0,2*np.pi,9,endpoint=False)+rs.uniform(-.25,.25,9):
        L=rs.uniform(.6,1.5); n=int(L/.03); t=np.linspace(0,1,n); aa=a+np.cumsum(rs.normal(0,.03,n))
        r=.13+t*L; R=(.075*(1-t)**1.1+.012)*rs.uniform(.8,1.15); z=.085*np.exp(-t*L/.16)+.006-.05*t+.008*np.sin(t*L*9+a)
        P=np.c_[tr[0][2,0]+np.cos(aa)*r,np.sin(aa)*r,z-R*.35]; V,F=tube(P,R,14); add(V,F); samp(P,R,2)
    # pruning wound: a short stub cut flat, facing the viewer and slightly left
    c,_=unproj(1068,1352,-.05); c=np.array(c); nrm=np.array([-.42,-1,.10]); nrm/=np.linalg.norm(nrm); rt=np.cross(nrm,[0,0,1.]); rt/=np.linalg.norm(rt); up=np.cross(rt,nrm)
    if up[2]<0: up=-up
    A,Bv=.088,.185; cap=c+nrm*.215; th=np.linspace(0,2*np.pi,40,endpoint=False); V=[];F=[]
    prof=[(0,1.05),(.10,1.16),(.18,1.10),(.205,1.03),(.215,.97)]
    for h,k in prof: V.append(c+nrm*h+k*(A*np.cos(th)[:,None]*rt+Bv*np.sin(th)[:,None]*up))
    V=np.vstack(V+[c[None],cap[None]]); n=40
    for a in range(4):
        for j in range(n): k=(j+1)%n; F.append((a*n+j,a*n+k,a*n+n+k,a*n+n+j))
    for j in range(n): k=(j+1)%n; F.append((200,k,j)); F.append((201,160+j,160+k))
    add(V,F)
    me=bpy.data.meshes.new('w'); me.from_pydata(np.vstack(Vs).tolist(),[],Fs); ob=bpy.data.objects.new('w',me); bpy.context.collection.objects.link(ob)
    m=ob.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=voxel; m.adaptivity=0
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    N=len(ev.vertices); v=np.empty(N*3,np.float32); ev.vertices.foreach_get('co',v); v=v.reshape(-1,3).astype(float)
    nl=len(ev.loops); li=np.empty(nl,np.int32); ev.loops.foreach_get('vertex_index',li); ls=np.empty(len(ev.polygons),np.int32); ev.polygons.foreach_get('loop_start',ls)
    assert nl==4*len(ls); f=li.reshape(-1,4); bpy.data.objects.remove(ob)
    print('wood verts',N)
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,3]],f[:,[3,0]]]); W=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(N,N)).tocsr(); W.data[:]=1; dg=np.asarray(W.sum(1)).ravel()[:,None]
    lap=lambda x:(W@x)/dg-x
    for _ in range(10): v=v+.55*lap(v); v=v-.57*lap(v)
    S=np.vstack(S); tree=cKDTree(S[:,:3]); d,ix=tree.query(v,k=24,workers=-1)
    b=np.argmin(d-S[ix,3]*1.0,axis=1); ix=ix[np.arange(N),b]; s=S[ix]
    rel=v-s[:,:3]; al=(rel*s[:,4:7]).sum(1); x=(rel*s[:,7:10]).sum(1); y=(rel*s[:,10:13]).sum(1); rad=np.hypot(x,y)+1e-6; r=s[:,3]; L=s[:,13]+al
    def normals(v):
        n=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]]); o=np.zeros_like(v)
        for k in range(4):
            for a in range(3): o[:,a]+=np.bincount(f[:,k],n[:,a],N)
        return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
    n0=normals(v); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    # coordinates wrapped round the limb, so bark follows the grain without a seam
    rq=np.maximum(r,.02); co=np.c_[x/rad*rq,y/rad*rq,L]+np.c_[np.zeros((N,2)),ix*0]
    big=ss(.055,.14,r); mid=ss(.018,.06,r)
    wob=np.c_[fbm(np.c_[co[:,:2]*6,co[:,2]*4],2),fbm(np.c_[co[:,:2]*6+9,co[:,2]*4],2)]*.014
    q=np.c_[(co[:,:2]+wob)/.034,co[:,2]/.21]; n1=fbm(q,3,.45); rid=1-np.abs(n1)*3.2; fis=np.clip(rid,0,1)**2.2             # 1 in fissures
    q2=np.c_[(co[:,:2]+wob)/.014,co[:,2]/.10]; n2=fbm(q2,3)
    step=np.floor(fbm(np.c_[co[:,:2]/.045,co[:,2]/.30]+5,2)*6)/6            # overlapping plates
    ring=perlin(np.c_[co[:,:2]*9,co[:,2]/.011])*perlin(np.c_[co[:,:2]*30,co[:,2]*14+4])
    lump=fbm(v*7,3)
    disp=big*(-.0135*fis+.006*n2+.007*step)+(1-big)*mid*(-.0035*fis+.0024*n2+.0022*ring)+(1-mid)*(.0008*n2+.0007*ring)+lump*np.minimum(.013,r*.13)
    # wound
    w=v-cap; e=np.sqrt(((w@rt)/A)**2+((w@up)/Bv)**2); h=w@nrm; near=(np.abs(h)<.05)&(e<1.6)
    face=near&(e<.86)&(h>-.02); rim=np.where(near,np.exp(-((e-1.0)/.12)**2),0)
    scar=np.where(near,1-ss(.80,.92,e),0)*(h>-.03)
    an=np.arctan2(w@up/Bv,w@rt/A); chk=fbm(np.c_[np.cos(an)*4,np.sin(an)*4,e*1.2],3); fine=fbm(np.c_[w@rt,w@up,h]*150,3)
    disp=disp*(1-scar)*(1-.6*np.clip(rim,0,1))+rim*.017+scar*(-.006+.004*chk+.0035*fine)
    v=v+n0*disp[:,None]; nn=normals(v)
    cre=np.clip(big*fis+(1-big)*mid*fis*.7+.35*np.clip(-n2*2,0,1),0,1)*(1-scar)
    return dict(v=v,f=f,co=co,r=r,crev=cre,scar=scar,plate=np.clip(.5+step*.8,0,1),n=nn,big=big,tails=tails)
