"""Visual cap and the hand-authored fin sheet. Generation takes no photo inputs."""
from pathlib import Path
import bpy,math,hashlib
from mathutils import Vector as V

ART='TJ • V20 • Fin'
PREVIOUS='TJ • V04 • Fin'
CAP='SM_TJ_FinCap'
def plate():
    f=Path('.research/mac-visual-r20/ink/Tail.png').resolve()
    sha=hashlib.sha256(f.read_bytes()).hexdigest()
    assert sha=='10f678f828d5c061bc256fbecac929414e13239a18ec00a3908f32f98f84aaf0'
    old=bpy.data.images[PREVIOUS]
    image=bpy.data.images.load(str(f),check_existing=False)
    image.name=ART
    assert list(image.size)==list(old.size)==[2048,2048] and image.alpha_mode==old.alpha_mode
    assert image.colorspace_settings.name==old.colorspace_settings.name=='sRGB'
    image.pack()
    image.filepath='//paint/Visual20-Tail.png'
    for packed in image.packed_files:packed.filepath=image.filepath
    assert hashlib.sha256(image.packed_file.data).hexdigest()==sha
    users=[]
    for m in bpy.data.materials:
        if not m.node_tree:continue
        for node in m.node_tree.nodes:
            if node.type=='TEX_IMAGE' and node.image==old:
                node.image=image
                users.append(m.name)
    assert sorted(users)==['M_TJ_FinPaint','M_TJ_Rudder'] and old.users==0,(users,old.users)
    bpy.data.images.remove(old)
    return dict(plate=ART,sha256=sha,materials=sorted(users),art='print_fin.py',
        purpose='Compensate for the fin height change. Allow the short upper lip to cast its own shadow.')

def cap(body,rise,topology):
    # Rounded sections form a small, blunt leading cap on the fixed fin.
    # The rear begins inside the fixed skin, ahead of the animated cut.
    sections=[(-5.736,.047,.042),(-5.715,.072,.065),(-5.672,.084,.079),
              (-5.415,.081,.078),(-5.333,.077,.076),(-5.301,.073,.071),(-5.293,.062,.060)]
    profile=[(1,.59),(.90,.87),(.66,1),(-.66,1),(-.90,.87),(-1,.59),
             (-1,-.59),(-.90,-.87),(-.66,-1),(.66,-1),(.90,-.87),(1,-.59)]
    n=len(profile)
    loc=V((-5.5,0,4.289+rise))
    pts=[(x+.119-loc.x,a*w,b*h)for x,w,h in sections for a,b in profile]
    faces=[]
    charts=[]
    for i in range(1,len(sections)):
        for j in range(n):
            indices=[(i-1,j),(i-1,j+1),(i,j+1),(i,j)]
            faces.append([u*n+v%n for u,v in indices])
            charts.append([(.035+.93*(sections[u][0]-sections[0][0])/(sections[-1][0]-sections[0][0]),.035+.605*v/n)for u,v in indices])
    for i,orientation in [(0,-1),(len(sections)-1,1)]:
        ids=list(range(n))[::orientation]
        faces.append([i*n+j for j in ids])
        charts.append([(.272+.458*(i>0)+.132*profile[j][0],.82+.132*profile[j][1])for j in ids])
    mesh=bpy.data.meshes.new('TJ • Fin cap')
    mesh.from_pydata(pts,[],faces)
    mesh.update()
    ob=bpy.data.objects.new(CAP,mesh)
    bpy.context.scene.objects['SM_TJ_Fin'].users_collection[0].objects.link(ob)
    ob.parent=body
    ob.location=loc
    assert ob.name==CAP and not mesh.validate()
    state=topology(ob)
    assert state['signed_volume']>0 and not state['open_edges'] and state['min_area']>1e-7,state
    uv=mesh.uv_layers.new(name='UV_Base')
    for i,(face,chart)in enumerate(zip(mesh.polygons,charts)):
        face.use_smooth=i<len(faces)-2
        for l,p in zip(face.loop_indices,chart):uv.data[l].uv=p
    # Derive the small chamfer highlights from the neighbouring broad flat bands.
    normal=ob.modifiers.new('Crown highlights','WEIGHTED_NORMAL')
    normal.keep_sharp=True
    normal.weight=40
    mat=bpy.data.materials.new('M_TJ_V20_Cap')
    mat.use_nodes=True
    base=mat.node_tree.nodes['Principled BSDF']
    base.inputs['Base Color'].default_value=(.143,.181,.208,1)
    base.inputs['Metallic'].default_value=.03
    base.inputs['Roughness'].default_value=.415
    mesh.materials.append(mat)
    return dict(name=ob.name,topology=state,rings=len(sections),fixed=True,
        note='Shallow side projection and rounded blunt end visible in AW 03:34, AFP and HAL. Hidden edges, precise span and finish remain provisional.')
