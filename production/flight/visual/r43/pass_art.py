"""Retain the original angle-dependent strength and transmission.
Reduce roughness over the inherited inward near-eye mask only. The
outward surface, painted edges and fixed screen keep their settings.
"""
import bpy
PARENT='3e8817ce907b1e5694e7eac75f371c2c49e50de54593efa093212a270d990237'
SCOPE='Resolve faint, moving cabin reflections within the existing glazing. No painted reflection or change to opacity, outline, eye, keys or framing.'
PANE='SM_TJ_Canopy'
OLD='M_TJ_V19_MovingGlass'
NEW='M_TJ_V43_MovingGlass'
LABEL='Cabin reflection roughness'
def apply():
    s=bpy.context.scene
    assert bpy.app.background and s['Mac study']=='mac-visual-r42' and s.frame_current==1
    pane=s.objects[PANE]
    mat=pane.material_slots[0].material
    assert pane.parent.name=='CTRL_TJ_Canopy'and mat.name==OLD and mat.users==1
    assert s.objects['SM_TJ_Screen'].material_slots[0].material.name=='M_TJ_Study_Optical'
    tree=mat.node_tree
    nodes=tree.nodes
    mask=next(n for n in nodes if n.label=='Inward glass near seat')
    assert mask.operation=='MULTIPLY'
    assert mask.inputs[1].links[0].from_socket.name=='Backfacing'
    p=next(n for n in nodes if n.label=='Sky reflection')
    rough=p.inputs['Roughness']
    assert not rough.is_linked and abs(rough.default_value-.163)<1.e-6
    old=rough.default_value
    inside=.046
    opt=nodes.new('ShaderNodeMix')
    opt.data_type='FLOAT'
    opt.name=opt.label=LABEL
    opt.location=(-634,-209)
    opt.width=211
    opt.inputs[2].default_value=old
    opt.inputs[3].default_value=inside
    tree.links.new(mask.outputs[0],opt.inputs[0])
    tree.links.new(opt.outputs[0],rough)
    mat.name=NEW
    return dict(object=PANE,prior=OLD,material=NEW,source=mask.label,
                shading=p.label,input=rough.name,settings=[old,inside],
                limits='Artist comparison in the existing near-eye setup. These are shader parameters only. No measured optical properties or runtime shader asserted.')
def validate(a,b):
    changes={}
    for k,v in a.items():
        if not isinstance(v,dict):
            assert v==b[k]
            continue
        assert v.keys()==b[k].keys()
        changed=sorted(n for n,d in v.items()if b[k][n]!=d)
        assert changed==([PANE]if k=='slots'else []),k
        changes[k]=dict(changed=changed,new=[],removed=[])
    return changes
