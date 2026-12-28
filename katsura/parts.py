"""Mesh helpers and the small parts: bud nodes, spur shoots, bark flakes, oak leaves, chips, turf, label."""
import bpy,math,numpy as np
from .pn import fbm
def inside(poly,p):
    """which points p (n,2) lie inside a closed polygon (even-odd rule)"""
    p=np.asarray(p,float); a=np.asarray(poly,float); b=np.roll(a,-1,axis=0); r=np.zeros(len(p),bool)
    for (x0,y0),(x1,y1) in zip(a,b):
        if y0!=y1: r^=((y0>p[:,1])!=(y1>p[:,1]))&(p[:,0]<(x1-x0)*(p[:,1]-y0)/(y1-y0)+x0)
    return r
def mesh(name,V,F,attrs={},smooth=True,mat=None,coll=None,mats=None,mi=None):
    V=np.asarray(V,np.float32); me=bpy.data.meshes.new(name)
    if isinstance(F,np.ndarray): k=F.shape[1]; li=F.ravel(); ls=np.arange(len(F))*k
    else: li=np.fromiter((i for f in F for i in f),np.int32); ls=np.r_[0,np.cumsum([len(f) for f in F])[:-1]] if len(F) else np.zeros(0)
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index',li.astype(np.int32)); me.polygons.add(len(ls)); me.polygons.foreach_set('loop_start',ls.astype(np.int32))
    if len(ls): me.polygons.foreach_set('use_smooth',np.full(len(ls),smooth))
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.update(calc_edges=True)
    for n,a in attrs.items():
        a=np.asarray(a); t='FLOAT_VECTOR' if a.ndim==2 else 'INT' if a.dtype.kind=='i' else 'FLOAT'
        me.attributes.new(n,t,'POINT').data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'value',a.astype(np.int32 if t=='INT' else np.float32).ravel())
    for m in(mats or ([mat] if mat else [])): me.materials.append(m)
    ob=bpy.data.objects.new(name,me)
    if coll: coll.objects.link(ob)
    return ob
def grid(nu,nv,fn,wrap=True):
    """surface of revolution-like patch; fn(u 0..1 round, v 0..1 along) -> xyz"""
    u=np.arange(nu)/nu if wrap else np.linspace(0,1,nu); v=np.linspace(0,1,nv); U,Vv=np.meshgrid(u,v); P=np.stack(fn(U,Vv),-1).reshape(-1,3); F=[]
    for j in range(nv-1):
        for i in range(nu if wrap else nu-1): k=(i+1)%nu; F.append((j*nu+i,j*nu+k,(j+1)*nu+k,(j+1)*nu+i))
    return P,F,Vv.ravel()
class Acc:
    def __init__(s): s.V=[];s.F=[];s.t=[];s.m=[];s.n=0
    def add(s,P,F,t,m=0): s.V.append(P); s.F+= [tuple(i+s.n for i in f) for f in F]; s.t.append(t); s.m+=[m]*len(F); s.n+=len(P)
def bud(L,W,curl,rs):
    """two valvate scales pressed to the stem, tip hooked slightly inward ('crab claw')"""
    def fn(u,v):
        a=u*2*np.pi; prof=np.sin(np.pi*np.clip(v*.93+.07,0,1)**.62)**.75*(1-.25*v); prof=np.where(v>.995,.02,prof)
        seam=1-.17*np.exp(-(np.minimum(np.abs(np.cos(a)),1)/.13)**2)*np.clip(v*3,0,1)        # groove where the two scales meet
        w=W*prof*seam*(1+.05*np.sin(a*3+4*v)); x=np.cos(a)*w*1.02; y=np.sin(a)*w*.78
        return y+W*.55+.18*L*np.sin(np.pi*v*.9)*.4-curl*L*v**2.4, x, v*L
    P,F,t=grid(20,14,fn); return P,F,t
def bud_node(name,rs,left=1.,right=1.):
    """one opposite pair on a swollen node. Units: metres, for a twig of 1.6 mm radius, +Z toward the twig tip"""
    A=Acc(); mm=.001
    def sw(u,v):
        a=u*2*np.pi; z=(v-.55)*8.6; k=np.exp(-((z+.3)/1.35)**2); lob=1+.32*np.abs(np.cos(a))**3
        r=1.52+k*.62*lob+.05*np.sin(a*5+z)*k; r=np.where((v<.01)|(v>.99),1.2,r); return r*np.cos(a),r*np.sin(a),z
    P,F,t=grid(22,18,sw); A.add(P,F,t,1)
    for sgn,k in((1,left),(-1,right)):
        if k<=0:                                   # scar of a lost bud
            P,F,t=grid(10,5,lambda u,v:(1.9+.35*np.sqrt(1-v*v*.99),np.cos(u*6.283)*v*.75,np.sin(u*6.283)*v*.8+.2)); P=P*[sgn,1,1]; A.add(P,F,t,1); continue
        L=rs.uniform(4.3,5.6)*k; W=rs.uniform(1.12,1.38)*k; P,F,t=bud(L,W,rs.uniform(.05,.13),rs)
        th=rs.uniform(.10,.34); x=P[:,0]*math.cos(th)+P[:,2]*math.sin(th); z=-P[:,0]*math.sin(th)+P[:,2]*math.cos(th)
        a=rs.uniform(-.18,.18); y=P[:,1]; X=(x+1.55); P=np.c_[X*math.cos(a)-y*math.sin(a),X*math.sin(a)+y*math.cos(a),z+.35]*[sgn,sgn,1]; A.add(P,F,t,0)
        P,F,t=grid(12,5,lambda u,v:(1.75+.85*np.sqrt(1.0001-v*v),np.cos(u*6.283)*v*1.15,np.sin(u*6.283)*v*.85-.55)); A.add(P*[sgn,1,1],F,t,1)   # leaf-scar ledge below bud
    return np.vstack(A.V)*mm,A.F,np.concatenate(A.t),A.m
