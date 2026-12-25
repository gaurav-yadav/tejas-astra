"""V55 · Relief and finish on the existing fixed tail fairing.

Use the light band and dark lower roll in 0100, 0104 and 0296 as
appearance cues. No assumed function. Depths and surface values are
provisional. Leave the opposite flank free of the unconfirmed ridge.
"""
from math import sin,cos,pi,tau
from pathlib import Path
import hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from cutline import get
from fin_fairing import delta as previous,smooth


def shape(x,y,z):
    t=(-x-4.364)/1.412
    if y<=0 or not 0<t<1:return 0.
    axis=2.712+.016*t-.022*sin(pi*t)
    # A very fine point, then more mass on the underside. The profile
    # closes before the yellow mark. The upper glint comes from the sun.
    height=sin(pi*t**1.11)
    spread=.009+.067*sin(pi*t**1.33)**.75
    r=(z-axis)/spread
    if abs(r)>=1:return 0.
    crown=(1-r*r)**1.84
    tip=(1-r*r)**13.7
    return .0572*height**.91*(.73*crown+.27*tip)*(1+.37*r)


def crest(skin):
    mesh=skin.data
    assert len(mesh.vertices)==6046 and len(mesh.uv_layers)==5
    moved=[]
    for v in mesh.vertices:
        x,y,z=v.co
        if y<0 or not -5.79<x<-4.30:continue
        old=previous(x,y,z)
        if y<=old:continue
        # Preserve the existing junction beneath the fixed fin. The
        # ridge belongs only to the exposed face of the fairing.
        fresh=old+smooth((y-.095)/.062)*(shape(x,y,z)-old)
        if abs(fresh-old)>1.e-8:
            v.co.y=y+fresh-old
            moved.append((v.index,old,fresh))
    mesh.update()
    assert len(moved)>330 and not mesh.validate()
    return dict(count=len(moved),old=max(v[1] for v in moved),new=max(v[2] for v in moved),
                range=[list(map(min,zip(*(mesh.vertices[i].co for i,_,_ in moved)))),
                       list(map(max,zip(*(mesh.vertices[i].co for i,_,_ in moved))))])


def metal(label,rgb,rough,amount):
    m=bpy.data.materials.new('M_TJ_V55_'+label)
    m.use_nodes=True
    i=m.node_tree.nodes['Principled BSDF'].inputs
    i['Base Color'].default_value=m.diffuse_color=(*rgb,1.)
    i['Roughness'].default_value=m.roughness=rough
    i['Metallic'].default_value=m.metallic=amount
    return m


