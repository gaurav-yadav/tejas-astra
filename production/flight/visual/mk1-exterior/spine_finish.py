"""V29. Pack the original dorsal finish and the two independent metal fields.

The spine wraps at its hidden underside. Subdivide the old base finish
by material use so the aft painted parts keep their existing response.
"""
from math import copysign
import bpy
from coating import texture,seat_rows
from cutline import get


def spine(ob):
    m=ob.data
    assert len(m.vertices)==1240 and len(m.polygons)==1202
    for idx in range(0,len(m.vertices),40):
        assert abs(m.vertices[idx].co.z-m.vertices[idx+20].co.z)<.00001
        assert m.vertices[idx].co.y>.1 and m.vertices[idx+10].co.y<.0001
        assert m.vertices[idx+10].co.z>m.vertices[idx].co.z
    def project(face,verts):
        if len(verts)!=4:
            # Aft cap is buried. Leave forward cap clear at the edge of
            # the field so the original finish on the canopy rim survives.
            return [(.999,.01)]*len(verts)
        q=[]
        for k,p in zip(face.vertices,verts,strict=True):
            row=(10-k%40+20)%40-20
            if row==-20:row=copysign(20,face.center.y)
            u=(p.x+3.305)/5.
            v=.5+row/25.
            q.append((u,v))
        assert max(t[1]for t in q)-min(t[1] for t in q)<.0401
        return q
    return project


def alloy(ob):
    west=ob.name.endswith('_L')
    def project(face,verts):
        assert all((-3.92<p.x<-3.42 and 2.56<p.z<2.75 and (p.y>0)==west)for p in verts)
        return [((p.x+3.92)/.50,(.5 if west else 0.)+(p.z-2.56)/.38)for p in verts]
    return project


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    skin=get('Spine')
    assert skin.data.materials[0].name=='M_TJ_Airframe' and skin.data.materials[0].users==1
    panels=texture('TJ • V29 • Dorsal strip','V29-spine.png')
    dorsal=seat_rows([skin],'V29Spine',panels,spine,
                     contrast=.992,rough=.655,relief=.0046,strength=.488)
    silver=texture('TJ • V29 • Fin insert','V29-grain.png')
    parts=[get(k+'_'+s)for s in 'LR' for k in ['AftInset','CrownReturn','AftLip']]
    # Recesses keep their old dark values. The turned edge catches a
    # brighter highlight than the rectangular backing that frames it.
    paint={
        'Flange':((.325,.357,.358),.372,.613),
        'Shell':((.418,.437,.414),.315,.784),
        'Turn':((.529,.562,.526),.237,.855),
        'Seat':((.059,.067,.069),.548,.382)}
    def applies(ob,i):
        name=ob.data.materials[i].name
        return name.startswith('M_TJ_V6_Scoop_') and name.split('_')[-1] in paint
    metal=seat_rows(parts,'V29Insert',silver,alloy,predicate=applies,
                    contrast=.473,rough=.426,relief=.00019,strength=.134)
    assert len(metal['added'])==4
    for name in metal['added']:
        m=bpy.data.materials[name]
        tone,r,a=paint[name.split('_')[-1]]
        p=m.node_tree.nodes['Principled BSDF'].inputs
        base=m.node_tree.nodes['V29Insert · Coating and wear']
        rg=m.node_tree.nodes['V29Insert · Finish variation']
        assert not base.inputs[1].is_linked and not rg.inputs[0].is_linked
        m.diffuse_color=base.inputs[1].default_value=(*tone,1.)
        m.roughness=rg.inputs[0].default_value=r
        m.metallic=p['Metallic'].default_value=a
    return dict(dorsal=dorsal,side=metal,source=['0100','0296','f20180','f02530','LA-5018','LA-5017'],
                scope='Angular paint below local port relief, interrupted runs and varied metal response.')