def spur(rs):
    """ringed short shoot on older wood, tipped by a single bud (points along +X)"""
    A=Acc(); L=rs.uniform(4,8)
    P,F,t=grid(14,26,lambda u,v:(v*L,(1.45-.25*v+.22*np.sin(v*L*4.2))*np.cos(u*6.283)*np.where(v>.99,.3,1),(1.45-.25*v+.22*np.sin(v*L*4.2))*np.sin(u*6.283)*np.where(v>.99,.3,1)+v*v*1.2)); A.add(P,F,t,1)
    P,F,t=bud(4.6,1.35,.02,rs); P=np.c_[P[:,2]*.93+L-.6,P[:,1],P[:,0]-.6+P[:,2]*.3+1.0]; A.add(P,F,t,0); return np.vstack(A.V)*.001,A.F,np.concatenate(A.t),A.m
def oak_leaf(rs):
    """pin / red oak: pointed lobes, deep rounded sinuses, curled when dry; unit length 1 along +Y"""
    from scipy.spatial import Delaunay,cKDTree
    half=[(.0,.0),(.035,.05),(.09,.10),(.23,.10),(.27,.155),(.12,.215),(.095,.27),(.17,.33),(.36,.37),(.45,.47),(.31,.455),(.21,.475),(.13,.52),(.115,.58),(.18,.63),(.34,.70),(.38,.80),(.24,.765),(.13,.775),(.085,.82),(.10,.88),(.05,.92),(.0,1.02)]
    def side(s): return [(x*s*(1+rs.uniform(-.14,.14)),y+(rs.uniform(-.02,.02) if x>0 else 0)) for x,y in half]
    o=np.array(side(1)+side(-1)[::-1][1:-1]); n=len(o); d=np.vstack([np.linspace(o[i],o[(i+1)%n],5)[:-1] for i in range(n)])
    g=np.stack(np.meshgrid(np.linspace(-.6,.6,40),np.linspace(0,1.02,36)),-1).reshape(-1,2)+rs.uniform(-.006,.006,(1440,2))
    p=np.vstack([d,g[inside(d,g)&(cKDTree(d).query(g)[0]>.010)]]); T=Delaunay(p).simplices; c=p[T].mean(1); T=T[inside(d,c)]
    a=p[T[:,1]]-p[T[:,0]]; b=p[T[:,2]]-p[T[:,0]]; f=(a[:,0]*b[:,1]-a[:,1]*b[:,0])<0; T[f]=T[f][:,::-1]
    x,y=p[:,0],p[:,1]; vein=np.exp(-(x/.012)**2)
    for y0,s in((.12,.35),(.28,.42),(.5,.42),(.68,.3)):
        vein=np.maximum(vein,np.exp(-((y-y0-np.abs(x)*.62)/.011)**2)*(np.abs(x)<s))
    k=rs.uniform(.5,2.2); tw=rs.uniform(-.7,.7); z=k*x**2*rs.choice([1,1,-1])+rs.uniform(-.3,.5)*(y-.5)**2+tw*x*(y-.4)+.05*fbm(np.c_[x*4,y*4,x*0+rs.uniform(0,50)],3)+.10*fbm(np.c_[x*1.6,y*1.6,x*0+rs.uniform(0,50)],2)-.02*vein
    V=np.c_[x,y-.45,z]; F=[tuple(q) for q in T]; nv=len(V)
    P,Fp,_=grid(6,9,lambda u,v:(.011*np.cos(u*6.283)+.04*v*v*tw,-.45-.17*v+.0*u,.011*np.sin(u*6.283)-.03*v)); 
    return np.vstack([V,P]),F+[tuple(i+nv for i in f) for f in Fp],np.r_[vein,np.full(len(P),.6)]
