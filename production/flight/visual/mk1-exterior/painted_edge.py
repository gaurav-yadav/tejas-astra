"""V8. A painted lip across the fixed wing, with the recess still dark.

The Aero India photographs support a fine, intermittent division under
the print. Leave the four animated controls and their frames in place.
"""
import bpy


def finish(tag, colour, roughness, metal=.078):
    key='M_TJ_V8_'+tag
    assert key not in bpy.data.materials
    mat=bpy.data.materials.new(key)
    mat.use_nodes=True
    mat.diffuse_color=(*colour,1)
    mat.metallic=metal
    mat.roughness=roughness
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=mat.diffuse_color
    shader.inputs['Roughness'].default_value=roughness
    shader.inputs['Metallic'].default_value=metal
    return mat


def divide(s,root,side):
    # Resample the existing two shells on a shared span grid. The plan and
    # tank-free outline stay put. Re-use the packed upper/lower paint at
    # each new row and give each stencil an independent visual centre.
    from bisect import bisect_left
    sign=1 if side=='L' else -1
    grid=[]
    parts=[]
    for group in ('Inner','Outer'):
        key=group+'Edge'
        ob=s.objects['SM_TJ_'+key+'_'+side]
        m=ob.data
        xf=root.matrix_world.inverted() @ ob.matrix_world
        line=s.objects['SM_TJ_'+key+'Return_'+side].data
        curve=line.splines[0].points
        assert len(curve)*4==len(m.vertices)
        uv=m.uv_layers['UV_Wings'].uv
        coords={loop.vertex_index:uv[i].vector.copy()for i,loop in enumerate(m.loops)
                if uv[i].vector.x>=0}
        for i,node in enumerate(curve):
            ring=[xf@m.vertices[i*4+a].co for a in range(4)]
            grid.append((abs(ring[0].y),ring+[coords[i*4+a]for a in range(4)]+[node.co.xyz.copy()]))
        parts.append((m,xf.inverted(),line))
    span=[y for y,row in grid]
    assert len(span)==23 and abs(span[12]-2.500)<.001
    def interp(y):
        j=max(1,min(len(span)-1,bisect_left(span,y)))
        amount=(y-span[j-1])/(span[j]-span[j-1])
        assert -.00001<=amount<=1.00001
        return [p.lerp(q,amount)for p,q in zip(grid[j-1][1],grid[j][1])]
    for (m,inv,line),rows,cy in zip(parts,(
            span[:9]+[1.783,1.918,2.064,2.156],
            [2.162,2.416,2.700,3.039,3.362]+span[18:]),
            (1.480,3.383),strict=True):
        line.bevel_depth=.0079
        assert len(rows)==len(line.splines[0].points)
        # A small printed clearance ahead of the split, visible in f18484.
        mid=interp(cy)
        cx=(mid[0].x+mid[1].x)/2.
        plate=m.uv_layers['UV_Wings'].uv
        label=m.uv_layers['UV_V04_EdgeLabel'].uv
        slices=[interp(y)for y in rows]
        for j,values in enumerate(slices):
            line.splines[0].points[j].co.xyz=values[8]
            for k,p in enumerate(values[:4]):
                m.vertices[4*j+k].co=inv@p
        for i,loop in enumerate(m.loops):
            j,k=divmod(loop.vertex_index,4)
            if plate[i].vector.x>=0:plate[i].vector=slices[j][4+k]
            if tuple(label[i].vector)==(-1.,-1.):continue
            p=slices[j][k]
            label[i].vector=(.5-(p.y-cy*sign)/.516,.5+(p.x-cx-.032*(abs(p.y)-cy))/.121)
        m.update()


def apply():
    s=bpy.context.scene
    root=s.objects['TJ • Root']
    seam=finish('PaintedReturn',(.123,.157,.186),.485)
    record={}
    for side,sign in zip('LR',(1,-1)):
        wing=s.objects['SM_TJ_Wing_'+side]
        mesh=wing.data
        assert wing.matrix_basis.is_identity and mesh.users==1
        assert mesh.materials[1].name=='M_TJ_Break'
        slot=len(mesh.materials)
        mesh.materials.append(seam)
        affected=[]
        for p in mesh.polygons:
            if p.material_index!=1 or abs(p.normal.z)<.74:continue
            if not (-4.078<p.center.x<-3.966 and abs(p.center.y)>.957):continue
            # Exposed faces on the upper and lower lip. Keep vertical sides
            # of the actual break on their original darker material.
            p.material_index=slot
            affected.append(p.index)
        mesh.update()
        assert len(affected)>32, (side,len(affected))
        record[side]=affected
        divide(s,root,side)
    return record
