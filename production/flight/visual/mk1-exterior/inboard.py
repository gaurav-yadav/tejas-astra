"""V45 · left shoulder red centre and adjoining pale ring.

The ministry LA-5018 bank and the local 12:51.85 shot both show these
contrasts on the left. The right remains unchanged pending another photo.
"""
import bpy
from coating import texture
from cutline import get
from hood_marks import X0,Z0,DX,DZ

ROOT='UV_V44_Root'
BODY='UV_V6_Shoulder'
FIELD='UV_V15_Field'


def extend(ob,is_ledge):
    """Reuse unpainted V44 area at the left rear of the previous patch."""
    m=ob.data
    uv=m.uv_layers[ROOT]
    assert ob.matrix_basis.is_identity and ob.name.endswith('_L')
    added=valid=0
    for f in m.polygons:
        if f.material_index or (is_ledge and f.index%14<9):continue
        if not is_ledge and (f.normal.z<.18 or f.center.z<2.04):continue
        corners=[m.vertices[i].co for i in f.vertices]
        x,y,z=zip(*corners)
        if max(x)<.1 or min(x)>.79 or max(y)<.913 or min(y)>1.248:continue
        assert f.center.y>0
        valid+=1
        old=[uv.data[i].uv[:] for i in f.loop_indices]
        if all(abs(u-.002)+abs(v-.998)<.00001 for u,v in old):
            assert max(x)<.66
            for i,p in zip(f.loop_indices,corners):
                uv.data[i].uv=((p.x-.112)/1.6,1.-(p.y-.62)/1.6)
            added+=1
    m.update()
    return dict(added=added,valid=valid)


def refit(ob):
    # The V28 shoulder lowered a few points relative to the earlier V6
    # chart. Keep the red centre registered to the present outer skin.
    m=ob.data
    uv=m.uv_layers[BODY]
    moved=set()
    worst=0.
    for j,k in enumerate(m.loops):
        p=m.vertices[k.vertex_index].co
        if -.11<p.x<.15 and p.y>.65 and 2.428<p.z<2.502:
            u,v=uv.data[j].uv
            assert abs(X0+u*DX-p.x)<1.e-5
            worst=max(worst,abs(Z0+(v-.5)*2*DZ-p.z))
            uv.data[j].uv.y=.5+(p.z-Z0)/(DZ*2.)
            moved.add(k.vertex_index)
    m.update()
    assert len(moved)==4 and worst<.036
    return dict(points=sorted(moved),old_error=worst)


