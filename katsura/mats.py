"""Shaders. All colours are sRGB hex, sampled by eye from the two reference photos."""
import bpy
def lin(h,a=1):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(a,)
class M:
    def __init__(s,name,rough=.8,spec=.3):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.n=s.t.nodes; s.b=s.n.get('Principled BSDF') or s.n.new('ShaderNodeBsdfPrincipled')
        s.b.inputs['Roughness'].default_value=rough; s.b.inputs['Specular IOR Level'].default_value=spec; s.x=-300
    def add(s,k,ins={},**p):
        n=s.n.new(k); n.location=(s.x,0); s.x-=40
        for a,v in p.items(): setattr(n,a,v)
        for a,v in ins.items(): s.set(n.inputs[a],v)
        return n
    def set(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        elif isinstance(v,str): i.default_value=lin(v)
        else: i.default_value=v
    def attr(s,name): return s.add('ShaderNodeAttribute',attribute_name=name)
    def noise(s,scale,vec=None,detail=4,rough=.55,dist=0):
        n=s.add('ShaderNodeTexNoise',{'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist})
        if vec is not None: s.set(n.inputs['Vector'],vec)
        return n.outputs[0]
    def map(s,vec,scale): return s.add('ShaderNodeMapping',{'Vector':vec,'Scale':scale}).outputs[0]
    def rng(s,v,a,b,c=0,d=1): return s.add('ShaderNodeMapRange',{'Value':v,'From Min':a,'From Max':b,'To Min':c,'To Max':d}).outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.add('ShaderNodeMix',data_type='RGBA',blend_type=mode); 
        on=[i for i in n.inputs if i.enabled]; s.set(on[0],f); s.set(on[1],a); s.set(on[2],b); return next(o for o in n.outputs if o.enabled)
    def math(s,op,a,b=0):
        n=s.add('ShaderNodeMath',operation=op); s.set(n.inputs[0],a); s.set(n.inputs[1],b); return n.outputs[0]
    def bump(s,h,dist,strength=1):
        n=s.add('ShaderNodeBump',{'Height':h,'Distance':dist,'Strength':strength}); s.set(s.b.inputs['Normal'],n.outputs[0])
    def color(s,c): s.set(s.b.inputs['Base Color'],c)
def bark():
    m=M('Bark',.88,.2); co=m.attr('bark_co').outputs['Vector']; cre=m.attr('crev').outputs['Fac']; r=m.attr('limb_r').outputs['Fac']; sc=m.attr('scar').outputs['Fac']; pl=m.attr('plate').outputs['Fac']
    pos=m.add('ShaderNodeNewGeometry').outputs['Position']
    fib=m.noise(1,m.map(co,(140,140,16)),6,.62); pat=m.noise(1.6,pos,3); blot=m.noise(7,pos,4)
    old=m.mix(m.rng(fib,.3,.72),'#6e6156','#a09283'); old=m.mix(m.rng(pl,.2,.9,0,.45),old,'#b0a190'); old=m.mix(m.rng(pat,.42,.66,0,.5),old,'#6f6650')
    yng=m.mix(m.rng(fib,.3,.7),'#665d55','#9a9086'); yng=m.mix(m.rng(blot,.5,.72,0,.7),yng,'#a49b8e')
    c=m.mix(m.rng(r,.03,.10),yng,old); lic=m.noise(38,pos,3); c=m.mix(m.rng(lic,.62,.70,0,.35),c,'#a6a898')
    c=m.mix(m.math('MULTIPLY',cre,.88),c,'#231c18')
    age=m.noise(1,m.map(pos,(60,60,60)),5); chk=m.noise(1,m.map(pos,(18,18,34)),5,.6)
    face=m.mix(m.rng(chk,.35,.68),'#b0a688','#dad0b2'); face=m.mix(m.rng(age,.52,.7,0,.6),face,'#8d8468')
    m.color(m.mix(sc,c,face)); lent=m.noise(1,m.map(co,(45,45,190)),2)
    h=m.math('ADD',m.math('MULTIPLY',fib,.7),m.math('MULTIPLY',m.rng(lent,.62,.74),.35)); m.bump(h,.006,.75); return m.m
def twig(name,pale,tan,dark):
    m=M(name,.7,.35); r=m.attr('tw_r').outputs['Fac']; co=m.attr('tw_co').outputs['Vector']; pos=m.add('ShaderNodeNewGeometry').outputs['Position']
    n=m.noise(9,pos,3); f=m.noise(1,m.map(pos,(420,420,420)),3)
    c=m.mix(m.rng(r,.0013,.0032),tan,pale); c=m.mix(m.rng(r,.006,.013),c,dark); c=m.mix(m.rng(n,.4,.7,0,.45),c,dark); c=m.mix(m.rng(f,.60,.70,0,.7),c,'#c9c0b2')
    rnd=m.add('ShaderNodeObjectInfo').outputs['Random']; m.color(c); m.bump(f,.0006,.6); return m.m
def simple(name,a,b,scale,rough=.8,spec=.3,var=None,bump=None,coord='Object',sss=0):
    m=M(name,rough,spec); v=m.add('ShaderNodeTexCoord').outputs[coord]; n=m.noise(scale,v,5); c=m.mix(m.rng(n,.33,.67),a,b)
    if var: 
        rnd=m.add('ShaderNodeObjectInfo').outputs['Random']; c=m.mix(rnd,c,var,'MIX') if not isinstance(var,tuple) else m.mix(m.rng(rnd,0,1,0,var[1]),c,var[0])
    m.color(c)
    if bump: m.bump(n,bump,.8)
    return m.m
def bud():
    m=M('Bud scales (crimson)',.33,.55); v=m.attr('bt').outputs['Fac']; rnd=m.add('ShaderNodeObjectInfo').outputs['Random']
    c=m.mix(v,'#8a3430','#4a1220'); c=m.mix(m.rng(rnd,0,1,0,.55),c,'#6d1a26'); m.color(c); m.b.inputs['Coat Weight'].default_value=.25; return m.m
def ground():
    m=M('Ground: mulch and turf',.95,.15); pos=m.add('ShaderNodeNewGeometry').outputs['Position']; bed=m.attr('bed').outputs['Fac']
    a=m.noise(55,pos,8,.7); b=m.noise(6,pos,4); g1=m.noise(1,m.map(pos,(90,90,90)),4); g2=m.noise(1.3,pos,3); g3=m.noise(.11,pos,3)
    mul=m.mix(m.rng(a,.35,.68),'#1c1512','#4a3b32'); mul=m.mix(m.rng(b,.45,.7,0,.4),mul,'#2a211c')
    tf=m.mix(m.rng(g1,.3,.7),'#435c30','#66824a'); tf=m.mix(m.rng(g2,.4,.7,0,.5),tf,'#748e50'); tf=m.mix(m.rng(g3,.45,.7,0,.35),tf,'#8b985a')
    pa=m.attr('path').outputs['Fac']; wd=m.attr('wood').outputs['Fac']; asp=m.mix(m.rng(a,.3,.7),'#7d7c80','#a3a1a6'); lit=m.mix(m.rng(m.noise(3,pos,6,.7),.35,.65),'#5a5048','#83766a')
    c=m.mix(wd,tf,lit); c=m.mix(pa,c,asp); m.color(m.mix(bed,c,mul)); m.bump(m.math('ADD',a,m.math('MULTIPLY',g1,.6)),.012,.9); return m.m
def grass():
    m=M('Grass',.55,.35); t=m.attr('bt').outputs['Fac']; rnd=m.add('ShaderNodeObjectInfo').outputs['Random']; pos=m.add('ShaderNodeNewGeometry').outputs['Position']
    c=m.mix(t,'#3f6030','#7c9e5c'); c=m.mix(m.rng(rnd,.0,1,0,.5),c,'#5b803f'); c=m.mix(m.rng(m.noise(1.1,pos,3),.45,.7,0,.45),c,'#8aa060'); c=m.mix(m.rng(rnd,.93,.95),c,'#a2985f')
    m.color(c); m.b.inputs['Transmission Weight'].default_value=0; return m.m
def leaf():
    m=M('Fallen oak leaf',.7,.3); rnd=m.add('ShaderNodeObjectInfo').outputs['Random']; v=m.add('ShaderNodeTexCoord').outputs['Object']; n=m.noise(22,v,5); vein=m.attr('vein').outputs['Fac']
    r=m.add('ShaderNodeValToRGB',{'Fac':rnd}); e=r.color_ramp.elements; e[0].color=lin('#d8bd98'); e[1].color=lin('#84583f')
    for p,h in((.3,'#c9a57e'),(.6,'#b98e64'),(.82,'#a06c4a')): q=e.new(p); q.color=lin(h)
    c=m.mix(m.rng(n,.42,.7,0,.6),r.outputs[0],'#7d5a40'); c=m.mix(m.math('MULTIPLY',vein,.55),c,'#d9c09a'); m.color(c); m.bump(m.math('SUBTRACT',n,vein),.002,.7); return m.m
def flat(name,h,rough=.5,spec=.4): m=M(name,rough,spec); m.color(h); return m.m

def foliage(name,cols,vein,trans=.38,rough=.5):
    """thin leaf with light passing through; colour varies leaf to leaf and in broad patches over the crown"""
    m=M(name,rough,.35); rnd=m.add('ShaderNodeObjectInfo').outputs['Random']; pos=m.add('ShaderNodeNewGeometry').outputs['Position']; v=m.attr('bt').outputs['Fac']; big=m.noise(1.1,pos,3); f=m.math('ADD',m.math('MULTIPLY',rnd,.62),m.math('MULTIPLY',m.rng(big,.3,.7),.38))
    r=m.add('ShaderNodeValToRGB',{'Fac':f}); e=r.color_ramp.elements; e[0].color=lin(cols[0]); e[1].color=lin(cols[-1])
    for i,h in enumerate(cols[1:-1]): q=e.new((i+1)/(len(cols)-1)); q.color=lin(h)
    c=m.mix(m.math('MULTIPLY',v,.35),r.outputs[0],vein); m.color(c); t=m.add('ShaderNodeBsdfTranslucent'); m.set(t.inputs['Color'],c); x=m.add('ShaderNodeMixShader'); x.inputs[0].default_value=trans; m.t.links.new(m.b.outputs[0],x.inputs[1]); m.t.links.new(t.outputs[0],x.inputs[2]); o=next(n for n in m.n if n.type=='OUTPUT_MATERIAL'); m.t.links.new(x.outputs[0],o.inputs[0]); return m.m

def distant():
    """bark seen through haze that thickens with distance"""
    m=M('Distant wood',.95,.1); d=m.add('ShaderNodeCameraData').outputs['View Z Depth']; n=m.noise(.4,m.add('ShaderNodeNewGeometry').outputs['Position'],3); c=m.mix(m.rng(n,.35,.65),'#4a443f','#77706a'); m.color(m.mix(m.rng(d,16,95,0,.62),c,'#a9adb3')); return m.m
