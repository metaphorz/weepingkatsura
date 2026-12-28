"""Grow the weeping katsura skeleton: traced limbs -> 3D, then hidden-side limbs, branches, twigs."""
import math,random,numpy as np
from scipy.interpolate import PchipInterpolator
from .limbs import LIMBS
from .cam import *
R=random.Random(19); G=R.gauss; U=R.uniform
def nrm(a):
    l=math.sqrt(a[0]**2+a[1]**2+a[2]**2) or 1; return (a[0]/l,a[1]/l,a[2]/l)
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def smooth(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
DEPTH=1.45                       # widen the crown front-to-back beyond the cautious traced depths
limbs={}                         # name -> (pts Nx3, r N)
def spline(P,Rr,step=.03,gn=.0):
    P=np.array(P,float);Rr=np.array(Rr,float)
    s=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(P,axis=0),axis=1)))]
    # Catmull-Rom style: cubic through points w/ centripetal parameter, pchip for radius
    from scipy.interpolate import CubicSpline
    cs=CubicSpline(s,P,bc_type='natural'); pr=PchipInterpolator(s,Rr)
    u=np.linspace(0,s[-1],4000); Q=cs(u); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    n=max(4,int(L[-1]/step)); uu=np.interp(np.linspace(0,L[-1],n),L,u)
    Q=cs(uu); q=pr(uu)
    if gn:                        # knobbly irregularity
        a=np.linspace(0,L[-1],n); rs=np.random.default_rng(int(abs(P[0,2])*1e4)%99991+len(P))
        for ax in range(3):
            for f in (3.1,6.7,12.): Q[:,ax]+=gn*q*rs.normal()*np.sin(a*f+rs.uniform(0,6.3))*np.minimum(1,a/.25)
        q=q*(1+.07*np.sin(a*17+rs.uniform(0,6))+.05*np.sin(a*41+rs.uniform(0,6)))
    return Q,q
for k,v in LIMBS.items():
    P=[];Q=[]
    for x,y,o,r in v:
        o2=o*(DEPTH if abs(o)>.35 else 1+(DEPTH-1)*abs(o)/.35); o2=o2 if o>-1 else min(-DEPTH,o) if o>-DEPTH else o   # nearest limbs were placed by where they touch the ground
        p,t=unproj(x,y,o2)
        if p[2]<.03 and k!='trunk': p=(p[0],p[1],.03)
        P.append(p);Q.append(r*(.62+.38*smooth(2.5,11,r))*t/F)
    limbs[k]=spline(P,Q,gn=0 if k=='trunk' else .28)
trunk=limbs['trunk']
def trunk_at(z):
    P,q=trunk; i=int(np.argmin(abs(P[:,2]-z))); return tuple(P[i]),q[i]
def strand(p,d,L,r0,r1,droop,wander,ds,ground=.02,lift=0.,taper=.8):
    h=math.hypot(p[0],p[1])+.3; a=U(0,6.3); f=U(0,.42); o=U(-.02,.40) if h>1 else 0
    tg=nrm((p[0]/h*o+math.cos(a)*f,p[1]/h*o+math.sin(a)*f,-1))        # each shoot hangs at its own slight angle, fanning the curtain
    n=max(3,int(L/ds)); pts=[p]; rad=[r0]; w=[0,0,0]; low=0
    for i in range(1,n+1):
        t=i/n
        for a in range(3): w[a]=w[a]*.72+G(0,1)*wander
        g=droop*ds
        d=nrm((d[0]*(1-g*.55)+w[0]*ds+g*tg[0],d[1]*(1-g*.55)+w[1]*ds+g*tg[1],d[2]+w[2]*ds+g*tg[2]*(1-.35*max(0,-d[2]))))
        q=(p[0]+d[0]*ds,p[1]+d[1]*ds,p[2]+d[2]*ds)
        if q[2]<ground+r0:
            q=(q[0],q[1],ground+r0+U(0,.006)); d=nrm((d[0]+G(0,.15),d[1]+G(0,.15),abs(d[2])*.10)); low+=1
        p=q; pts.append(p); rad.append(r0+(r1-r0)*t**taper)
        if low*ds>.16: break
    return pts,rad
