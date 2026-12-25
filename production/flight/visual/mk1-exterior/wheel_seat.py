"""V50 · Reduce the exposed wheel edge and carry the dark centre down.

Frontal AW04_015 and f06408 constrain the silhouette. The depth, the
central profile and dark finish are provisional game art.
"""
from mathutils import Vector
import bpy
from cutline import get
from nose_leg import Relief
from sleeve import reshape


def move(root,side,sg,mat,shift):
    carrier=get('Front_'+side+'Tyre').parent
    keys=['Front_'+side+k for k in ['Hub','Centre']]
    rim='V3_NoseLeg_Lip_'+side
    labels=keys+[rim]
    labels+=[k+'_'+side for k in ['FrontRim','FrontBoss','FrontInset']]
    labels+=[f'HubInset1_{i}_{side}' for i in range(8)]
    for label in labels:
        ob=get(label)
        assert ob.parent==carrier and ob.data.users==1
        to_root=root.matrix_world.inverted()@ob.matrix_world
        delta=to_root.inverted().to_3x3()@Vector((0,-sg*shift,0))
        if ob.type=='CURVE':
            assert len(ob.data.splines)==1 and ob.data.splines[0].type=='POLY'
            for p in ob.data.splines[0].points:p.co.xyz+=delta
            continue
        m=ob.data
        if label==rim:
            assert len(m.vertices)==2948
            # Fold the inner return into the wheel bore. A straight
            # translation puts the original deep lip through the bead.
            # Keep the exposed edge and the centre of the face.
            rings={0:(.174,.0943),1:(.19355,.09458),2:(.19426,.1042),
                   7:(.19537,.0974),8:(.19518,.0952),9:(.19557,.0946)}
            inverse=to_root.inverted()
            for v in m.vertices:
                row=v.index//64
                if row not in rings:
                    v.co+=delta
                    continue
                p=to_root@v.co
                y,r=rings[row]
                d=Vector((p.x-2.725,0.,p.z-.4535)).normalized()
                v.co=inverse@(Vector((2.725,sg*y,.4535))+d*r)
            uv=m.uv_layers['UVMap'].data
            for loop in m.loops:
                if loop.vertex_index//64 in (0,1):
                    p=to_root@m.vertices[loop.vertex_index].co
                    uv[loop.index].uv=((.25 if sg==1 else .75)+(p.x-2.725)/.464,
                                       .5+(p.z-.4535)/.232)
        else:
            # Shorten only the outboard part. Preserve the seating
            # surfaces inside the gap and their original UVs.
            assert len(m.vertices)==256 and len(m.materials)==1
            inner=set()
            for v in m.vertices:
                if (to_root@v.co).y*sg>.119:v.co+=delta
                else:inner.add(v.index)
            assert len(inner)==128
            m.materials.append(mat)
            for f in m.polygons:
                if all(k in inner for k in f.vertices):f.material_index=1
        m.update()
    return ['SM_TJ_'+label for label in labels]


def apply():
    root=bpy.context.scene.objects['TJ • Root']
    axle=get('FrontAxle')
    assert axle.parent.name=='CTRL_TJ_FrontCarrier'
    assert axle.active_material.name=='M_TJ_Cast'
    cast,shadow,_,edge,_=get('V3_NoseStroke').data.materials
    shift=.0234
    sides={sd:move(root,sd,sg,edge,shift)for sd,sg in [('L',1),('R',-1)]}
    # A small step toward each inner hub, with a low rounded face
    # that extends the existing central shadow toward the pavement.
    a=Relief()
    span=[(-.135,.033),(-.046,.033),(-.040,.033),(-.037,.035),
          (-.032,.035),(-.029,.034),(-.024,.034),(-.020,.0365),(-.017,.0375)]
    span=span+[(-y,r) for y,r in reversed(span)]
    paints=[1,1,1,0,1,1,1,0]
    a.sweep([(2.725,y,.4535) for y,r in span],[r for y,r in span],
            paints+[0]+paints[::-1],20)
    # Carry a rounded rectangle down across the middle. A simple
    # ellipsoid changes silhouette abruptly at the horizontal join.
    bridge=[(2.725,.410,.022,.0132),(2.725,.412,.029,.0152),
            (2.725,.418,.036,.0160),(2.725,.432,.043,.0164),
            (2.725,.456,.045,.0165),(2.723,.474,.044,.0164),
            (2.717,.497,.038,.0162),(2.710,.519,.031,.0162),
            (2.705,.551,.027,.0157),(2.70,.59,.025,.0148),
            (2.696,.622,.023,.0132)]
    start=len(a.points)
    a.sweep([(x,0,z) for x,z,r,w in bridge],[r for x,z,r,w in bridge],
            [1]+[0]*(len(bridge)-2),16,fixed=(0,0,1))
    for i,(x,z,r,w) in enumerate(bridge):
        for p in a.points[start+16*i:start+16*(i+1)]:
            dx,dy=(p.x-x)/r,p.y/r
            scale=(abs(dx)**4+abs(dy)**4)**(-.25)
            p.x=x+r*dx*scale
            p.y=w*dy*scale
    axle.data.materials[0]=cast
    reshape(axle,root,a,[shadow])
    return dict(moved=sides,shift=shift,axle=axle.name)
