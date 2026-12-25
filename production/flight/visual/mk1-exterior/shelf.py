"""V30 · Aft inboard silhouette. Coordinates are a local visual fit to the roll."""
import bpy

# First of the two existing corners in each section, expected XY and new crest.
# The trailing edge remains thin. The edge of the moving panel is untouched.
CORNERS = (
    (51, -5.6798, .626, -5.7504, .626, 2.0069, .0111),
    (65, -5.5191, .708, -5.7481, .678, 2.0099, .0091),
    (80, -5.2924, .790, -5.7240, .705, 2.0128, .0082),
    (97, -5.1031, .868, -5.0210, .812, 2.0398, .0106),
)


def apply():
    assert bpy.app.background
    result={}
    for side,sign in [('L',1),('R',-1)]:
        obj=bpy.data.objects['SM_TJ_Wing_'+side]
        mesh=obj.data
        assert mesh.users==1 and len(mesh.uv_layers)==8
        marks=[]
        for i,x,y,u,v,h,t in CORNERS:
            top,bottom=(mesh.vertices[j].co for j in (i,i+1))
            thickness=top.z-bottom.z
            assert .011<thickness<.014
            for p in (top,bottom):
                assert abs(p.x-x)<.0002 and abs(p.y-sign*y)<.0002
            marks.append([i,list(top),list(bottom)])
            top[:]=(u,sign*v,h)
            bottom[:]=(u,sign*v,h-t)
        mesh.update()
        mesh.calc_loop_triangles()
        touched={j for i,*_ in CORNERS for j in (i,i+1)}
        faces=[f for f in mesh.loop_triangles if touched.intersection(f.vertices)]
        # Corner fold and degenerate face guards on the original quad strips.
        low=min(t.normal.dot(mesh.polygons[t.polygon_index].normal) for t in faces)
        area=min(t.area for t in faces)
        assert low>.95 and area>.00005,(side,low,area)
        result[side]=dict(original=marks,vertices=len(touched),triangle_alignment=low,
                          smallest_area=area)
    return result
