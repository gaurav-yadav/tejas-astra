"""The four existing single-face ribbons at the aft hatches.
V09 and M show two short returns on the forward side of the main seam.
Use the saved strip topology on each side. No revisions to frame, UV or poses.
"""
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
def apply():
    s=bpy.context.scene
    inv=s.objects['TJ • Root'].matrix_world.inverted()
    skin=s.objects['SM_TJ_Body']
    ev=skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=ev.to_mesh()
    m.calc_loop_triangles()
    T=inv@skin.matrix_world
    tree=BVHTree.FromPolygons([T@v.co for v in m.vertices],[p.vertices[:]for p in m.loop_triangles],all_triangles=True)
    ev.to_mesh_clear()
    result={}
    for side,sg in [('L',1),('R',-1)]:
        guide=s.objects['SM_TJ_SkinBreak2_'+side]
        knots=[(inv@guide.matrix_world)@p.co.xyz for p in guide.data.splines[0].points]
        def seam(z):
            for a,b in zip(knots,knots[1:]):
                if min(a.z,b.z)-1.e-6<=z<=max(a.z,b.z)+1.e-6:
                    return a.lerp(b,(z-a.z)/(b.z-a.z)).x
            raise ValueError((z,side))
        for ix,(tip,low,high) in enumerate([(-4.119,2.249,2.381),(-4.178,2.398,2.478)]):
            name='SM_TJ_AftSeam%d_%s'%(ix,side)
            o=s.objects[name]
            strip=o.data
            assert strip.users==1 and len(strip.vertices)==26 and len(strip.polygons)==12
            assert o.material_slots[0].material.name=='M_TJ_Line'
            assert o.parent==s.objects['TJ • Root']
            back=(inv@o.matrix_world).inverted()
            # Two parallel boundaries form each three-sided outline.
            # Make the path turn at the existing shell creases. Even a
            # narrow strip cuts through the skin when it bridges a corner.
            lower_turn,upper_turn=[(2.2729,2.3517),(2.4212,2.458)][ix]
            for j,w in enumerate([-.00235,.00235]):
                left,right=low-w,high+w
                end=tip+w
                corner=.0085+w
                x0,x1=seam(left),seam(right)
                shape=[(x0,left),(x0+(end-corner-x0)*.41,left),(end-corner,left),
                       (end-.2929*corner,left+.2929*corner),(end,left+corner),
                       (end,lower_turn),(end,(left+right)/2),(end,upper_turn),
                       (end,right-corner),(end-.2929*corner,right-.2929*corner),(end-corner,right),
                       (x1+(end-corner-x1)*.41,right),(x1,right)]
                for k,(x,z) in enumerate(shape):
                    pt,n,_,_=tree.ray_cast(V((x,sg*2,z)),V((0,-sg,0)),1.99)
                    assert pt and n.y*sg>.245,(x,z,pt,n)
                    strip.vertices[k+13*j].co=back@(pt+V((0,sg*.00147,0)))
            strip.update()
            assert all(f.normal.y*sg>.14 and f.area>1.e-7 for f in strip.polygons)
            result[name]=dict(centreline=[tip,low,high],intent='Three-sided return at the adjacent seam. Estimate from M and V09.')
        # The visible marks have softer ends in M and V09. Reuse every
        # original boundary vertex. Keep centres, span and UVs fixed.
        for k in range(2):
            for j in range(3):
                name='SM_TJ_RearMark%d%d_%s'%(k,j,side)
                o=s.objects[name]
                mesh=o.data
                assert len(mesh.vertices)==26 and len(mesh.polygons)==12
                assert mesh.users==1 and o.material_slots[0].material.name=='M_TJ_Depth'
                t=inv@o.matrix_world
                points=[t@v.co for v in mesh.vertices]
                cx=sum(v.x for v in points)/26
                cz=sum(v.z for v in points)/26
                assert abs(abs(points[0].x-cx)-.025)<.00001 and abs(abs(points[0].z-cz)-.0115)<.00001
                for v,q in zip(mesh.vertices,points):
                    # Rounded rectangular plan with a short flat through the middle.
                    f=(q.x-cx)/.025
                    u=abs(f)
                    x=cx+.025*f*(1+.39*(1.-u*u))
                    edge=.0115*(1.-.69*u**8)
                    z=cz+(edge if q.z>cz else -edge)
                    hit,n,_,_=tree.ray_cast(V((x,sg*2.,z)),V((0,-sg,0)),1.99)
                    assert hit and sg*n.y>.19
                    v.co=t.inverted()@(hit+V((0,sg*.00175,0)))
                mesh.update()
                assert all(f.normal.y*sg>.1 and f.area>1e-7 for f in mesh.polygons)
                result[name]=dict(centre=[cx,cz],intent='Softer ends of the existing three lower pairs. Top pair retained.')
    return result
