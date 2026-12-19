"""Local polish on existing surfaces, with broad pigment variation underneath.
B2 shows a highlight across a dark cap. K shows a dull dark liner against a
painted rail. The precise amount of wear, distribution and colours are estimates.
"""
import bpy
import hashlib,struct
from math import exp

attr='V06 Contact'
def patch(x,centre,width):
    return exp(-((x-centre)/width)**2)
def smooth(x):
    a=max(0,min(1,x))
    return a*a*(3.-2.*a)
def influence(name,v,p):
    x,y,z=p
    if name=='In_CentreGrip':
        # The broad middle bulge is contacted much more than the base.
        return (.5+.5*patch(y,-.013,.021))*patch(z,2.282,.037)*smooth((z-2.236)/.020)
    if name=='In_ThumbRest':
        return min(1.,.71*patch(z,2.331,.018)+.44*patch(x,3.193,.008)*patch(z,2.318,.019))
    if name=='In_PowerGrip':
        return (.73+.27*patch(y,.211,.014))*smooth((z-2.383)/.019)
    # Each side has the same section but the highlights need not be mirror images.
    sign=1 if y>0 else -1
    along=max(patch(x,3.108-sign*.040,.152),.62*patch(x,2.791+sign*.054,.099),
              .38*patch(x,3.376,.062))
    if name.startswith('In_SillLiner'):
        return along*[0,.26,.87,1.,.69,.39,0.][v.index%7]
    assert name in ('Sill_L','Sill_R')
    return along*max(patch(v.index%40,7.2,1.42),.53*patch(v.index%40,13.65,1.44))

def reader(o):
    data=o.data.attributes[attr]
    a=[v.value for v in data.data]
    return dict(vertices=len(a),active=sum(v>.05 for v in a),peak=max(a),
                sha256=hashlib.sha256(struct.pack('<%sf'%len(a),*a)).hexdigest())

