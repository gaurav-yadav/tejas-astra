"""V44 · fine upper root marks across the fixed wing, ledge and cheek.

The wing already uses all eight UV channels, so this pass addresses
the existing V15 surface with a guarded transform. The smaller surfaces
share a local auxiliary chart. No photographic texture input.
"""
import bpy
from coating import attribute,texture
from cutline import get
from upper_field import ATLAS


AUX='UV_V44_Root'
BASE='UV_V15_Field'
SHOULDER='M_TJ_V44_RootSatin'


def aux(ob,side,is_ledge):
    assert ob.matrix_basis.is_identity
    count=0
    def local(f,points):
        nonlocal count
        # The dark plane, its crown and the lower skins remain neutral.
        if (f.material_index or (is_ledge and f.index%14<9) or
            (not is_ledge and (f.normal.z<.18 or f.center.z<2.04))):
            return [(.002,.998)]*len(points)
        x,y,z=zip(*points)
        if max(x)<.53 or min(x)>1.52 or max(map(abs,y))<.89 or min(map(abs,y))>1.24:
            return [(.002,.998)]*len(points)
        assert f.center.y*(1 if side=='L'else -1)>0
        count+=1
        return [((x-.112)/1.6,1.-(abs(y)-.62)/1.6-(.5 if side=='R'else 0.))for x,y,z in points]
    attribute(ob,AUX,local)
    assert count>0
    return count


def paint(mat,img,is_wing):
    nt=mat.node_tree
    bs=nt.nodes['Principled BSDF']
    link=nt.links.new
    base=min(n.location.y for n in nt.nodes)-831
    def node(kind,id,col,row):
        n=nt.nodes.new('ShaderNode'+kind)
        n.name=n.label='V44 · '+id
        n.width=185
        n.location=(-2784+247*col,base+249*row)
        return n
    def math(op,id,col,row,*values):
        n=node('Math',id,col,row)
        n.operation=op
        for i,value in enumerate(values):
            if hasattr(value,'node'):link(value,n.inputs[i])
            else:n.inputs[i].default_value=value
        return n.outputs[0]
    def prev(name):
        socket=bs.inputs[name]
        return socket.links[0].from_socket if socket.is_linked else socket.default_value
    uv=node('UVMap','Wing field' if is_wing else 'Auxiliary chart',0,.5)
    uv.uv_map=BASE if is_wing else AUX
    feed=uv.outputs[0]
    if is_wing:
        # Two stacked panels. Clamp the left wing to the neutral middle
        # gutter before the transformed chart could sample the right one.
        assert ATLAS==(-4.18,.63,6.976,3.52)
        n=node('SeparateXYZ','Shared UV',1,.5)
        link(feed,n.inputs[0])
        u,v=n.outputs[:2]
        x=math('MULTIPLY_ADD','Longitudinal',2,1.5,u,6.976/1.6,(-4.18-.112)/1.6)
        y=math('MULTIPLY_ADD','Span',2,.42,v,4.4,-3.40625)
        right=math('LESS_THAN','Right wing',2,-.69,v,.5)
        y=math('MULTIPLY_ADD','Right half',3,.42,right,1.7,y)
        left=math('MULTIPLY_ADD','Left stop',3,-.69,right,-.502,.502)
        coord=node('CombineXYZ','Crop',5,.5)
        link(x,coord.inputs[0])
        link(math('MAXIMUM','Neutral edge',4,.42,left,y),coord.inputs[1])
        feed=coord.outputs[0]
        # Feed a separate layer. Keep the underlying panel line continuous.
    sample=node('TexImage','Fine impressions',6,0)
    sample.image=img
    sample.extension='EXTEND'
    link(feed,sample.inputs[0])
    sep=node('SeparateColor','Three channels',7,.5)
    link(sample.outputs[0],sep.inputs[0])
    r,g,b=sep.outputs[:3]
    tone=node('MixRGB','Broken rows',9,1.49)
    tone.blend_type='MULTIPLY'
    tone.inputs[0].default_value=1.
    link(prev('Base Color'),tone.inputs[1])
    link(math('MULTIPLY','Relative value',8,1.5,r,255./148.),tone.inputs[2])
    link(tone.outputs[0],bs.inputs['Base Color'])
    scuff=math('SUBTRACT','Paint wear',8,.41,g,128./255.)
    link(math('ADD','Existing sheen',9,.41,scuff,prev('Roughness')),bs.inputs['Roughness'])
    bump=node('Bump','Press marks',9,-.67)
    bump.inputs['Strength'].default_value=.39
    bump.inputs['Distance'].default_value=.0024
    if bs.inputs['Normal'].is_linked:link(prev('Normal'),bump.inputs['Normal'])
    link(b,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])


def apply():
    assert bpy.app.background and not bpy.data.materials.get(SHOULDER)
    img=texture('TJ • V44 • Root marks','V44-root.png')
    assert tuple(img.size)==(2048,2048)
    ramp=bpy.data.materials['M_TJ_Satin'].copy()
    ramp.name=SHOULDER
    layers={}
    for side in 'LR':
        wing,cheek,ledge=(get(part+'_'+side)for part in ('Wing','Cheek','ShoulderRamp'))
        assert len(wing.data.uv_layers)==8 and wing.data.uv_layers.get(BASE)
        assert wing.material_slots[0].material.name=='M_TJ_V1_SkinWingPrint'
        assert cheek.material_slots[0].material.name=='M_TJ_Shoulders'
        assert ledge.material_slots[0].material.name=='M_TJ_Satin'
        ledge.material_slots[0].material=ramp
        layers[ledge.name]=aux(ledge,side,True)
        layers[cheek.name]=aux(cheek,side,False)
    targets=[bpy.data.materials[n]for n in ('M_TJ_V1_SkinWingPrint','M_TJ_Shoulders',SHOULDER)]
    for i,m in enumerate(targets):
        assert sum(o.material_slots[0].material==m for o in bpy.context.scene.objects
                   if o.material_slots)==2
        paint(m,img,i==0)
    return dict(materials=[m.name for m in targets],layers=layers,map=img.name)
