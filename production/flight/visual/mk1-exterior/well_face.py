"""V57. Pale rear wall and dark rounded inset seen behind the bright diagonal.

Use after the two tab cutouts. The height and width of the original recess
are retained. The wall is a separate seated skin, with a shallow dark face.
The relief, outline, far side and shaded interior are visual estimates.
"""
from math import atan2,cos,sin,tau
import bpy
from mathutils import Vector
import coating
from cutline import get


def face(obj,sg,coat):
    g=obj.data
    assert len(g.vertices)==306 and len(g.materials)==5 and g.users==1
    assert g.materials[2].name=='M_TJ_V5_WornSide'
    g.materials[2]=coat
    # Same fixed wall from H01. Adopt the ends on the back as contact
    # points. The radius of the original patch was .025 in model units.
    a,b=Vector((-.226369,.314953,-.160049)),Vector((-.239959,.684088,-.182794))
    c,d=Vector((-.265118,.318798,-.083931)),Vector((-.276835,.688609,-.105896))
    pts,uv,faces=[],[],[]
    def point(u,v,h):
        q=a.lerp(b,u).lerp(c.lerp(d,u),v)
        q.x=sg*(q.x+h)
        pts.append(q)
        uv.append((u,v))
        return len(pts)-1
    def poly(ids,slot,smooth=False):
        faces.append((ids if sg>0 else ids[::-1],slot,smooth))
    centre=point(.5,.5,.0018)
    # Put extra samples at either shoulder. The same parameterisation
    # carries the new paint around the rounded corners of the inset.
    us=(.006,.09,.18,.27,.36,.45,.51,.55,.58,.605,.626,.646,.662,.677,
        .692,.706,.72,.734,.748,.763,.778,.794,.814,.835,.86,.89,.93,.967,.994)
    vs=(.158,.29,.41,.5,.59,.71,.842)
    edge=[*((u,.034)for u in us),*((1.,v)for v in vs),
          *((u,.966)for u in reversed(us)),*((0.,v)for v in reversed(vs))]
    n=len(edge)
    def band(ring,slot,smooth=False):
        now=len(pts)
        for u,v,h in ring:point(u,v,h)
        assert len(pts)==now+n
        for i in range(n):
            j=(i+1)%n
            if now==1:poly((centre,now+j,now+i),slot)
            else:poly((now+i-n,now+j-n,now+j,now+i),slot,smooth)
    band([(u,v,-.0006 if u in (0.,1.) else .0011)for u,v in edge],0)
    band([(u,v,.0036)for u,v in edge],1)
    band([(.5+(u-.5)*.992,.5+(v-.5)*.971,.0047)for u,v in edge],2)
    for size,height,slot in [(1.,.0047,2),(.968,.00445,1),(.941,.00312,3),
                             (.918,.00245,4)]:
        ring=[]
        for u,v in edge:
            t=atan2((v-.5)*.085/.0315,(u-.72)*.37/.039)
            def roundoff(value):
                return value*abs(value)**(-.135) if abs(value)>1.e-7 else 0.
            ring.append((.72+.039/.37*size*roundoff(cos(t)),
                         .5+.0315/.085*size*roundoff(sin(t)),height))
        band(ring,slot)
    h=point(.72,.5,.00235)
    for i in range(n):
        poly((h-n+i,h-n+(i+1)%n,h),4)
    g.clear_geometry()
    g.from_pydata(pts,[],[f for f,_,_ in faces])
    u=g.uv_layers.get('UV_Base') or g.uv_layers.new(name='UV_Base')
    for f,(_,slot,smooth) in zip(g.polygons,faces,strict=True):
        f.material_index=slot
        f.use_smooth=smooth
        for j in f.loop_indices:
            u.data[j].uv=uv[g.loops[j].vertex_index]
    g.update()
    assert not g.validate()
    # Keep all ten small metal heads on the wall, each over the painted
    # surround in recess_art. Find the seat on the revised mesh itself.
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(pts,[f for f,_,_ in faces])
    studs=get('V5_BrakeWell_'+obj.name[-1])
    assert studs.parent==obj.parent and len(studs.data.vertices)==368
    assert all(abs(studs.matrix_local[r][c]-obj.matrix_local[r][c])<1.e-5
               for r in range(4) for c in range(4))
    heads=[(312,y)for y in (70,56,42,28,15)]+[(220,y)for y in (15,28,42,56,70)]
    for idx,(x,y) in enumerate(heads):
        u=x/370.
        v=1.-y/85.
        q=a.lerp(b,u).lerp(c.lerp(d,u),v)
        q.x=0
        hit,normal,k,_=tree.ray_cast(q,Vector((-sg,0,0)))
        assert hit and faces[k][1]==2 and normal.x*sg>.71
        first=144+idx*16
        group=list(studs.data.vertices)[first:first+16]
        mid=sum((i.co for i in group),Vector())/16
        for i in group:i.co=hit+.803*(i.co-mid)+.00015*normal
    studs.data.update()
    assert not studs.data.validate()
    return dict(vertices=len(pts),faces=len(faces),triangles=len(g.loops)-2*len(g.polygons),heads=len(heads))


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    pic=coating.texture('TJ • V57 • Recess skin','V57-inner.png')
    wall=bpy.data.materials['M_TJ_V5_WornSide']
    coat=coating.layer(wall,'V57','UV_Base',pic,contrast=1.,rough=.87,relief=.0021,strength=.46)
    sides={sd:face(get('V1_BrakeSide_'+sd),sg,coat)for sd,sg in [('L',1),('R',-1)]}
    return dict(sides=sides,map=pic.name,finish=coat.name,
                limits='Right plate behind diagonal in f05347 and f05350. Shape, finish and the opposite side estimated.')
