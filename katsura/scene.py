"""Assemble the weeping katsura and its setting in the current Blender file."""
import bpy,math,random,numpy as np
from . import grow,wood,mats,nodes,parts,cam
from .parts import mesh
from .pn import fbm,perlin
from .shots import SHOTS
S={}
def coll(name,parent=None,hide=False):
    c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    return c
def curves(name,strands_n,P,R,c,res=3):
    d=bpy.data.hair_curves.new(name); d.add_curves([int(x) for x in strands_n]); d.attributes['position'].data.foreach_set('vector',np.asarray(P,np.float32).ravel())
    (d.attributes.get('radius') or d.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',np.asarray(R,np.float32))
    a=d.attributes.new('resolution','INT','CURVE'); a.data.foreach_set('value',np.full(len(strands_n),res,np.int32)); d.set_types(type='CATMULL_ROM')
    o=bpy.data.objects.new(name,d); c.objects.link(o); return o
def ground_px(px,py):
    a,_=cam.unproj(px,py,0.); b=np.array(a); e=np.array([cam.CX,-cam.D,cam.EYE]); d=b-e; t=-e[2]/d[2]; return e+d*t
def bed_outline():
    f=[ground_px(*p)[:2] for p in((1932,1822),(1800,1846),(1600,1893),(1400,1932),(1200,1953),(1000,1974),(850,1998),(700,2036),(500,2050),(300,2030),(100,1992),(-60,1945))]
    back=[(-5.7,-1.2),(-5.5,.6),(-4.4,2.1),(-2.4,3.0),(0,3.2),(2.4,3.0),(4.3,2.2),(5.3,1.0)]
    P=np.array([tuple(p) for p in f]+back); from scipy.interpolate import splprep,splev
    tck,_=splprep(np.vstack([P,P[:1]]).T,s=.05,per=True); return np.array(splev(np.linspace(0,1,500,endpoint=False),tck)).T
def bed_dist(xy,O):
    """signed distance to the bed edge, + inside"""
    from scipy.spatial import cKDTree; from matplotlib.path import Path
    d,_=cKDTree(O).query(xy); return np.where(Path(O).contains_points(xy),d,-d)
def height(xy,db):
    x,y=xy[:,0],xy[:,1]; q=np.c_[x,y,x*0]; s=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
    edge=db+.10*fbm(q*3,3); b=s(-.05,.06,edge)
    h=(1-b)*(-.012+.012*fbm(q*.9,2))+b*(-.035+.035*s(0,.35,edge)+.016*fbm(q*2.3,3)+.011*fbm(q*17,3)+.006*np.abs(perlin(q*55)))
    r=np.hypot(x,y); return h+.05*np.exp(-(r/.38)**2),b
def bark_flakes(w,c,mat):
    """thin curling strips lifting off the lower trunk"""
    rs=np.random.default_rng(8); v,n,co,r=w['v'],w['n'],w['co'],w['r']; ok=np.where((r>.115)&(np.hypot(v[:,0],v[:,1])<.42)&(v[:,2]>.10)&(v[:,2]<3.2)&(w['scar']<.05)&(w['crev']<.35))[0]
    V=[];F=[];cc=[];rr=[];k=0
    for i in rs.choice(ok,1500,replace=False):
        N=n[i]; up=np.array([0,0,1.]); T=up-N*(up@N)
        if np.linalg.norm(T)<.4: continue
        T/=np.linalg.norm(T); T=T+np.cross(N,T)*rs.normal(0,.10); B=np.cross(N,T); L=rs.uniform(.03,.13); W=rs.uniform(.0018,.0055); cu=rs.uniform(.01,.07)*L*rs.choice([1,1,1,2.6]); e=rs.choice([-1,1]); m=8; tw=rs.normal(0,.25)
        for j in range(m):
            s=j/(m-1); wd=W*(1-.75*s**3)*(.65+.35*min(1,s*5)); lift=.0005+cu*s**2.3; p=v[i]+T*(e*L*(s-.25))+N*lift
            for q,z in((-1,.0),(0,-.0012),(1,.0)): V.append(p+B*q*wd+N*(z+q*tw*wd*s)); cc.append(co[i]+[q*wd,0,e*L*s]); rr.append(r[i])
        for j in range(m-1):
            for q in(0,1): a=k+j*3+q; F.append((a,a+1,a+4,a+3))
        k+=m*3
    o=mesh('Bark flakes',V,np.array(F),dict(bark_co=np.array(cc),limb_r=np.array(rr),plate=np.full(len(V),.75)),mat=mat,coll=c); m=o.modifiers.new('Thickness','SOLIDIFY'); m.thickness=.0007; return o
def scatter(name,P,rot,size,pick,src,c,vp=1.):
    o=mesh(name,P,np.zeros((0,3),np.int32),dict(rot=np.asarray(rot,float),size=np.asarray(size,float),pick=np.asarray(pick,np.int32)),coll=c); nodes.attach(o,S['scatter'],Collection=src,Viewport_amount=vp); return o
def label(c):
    """plant label on its stake, 11.5 x 7.1 cm, set exactly where the photo has it"""
    g=ground_px(1178,1935); G=bpy.data.collections.new('Plant label'); c.children.link(G); W,H,T=.115,.071,.0016
    face,edge,white,black=mats.flat('Label face','#4b4a55',.42),mats.flat('Label core','#26262b',.5),mats.flat('Label lettering','#f1f1ee',.5),mats.flat('Stake','#17191b',.55)
    e=bpy.data.objects.new('Label pivot',None); e.empty_display_size=.05; G.objects.link(e); hz=.205
    def box(n,x,y,z,w,h,t,m,b=.0004):
        V=[(x+i*w/2,y+k*t/2,z+j*h/2) for i in(-1,1) for j in(-1,1) for k in(-1,1)]; o=mesh(n,V,np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]),smooth=False,mat=m,coll=G); o.parent=e
        if b: q=o.modifiers.new('Bevel','BEVEL'); q.width=b; q.segments=3
        return o
    box('Label plate',0,0,0,W,H,T,edge); box('Label face',0,-T/2-.0001,0,W-.0008,H-.0008,.0003,face,0)
    for n,x,z,w,h in(('top',0,H/2-.0011,W-.001,.0014),('bottom',0,-H/2+.0011,W-.001,.0014),('left',-W/2+.0011,0,.0014,H-.001),('right',W/2-.0011,0,.0014,H-.001)): box('Label border '+n,x,-T/2-.00028,z,w,h,.0003,white,0)
    import os; fp='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'; fp=os.path.join(os.path.dirname(__file__),'..','data','LiberationSerif-Bold.ttf') if not os.path.exists(fp) else fp; font=bpy.data.fonts.load(fp)
    dg=bpy.context.evaluated_depsgraph_get()
    for t,z,sz,wd in(('weeping katsura tree',.0245,.0098,.064),('Cercidiphyllum',.0128,.0148,.080),('japonicum',.0002,.0148,.054),('(Weeping Group)',-.0133,.0148,.089),('CERCIDIPHYLLACEAE',-.0251,.0080,.068),('632/9',-.0302,.0052,.0105)):
        cu=bpy.data.curves.new(t,'FONT'); cu.body=t; cu.font=font; cu.size=sz; cu.align_x='CENTER'; cu.extrude=.00012; cu.resolution_u=5; o=bpy.data.objects.new('tmp',cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q=bpy.data.objects.new('Text: '+t,me); G.objects.link(q); q.parent=e
        me.materials.clear(); me.materials.append(white); w=max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices); q.scale=(wd/w,1,1) if w else (1,1,1); q.rotation_euler=(math.pi/2,0,0); q.location=(.046 if '632' in t else 0,-T/2-.0005,z-sz*.12)
    st=box('Stake',.004,.0035,-(hz+.12)/2-.01,.0125,hz+.12,.004,black,.0006); e.location=(g[0],g[1],hz); e.rotation_euler=(-.10,.03,.10); st.rotation_euler=(.09,-.10,0); st.location=(-.012,-.010,0); return e