def cluster(sd,skin,tree,alloy,rim):
    sg=1 if sd=='L' else -1
    ob=get('V1_HousingInk_'+sd)
    mesh=ob.data
    assert ob.parent==skin.parent and mesh.users==1
    assert len(mesh.vertices)==100 and len(mesh.materials)==2
    assert mesh.materials[0].name=='M_TJ_V1_CheekTick'
    mesh.materials.append(alloy)
    mesh.materials.append(rim)
    verts=[]
    faces=[]
    def point(x,z,relief):
        p,n,i,_=tree.ray_cast((x,sg*.80,z),(0,-sg,0))
        assert p is not None and sg*n.y>.57 and skin.data.polygons[i].material_index==0
        verts.append(Vector((x,p.y+sg*relief,z)))
        return len(verts)-1
    def roundel(x,z,sections,sides):
        start=len(verts)
        for j,(radius,rise,slot) in enumerate(sections):
            for i in range(sides):
                a=tau*i/sides
                point(x+radius*cos(a),z-sg*radius*sin(a),rise)
                if j:
                    k=(i+1)%sides
                    b=start+(j-1)*sides
                    faces.append(((b+i,b+k,b+sides+k,b+sides+i),slot,True))
        end=len(verts)
        faces.append((tuple(reversed(range(start,start+sides))),1,False))
        # A fan follows the fairing where a flat bridging n-gon would dip.
        centre=point(x,z,sections[-1][1])
        for i in range(sides):
            faces.append(((end-sides+i,end-sides+(i+1)%sides,centre),sections[-1][2],True))

    # Two above, two on either side, four below. Positions follow the
    # small shaded rings in base_heads. Vary the top facets slightly.
    for i,(dx,dz) in enumerate(((-12.6,36),(12.6,36),(-38,11),(38,11),
                               (-38,-12),(38,-12),(-38,-33),(-12.6,-33),(12.6,-33),(38,-33))):
        h=.00178+.000217*cos(i*2.73+sg*.64)
        r=.00498+.000218*sin(i*8.)
        roundel(-5.802-.001*dx,2.588+.001*dz,
                [(r,-.0014,1),(r,.00038,1),(.79*r,h*.84,2),(.43*r,h,2)],10)
    roundel(-5.802,2.588,[(.0197,-.00136,1),(.0198,.00054,1),
             (.0186,.00156,3),(.0165,.00179,2),(.0156,.00127,1),
             (.0125,.00124,2),(.007,.00124,2)],28)
    # Paint the U on the face in the existing ochre. The stripe follows
    # the curved host, with narrow square ends and a smooth lower arc.
    base=len(verts)
    path=[(pi,.0076),*[(pi+i*pi/16,0.) for i in range(17)],(tau,.0076)]
    for i,(a,dz) in enumerate(path):
        for r in (.0091,.01372):
            point(-5.802+r*cos(a),2.58745+dz+r*sin(a),.00158)
        if i:
            j=base+2*i
            loop=(j-2,j-1,j+1,j)
            faces.append((loop[::-1] if sg>0 else loop,0,True))

    mesh.clear_geometry()
    mesh.from_pydata(verts,[],[f[0]for f in faces])
    uv=mesh.uv_layers.get('UV_Base') or mesh.uv_layers.new(name='UV_Base')
    for p,(_,slot,smooth) in zip(mesh.polygons,faces,strict=True):
        p.use_smooth=smooth
        p.material_index=slot
        axis=1 if slot==0 else max(range(3),key=lambda i:abs(p.normal[i]))
        if slot==0:assert p.normal.y*sg>.66
        for j in p.loop_indices:
            x,y,z=verts[mesh.loops[j].vertex_index]
            u,v=((sg*y-.085,z-2.538),(-x-5.752,z-2.538),(-x-5.752,sg*y-.085))[axis]
            uv.data[j].uv=(.05+u*8,.05+v*8)
    mesh.update()
    assert not mesh.validate()
    return dict(vertices=len(verts),triangles=len(mesh.loops)-2*len(mesh.polygons),
                heads=10,stroke_faces=len(path)-1)


def change(label,source,filename,host):
    # Replace just this generated pass of the authored map. The channel
    # roles, sampler, name, UV set, material and node graph all stay put.
    from coating import texture
    art=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    key='TJ • '+label
    old=bpy.data.images[key]
    assert old.users==1 and old.packed_file.data==(art/source).read_bytes()
    ref=[n for n in host.data.materials[0].node_tree.nodes if getattr(n,'image',None)==old]
    assert len(ref)==1
    image=texture(key+' · pending',filename)
    assert tuple(old.size)==tuple(image.size) and old.alpha_mode==image.alpha_mode
    assert old.colorspace_settings.name==image.colorspace_settings.name
    ref[0].image=image
    assert old.users==0
    bpy.data.images.remove(old)
    image.name=key
    assert image.users==1 and image.name==key
    return dict(image=key,source=source,filename=filename,host=host.name,
                digest=hashlib.sha256(image.packed_file.data).hexdigest())


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    skin=get('FinBase')
    info=crest(skin)
    m=skin.data
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],[list(p.vertices) for p in m.polygons])
    alloy=metal('GreyHead',(.124,.143,.155),.362,.48)
    rim=metal('Ring',(.205,.240,.245),.295,.61)
    sides={sd:cluster(sd,skin,tree,alloy,rim)for sd in 'LR'}
    images=[change('V29 • Dorsal strip','V29-spine.png','V55-rise.png',get('Spine')),
            change('V10 • Fin base','V10-base.png','V55-fairing.png',skin)]
    return dict(crest=info,sides=sides,images=images,
                limits='Estimated shading, depth, small marks and right-hand correspondence.')
