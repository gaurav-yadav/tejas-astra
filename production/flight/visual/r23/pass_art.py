"""Pair of fixed, shallow tapered accents for the appearance study.
Dimensions in existing mesh coordinates. Position guided by three local crops.
The photographed dark shapes do not establish a function or depth.
"""
from mathutils import Vector
import bpy,bmesh
import hashlib,struct

PARENT='8c85dfed0ba8b6507c5e6c488bc09a60ed6f63d65874b5c587cc81d424952957'
SCOPE='Add the dark taper below each upper air brake and suppress the last old printed return. Keep all moving parts and cockpit artwork.'
NAMES=['SM_TJ_AftTaper_'+s for s in 'LR']
# A broad rounded front and a shorter highlight at the aft tip.
X,Z=-4.555,2.132
EDGE=[(-.062,-.002),(-.055,-.0055),(-.022,-.016),(.022,-.033),(.031,-.035),
      (.037,-.032),(.039,-.025),(.040,.018),(.038,.028),(.033,.032),
      (.025,.033),(-.010,.022),(-.047,.008),(-.060,.003)]
# Fit above the wing fillet without moving the lower brake cut.
EDGE=[(x,z*.803)for x,z in EDGE]
SLOTS=['BrakePaint','BrakeRail','BrakeInner','BrakeDark','BrakeDeep','BrakeWell']
def mask(body):
    a=body.data.attributes['TJ_BrakeOverlap']
    def checksum():
        return hashlib.sha256(b''.join(struct.pack('<f',e.value)for e in a.data)).hexdigest()
    before=checksum()
    edited=[]
    for v,e in zip(body.data.vertices,a.data):
        x,y,z=v.co
        if -5.045<x<-4.104 and abs(y)>.48 and (2.087<z<2.111 or (-4.12<x and 2.178<z<2.195)):
            assert e.value==0
            edited.append(v.index)
            e.value=1.
    assert len(edited)==10,edited
    body.data.update()
    return dict(attribute=a.name,vertices=edited,before=before,after=checksum(),
                scope='Only the existing lower return mask on the fixed fuselage. No packed sheet changed.')
def patch(side,sg,root,ev):
    ref=bpy.data.objects['SM_TJ_AftStrip_'+side]
    assert ref.parent==root
    vtx=[];faces=[];slots=[];uv=[]
    def dot(u,v,relief):
        x,z=X+u,Z+v
        hit,p,n,face=ev.ray_cast((x,sg*2,z),(0,-sg,0),distance=2.)
        assert hit and sg*p.y>.60 and sg*n.y>.65
        # The two host triangles choose opposite diagonals. Use the outer
        # envelope at each sample to keep mirror symmetry and avoid crossings.
        ok,q,m,j=ev.ray_cast((x,-sg*2,z),(0,sg,0),distance=2.)
        assert ok and abs(p.y+q.y)<.0015
        p.y=sg*(max(abs(p.y),abs(q.y))+relief)
        vtx.append(p[:])
        uv.append(((u+.066)/.11,(v+.041)/.082))
        return len(vtx)-1
    def ring(scale,level,tilt=0.,bias=0.):
        return [dot(u*scale+bias,v*scale,level+tilt*(u+.06)/.1)for u,v in EDGE]
    def face(indices,i):
        faces.append(indices if sg<0 else indices[::-1]);slots.append(i)
    # The outer wrap picks up light. Recessed centre is dark with only a
    # subdued grey facet. Ring bases sit just over the evaluated body.
    loops=[ring(1.,.00095),ring(.988,.0022,.0009),ring(.902,.0026,.0029),
           ring(.823,.00195,.00025,.0014)]
    for k,(a,b) in enumerate(zip(loops,loops[1:])):
        for i in range(len(EDGE)):
            j=(i+1)%len(EDGE)
            m=1 if k==0 else (0 if i in (0,1,7,8,9,10)else 2)if k==1 else (3 if 4<=i<=9 else 5)
            face((a[i],a[j],b[j],b[i]),m)
    back=dot(0.,0.,.00095)
    centre=dot(0.,0.,.00182)
    for i in range(len(EDGE)):
        j=(i+1)%len(EDGE)
        face((back,loops[0][j],loops[0][i]),3)
        face((loops[-1][i],loops[-1][j],centre),4 if 2<=i<=9 else 3)
    mesh=bpy.data.meshes.new('Aft taper · '+side)
    mesh.from_pydata(vtx,[],faces)
    for m in SLOTS:mesh.materials.append(bpy.data.materials['M_TJ_Study_'+m])
    coords=mesh.uv_layers.new(name='UV_Base')
    for f,i in zip(mesh.polygons,slots):
        f.material_index=i
        for li in f.loop_indices:coords.data[li].uv=uv[mesh.loops[li].vertex_index]
    mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bm.normal_update()
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
    assert bm.calc_volume(signed=True)>0 and min(f.calc_area()for f in bm.faces)>1e-10
    assert all(p.normal.y*sg>.72 for p in mesh.polygons if centre in p.vertices[:])
    bm.free()
    ob=bpy.data.objects.new('SM_TJ_AftTaper_'+side,mesh)
    ref.users_collection[0].objects.link(ob)
    ob.parent=root
    ob['intent']='Shallow interpretation of a dark taper below the air brake. Appearance only.'
    return dict(name=ob.name,vertices=len(vtx),polygons=len(faces),centre=vtx[-1],
                min_offset=.00095,outline=[[X+u,Z+v]for u,v in EDGE])
def apply():
    s=bpy.context.scene
    root=s.objects['TJ • Root']
    body=s.objects['SM_TJ_Body']
    assert body.parent==root and not body.animation_data
    fade=mask(body)
    bpy.context.view_layer.update()
    ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    items=[patch(k,sign,root,ev) for k,sign in [('L',1),('R',-1)]]
    return dict(mask=fade,details=items,palette=SLOTS,limits='Approximate sizes in local mesh coordinates. No physical function inferred.')
def validate(a,b):
    result={}
    for k,old in a.items():
        if k in ('timeline','lighting','eyes'):
            assert old==b[k]
            continue
        new=b[k]
        added=sorted(set(new)-set(old))
        required=NAMES if k in ('shapes','objects','slots') else [n+' / UV_Base'for n in NAMES]if k=='uvs'else []
        assert added==required,(k,added)
        assert all(n in new and new[n]==v for n,v in old.items()),k
        result[k]=dict(changed=[],new=added,removed=[])
    return result