def backdrop(c,mat):
    """bare woodland on the skyline, generated with the same strand routine"""
    R=random.Random(4); grow.R.seed(77); src=bpy.data.collections.new('Backdrop trees (source)'); objs=[]
    for k in range(4):
        St=[]; H=R.uniform(13,17); p,q=grow.strand((0,0,-.2),(R.uniform(-.05,.05),0,1),H,R.uniform(.2,.3),.02,0,.12,.45,ground=-9); St.append((p,q))
        def side(p,q,lv):
            for i in range(int(len(p)*(.28 if lv==0 else .15)),len(p)):
                for _ in range(1 if lv==0 else R.choice([0,1,1,1,2])):
                    a=R.uniform(0,6.3); T=grow.nrm(tuple(p[i][z]-p[i-1][z] for z in range(3))); d=grow.nrm((T[0]*.6+math.cos(a)*.8,T[1]*.6+math.sin(a)*.8,T[2]*.6+.25)); L=(H*.42*(1-.6*i/len(p)) if lv==0 else .5*len(p)*(.35 if lv==1 else .25)*(1-.5*i/len(p)))*R.uniform(.6,1.1)
                    if L<.3: continue
                    pp,qq=grow.strand(p[i],d,L,q[i]*.55,.006,-.06,.35,.35 if lv==0 else .25,ground=-9); St.append((pp,qq))
                    if lv<3: side(pp,qq,lv+1) if len(St)<7000 else None
        side(p,q,0); o=curves('Backdrop tree %d'%k,[len(s[0]) for s in St],np.concatenate([s[0] for s in St]),np.concatenate([s[1] for s in St]),src,1); nodes.attach(o,S['twigs'],Material=mat,Render_sides=4,Bud_amount=0.,Leaves=S['src_leaf'],Leaf_spring=S['bk'][0],Leaf_summer=S['bk'][1],Leaf_autumn=S['bk'][2],Leaf_size=1.25,Leaf_spacing=.16,Leaf_amount=.8,Leaf_max_twig_radius=.05,Realize_leaves=True); objs.append(o)
    n=620; a=np.array([R.uniform(0,6.283) for _ in range(n)]); d=np.array([35+42*R.random()**1.25 for _ in range(n)]); d=np.where(np.sin(a)<-.15,64+(d-35)*.5,d); P=np.c_[np.cos(a)*d,np.sin(a)*d]; sz=[R.uniform(.62,1.12) for _ in range(n)]; pk=[R.randrange(4) for _ in range(n)]
    P=np.vstack([P,[(-11.3,5.6),(11.5,15.5),(-13,24),(16,27)]]); sz+=[1.12,.62,.9,.9]; pk+=[1,2,0,3]      # the big tree at left and the one behind at right in the photo
    scatter('Backdrop woodland',np.c_[P,far_h(P)],np.c_[np.zeros((len(P),2)),np.arange(len(P))*2.4],sz,pk,src,c,.3); return objs