# ---- limbs on the far side and a few toward the viewer (not visible / not separable in the photo)
hidden=[ # height, azimuth deg (90=away, 270=toward viewer), length, r, upward tilt, droop
 (1.75,62,4.6,.062,.35,.30),(1.55,118,4.9,.066,.30,.28),(2.25,92,4.5,.058,.45,.34),(2.7,38,4.0,.052,.5,.36),
 (2.75,146,4.2,.055,.5,.36),(3.3,75,4.0,.050,.6,.40),(3.55,112,3.9,.048,.6,.40),(4.2,55,3.2,.040,.75,.45),
 (4.3,135,3.3,.040,.75,.45),(4.9,90,2.8,.032,.9,.48),(5.4,120,2.2,.024,1.0,.5),(5.6,60,2.2,.024,1.0,.5),
 (3.15,318,2.9,.040,.6,.55),(4.6,312,2.3,.028,.85,.6),
 (2.35,322,3.5,.040,.45,.42),(1.35,300,3.0,.036,.42,.42)]
for i,(h,az,L,r,up,dr) in enumerate(hidden):
    c,tr=trunk_at(h); a=math.radians(az); d=nrm((math.cos(a),math.sin(a),up))
    p,q=strand(c,d,L,r,.0045,dr,.42,.05,taper=.75)
    limbs['hid%d'%i]=spline(p[:-2:4]+[p[-1]],q[:-2:4]+[q[-1]],gn=.2)
    # one or two forks each
    P,Q=limbs['hid%d'%i]
    for j in range(2):
        m=int(len(P)*U(.25,.6)); T=nrm(P[m]-P[m-2]); s=1 if j else -1
        d=nrm((T[0]-s*T[1]*.8,T[1]+s*T[0]*.8,T[2]+.25))
        p,q=strand(tuple(P[m]),d,L*(1-m/len(P))*U(.8,1.05),Q[m]*.7,.004,dr*1.2,.5,.05,taper=.75)
        limbs['hid%d_%d'%(i,j)]=spline(p[:-2:4]+[p[-1]],q[:-2:4]+[q[-1]],gn=.22)
def veils(p):
    """does a front shoot hang across the trunk and pruning wound as seen in the photo?"""
    for q in p[::3]:
        if q[1]<-.25:
            a=proj(*q)
            if a and 985<a[0]<1165 and 1190<a[1]<1790: return True
    return False
branches=[];twigs=[]
def laterals(P,Q,gap,Lf,rf,lvl,start,k,wander,upb,ang,store,rec=None,outw=.0):
    """spawn opposite/sub-opposite laterals along polyline"""
    s=0;nxt=start; tot=sum(math.dist(P[i],P[i+1]) for i in range(len(P)-1)); az=U(0,6.3)
    for i in range(1,len(P)):
        sl=math.dist(P[i],P[i-1]); s+=sl
        while s>=nxt:
            nxt+=gap*U(.55,1.5); t=min(1,s/tot); T=nrm((P[i][0]-P[i-1][0],P[i][1]-P[i-1][1],P[i][2]-P[i-1][2]))
            az+=math.pi*.5+G(0,.45); n=1 if R.random()<.62 else 2
            for m in range(n):
                a=az+m*math.pi; u=nrm(cross(T,(.13,.21,1) if abs(T[2])<.95 else (1,.2,0))); v=cross(T,u)
                c,z=math.cos(a),math.sin(a); th=ang*U(.7,1.3); st,cT=math.sin(th),math.cos(th)
                out=nrm((P[i][0],P[i][1],0))
                d=nrm(tuple(T[q]*cT+(u[q]*c+v[q]*z)*st+out[q]*outw+(upb if q==2 else 0) for q in range(3)))
                pz=P[i][2]; L=Lf(t,pz); r0=min(rf(L),Q[i]*.8)
                if L<.06: continue
                kk=k(pz); p2,q2=strand(tuple(P[i]),d,L,r0,.00115,kk,wander,.055 if lvl>1 else .06)
                if lvl<4 and veils(p2) and R.random()<(.30 if lvl==2 else .42): continue
                store.append((p2,q2,lvl))
                if rec: rec(p2,q2,L)
K =lambda z:(.62+2.1*(1-smooth(4.4,7.0,z)))*(.62+.38*smooth(.8,2.0,z))
def hang(z): return smooth(.3,2.2,z)
def twig2(P,Q,L):
    if L>.55 and R.random()<.55: laterals(P,Q,.34,lambda t,z:U(.15,.5)*(1-.4*t),lambda L:.0011+.0014*L,4,.2,lambda z:K(z)*1.1,.6,.0,.42,twigs)
