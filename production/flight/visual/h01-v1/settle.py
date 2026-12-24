"""Final local edge treatment on the V1b file, in a new background copy.
All coordinates are art-space values, never inferred real-world dimensions.
"""
from pathlib import Path
import bpy,sys,json,re,hashlib
from mathutils import Vector
C=Path(__file__).resolve().parent
E=C.parents[2]/'evidence/h01-v1'
P=E.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=bpy.context.scene
src=Path(bpy.data.filepath).resolve()
study=json.loads((E/'study-b.json').read_text())
assert bpy.app.background and src==E/study['file']
assert sha(src)==study['sha256']==json.loads((E/'reopen-b.json').read_text())['sha256']
assert sha(P/'Tejas-Mk1.blend')==study['upstream_sha256']
for f,h in study['scripts'].items():assert sha(C/f)==h
tag,=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch(r'[a-z]+[a-z0-9-]*',tag)
final=tag=='v1c'
dest=E if final else E/'iterations'/tag
dest.mkdir(exist_ok=True,parents=True)
file=dest/('Tejas-Mk1-H01-V1c.blend' if final else 'Tejas-Mk1-H01-V1.blend')
doc=dest/('study-c.json' if final else 'study.json')
assert not file.exists() and not doc.exists()
assert s.frame_current==1 and len(s.objects)==711

def edge(side,sg):
    obj=s.objects['SM_TJ_V1_Margin_'+side]
    m=obj.data
    assert len(m.vertices)==222 and m.users==1
    # Continue the original lower arc into the stationary edge. Retain
    # positive separation from the moving panels. Do not touch the motion.
    for row in range(37):
        i=3*row
        a,b=[m.vertices[i+j].co.copy() for j in (0,2)]
        assert abs(a.y*sg-.859)<1.e-5 and abs(b.y*sg-.9205)<1.e-5
        for j,y in enumerate((.853,.889,.92478)):
            q=a.lerp(b,(y-.859)/(.9205-.859))
            if row in (0,36):
                # Seat the strip between the existing transverse edges.
                # The old strip ended early and left a dark tail to each seam.
                other=3 if row==0 else -3
                na,nb=[m.vertices[i+other+k].co.copy() for k in (0,2)]
                z=na.lerp(nb,(sg*y-na.y)/(nb.y-na.y)).z
                x=-2.40772 if row==0 else -.34528
                q.z+=(z-q.z)*(x-q.x)/(na.x-q.x)
                q.x=x
            q.z+=.00067
            m.vertices[i+j].co=q
            m.vertices[111+i+j].co=q+Vector((0,0,.004))
    for loop in m.loops:
        x,y,z=m.vertices[loop.vertex_index].co
        m.uv_layers['UV_Base'].data[loop.index].uv=((x+6.6)/13.2,(y+4.1)/8.2)
    m.update()
    # The long sides and outer skin must shade independently. The highlight
    # should pass across the two skin rows without curling around their edges.
    skin=[Vector((0,0,0)) for v in m.vertices]
    for p in m.polygons:
        if p.index<144:
            for i in p.vertices:skin[i]+=p.normal
    split=[(0.,0.,0.)]*len(m.loops)
    for p in m.polygons:
        if p.index<144:
            for i in p.loop_indices:split[i]=skin[m.loops[i].vertex_index].normalized()[:]
    m.normals_split_custom_set(split)
    m.update()

def grille_ink():
    # The inherited yellow symbol is cropped by the new grille. Trim that
    # part of the fuselage ink only. Both originals remain packed unchanged.
    ob=s.objects['SM_TJ_Body']
    tree=ob.material_slots[0].material.node_tree
    plate=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name=='TJ • V04 • Fuselage')
    out=plate.outputs['Alpha']
    assert len(out.links)==1
    target=out.links[0].to_socket
    x=plate.location.x-1700
    y=min(n.location.y for n in tree.nodes)-480
    def new(name,op=None):
        nonlocal x
        n=tree.nodes.new(name)
        n.location=x,y
        x+=212
        if op:n.operation=op
        return n
    connect=tree.links.new
    tex=new('ShaderNodeTexCoord')
    abspos=new('ShaderNodeVectorMath','ABSOLUTE')
    connect(tex.outputs['Object'],abspos.inputs[0])
    loc=new('ShaderNodeVectorMath','DISTANCE')
    connect(abspos.outputs['Vector'],loc.inputs[0])
    loc.inputs[1].default_value=(4.8346,.5967,1.7196)
    mask=new('ShaderNodeMath','GREATER_THAN')
    mask.label='Clear both grille seats'
    mask.inputs[1].default_value=.0465
    connect(loc.outputs['Value'],mask.inputs[0])
    mult=new('ShaderNodeMath','MULTIPLY')
    connect(out,mult.inputs[0])
    connect(mask.outputs[0],mult.inputs[1])
    connect(mult.outputs[0],target)

for side,sg in [('L',1),('R',-1)]:edge(side,sg)
grille_ink()
study.update(study=tag,revision='H01-V1c',parent=src.name,direct_parent_sha256=sha(src),
             first_integrated_sha256=study['direct_parent_sha256'],file=file.name)
study['scripts']['settle.py']=sha(Path(__file__))
study['notes']['settle']=dict(refs=['f20533','f17478'],scope='Paired fixed margin and lower grille ink. Visual finishing only.')
s['Exterior study']='H01-V1c / '+tag+' / lower-surface close review'
bpy.context.view_layer.update()
assert s.frame_current==1 and len(bpy.data.actions)==32
assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude
bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
assert sha(src)==study['direct_parent_sha256'] and sha(P/'Tejas-Mk1.blend')==study['upstream_sha256']
study['sha256']=sha(file)
doc.write_text(json.dumps(study,indent=2,ensure_ascii=False)+'\n')
print('SAVED',file,study['sha256'])