def far_h(P):
    r=np.hypot(P[:,0],P[:,1]); t=np.clip((r-31)/45,0,1); return -.012+5.2*t*t*(3-2*t)
def paths(xy):
    """asphalt paths traced from the photo; returns 0..1 mask"""
    from scipy.spatial import cKDTree; m=np.zeros(len(xy)); s=lambda v:np.clip(v,0,1)
    a,b=ground_px(1640,2576)[:2],ground_px(1932,2290)[:2]; n=np.array([-(b-a)[1],(b-a)[0]]); n/=np.linalg.norm(n); d=(xy-a)@n; m=np.maximum(m,s(-d/.03)*(xy[:,1]<-3)*(d>-2.6)*(xy[:,0]>0))
    for L,w in(([ground_px(*p)[:2] for p in((-500,1880),(0,1735),(160,1690),(300,1652),(420,1622),(520,1604))],1.05),([(-60,26),(-25,27.5),(0,29),(30,33),(60,38)],1.1)):
        L=np.array(L); u=np.linspace(0,1,900); k=np.linspace(0,1,len(L)); C=np.c_[np.interp(u,k,L[:,0]),np.interp(u,k,L[:,1])]; from scipy.ndimage import gaussian_filter1d as g; C=g(C,25,axis=0,mode='nearest'); d,_=cKDTree(C).query(xy); m=np.maximum(m,s((w-d)/.12+.5))
    return m
