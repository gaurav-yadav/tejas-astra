"""V69. Narrow the existing scoop at the head of the spine.

Compare the dark aperture to the swept front corner in 0100 and 0104.
Keep the inner sill on the curved rise. This is a visual estimate.
"""
import hashlib
import bpy
from pathlib import Path
from coating import texture
from cutline import get
from scoops import Surface
from weather import grain


def brow():
    ob=get('V6_Scoop_Brow')
    g=ob.data
    assert ob.matrix_local.is_identity and len(g.vertices)==314 and g.users==1
    seat=Surface([get('Spine'),get('FinBase')])
    moved=0
    for i,v in enumerate(g.vertices[:312]):
        x,y,z=v.co
        # Retain the buried end at the top of the rise. Draw the two
        # cheeks inward, including the lip, the turn and the backing.
        scale=(1.,1.,.92,.856,.785)[min(i//24,4)]
        yy=y*scale
        h=seat.crown(x,yy)-seat.crown(x,y)
        v.co.y=yy
        v.co.z+=h
        if abs(yy-y)>1.e-7:moved+=1
    # The inner stop is unchanged along the intersection with the crown.
    g.vertices[313].co.z=sum(g.vertices[288+j].co.z for j in range(24))/24.
    g.update()
    assert not g.validate()
    for n,col,r,metal in [
        ('Roll',(.154,.196,.211),.502,.116),
        ('Brow',(.156,.201,.226),.421,.104)]:
        mat=bpy.data.materials['M_TJ_V6_Scoop_'+n]
        assert mat.users==1 and mat.name in g.materials
        mat.diffuse_color=(*col,1.)
        mat.metallic=metal
        mat.roughness=r
        inp=mat.node_tree.nodes['Principled BSDF'].inputs
        inp['Base Color'].default_value=mat.diffuse_color
        inp['Metallic'].default_value=metal
        inp['Roughness'].default_value=r
        grain(mat,.081,.046,151.,.00007)
    return moved


def bend():
    # A gentle change in the rate of turn either side of the rising
    # transverse joint. Keep the original silhouette and all vertices.
    from math import cos,sin
    g=get('Spine').data
    assert g.has_custom_normals and g.users==1
    normals=[n.vector.copy() for n in g.corner_normals]
    original=[n.copy() for n in normals]
    changed=set()
    # The V28 strip has 40 vertices per section. The crown is column 10.
    # The V29 recess occupies a different group further along the spine.
    tilt={600:-.009,640:-.021,680:-.041,720:-.018,760:.068,800:-.043,
          840:-.071,880:-.044,920:-.009}
    for l in g.loops:
        i=l.vertex_index
        row=i-i%40
        if row not in tilt:continue
        j=10-abs(10-i%40)
        if not 1<=j<=8:continue
        v=normals[l.index]
        part=(0.,.22,.58,.89,1.,1.,.79,.4,.1)[j]
        ang=tilt[row]*part*(1. if i%40<10 else -1.)
        v.y,v.z=v.y*cos(ang)-v.z*sin(ang),v.y*sin(ang)+v.z*cos(ang)
        changed.add(l.index)
    g.normals_split_custom_set(normals)
    g.update()
    assert g.has_custom_normals
    diff=[(n.vector-original[j]).length for j,n in enumerate(g.corner_normals)]
    error=max(d for i,d in enumerate(diff) if i not in changed)
    print('normal changes',len(changed),error,max(diff))
    assert error<.0002 and max(diff)<.074
    return dict(corners=len(changed),off_patch=error,largest=max(diff))


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    moved=brow()
    turn=bend()
    key='TJ • V29 • Dorsal strip'
    old=bpy.data.images[key]
    root=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    assert old.users==1 and old.packed_file.data==(root/'V55-rise.png').read_bytes()
    mat=get('Spine').data.materials[0]
    assert mat.name=='M_TJ_V29Spine_Airframe' and mat.users==1
    slot,=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==old]
    new=texture(key+' · polish','V69-spine.png')
    assert new.colorspace_settings.name==old.colorspace_settings.name
    assert new.alpha_mode==old.alpha_mode and tuple(new.size)==tuple(old.size)
    slot.image=new
    assert not old.users
    bpy.data.images.remove(old)
    new.name=key
    assert new.name==key
    return dict(moved=moved,normals=turn,digest=hashlib.sha256(new.packed_file.data).hexdigest())
