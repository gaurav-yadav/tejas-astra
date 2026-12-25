"""V41 · use one shoulder stencil on the body in place of raised stripes."""
import bpy,bmesh
from collections import Counter
from cutline import get
from coating import texture
from shoulder_stencil_art import FILE,X0,Z0,W
from hood_marks import X0 as U0,Z0 as V0,DX,DZ

LAYER='UV_V6_Shoulder'


def trim(ob,side):
    m=ob.data
    assert m.users==1 and not ob.modifiers and ob.matrix_local.is_identity
    assert not m.has_custom_normals and [u.name for u in m.uv_layers]==['UV_Base']
    ids={v.index for v in m.vertices if
         (1.12<v.co.x<1.45 and 2.26<v.co.z<2.50) or
         (1.70<v.co.x<2.30 and 2.198<v.co.z<2.50)}
    assert len(ids)==(1101 if side=='L'else 1095)
    assert all(not ids.intersection(f.vertices) or ids.issuperset(f.vertices)
               for f in m.polygons)
    def retained(ignore):
        uv=m.uv_layers['UV_Base']
        def corner(loop):
            return (*m.vertices[m.loops[loop].vertex_index].co,*uv.data[loop].uv)
        return Counter((f.material_index,f.use_smooth,
                        tuple(corner(k) for k in f.loop_indices))
                       for f in m.polygons if f.vertices[0] not in ignore)
    keep=retained(ids)
    removed=len(m.polygons)-sum(keep.values())
    assert removed==(1339 if side=='L' else 1330)
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in ids],context='VERTS')
    bm.to_mesh(m)
    bm.free()
    m.update()
    assert not m.validate() and retained(set())==keep
    return dict(removed=removed,retained=len(m.polygons))


def apply():
    assert bpy.app.background and V0==Z0
    body=get('Body')
    m=body.data
    mat=m.materials[0]
    assert mat.users==1 and mat.name=='M_TJ_V10Quarter_V6_Airframe'
    edits={side:trim(get('V1_Service_'+side),side)for side in 'LR'}
    # The V6 shoulder UVs extend forward past the V6 image tile. Take a
    # new window along them. Reject any other region that could wrap here.
    uv=m.uv_layers[LAYER]
    width=W/2000.
    seen=[0,0]
    for f in m.polygons:
        if f.material_index:continue
        samples=[uv.uv[i].vector[:] for i in f.loop_indices]
        xi=[U0+u*DX for u,v in samples]
        if max(xi)<1.14 or min(xi)>2.26 or (min(xi)>1.44 and max(xi)<2.03):continue
        for s in (0,1):
            zi=[V0+(v-.5*s)*(2*DZ)for u,v in samples]
            if max(zi)<2.21 or min(zi)>2.49:continue
            assert (f.center.y>0)==bool(s)
            for x,z,j in zip(xi,zi,f.vertices):
                p=m.vertices[j].co
                assert abs(x-p.x)<.000003 and abs(z-p.z)<.000010,(j,x-p.x,z-p.z)
            seen[s]+=1
    assert min(seen)>0
    art=texture('TJ • V41 • Shoulder stencil',FILE)
    nt=mat.node_tree
    # A fragment of the earlier V04 symbol was still visible just
    # outside the H01 mask. Its final coloured texel falls at .1131 in
    # this chart. The next .009 of the surrounding annulus is unprinted.
    circle,=[n for n in nt.nodes if n.label=='Sill symbol']
    assert circle.operation=='DISTANCE'
    clip,=[a.to_node for a in circle.outputs[1].links]
    assert clip.operation=='GREATER_THAN' and abs(clip.inputs[1].default_value-.108)<.00001
    clip.inputs[1].default_value=.119
    bs=nt.nodes['Principled BSDF']
    low=min(n.location.y for n in nt.nodes)
    link=nt.links.new
    def new(kind,tag,x,y):
        n=nt.nodes.new('ShaderNode'+kind)
        n.label=n.name='V41 · '+tag
        n.location=(-2125+255*x,low-628+238*y)
        n.width=195
        return n
    def feed(a,b):
        if hasattr(a,'node'):link(a,b)
        else:b.default_value=a
    def mix(label,x,y,mask,a,b):
        n=new('MixRGB',label,x,y)
        for i,value in enumerate((mask,a,b)):feed(value,n.inputs[i])
        return n.outputs[0]
    def upstream(k):
        inp=bs.inputs[k]
        assert len(inp.links)==1
        return inp.links[0].from_socket
    u=new('UVMap','Shoulder chart',0,0)
    u.uv_map=LAYER
    align=new('VectorMath','Forebody window',1,0)
    align.operation='MULTIPLY_ADD'
    align.inputs[1].default_value=(DX/width,1.,1.)
    align.inputs[2].default_value=((U0-X0)/width,0.,0.)
    link(u.outputs[0],align.inputs[0])
    im=new('TexImage','Two local stencils',2,0)
    im.image=art
    im.extension='CLIP'
    im.interpolation='Linear'
    link(align.outputs[0],im.inputs[0])
    split=new('SeparateColor','Red, charcoal, satin',3,0)
    link(im.outputs[0],split.inputs[0])
    red,dark,finish=split.outputs[:3]
    line=mix('Thin strokes',4,.76,dark,upstream('Base Color'),(.029,.042,.050,1.))
    ink=mix('Warning paint',5,.76,red,line,(.670,.018,.073,1.))
    link(ink,bs.inputs['Base Color'])
    gloss=new('Mix','Stencil sheen',5,-.72)
    gloss.data_type='FLOAT'
    link(finish,gloss.inputs[0])
    link(upstream('Roughness'),gloss.inputs[2])
    gloss.inputs[3].default_value=.693
    link(gloss.outputs[0],bs.inputs['Roughness'])
    return dict(sides=edits,faces=seen,host=mat.name,layer=LAYER,image=art.name)