def apply(amount=1.0):
    assert 0<amount<=1
    scene=bpy.context.scene
    inv=scene.objects['TJ • Root'].matrix_world.inverted()
    # Pigment is scene linear. Touch on dark parts is mostly change in gloss.
    recipes=[
        ('V02_Handhold',['In_CentreGrip','In_ThumbRest'],(.056,.062,.064,1.),.122,-.184),
        ('V03_ThrottleRubber',['In_PowerGrip'],(.056,.06,.062,1.),.096,-.124),
        ('V01_SillRubber',['In_SillLiner_L','In_SillLiner_R'],(.061,.057,.054,1.),.137,-.137),
        ('V03_FramePaint',['Sill_L','Sill_R'],(.248,.245,.232,1.),.138,-.070)]
    study={}
    for source,parts,tint,mix,dr in recipes:
        material=bpy.data.materials['M_TJ_'+source]
        objs=[scene.objects['SM_TJ_'+p]for p in parts]
        expected=[336,136] if source=='V02_Handhold' else None
        users=[o for o in scene.objects if any(s.material==material for s in o.material_slots)]
        assert set(objs)<=set(users)
        slots={o:next(i for i,s in enumerate(o.material_slots)if s.material==material)for o in objs}
        for o in objs:
            assert o.data.users==1 and attr not in o.data.attributes
            if source=='V03_FramePaint':assert len(o.data.vertices)==1240
            if source=='V01_SillRubber':assert len(o.data.vertices)==(133 if o.name.endswith('_L') else 154)
        if set(objs)!=set(users):
            assert source=='V03_FramePaint' and len(users)==7
            material=material.copy()
            material.name='M_TJ_V06_SillPaint'
            for o in objs:o.material_slots[slots[o]].material=material
            assert all(o.material_slots[slots[o]].material==material for o in objs)
        report={}
        for i,(o,p) in enumerate(zip(objs,parts)):
            a=o.data.attributes.new(attr,'FLOAT','POINT')
            T=inv@o.matrix_world
            verts={k for f in o.data.polygons if f.material_index==slots[o]for k in f.vertices}
            if expected:assert len(verts)==expected[i]
            weights=[influence(p,v,T@v.co) if v.index in verts else 0 for v in o.data.vertices]
            a.data.foreach_set('value',weights)
            report[p]=reader(o)
            assert .38<report[p]['peak']<=1.0001 and min(weights)>=0.
        nodes=material.node_tree.nodes
        link=material.node_tree.links.new
        bs=nodes['Principled BSDF']
        col=bs.inputs['Base Color']
        rough=bs.inputs['Roughness']
        assert rough.links[0].from_node==nodes['Map Range'] and bs.inputs['Normal'].is_linked
        old_colour=col.links[0].from_socket
        old_rough=rough.links[0].from_socket
        def node(kind,label,x,y):
            n=nodes.new('ShaderNode'+kind)
            n.name='V06 · '+label;n.label=label;n.location=(x,y)
            return n
        # Keep the existing rubber grain and the original paint input.
        mask=node('Attribute','Rub map',-527,-670)
        mask.attribute_name=attr
        smoothness=node('Math','Grain at edges',-281,-685)
        smoothness.operation='MULTIPLY_ADD'
        link(nodes['Noise Texture'].outputs['Fac'],smoothness.inputs[0])
        smoothness.inputs[1].default_value=.64
        smoothness.inputs[2].default_value=.68
        strength=node('Math','Hand contact',-65,-668)
        strength.operation='MULTIPLY'
        strength.use_clamp=True
        link(mask.outputs['Fac'],strength.inputs[0])
        link(smoothness.outputs[0],strength.inputs[1])
        f=node('Math','Pigment amount',381,37)
        f.operation='MULTIPLY'
        link(strength.outputs[0],f.inputs[0])
        f.inputs[1].default_value=mix*amount
        pigment=node('MixRGB','Soft rubbing',625,572)
        link(f.outputs[0],pigment.inputs[0])
        link(old_colour,pigment.inputs[1])
        pigment.inputs[2].default_value=tint
        link(pigment.outputs[0],col)
        polish=node('Math','Local polish',638,230)
        polish.operation='MULTIPLY_ADD'
        link(strength.outputs[0],polish.inputs[0])
        polish.inputs[1].default_value=dr*amount
        link(old_rough,polish.inputs[2])
        link(polish.outputs[0],rough)
        bs.location=(955,535)
        nodes['Material Output'].location=(1300,535)
        study[material.name]=dict(part_attributes=report,pigment=mix*amount,roughness=dr*amount,
                                  colour_linear=list(tint))
    return study

def glass(weight):
    """Subtle partial gloss on the demo cards. Same image and emission input."""
    assert 0<=weight<=.25
    records={}
    for side in ('left','right','centre'):
        mat=bpy.data.materials['M_TJ_Study_Display_'+side]
        tree=mat.node_tree
        n=tree.nodes
        out=n['Material Output']
        img=n['Test preset']
        em=n['Emission']
        bs=n['Principled BSDF']
        assert img.image.packed_file and em.inputs[0].links[0].from_node==img
        assert out.inputs[0].links[0].from_node==em and not bs.outputs[0].is_linked
        assert abs(em.inputs[1].default_value-2.05)<1e-4
        if weight:
            bs.inputs['Base Color'].default_value=(.003,.008,.009,1)
            bs.inputs['Roughness'].default_value=.195
            bs.inputs['IOR'].default_value=1.458
            bs.inputs['Metallic'].default_value=.0
            bs.location=(-84,-289)
            img.location=(-554,253)
            em.location=(-131,279)
            layer=n.new('ShaderNodeMixShader')
            layer.name='V06 · Glass share'
            layer.label='Review glass'
            layer.location=(242,261)
            layer.inputs[0].default_value=weight
            out.location=(517,261)
            tree.links.new(em.outputs[0],layer.inputs[1])
            tree.links.new(bs.outputs[0],layer.inputs[2])
            tree.links.new(layer.outputs[0],out.inputs[0])
        records[side]={'image':img.image.name,'glass':weight,'test_emission':em.inputs[1].default_value}
    return records
