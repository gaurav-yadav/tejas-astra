"""V67. Low relief on two small patches abreast of the forward wear field."""
from pathlib import Path
import hashlib
from math import cos,sin,pi,copysign
import bpy
import bmesh
from coating import texture
from cutline import get
from underlay import lower_skin


def panels():
    z=lower_skin('Body')
    verts=[];faces=[];coat=[];smooth=[]
    def face(vs,m,soft=False):
        faces.append(vs)
        coat.append(m)
        smooth.append(soft)
    # Each island starts just inside the curved skin. The profile and
    # height following the dot are estimates made under simulated sun.
    def island(x,y,levels,power=1.,slope=0.):
        n=24
        def arc(t):return copysign(abs(t)**power,t)
        for k,(rx,ry,h,mat) in enumerate(levels):
            row=[]
            for j in range(n):
                a=2.*pi*j/n
                u=rx*arc(cos(a))
                v=ry*arc(sin(a))
                xx=x+u+(.002*min(1.,max(0.,(.016-h)/.014)) if power<1. else .0)
                yy=y+v+slope*u+.0042*(u/rx)**2*(power<1.)
                row.append(len(verts))
                arch=.0015*(u/rx)**2 if power<1. and k>=4 else 0.
                verts.append((xx,yy,z(xx,yy)-h+arch))
            if not k:face(row,mat)
            else:
                for j in range(n):
                    m=mat
                    if power==1. and k in (2,3) and j in (1,2,3,12,13,14):m=4
                    if power<1. and k==5 and j in (12,13,14,15,22,23):m=5
                    face((old[j-1],row[j-1],row[j],old[j]),m,k in (2,3,4,5))
            old=row
        face(row[::-1],mat)
    for x,y,size,h in ((.185,-.401,.92,.68),(.234,.466,.85,.49)):
        island(x,y,[(a*size,b*size,t*h,m)for a,b,t,m in (
            (.030,.026,-.002,1),(.031,.026,.001,1),
            (.027,.022,.004,0),(.019,.018,.013,0),
            (.017,.017,.016,1),(.014,.014,.015,2),
            (.013,.013,.006,3))])
    # The pale bar appears on screen above the centreline in f20533.
    # Do not assume a corresponding pale patch on the other side.
    island(.19,-.342,[(.034,.012,-.002,1),(.035,.012,.0015,1),
                       (.035,.011,.0038,0),(.033,.010,.0075,0),
                       (.033,.009,.0098,4),(.035,.010,.012,4),
                       (.034,.008,.015,5),(.029,.0023,.017,5)],.57,.093)
    key='SM_TJ_V67_BellyTrim'
    assert key not in bpy.data.objects
    mesh=bpy.data.meshes.new(key)
    mesh.from_pydata(verts,[],faces)
    for k in ['V12_Pale','V12_Slate','V12_ApertureRim','V64_Inset','V12_Steel','V5_Bright']:
        mesh.materials.append(bpy.data.materials['M_TJ_'+k])
    uv=mesh.uv_layers.new(name='UV_Base')
    # Pack the solid-colour faces as individual patches, including the
    # end caps. Do not project the vertical walls into a line.
    for i,(f,m,soft) in enumerate(zip(mesh.polygons,coat,smooth,strict=True)):
        f.material_index=m
        f.use_smooth=soft
        for j,l in enumerate(f.loop_indices):
            a=2.*pi*j/len(f.loop_indices)+pi/4.
            uv.data[l].uv=((i%22+.5+.43*cos(a))/22,(i//22+.5+.43*sin(a))/22)
    mesh.update()
    assert not mesh.validate()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert bm.calc_volume(signed=True)>0
    bm.free()
    obj=bpy.data.objects.new(key,mesh)
    host=get('Body')
    host.users_collection[0].objects.link(obj)
    obj.parent=host.parent
    return dict(name=key,verts=len(verts),faces=len(faces),slots=[i.name for i in mesh.materials])


def apply():
    return dict(form=panels(),film=replace())


def replace():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    key='TJ • V22 • Keel finish'
    material=bpy.data.materials['M_TJ_V10Quarter_V6_Airframe']
    src=bpy.data.images[key]
    slot=material.node_tree.nodes['V22 · Skin, sheen, relief and footprint']
    assert src==slot.image and src.users==1 and material.users==1
    art=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    assert src.packed_file.data==(art/'V65-patina.png').read_bytes()
    replacement=texture(key+' · margin','V67-fields.png')
    replacement.alpha_mode='CHANNEL_PACKED'
    assert tuple(replacement.size)==tuple(src.size)
    assert src.alpha_mode==replacement.alpha_mode
    assert replacement.colorspace_settings.name==src.colorspace_settings.name
    slot.image=replacement
    assert not src.users
    bpy.data.images.remove(src)
    replacement.name=key
    assert replacement.name==key
    return dict(key=key,material=material.name,digest=hashlib.sha256(replacement.packed_file.data).hexdigest())