def chip(rs):
    V=np.array([(x,y,z) for x in(-1,-.3,.4,1) for y in(-1,1) for z in(-1,1)],float)*[.5,.16,.05]+rs.normal(0,.03,(16,3)); F=[]
    for i in range(3): a=i*4; b=a+4; F+= [(a,a+1,b+1,b),(a+1,a+3,b+3,b+1),(a+3,a+2,b+2,b+3),(a+2,a,b,b+2)]
    return V,F+[(0,2,3,1),(12,13,15,14)]
def stone(rs):
    P,F,t=grid(10,7,lambda u,v:(np.sin(np.pi*np.clip(v,.02,.98))*np.cos(u*6.283),np.sin(np.pi*np.clip(v,.02,.98))*np.sin(u*6.283)*.75,-np.cos(np.pi*v)*.5)); return P*(1+.35*fbm(P*1.3+rs.uniform(0,40,3),2))[:,None]*.5,F
def tuft(rs,n=16):
    V=[];F=[];t=[]
    for i in range(n):
        a=rs.uniform(0,6.283); b=rs.uniform(0,.035); x0,y0=b*math.cos(a),b*math.sin(a); d=rs.uniform(0,6.283); L=rs.uniform(.032,.066); ln=rs.uniform(.15,1.0); w=rs.uniform(.0011,.0019); k=len(V)
        for j in range(4):
            s=j/3; ww=w*(1-s**2*.92); r=ln*L*s**1.8*.8; z=L*s*(1-.25*ln*s); cx,cy=x0+math.cos(d)*r,y0+math.sin(d)*r
            V+=[(cx-math.sin(d)*ww,cy+math.cos(d)*ww,z-.006),(cx+math.sin(d)*ww,cy-math.cos(d)*ww,z-.006)]; t+=[s,s]
        F+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(3)]
    return V,F,t

def heart(rs,size,cup):
    """katsura leaf: heart-shaped, crenate, palmate veins. Blade hangs along +Z from the petiole end at the origin, facing +X. metres"""
    nu,nv=28,6; th=np.linspace(-np.pi,np.pi,nu,endpoint=False); edge=.52*(1+.10*np.cos(th))*(1-.36*np.exp(-((np.abs(th)-np.pi)/.34)**2)+.13*np.exp(-(th/.30)**2))*(1+.018*np.cos(th*24)); V=[(0,0,0)];t=[1.]
    for j in range(1,nv):
        q=j/(nv-1); y=np.sin(th)*edge*q*.98; z=np.cos(th)*edge*q+.33*q; vein=np.maximum.reduce([np.exp(-((th-a)/.07)**2) for a in(-1.7,-.85,0,.85,1.7)]); x=cup*(y**2*1.1+(z*.55)**2*.5)-.018*vein*q+.03*np.sin(th*3+rs.uniform(0,6))*q
        V+=list(zip(x,y,z)); t+=list(vein)
    F=[(0,1+i,1+(i+1)%nu) for i in range(nu)]+[(1+(j-1)*nu+i,1+j*nu+i,1+j*nu+(i+1)%nu,1+(j-1)*nu+(i+1)%nu) for j in range(1,nv-1) for i in range(nu)]
    return np.array(V)*size,F,np.array(t)
def leaf_pair(rs):
    """opposite pair; +Z is toward the twig tip, which hangs downward"""
    A=Acc()
    for sg in(1,-1):
        if rs.uniform()<.07: continue
        s=rs.uniform(.052,.082); P,F,t=heart(rs,s,rs.uniform(-.5,.9)); tl=rs.uniform(-.75,.25); tw=rs.uniform(-1.1,1.1); L=rs.uniform(.018,.032); a=rs.uniform(.45,1.05)
        x,y,z=P.T; x,z=x*math.cos(tl)-z*math.sin(tl),x*math.sin(tl)+z*math.cos(tl); x,y=x*math.cos(tw)-y*math.sin(tw),x*math.sin(tw)+y*math.cos(tw); e=np.array([math.sin(a)*L,0,math.cos(a)*L]); A.add((np.c_[x,y,z]+e)*[sg,1,1],F if sg>0 else [f[::-1] for f in F],t)
        p,f,_=grid(4,4,lambda u,v:(e[0]*v**.8+.0006*np.cos(u*6.283),.0006*np.sin(u*6.283),e[2]*v**1.3)); A.add(p*[sg,1,1],f,np.ones(len(p)))
    if not A.V: return leaf_pair(rs)
    return np.vstack(A.V),A.F,np.concatenate(A.t),A.m

def leaf_spray(rs,n=9):
    """light-weight cluster of folded diamond leaves for trees in the distance"""
    V=[];F=[]
    for i in range(n):
        c=rs.normal(0,.13,3); a=rs.normal(size=3); a/=np.linalg.norm(a); b=np.cross(a,rs.normal(size=3)); b/=np.linalg.norm(b); L=rs.uniform(.05,.085); k=len(V); V+=[c-a*L,c+b*L*.62,c+a*L,c-b*L*.62]; F+=[(k,k+1,k+2,k+3)]
    return np.array(V),F