SKIES={0:dict(hz='#cfdbe8',zn='#dfe8f3',cl=(.78,1.1),sun=1.1,ang=1.2,col=(1,.97,.93),rot=(42,-32),exp=.72),1:dict(hz='#dfe8f0',zn='#8fb8e6',cl=(.9,1.12),sun=4.4,ang=.06,col=(1,.95,.86),rot=(46,-50),exp=.22),
       2:dict(hz='#d6e6f2',zn='#5b97dc',cl=(.8,1.25),sun=4.4,ang=.02,col=(1,.95,.87),rot=(40,-52),exp=.12),3:dict(hz='#e6e6e2',zn='#6f9fd8',cl=(.9,1.1),sun=5.2,ang=.03,col=(1,.86,.68),rot=(56,-52),exp=.12)}
def set_season(k):
    """0 winter, 1 spring, 2 summer, 3 autumn: foliage, ground litter, sky and sun"""
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='NODES' and m.node_group and m.node_group.name.startswith('Katsura twigs'):
                i=next(i.identifier for i in m.node_group.interface.items_tree if i.name=='Season'); getattr(m.properties.inputs,i).value=k; o.update_tag()
    for n,v in(('Fallen oak leaves',(0,3)),('Fallen katsura leaves',(3,))):
        o=bpy.data.objects.get(n)
        if o: o.hide_render=o.hide_viewport=k not in v
    q=SKIES[k]; t=bpy.context.scene.world.node_tree; e=next(n for n in t.nodes if n.type=='VALTORGB').color_ramp.elements; e[0].color=mats.lin(q['hz']); e[1].color=mats.lin(q['zn']); r=next(n for n in t.nodes if n.type=='MAP_RANGE'); r.inputs[3].default_value,r.inputs[4].default_value=q['cl']
    s=bpy.data.objects['Bright patch of cloud']; s.data.energy,s.data.angle,s.data.color=q['sun'],q['ang'],q['col']; s.rotation_euler=(math.radians(q['rot'][0]),0,math.radians(q['rot'][1])); bpy.context.scene.view_settings.exposure=q['exp']; bpy.context.view_layer.update()
