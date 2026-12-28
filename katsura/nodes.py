"""Geometry-node groups: twigs from curves (with buds at every node) and a point scatterer."""
import bpy
class G:
    def __init__(s,name,ins):
        s.g=bpy.data.node_groups.new(name,'GeometryNodeTree'); s.g.is_modifier=True; I=s.g.interface
        I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        for n,t,d,*mm in ins:
            q=I.new_socket(n,in_out='INPUT',socket_type='NodeSocket'+t)
            if d is not None: q.default_value=d
            if mm: q.min_value,q.max_value=mm
        s.i=s.g.nodes.new('NodeGroupInput'); s.o=s.g.nodes.new('NodeGroupOutput'); s.x=200; s.i.location=(0,0)
    def n(s,k,ins={},**p):
        n=s.g.nodes.new(k); n.location=(s.x,(s.x*37)%500-250); s.x+=170
        for a,v in p.items(): setattr(n,a,v)
        for a,v in ins.items(): s.put(n.inputs[a],v)
        return n
    def put(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.g.links.new(v,i)
        else: i.default_value=v
    def math(s,op,a,b=0,**k): return s.n('ShaderNodeMath',{0:a,1:b},operation=op,**k).outputs[0]
    def cmp(s,op,a,b): return s.n('FunctionNodeCompare',{0:a,1:b},data_type='FLOAT',operation=op).outputs[0]
    def bo(s,op,a,b=False): return s.n('FunctionNodeBooleanMath',{0:a} if op=='NOT' else {0:a,1:b},operation=op).outputs[0]
    def rnd(s,a,b,seed): return s.n('FunctionNodeRandomValue',{'Min':a,'Max':b,'Seed':seed},data_type='FLOAT').outputs[0]
    def idx(s,t,i,v):
        n=s.n('GeometryNodeIndexSwitch',data_type=t)
        while len(n.index_switch_items)<len(v): n.index_switch_items.new()
        s.put(n.inputs[0],i)
        for k,q in enumerate(v): s.put(n.inputs[k+1],q)
        return n
    def end(s,x): s.g.links.new(x,s.o.inputs[0]); s.o.location=(s.x+100,0); return s.g
def twig_group():
    g=G('Katsura twigs',[('Material','Material',None),('Bud nodes','Collection',None),('Spur shoots','Collection',None),('Thickness','Float',1.,.2,3.),('Render sides','Int',7,3,24),('Render as mesh','Bool',False),('Bud spacing','Float',.03,.01,.5),('Bud size','Float',1.,.0,4.),('Bud amount','Float',.95,0.,1.),('Buds in viewport','Bool',False),('Season','Int',0,0,3),('Leaves','Collection',None),('Leaf spring','Material',None),('Leaf summer','Material',None),('Leaf autumn','Material',None),('Leaf amount','Float',.36,0.,1.),('Leaf size','Float',1.,.05,20.),('Leaf spacing','Float',.045,.01,3.),('Leaf max twig radius','Float',.0042,.0005,1.),('Realize leaves','Bool',False)])
    I=g.i.outputs; vp=g.n('GeometryNodeIsViewport').outputs[0]; r=g.n('GeometryNodeInputNamedAttribute',{'Name':'radius'},data_type='FLOAT').outputs[0]; rt=g.math('MULTIPLY',r,I['Thickness'])
    sides=g.n('GeometryNodeSwitch',{0:vp,1:I['Render sides'],2:3},input_type='INT').outputs[0]
    cap=g.n('GeometryNodeStoreNamedAttribute',{'Geometry':I['Geometry'],'Name':'tw_r','Value':rt},data_type='FLOAT',domain='POINT').outputs[0]
    prof=g.n('GeometryNodeCurvePrimitiveCircle',{'Resolution':sides,'Radius':1.}).outputs[0]
    me=g.n('GeometryNodeCurveToMesh',{'Curve':cap,'Profile Curve':prof,'Scale':rt,'Fill Caps':True}).outputs[0]
    me=g.n('GeometryNodeSetShadeSmooth',{0:me}).outputs[0]; me=g.n('GeometryNodeSetMaterial',{'Geometry':me,'Material':I['Material']}).outputs[0]
    seas=I['Season']; pick=lambda *v:(lambda n:n.outputs[0])(g.idx('FLOAT',seas,v)); amt=g.math('MULTIPLY',I['Leaf amount'],pick(0.,.9,1.,.62)); lsz=g.math('MULTIPLY',I['Leaf size'],pick(0.,.42,.84,.80))
    # native curves for rendering (round, light on memory); switch on 'Render as mesh' for export or sculpting
    cu=g.n('GeometryNodeSetMaterial',{'Geometry':g.n('GeometryNodeSetCurveRadius',{'Curve':cap,'Radius':rt}).outputs[0],'Material':I['Material']}).outputs[0]
    me=g.n('GeometryNodeSwitch',{0:g.bo('OR',vp,I['Render as mesh']),1:cu,2:me},input_type='GEOMETRY').outputs[0]
    show=g.bo('OR',g.bo('NOT',vp),I['Buds in viewport'])
    def inst(coll,length,lo,hi,seed,turn,unit,smin,smax):
        p=g.n('GeometryNodeCurveToPoints',{'Curve':I['Geometry'],'Length':length},mode='LENGTH'); R=g.n('GeometryNodeInputNamedAttribute',{'Name':'radius'},data_type='FLOAT').outputs[0]; RT=g.math('MULTIPLY',R,I['Thickness'])
        idx=g.n('GeometryNodeInputIndex').outputs[0]; an=g.math('ADD',g.math('MULTIPLY',idx,turn),g.rnd(-.4,.4,seed))
        q=g.n('FunctionNodeAxisAngleToRotation',{'Axis':(0,0,1),'Angle':an}).outputs[0]; ro=g.n('FunctionNodeRotateRotation',{0:p.outputs['Rotation'],1:q},rotation_space='LOCAL').outputs[0]
        sel=g.bo('AND',g.bo('AND',g.cmp('GREATER_THAN',R,lo),g.cmp('LESS_THAN',R,hi)),g.bo('AND',show,g.cmp('LESS_THAN',g.rnd(0.,1.,seed+1),g.math('MULTIPLY',I['Bud amount'],g.idx('FLOAT',I['Season'],(1.,.3,0.,.35)).outputs[0]))))
        sc=g.math('MULTIPLY',g.n('ShaderNodeClamp',{0:g.math('DIVIDE',RT,unit),1:smin,2:smax}).outputs[0],I['Bud size']); ci=g.n('GeometryNodeCollectionInfo',{'Collection':coll,'Separate Children':True,'Reset Children':True}).outputs[0]
        q=g.n('FunctionNodeRandomValue',{'Seed':seed+2},data_type='INT'); on=[i for i in q.inputs if i.enabled]; on[0].default_value,on[1].default_value=0,99; pk=next(x for x in q.outputs if x.enabled)
        pts=p.outputs[0]
        if unit==1.: # spurs sit on the bark surface
            v=g.n('FunctionNodeRotateVector',{0:g.n('ShaderNodeCombineXYZ',{0:g.math('MULTIPLY',RT,.8)}).outputs[0],1:ro}).outputs[0]; pts=g.n('GeometryNodeSetPosition',{'Geometry':pts,'Offset':v}).outputs[0]
        return g.n('GeometryNodeInstanceOnPoints',{'Points':pts,'Selection':sel,'Instance':ci,'Pick Instance':True,'Instance Index':pk,'Rotation':ro,'Scale':sc}).outputs[0]
    b=inst(I['Bud nodes'],I['Bud spacing'],.0,.0034,11,1.5708,.0016,.72,1.7); s=inst(I['Spur shoots'],g.math('MULTIPLY',I['Bud spacing'],2.1),.0034,.011,23,2.4,1.,1.,1.)
    # foliage: opposite pairs at the same kind of nodes, switched by Season (0 winter, 1 spring, 2 summer, 3 autumn)
    p=g.n('GeometryNodeCurveToPoints',{'Curve':I['Geometry'],'Length':I['Leaf spacing']},mode='LENGTH'); R=g.n('GeometryNodeInputNamedAttribute',{'Name':'radius'},data_type='FLOAT').outputs[0]
    q=g.n('FunctionNodeAxisAngleToRotation',{'Axis':(0,0,1),'Angle':g.rnd(0.,6.283,51)}).outputs[0]; ro=g.n('FunctionNodeRotateRotation',{0:p.outputs['Rotation'],1:q},rotation_space='LOCAL').outputs[0]
    sel=g.bo('AND',g.bo('AND',g.cmp('LESS_THAN',R,I['Leaf max twig radius']),show),g.cmp('LESS_THAN',g.rnd(0.,1.,52),amt)); ci=g.n('GeometryNodeCollectionInfo',{'Collection':I['Leaves'],'Separate Children':True,'Reset Children':True}).outputs[0]
    pk=g.n('FunctionNodeRandomValue',{'Seed':53},data_type='INT'); on=[i for i in pk.inputs if i.enabled]; on[0].default_value,on[1].default_value=0,99
    lf=g.idx('GEOMETRY',seas,[g.n('GeometryNodeSetMaterial',{'Geometry':ci,'Material':I[m]}).outputs[0] for m in('Leaf spring','Leaf spring','Leaf summer','Leaf autumn')]).outputs[0]
    lv=g.n('GeometryNodeInstanceOnPoints',{'Points':p.outputs[0],'Selection':sel,'Instance':lf,'Pick Instance':True,'Instance Index':next(x for x in pk.outputs if x.enabled),'Rotation':ro,'Scale':g.math('MULTIPLY',lsz,g.rnd(.72,1.15,54))}).outputs[0]
    lv=g.n('GeometryNodeSwitch',{0:I['Realize leaves'],1:lv,2:g.n('GeometryNodeRealizeInstances',{0:lv}).outputs[0]},input_type='GEOMETRY').outputs[0]
    j=g.n('GeometryNodeJoinGeometry'); [g.g.links.new(x,j.inputs[0]) for x in(me,b,s,lv)]
    return g.end(j.outputs[0])
def scatter_group():
    """instances from a collection on the vertices of a mesh carrying rot (euler), size, pick attributes"""
    g=G('Scatter on points',[('Collection','Collection',None),('Viewport amount','Float',1.,0.,1.)]); I=g.i.outputs; A=lambda n,t:g.n('GeometryNodeInputNamedAttribute',{'Name':n},data_type=t).outputs[0]
    ci=g.n('GeometryNodeCollectionInfo',{'Collection':I['Collection'],'Separate Children':True,'Reset Children':True}).outputs[0]; ro=g.n('FunctionNodeEulerToRotation',{0:A('rot','FLOAT_VECTOR')}).outputs[0]
    vp=g.n('GeometryNodeIsViewport').outputs[0]; sel=g.bo('OR',g.bo('NOT',vp),g.cmp('LESS_THAN',g.rnd(0.,1.,3),I['Viewport amount']))
    return g.end(g.n('GeometryNodeInstanceOnPoints',{'Points':g.n('GeometryNodeMeshToPoints',{'Mesh':I['Geometry']}).outputs[0],'Selection':sel,'Instance':ci,'Pick Instance':True,'Instance Index':A('pick','INT'),'Rotation':ro,'Scale':A('size','FLOAT')}).outputs[0])
def attach(ob,grp,**vals):
    m=ob.modifiers.new(grp.name,'NODES'); m.node_group=grp
    ids={i.name:i.identifier for i in grp.interface.items_tree if i.in_out=='INPUT'}
    for k,v in vals.items(): getattr(m.properties.inputs,ids[k.replace('_',' ')]).value=v
    return m
