"""V49 · Nose-wheel tread study. Replace only the narrow crowns.

AW04_015 and f06408 show a denser group of narrow dark tracks when
viewed along the airframe. The five-groove pattern is a visual reading
of those crops. All curves are authored in model space.
"""
from math import cos, sin, tau, floor
from mathutils import Vector
from cutline import get

# Each entry is a fractional old profile index for UV transfer, then
# distance from the midline of this tyre and drawn radius in model mm.
# The deeper line in the V48 contact art follows the second groove.
HALF=[
    (0,None,None),(1,None,None),(2,None,None),
    (3,57.2,178.87),(3.24,54.0,180.97),(3.32,52.55,181.86),
    (3.43,51.10,179.32),(3.57,46.60,180.95),
    (3.65,45.15,184.58),(3.72,43.70,184.87),(3.85,36.8,186.01),
    (4,29.70,186.67),(5,28.20,186.82),(6,26.70,183.98),
    (7,22.40,184.17),(8,20.90,187.05),(8.12,19.45,187.14),
    (8.48,12.1,187.42),(8.68,5.35,187.5),(8.77,3.8,187.5),
    (8.89,2.2,184.45),(9,0,184.45)]


def shape(o):
    mesh=o.data
    uv_names=['UV_Base','UV_Wheels','UV_V48_Casing']
    assert (mesh.users==1 and not o.modifiers and not mesh.shape_keys
            and not mesh.has_custom_normals and not mesh.color_attributes)
    assert [x.name for x in mesh.uv_layers]==uv_names
    assert mesh.uv_layers.active.name=='UV_Base'
    assert len(mesh.vertices)==len(mesh.polygons)==64*19
    assert [m.name for m in mesh.materials]==['M_TJ_V48_Tyre','M_TJ_V48_ContactBand']
    assert all(p.use_smooth and p.loop_start==4*p.index for p in mesh.polygons)
    old=[v.co.copy() for v in mesh.vertices]
    # Preserve the authored centre, using the two opposed crown points.
    centre=(old[9*64]+old[9*64+32])/2.
    assert abs((old[9*64]-centre).length-.1875)<1.e-6
    uv0={u.name:[d.uv.copy() for d in u.data] for u in mesh.uv_layers}
    profiles=[(j,-y if y else y,r) for j,y,r in HALF]
    profiles.extend((18-j,y,r) for j,y,r in reversed(HALF[:-1]))
    pts=[]
    faces=[]
    slots=[]
    uvs={name:[] for name in uv_names}
    for i,(u,y,r) in enumerate(profiles):
        end=profiles[i+1][0] if i+1<len(profiles) else 19
        row=floor(u+1.e-6)
        assert 0<end-u<=1.000001 and end<=row+1.000001
        for j in range(64):
            if y is None:
                pts.append(old[row*64+j])
            else:
                theta=tau*j/64
                pts.append(centre+Vector((r*cos(theta),y,r*sin(theta)))*.001)
            k,i1=(j+1)%64,(i+1)%len(profiles)
            faces.append((i*64+j,i1*64+j,i1*64+k,i*64+k))
            slots.append(int(3<=row<15 or row==18))
            poly=mesh.polygons[64*row+j]
            assert list(poly.vertices)==[64*row+j,64*((row+1)%19)+j,64*((row+1)%19)+k,64*row+k]
            for name,source in uv0.items():
                a,b,c,d=source[poly.loop_start:poly.loop_start+4]
                if row==u and end==row+1:
                    uvs[name].extend((a,b,c,d))
                else:
                    uvs[name].extend((a.lerp(b,u-row),a.lerp(b,end-row),
                                      d.lerp(c,end-row),d.lerp(c,u-row)))
    mesh.clear_geometry()
    mesh.from_pydata(pts,[],faces)
    mesh.update()
    for name in uv_names:
        channel=mesh.uv_layers.get(name) or mesh.uv_layers.new(name=name,do_init=False)
        for target,v in zip(channel.data,uvs[name],strict=True):target.uv=v
    mesh.uv_layers.active=mesh.uv_layers['UV_Base']
    mesh.uv_layers.active.active_render=True
    for p,k in zip(mesh.polygons,slots,strict=True):
        p.material_index=k
        p.use_smooth=True
    mesh.update()
    assert not mesh.validate()
    for row in range(3):
        for j in range(64):
            assert mesh.vertices[row*64+j].co==old[row*64+j]
            assert mesh.vertices[len(pts)-(row+1)*64+j].co==old[(18-row)*64+j]
    return dict(rows=len(profiles),count=len(pts),centre=list(centre),
                uv=uv_names,grooves=5)


def apply():
    return {side:shape(get('Front_'+side+'Tyre'))for side in 'LR'}