def coat(mat,img,key):
    nt=mat.node_tree
    bs=nt.nodes['Principled BSDF']
    link=nt.links.new
    low=min(n.location.y for n in nt.nodes)-852
    body=key==BODY

    def inp(name):
        s=bs.inputs[name]
        return s.links[0].from_socket if s.is_linked else s.default_value
    def node(kind,name,x,y):
        n=nt.nodes.new('ShaderNode'+kind)
        n.name=n.label='V45 · '+name
        n.location=(-2734+244*x,low+247*y)
        n.width=185
        return n
    def op(kind,name,x,y,*args):
        n=node('Math',name,x,y)
        n.operation=kind
        for i,arg in enumerate(args):
            if hasattr(arg,'node'):link(arg,n.inputs[i])
            else:n.inputs[i].default_value=arg
        return n.outputs[0]
    uv=node('UVMap','Left shoulder',0,.51)
    uv.uv_map=key
    split=node('SeparateXYZ','Existing chart',1,.51)
    link(uv.outputs[0],split.inputs[0])
    s,t=split.outputs[:2]
    if body:
        assert Z0==2.18 and DZ==.512
        # Remove the earlier generic stencil and outline under the newly
        # evidenced circle. Mask just the old ink and relief layers, with
        # a short smooth border inside the blank space around the outline.
        def gate(key,value,centre,radius,row):
            d=op('SUBTRACT',key+' offset',3,row,value,centre)
            a=op('ABSOLUTE',key+' to edge',4,row,d)
            f=node('MapRange',key+' stop',5,row)
            f.interpolation_type='SMOOTHSTEP'
            link(a,f.inputs[0])
            f.inputs[1].default_value=radius+.006
            f.inputs[2].default_value=radius
            return f.outputs[0]
        u=gate('Width',s,(.086-X0)/DX,.127/DX,-1.28)
        v=gate('Height',t,(2.389-Z0)/(DZ*2.)+.5,.074/(DZ*2.),-2.97)
        mask=op('MULTIPLY','Previous outline',6,-2.4,u,v)
        inv=op('SUBTRACT','Retain neighbours',7,-2.4,1.,mask)
        ink=nt.nodes['V6 · Retain other stencils'].inputs[1]
        link(op('MULTIPLY','Suppress duplicate print',8,-2.4,ink.links[0].from_socket,inv),ink)
        old=nt.nodes['V6 · Clear old card'].inputs[0]
        link(op('MAXIMUM','Suppress old relief',8,-3.36,old.links[0].from_socket,mask),old)
        x=op('MULTIPLY_ADD','Spot station',2,1,s,DX/.8,(X0+.12)/.8)
        y=op('MULTIPLY_ADD','Spot height',2,0,t,DZ*2./.8,(Z0-DZ-2.2)/.8)
        y=op('MINIMUM','Lower half',3,0,y,.498)
    else:
        if key==FIELD:
            x=op('MULTIPLY_ADD','Station',2,1,s,6.976/.8,(-4.18-.06)/.8)
            y=op('MULTIPLY_ADD','Port only',2,0,t,7.04/.8,1.+(.85-7.67)/.8)
        else:
            x=op('MULTIPLY_ADD','Station',2,1,s,2.,(.112-.06)/.8)
            y=op('MULTIPLY_ADD','Port only',2,0,t,2.,-1.+(.85-.62)/.8)
        y=op('MAXIMUM','Upper half',3,0,y,.502)
    pair=node('CombineXYZ','Keep neutral border',4,.51)
    link(x,pair.inputs[0])
    link(y,pair.inputs[1])
    pic=node('TexImage','Paired finish',5,.51)
    pic.image=img
    pic.extension='EXTEND'
    link(pair.outputs[0],pic.inputs[0])
    raw=node('SeparateColor','Value, sheen, depth',6,.5)
    link(pic.outputs[0],raw.inputs[0])
    r,g,b=raw.outputs[:3]
    stain=node('MixRGB','Worn red' if body else 'Cool grey',7,1.79)
    tint=pic.outputs['Alpha']
    if not body:
        # Split masks at the clear space between the ring and panel.
        pale=op('LESS_THAN','Ring zone',6,-.62,x,(.375-.06)/.8)
        tint=op('MULTIPLY','Pale insert',7,-1.27,pale,tint)
        if key==FIELD:
            # Stop the old diagonal and its row at the new panel's edges.
            # This only gates the V15 detail. Preserve paint and rule.
            blank=op('SUBTRACT','Panel exclusion',7,-2.39,pic.outputs['Alpha'],tint)
            old=next(q for q in nt.nodes if q.type=='TEX_IMAGE' and q.image and
                     q.image.name=='TJ • V15 • Wing covers').outputs[0]
            target,=[edge.to_socket for edge in old.links]
            clear=node('MixRGB','Earlier field up to the seam',8,-2.74)
            clear.inputs[2].default_value=(168/255.,128/255.,128/255.,1.)
            link(blank,clear.inputs[0])
            link(old,clear.inputs[1])
            link(clear.outputs[0],target)
    link(tint,stain.inputs[0])
    link(inp('Base Color'),stain.inputs[1])
    stain.inputs[2].default_value=(.311,.016,.022,1.)if body else(.31,.369,.413,1.)
    tones=node('MixRGB','Weather and relief',8,1.57)
    tones.blend_type='MULTIPLY'
    tones.inputs[0].default_value=1.
    link(stain.outputs[0],tones.inputs[1])
    link(op('MULTIPLY','Value',7,.78,r,255./126.),tones.inputs[2])
    link(tones.outputs[0],bs.inputs['Base Color'])
    delta=op('SUBTRACT','Wear',7,-.22,g,128./255.)
    link(op('ADD','Local finish',8,.36,delta,inp('Roughness')),bs.inputs['Roughness'])
    worn=node('Bump','Pressed edge',8,-.82)
    worn.inputs['Strength'].default_value=.413
    worn.inputs['Distance'].default_value=.00297
    link(inp('Normal'),worn.inputs['Normal'])
    link(b,worn.inputs['Height'])
    link(worn.outputs[0],bs.inputs['Normal'])


def apply():
    assert bpy.app.background
    img=texture('TJ • V45 • Inboard finish','V45-inboard.png')
    img.alpha_mode='CHANNEL_PACKED'
    assert img.channels==4 and tuple(img.size)==(2048,2048)
    edits={}
    targets={}
    for n,key,slot in [('Cheek_L',ROOT,'M_TJ_Shoulders'),('ShoulderRamp_L',ROOT,'M_TJ_V44_RootSatin'),
                       ('Wing_L',FIELD,'M_TJ_V1_SkinWingPrint'),('Body',BODY,'M_TJ_V10Quarter_V6_Airframe')]:
        ob=get(n)
        mat=ob.material_slots[0].material
        assert mat.name==slot and key in ob.data.uv_layers,(mat.name,key)
        assert sum(1 for ob in bpy.context.scene.objects if ob.material_slots and ob.material_slots[0].material==mat)==(1 if key==BODY else 2)
        if key==BODY:edits[ob.name]=refit(ob)
        if key==ROOT:edits[ob.name]=extend(ob,n.startswith('ShoulderRamp'))
        coat(mat,img,key)
        targets[mat.name]=key
    return dict(map=img.name,materials=targets,charts=edits)