def twig1(P,Q,L):
    laterals(P,Q,.155,lambda t,z:min(L*.85,U(.3,1.45)*(1-.35*t))*(.45+.55*hang(z))*(1-.35*smooth(6,8,z)),lambda L:.0013+.0016*L,3,.13,lambda z:K(z)*1.15,.6,.02,.5,twigs,twig2)
for k,(P,Q) in limbs.items():
    if k in('hook',): continue
    tot=.03*len(P); top=P[:,2].max()
    if k=='trunk': st=tot-3.2
    else: st=max(.45,tot*(.16 if Q[0]<.03 else .24))
    up=.18
    big=lambda t,z:(U(.25,.7) if z>7.3 else U(.5,1.25) if z>6.3 else U(.8,1.9) if z>4.6 else U(1.0,2.9) if z>1.6 else U(.7,2.0))*(1-.35*t)
    gap=(.125 if P[-1][2]<6 else .11) if k!='trunk' else .12
    laterals([tuple(p) for p in P],list(Q),gap,big,lambda L:.0022+.0026*L,2,st,K,.7,up,.75,branches,twig1,outw=.35)
    # terminal continuation
    T=nrm(P[-1]-P[-4])
    for j in range(3):
        d=nrm((T[0]+G(0,.18*j),T[1]+G(0,.18*j),T[2]+G(0,.1)))
        z0=P[-1][2]; L=U(.2,.5) if z0>7.3 else U(.6,1.2) if z0>4 else U(.4,.9)
        p,q=strand(tuple(P[-1]),d,L,max(.0028,min(Q[-1],.006))*(1 if j==0 else .7),.0012,K(P[-1][2])*.9,1.0,.055)
        branches.append((p,q,2)); twig1(p,q,L)
# hanging shoots around the plant label, as in the close-up photo, each grown from an existing branch
_c=[(q,k) for q in (b[0] for b in list(branches)) for k in range(2,len(q)-2) if .62<q[k][2]<1.25 and math.hypot(q[k][0]-.20,q[k][1]+2.6)<.95]
for _ in range(15 if _c else 0):
    q,k=R.choice(_c); p0=q[k]; tx,ty=.18+U(-.40,.40),-2.68+U(-.32,.32); z=p0[2]
    p,q=strand(p0,nrm((tx-p0[0],ty-p0[1],-z*U(.75,1.05))),math.dist(p0,(tx,ty,0))*U(.85,1.02),U(.0024,.0034),.0013,.35,.5,.05)
    branches.append((p,q,2)); laterals(p,q,.10,lambda t,z:U(.12,.38),lambda L:.0013+.0016*L,3,.12,lambda z:1.6,.6,.0,.5,twigs)
# dense twiggy tangle seen on the upper-left limb
P,Q=limbs['lup']; idx=[i for i in range(len(P)) if -2.2<P[i][0]<-1.05 and P[i][2]<7]
for _ in range(120):
    i=R.choice(idx); a=U(0,6.3); p,q=strand(tuple(P[i]),nrm((math.cos(a)-.5,math.sin(a),U(.0,.9))),U(.25,.7),.0032,.0012,1.6,2.2,.05); twigs.append((p,q,3))
def pack(L):
    n=np.array([len(a[0]) for a in L],np.int32)
    return n,np.concatenate([np.array(a[0],np.float32) for a in L]),np.concatenate([np.array(a[1],np.float32) for a in L]),np.array([a[2] for a in L],np.int32)
bn,bp,br,bl=pack(branches); tn,tp,tr_,tl=pack(twigs)
ln=np.array([len(v[0]) for v in limbs.values()],np.int32); lp=np.concatenate([v[0] for v in limbs.values()]).astype(np.float32); lr=np.concatenate([v[1] for v in limbs.values()]).astype(np.float32)
DATA=dict(bn=bn,bp=bp,br=br,bl=bl,tn=tn,tp=tp,tr=tr_,tl=tl,ln=ln,lp=lp,lr=lr,names=np.array(list(limbs)))
Lm=lambda n,p:sum(np.linalg.norm(np.diff(p[a:a+c],axis=0),axis=1).sum() for a,c in zip(np.r_[0,np.cumsum(n)[:-1]],n))
print('limbs',len(ln),'%.0f m'%Lm(ln,lp),'| branches',len(bn),'%.0f m'%Lm(bn,bp),'| twigs',len(tn),'%.0f m'%Lm(tn,tp),'pts',len(bp)+len(tp),'bbox',np.vstack([lp,bp,tp]).min(0),np.vstack([lp,bp,tp]).max(0))