def world():
    w=bpy.data.worlds.new('Overcast'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground'); g=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); r=t.nodes.new('ShaderNodeValToRGB'); n=t.nodes.new('ShaderNodeTexNoise'); mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; r2=t.nodes.new('ShaderNodeMapRange')
    L=t.links; L.new(g.outputs['Generated'],s.inputs[0]); L.new(s.outputs[2],r.inputs[0]); e=r.color_ramp.elements; e[0].position=.0; e[0].color=mats.lin('#d3dae2'); e[1].position=.75; e[1].color=mats.lin('#e6ebf1')
    n.inputs['Scale'].default_value=1.6; n.inputs['Detail'].default_value=5; L.new(g.outputs['Generated'],n.inputs['Vector']); L.new(n.outputs[0],r2.inputs[0]); r2.inputs[1].default_value=.3; r2.inputs[2].default_value=.7; r2.inputs[3].default_value=.86; r2.inputs[4].default_value=1.06
    on=[i for i in mx.inputs if i.enabled]; on[0].default_value=1; L.new(r.outputs[0],on[1]); L.new(r2.outputs[0],on[2]); L.new(next(q for q in mx.outputs if q.enabled),bg.inputs[0]); bg.inputs[1].default_value=1.0
    if not bg.outputs[0].is_linked: o=t.nodes.get('World Output') or t.nodes.new('ShaderNodeOutputWorld'); L.new(bg.outputs[0],o.inputs[0])
    u=bpy.data.lights.new('Bright patch of cloud','SUN'); u.energy=1.1; u.angle=1.2; u.color=(1,.97,.93); o=bpy.data.objects.new(u.name,u); bpy.context.scene.collection.objects.link(o); o.rotation_euler=(math.radians(42),0,math.radians(-32))
def create(voxel=.0082,setting=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.unit_settings.system='METRIC'; Z=grow.DATA; rs=np.random.default_rng(12)
    S['twigs']=nodes.twig_group(); S['scatter']=nodes.scatter_group()
    MB=mats.bark(); MT=mats.twig('Twig bark','#b0a69d','#8d7570','#5c5350'); MU=mats.bud(); MN=mats.simple('Node and spur bark','#957f70','#b3a392',900,.75,.3)
    tree=coll('Weeping katsura'); src=bpy.data.collections.new('Sources (instanced parts)'); S['src']=src
    ML1=mats.foliage('Leaf spring',['#a45a56','#b56f58','#bd8a5e','#a9a062'],'#d89a78',.45,.42); ML2=mats.foliage('Leaf summer',['#64896a','#769c74','#88ab7c','#a3bd84'],'#bdd3a4',.45,.5); ML3=mats.foliage('Leaf autumn',['#e2a043','#edb84c','#f0c95e','#e58f4e','#c9c05e'],'#f6dc92',.5,.5); S['leafmats']={1:ML1,2:ML2,3:ML3}
    cv=bpy.data.collections.new('Katsura leaf pairs'); [(lambda h:mesh('Leaf pair %d'%i,h[0],h[1],dict(bt=h[2]),mat=ML2,coll=cv))(parts.leaf_pair(np.random.default_rng(i))) for i in range(12)]
    S['src_leaf']=bpy.data.collections.new('Leaf sprays (distance)'); [mesh('Leaf spray %d'%i,*parts.leaf_spray(np.random.default_rng(i)),smooth=False,mat=ML2,coll=S['src_leaf']) for i in range(6)]; S['bk']=[mats.foliage('Wood spring',['#7f9a4e','#93ac5a','#a8ad62','#9c7f58'],'#a8b878',.4),mats.foliage('Wood summer',['#587a48','#688c54','#7a9c5e','#8ba86a'],'#94b07a',.4),mats.foliage('Wood autumn',['#8a4a2c','#b06a34','#c08a3e','#7f7a3c'],'#c89a58',.35)]
    LV=dict(Leaves=cv,Leaf_spring=ML1,Leaf_summer=ML2,Leaf_autumn=ML3)
    # small parts that get instanced
    cb=bpy.data.collections.new('Bud nodes'); cs=bpy.data.collections.new('Spur shoots')
    for i,(l,r) in enumerate([(1,1),(1.08,.95),(.92,1.05),(1,1),(1.05,.8),(.9,.0),(1,1.1),(.85,.9)]): V,F,t,mi=parts.bud_node('b',np.random.default_rng(i),l,r); mesh('Bud node %d'%i,V,F,dict(bt=t),mats=[MU,MN],mi=mi,coll=cb)
    for i in range(4): V,F,t,mi=parts.spur(np.random.default_rng(i)); mesh('Spur shoot %d'%i,V,F,dict(bt=t),mats=[MU,MN],mi=mi,coll=cs)
    # wood
    w=wood.make(Z,voxel); S['wood']=w; mesh('Trunk and limbs',w['v'],w['f'],dict(bark_co=w['co'],crev=w['crev'],limb_r=w['r'],scar=w['scar'],plate=w['plate']),mat=MB,coll=tree); bark_flakes(w,tree,MB)
    tl=w['tails']; o=curves('Branches',np.r_[Z['bn'],[len(t[0]) for t in tl]],np.vstack([Z['bp']]+[t[0] for t in tl]),np.concatenate([Z['br']]+[t[1] for t in tl]),tree,4); nodes.attach(o,S['twigs'],Material=MT,Bud_nodes=cb,Spur_shoots=cs,Render_sides=9,Thickness=1.1,**LV)
    o=curves('Twigs',Z['tn'],Z['tp'],Z['tr'],tree,3); nodes.attach(o,S['twigs'],Material=MT,Bud_nodes=cb,Spur_shoots=cs,Render_sides=6,Thickness=1.15,**LV)
    if setting:
        st=coll('Setting'); O=bed_outline(); MG=mats.ground()
        MP=dict(path=0); a=np.arange(-7.6,7.61,.032); b=np.arange(-8.6,5.0,.032); X,Y=np.meshgrid(a,b); xy=np.c_[X.ravel(),Y.ravel()]; db=bed_dist(xy,O); h,bed=height(xy,db); nx=len(a); i=np.arange(len(xy)).reshape(len(b),nx); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        ed=np.minimum.reduce([X.ravel()+7.6,7.6-X.ravel(),Y.ravel()+8.6,b[-1]-Y.ravel()]); h=np.where(ed<.3,h*ed/.3-.012*(1-ed/.3),h); mesh('Mulch bed and near lawn',np.c_[xy,h],q,dict(bed=bed,path=paths(xy),wood=np.zeros(len(xy))),mat=MG,coll=st)
        x0,x1,y0,y1=a[0],a[-1],b[0],b[-1]; A=np.r_[np.linspace(-120,-34,30)[:-1],np.arange(-34,x0,.14),np.linspace(x0,x1,30),np.arange(x1+.14,34,.14),np.linspace(34,120,30)]; B=np.r_[np.linspace(-120,-12,24)[:-1],np.linspace(-12,y0,12),np.linspace(y0,y1,24)[1:],np.arange(y1+.12,38,.14),np.linspace(38,120,30)]
        X2,Y2=np.meshgrid(A,B); x2=np.c_[X2.ravel(),Y2.ravel()]; i=np.arange(len(x2)).reshape(len(B),-1); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); cc=x2[q].mean(1); q=q[~((cc[:,0]>x0)&(cc[:,0]<x1)&(cc[:,1]>y0)&(cc[:,1]<y1))]
        rr=np.hypot(*x2.T); wd=np.clip((rr-34+2.5*fbm(np.c_[x2*.12,rr*0],3))/4,0,1); mesh('Far lawn and wood floor',np.c_[x2,far_h(x2)],q,dict(bed=np.zeros(len(x2)),path=paths(x2),wood=wd),mat=MG,coll=st)
        cl=bpy.data.collections.new('Oak leaves (source)'); ML=mats.leaf(); [mesh('Oak leaf %d'%i,*(lambda r:(r[0],r[1],dict(vein=r[2])))(parts.oak_leaf(np.random.default_rng(40+i))),mat=ML,coll=cl) for i in range(10)]
        cc=bpy.data.collections.new('Mulch chips (source)'); mc=[mats.simple('Mulch chip dark','#2b211b','#57453a',60,var=('#1d1613',.6)),mats.simple('Mulch chip pale','#8d7258','#b99c7c',60,var=('#6e5644',.7))]
        for i in range(12): r=np.random.default_rng(i); V,F=parts.chip(r); mesh('Chip %d'%i,V,F,smooth=False,mat=mc[i>=10],coll=cc)
        cp=bpy.data.collections.new('Pebbles (source)'); mp=mats.simple('Pebble','#8b8d8e','#b9bbba',30,.7,var=('#6f6a66',.7)); [mesh('Pebble %d'%i,*parts.stone(np.random.default_rng(i)),mat=mp,coll=cp) for i in range(5)]
        ct=bpy.data.collections.new('Turf tufts (source)'); mg=mats.grass(); [mesh('Tuft %d'%i,V,F,dict(bt=np.array(t)),mat=mg,coll=ct) for i,(V,F,t) in enumerate(parts.tuft(np.random.default_rng(i)) for i in range(8))]
        cs2=bpy.data.collections.new('Source'); 
        def put(xy): d=bed_dist(xy,O); return np.c_[xy,height(xy,d)[0]],d
        box=lambda n,x0,x1,y0,y1:np.c_[rs.uniform(x0,x1,n),rs.uniform(y0,y1,n)]
        P,d=put(box(52000,-6.3,6.3,-5.6,3.6)); k=d>.0; P=P[k]; n=len(P); scatter('Mulch chips',P+[0,0,.004],np.c_[rs.normal(0,.35,(n,2)),rs.uniform(0,6.3,n)],np.exp(rs.normal(-4.05,.45,n)),rs.integers(0,12,n),cc,st,.15)
        P,d=put(box(900,-6,6,-5.5,3.4)); P=P[d>0]; n=len(P); scatter('Pebbles',P+[0,0,.004],rs.uniform(0,6.3,(n,3)),rs.uniform(.008,.032,n),rs.integers(0,5,n),cp,st)
        # leaves: thick drift on the near-left bed edge, thinner drift behind, strays on mulch and lawn
        t=rs.uniform(0,1,2600); e=O[(t*len(O)).astype(int)]; keep=rs.uniform(0,1,2600)<np.where((e[:,1]<-1.5)&(e[:,0]<-.9),1.,np.where(e[:,1]>1.2,.5,.16)); e=e[keep]; e=e+rs.normal(0,.13,e.shape)+np.where((e[:,0]<-2.6)&(e[:,1]<0),rs.uniform(-.1,.5,len(e)),0)[:,None]*[-.4,-.5]
        L=np.vstack([e,box(230,-5.5,5.5,-4.8,3),np.c_[rs.uniform(-6,6,240),rs.uniform(-8.3,-2.5,240)],box(300,-7.5,7.5,2.6,4.9)]); P,d=put(L); n=len(P); r=np.hypot(P[:,0],P[:,1])>.35; pile=np.where(np.arange(n)<len(e),rs.uniform(.0,.07,n),rs.uniform(.004,.012,n))+np.where(d<0,.034,0)
        sz=rs.uniform(.055,.115,n); scatter('Fallen oak leaves',(P+np.c_[np.zeros((n,2)),pile+sz*.05])[r],np.c_[rs.normal(0,.30,(n,2)),rs.uniform(0,6.3,n)][r],sz[r],rs.integers(0,10,n)[r],cl,st)
        # turf: dense in the reference foreground, open elsewhere
        N=60000; dd=2.0*(8.5/2.0)**rs.uniform(0,1,N)**.9; u=rs.uniform(-.60,.60,N); A=np.c_[cam.CX+u*dd*1.02,-cam.D+dd]; B=box(62000,-9,9,-9,6.5); P=np.vstack([A,B]); d=bed_dist(P,O); k=(paths(P)<.4)&(d<-.015)&((np.arange(len(P))>=N)|(P[:,1]>-8.55)); P=P[k]; inn=(abs(P[:,0])<7.5)&(P[:,1]>-8.5)&(P[:,1]<4.9); z=np.where(inn,height(P,d[k])[0],-.012); n=len(P)
        scatter('Turf',np.c_[P,z],np.c_[rs.normal(0,.1,(n,2)),rs.uniform(0,6.3,n)],rs.uniform(.65,1.12,n),rs.integers(0,8,n),ct,st,.06)
        # shed twigs lying on the mulch
        St=[]; grow.R.seed(5); Rr=grow.R
        while len(St)<150:
            x,y=Rr.uniform(-5,5),Rr.uniform(-4.4,2.8)
            if bed_dist(np.array([[x,y]]),O)[0]<.2 or math.hypot(x,y)<.5: continue
            a=Rr.uniform(0,6.3); r0=Rr.choice([.002,.002,.003,.004,.006,.008]); p,q=grow.strand((x,y,.006+r0),(math.cos(a),math.sin(a),0),Rr.uniform(.12,.75),r0,r0*.6,0,.9,.04,ground=-1); p=[(i[0],i[1],.007+r0+.3*abs(i[2]-.006-r0)) for i in p]; St.append((p,q))
        o=curves('Shed twigs',[len(s[0]) for s in St],np.concatenate([s[0] for s in St]),np.concatenate([s[1] for s in St]),st,3); nodes.attach(o,S['twigs'],Material=mats.twig('Shed twig','#b5ada1','#a08c78','#8d857b'),Render_sides=8,Bud_amount=0.)
        S['label']=label(st); back=coll('Backdrop'); backdrop(back,mats.distant())
        # autumn only: the tree's own leaves on the ground beneath it
        ck=bpy.data.collections.new('Fallen katsura leaves (source)'); [(lambda h:mesh('Fallen katsura %d'%i,h[0][:,[1,2,0]],h[1],dict(bt=h[2]),mat=S['leafmats'][3],coll=ck))(parts.heart(np.random.default_rng(i),1.,np.random.default_rng(i+9).uniform(.1,.9))) for i in range(8)]
        P,d=put(np.c_[rs.normal(0,2.6,15000),rs.normal(-.2,2.2,15000)]); P=P[(P[:,1]<4.6)&(P[:,1]>-7)&(abs(P[:,0])<7)]; n=len(P); scatter('Fallen katsura leaves',P+[0,0,.012],np.c_[rs.normal(0,.3,(n,2)),rs.uniform(0,6.3,n)],rs.uniform(.045,.075,n),rs.integers(0,8,n),ck,st)
    world(); 
    for s in SHOTS: add_camera(s)
    for f in list(bpy.data.fonts): bpy.data.fonts.remove(f)          # lettering is already mesh
    import inspect; t=bpy.data.texts.new('season.py'); t.write('# Pick a season, then press Run Script (Alt+P). 0 winter, 1 spring, 2 summer, 3 autumn\nSEASON = 2\n\nimport bpy, math\n'+inspect.getsource(mats.lin)+'class mats: lin = staticmethod(lin)\nSKIES = '+repr(SKIES)+'\n'+inspect.getsource(set_season)+'set_season(SEASON)\n')
    set_season(0); sc.camera=bpy.data.objects[SHOTS[0]['key']]; settings(1449,1932,64,.03); return S
def add_camera(s):
    c=bpy.data.cameras.new(s['key']); c.clip_start=.01; c.clip_end=400; o=bpy.data.objects.new(s['key'],c); k=bpy.data.collections.get('Cameras') or coll('Cameras'); k.objects.link(o); w,h=s['size']
    c.sensor_fit='VERTICAL' if h>w else 'HORIZONTAL'; c.sensor_height=c.sensor_width=24
    if s['loc']=='photo': o.location=(cam.CX,-cam.D,cam.EYE); o.rotation_euler=(math.pi/2+cam.TILT,0,0); c.lens=cam.F/cam.H*24; return
    from mathutils import Vector
    if s['loc']=='bud':
        # find a clean twig near the label, about 0.45 m up, and look at it side-on from 16 cm
        Z=grow.DATA; o0=np.r_[0,np.cumsum(Z['tn'])]; i=int(np.argmin([1e9 if n<8 else np.linalg.norm(Z['tp'][a+n//2]-[.15,-2.9,.47])+(5 if abs(Z['tp'][a+n//2+1][2]-Z['tp'][a+n//2][2])<.035 else 0) for a,n in zip(o0,Z['tn'])])); t=Vector([float(q) for q in Z['tp'][o0[i]+Z['tn'][i]//2]]); loc=t+Vector((.03,-.20,.035)); lens=38; fs,fo=9.,t
    else: loc,t,lens,fs,fo=Vector(s['loc']),Vector(s['tgt']),s['lens'],s.get('fstop'),s.get('focus')
    if s.get('clear'):      # nudge the camera to a spot with no twig right in front of the lens
        from scipy.spatial import cKDTree; Z=grow.DATA; k=cKDTree(np.vstack([Z['tp'],Z['bp'],Z['lp']])); rs=np.random.default_rng(1); C=np.array(loc)+np.vstack([[0,0,0],rs.normal(0,s['clear'],(400,3))]); C=C[C[:,2]>.45]; f=np.array(t)-C; f/=np.linalg.norm(f,axis=1)[:,None]
        loc=Vector([float(q) for q in C[np.argmax(np.min([k.query(C+f*h)[0]/(.05+h*.35) for h in(0.,.12,.25,.4,.6)],axis=0))]]); c.clip_start=.10
    o.location=loc; o.rotation_euler=(t-loc).to_track_quat('-Z','Y').to_euler(); c.lens=lens
    if fs: c.dof.use_dof=True; c.dof.aperture_fstop=fs; c.dof.focus_distance=(Vector(fo)-loc).length
def device(want='auto'):
    """fastest renderer present: OptiX or CUDA (NVIDIA, Colab), Metal (Mac), HIP, oneAPI, else the CPU. Returns its name."""
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
    if want=='cpu': return 'CPU'
    p=bpy.context.preferences.addons['cycles'].preferences; kinds=[k[0] for k in p.get_device_types(bpy.context)]; seen=[]
    for k in('OPTIX','CUDA','METAL','HIP','ONEAPI'):
        if k not in kinds: continue
        try: p.compute_device_type=k; p.refresh_devices()
        except Exception as e: seen.append('%s: %s'%(k,e)); continue
        d=[x for x in p.devices if x.type==k]
        if not d: continue
        for x in p.devices: x.use=x.type==k
        sc.cycles.device='GPU'; sc.cycles.denoising_use_gpu=True; return k+': '+', '.join(x.name for x in d)
    if want=='gpu': raise SystemExit('Error: no graphics card that Blender can use. In Colab choose Runtime > Change runtime type > L4 GPU, then Run all. '+' | '.join(seen))
    return 'CPU'
def settings(w,h,spp,thr):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=thr; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.transmission_bounces=1; c.transparent_max_bounces=4; c.caustics_reflective=c.caustics_refractive=False
    try: sc.cycles_curves.shape='THICK'; sc.cycles_curves.subdivisions=2
    except (AttributeError,TypeError): pass
    r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100; r.use_persistent_data=True; r.film_transparent=False; v=sc.view_settings; v.view_transform='AgX'; v.look='AgX - Medium High Contrast'
