"""V5. Ease the visible panel edges without moving the photographed slot pairs.

0296 (closed) and f05347 (raised) show different parts of the opening.
Keep the four rows, gently flare the inside and roll the sliver at the
outer margin. The adjustments are art ratios within the V4 mesh.
"""
from math import cos,sin,pi
from mathutils import Vector as V
import bpy,bmesh
from brake_shaft import metal


def split(bm,a,b,t=.5):
    edge=bm.edges.get((a,b))
    assert edge
    return bmesh.utils.edge_split(edge,a,t)[1]


def seam(bm,a,b):
    common=set(a.link_faces)&set(b.link_faces)
    assert len(common)==1
    face=common.pop()
    bmesh.utils.face_split(face,a,b)


def soften(bm,v,slot0):
    # Divide each rounded end into ten segments. Leave both long edges
    # and the adjoining skin corners fixed. BMesh carries all UV layers.
    for i in range(120,408,36):
        def loop(j):
            vs=v[j:j+12]
            head=(vs[2].co+vs[9].co)*.5
            tail=(vs[3].co+vs[8].co)*.5
            half=(head-tail)*.5
            radius=.25*((vs[2].co-vs[9].co)+(vs[3].co-vs[8].co))
            return (head+tail)*.5,half,radius
        c,h,r=loop(i)
        mid=loop(i+12)[0]
        low=loop(i+24)[0]
        # The inner ends are less pinched than the earlier deep cut.
        settings=[(c,.936,1.039),(c.lerp(mid,.65),.936,.962),(c.lerp(low,.53),.943,1.102)]
        midpoints={}
        for row,(centre,span,scale) in enumerate(settings):
            s=i+row*12
            for top,order in ((1,[2,1,0,11,10,9]),(-1,[8,7,6,5,4,3])):
                def point(t):
                    return centre+top*((span+scale*sin(pi*t)*r.length/h.length)*h+scale*cos(pi*t)*r)
                for j,k in enumerate(order):
                    v[s+k].co=point(j/5)
                for j,(a,b) in enumerate(zip(order,order[1:])):
                    nv=split(bm,v[s+a],v[s+b])
                    nv.co=point((j+.5)/5)
                    midpoints[row,top,j]=nv
        for row in range(2):
            for top in (1,-1):
                for j in range(5):
                    seam(bm,midpoints[row,top,j],midpoints[row+1,top,j])
        for a in v[i+12:i+24]:
            for f in a.link_faces:
                if f.material_index in (2,3):
                    if f.material_index==2:f.material_index=slot0
                    else:f.material_index=slot0+1
                    f.smooth=True

    # Roll the thin exposed perimeter into the thicker central return.
    # Preserve the lower central pad used by the older return object.
    for i in range(60):
        row,col=divmod(i,10)
        ratio=.48 if row==0 or col in (0,9) else (.61 if row<=3 else .90)
        v[i+60].co=v[i].co.lerp(v[i+60].co,ratio)

    # Keep the tab seats over the existing closed cutout. Split across
    # the square lips to fold their tips and chamfer the outside corners.
    for base in (408,420):
        rows=[v[z:z+4] for z in range(base,base+12,4)]
        rim=[]
        for index,(rear,end,inner,lower) in enumerate(rows):
            lower.co=end.co.lerp(lower.co,.63)
            inner.co=rear.co.lerp(inner.co,.78)
            up=split(bm,rear,end,.932)
            down=split(bm,inner,lower,.932)
            out=(end.co-lower.co).normalized()
            end.co-=out*.002
            lower.co+=out*.0015
            if index!=1:
                inset=(rows[1][1].co-end.co).normalized()*.0048
                end.co+=inset
                lower.co+=inset
            rim.append((up,down))
        for i in (0,2):
            seam(bm,*rim[i])
        for a,b in zip(rim,rim[1:]):
            seam(bm,a[0],b[0])
            seam(bm,a[1],b[1])
        for a,b in zip(rows,rows[1:]):
            endface=set(a[1].link_faces)&set(a[3].link_faces)&set(b[1].link_faces)
            assert len(endface)==1
            endface.pop().material_index=slot0+2
    for f in bm.faces:
        # Use the existing exterior finish and its UVs across the tab.
        if f.material_index==4:f.material_index=0
    bm.normal_update()


def apply():
    s=bpy.context.scene
    assert s.frame_current==1
    paints=[metal('CutLip',(.164,.196,.205),.56,.16,.156),
            metal('CutWall',(.086,.102,.11),.555,.18,.17),
            metal('TabNose',(.126,.153,.171),.52,.16,.039)]
    changed={}
    for side in 'LR':
        part=s.objects['SM_TJ_AirBrake_'+side]
        g=part.data
        assert g.users==1 and not g.shape_keys and len(g.vertices)==432
        uv=[u.name for u in g.uv_layers]
        assert len(uv)==3 and len(g.materials)==5
        for m in paints:g.materials.append(m)
        bm=bmesh.new()
        try:
            bm.from_mesh(g)
            order=list(bm.verts)
            soften(bm,order,5)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
            bm.to_mesh(g)
            g.update()
        finally:bm.free()
        assert not g.validate() and [u.name for u in g.uv_layers]==uv
        assert abs(g.vertices[1].co.y-.848)<.005
        changed[part.name]=len(g.vertices)
    return dict(changed=changed,opening='Centres and closed plan outline held. Rim profile and tab finish are visual estimates.')
