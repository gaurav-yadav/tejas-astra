"""Two fin strips, corrected warning paint and four readable wing labels."""
from math import cos,sin,radians
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import bpy
import paint_layers as l
from parts import srgb

def refit():
    fin=l.obj('Fin')
    fin.data.calc_loop_triangles()
    w=l.space(fin)
    # The diagonal of a non-planar authoring quad matters. Use the exact
    # evaluated split. Casting the raw polygon put the left strip inside.
    tree=BVHTree.FromPolygons([w@v.co for v in fin.data.vertices],
            [t.vertices[:] for t in fin.data.loop_triangles],all_triangles=True)
    rec={}
    for side,sg in [('L',1),('R',-1)]:
        o=l.obj('FinStrip_'+side);m=o.data
        assert m.users==1 and len(m.vertices)==26 and not o.modifiers
        xf=l.space(o)
        def hit(x,z):
            p=tree.ray_cast(V((x,.8*sg,z)),V((0,-sg,0)),1.0)[0]
            assert p is not None and sg*p.y>.014,(side,x,z,p)
            return p
        def offset(p):return (p.y-hit(p.x,p.z).y)*sg
        def bounds():
            pts=[xf@v.co for v in m.vertices]
            # Probe vertices, centre of each face and three intermediate rails.
            samples=[offset(p)for p in pts]
            for f in m.polygons:
                c=[pts[i] for i in f.vertices]
                assert len(c)==4
                for u in (.25,.50,.75):
                    for v in (.25,.50,.75):
                        p=(1-u)*((1-v)*c[0]+v*c[1])+u*((1-v)*c[3]+v*c[2])
                        samples.append(offset(p))
            return [round(v,7)for v in [min(samples),max(samples)]]
        before=bounds()
        assert before[0]<0 if side=='L' else before[1]>.003
        for v in m.vertices:
            q=xf@v.co
            dx=q.x+4.565;dz=q.z-3.592
            # Move toward the leading sweep, as in H (port) and A and D (starboard).
            x=-4.376+.951*dx;z=3.473+.951*dz
            p=hit(x,z)
            p.y+=sg*.00168
            v.co=xf.inverted()@p
        m.update()
        after=bounds()
        assert .0004<=after[0] and after[1]<.0031,after
        new=l.isolated(o,0,'FinLight_'+side)
        assert new.node_tree.nodes.get('Principled BSDF')
        p=new.node_tree.nodes['Principled BSDF']
        assert not p.inputs['Base Color'].is_linked
        p.inputs['Base Color'].default_value=new.diffuse_color=srgb('cbdcb7')
        p.inputs['Roughness'].default_value=.33
        rec[side]=dict(old_gap=before,new_gap=after,space='artist coordinates',material=new.name)
    return rec

def stencils():
    # Both words read from aft. Rotating the aircraft to face up on
    # screen then puts NO on the left and STEP on the right on both sides.
    img=l.pack('No-step',raw=True)
    m=bpy.data.materials['M_TJ_EdgePanels']
    uv='UV_V04_EdgeLabel'
    r={}
    for side,sg in [('L',1),('R',-1)]:
        for stem,a,b,slope in [('OuterEdge',-4.674,3.314,.128),('InnerEdge',-4.882,1.719,.149)]:
            o=l.obj(stem+'_'+side)
            assert len(o.material_slots)==1 and o.material_slots[0].material==m
            def mapping(f,pts):
                # Screen-facing surface only. All edges and the underside are parked.
                top=((pts[1]-pts[0]).cross(pts[2]-pts[0])).normalized()
                if top.z<.70:return
                out=[]
                for q in pts:
                    u=-(q.y-sg*b)
                    v=q.x-a-slope*(q.y*sg-b)
                    out.append((.5+u/.542,.5+v/.124))
                return out
            r[o.name]=dict(upper_faces=l.add_uv(o,uv,mapping),centre=[a,b*sg],slope=slope)
    r['material']=l.ink(m,uv,img,'142331',amount=.92)
    return r
def warnings():
    # The existing cheek projection bends the letters across the joint.
    # Bind a new side projection only to the broad, outer part of each cheek.
    uv='UV_V04_Intake'
    img=l.pack('Intake')
    r={}
    for side,sg in [('L',1),('R',-1)]:
        o=l.obj('Cheek_'+side)
        def mapping(f,pts):
            c=sum(pts,V())/len(pts)
            n=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized()
            if c.y*sg<.884 or n.y*sg<.20:return
            return [((q.x-.45)/1.50 if sg<0 else (1.95-q.x)/1.50,
                     ((q.z-1.345)/.75+(1 if sg<0 else 0))*.5) for q in pts]
        r[side]=l.add_uv(o,uv,mapping)
    m=bpy.data.materials['M_TJ_Shoulders'];nt=m.node_tree
    nodes=nt.nodes;link=nt.links.new
    uvnode=nodes.new('ShaderNodeUVMap')
    uvnode.uv_map=uv;uvnode.location=(-968,-933)
    tex=nodes.new('ShaderNodeTexImage')
    tex.extension='CLIP';tex.image=img;tex.location=(-739,-939)
    tex.label='Right and left lettering'
    link(uvnode.outputs[0],tex.inputs[0])
    mix=nodes.new('ShaderNodeMixRGB')
    mix.label='Intake warning on paint';mix.location=(-246,-973)
    colour=nodes['Principled BSDF'].inputs['Base Color']
    link(colour.links[0].from_socket,mix.inputs[1])
    link(tex.outputs['Color'],mix.inputs[2])
    link(tex.outputs['Alpha'],mix.inputs[0])
    link(mix.outputs[0],colour)
    return dict(faces=r,uv=uv,layer=img.name)

def apply():
    l.guard()
    return dict(colour=l.artwork(),fin=refit(),stencils=stencils(),warning=warnings())
