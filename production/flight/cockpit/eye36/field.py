"""Where do the review camera's sightlines land?
Ray tests are at Blender frame 373. Project a 31 by 31 sample of each
main face for each field at a constant 16:9 aspect. Keep true geometry
occlusion apart from points lost to framing. No simulator or eye claim.
"""
from pathlib import Path
import math,sys,json,bpy,hashlib,collections
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import views

src=Path(bpy.data.filepath)
h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
d=json.loads(src.with_name('study.json').read_text())
assert bpy.app.background and d['sha256']==h(src)
assert d['revision'] in ('mac-visual-r36','mac-visual-r37','mac-visual-r38')
folder=Path('.research')/d['revision']
s=bpy.context.scene
s.frame_set(373)
cam=s.camera
assert cam.name=='Review • Eye'
s.render.resolution_x=1280
s.render.resolution_y=720
s.render.resolution_percentage=100
assert s.render.pixel_aspect_x==s.render.pixel_aspect_y==1
root=s.objects['TJ • Root']
n=31
main=('left','centre','right')
areas={}
for k in main:
    o=s.objects['SM_TJ_In_Display_'+k]
    assert len(o.data.vertices)==4 and len(o.data.polygons)==1
    areas[k]=o,[o.matrix_world@v.co for v in o.data.vertices]
for k,t,idx in [('standbyL','Standby_L',31),('standbyR','Standby_R',31),('menu','KeypadHousing',51),
        ('stripL','WindowStrip_L',31),('stripR','WindowStrip_R',31),('stripLb','WindowStrip_L',111),('stripRb','WindowStrip_R',111)]:
    o=s.objects['SM_TJ_In_'+t]
    face=o.data.polygons[idx]
    # This model assigns the pilot-facing override on the object.
    mat=o.material_slots[face.material_index].material.name
    suffix='strip' if k.startswith('strip')else {'standbyL':'left','standbyR':'right','menu':'key'}[k]
    assert mat=='M_TJ_Study15_'+suffix and len(face.vertices)==8,(k,mat)
    areas[k]=o,[o.matrix_world@o.data.vertices[j].co for j in face.vertices]
framing={'level':(0,92),'forward':(-17,92),'look':(-30,92),'zoom':(-17,61),'panel':(-30,61)}
points={}
views.aim(cam,'forward')
bpy.context.view_layer.update()
graph=bpy.context.evaluated_depsgraph_get()
eye=cam.matrix_world.translation
for k in main:
    ob,v=areas[k]
    samples=[]
    for i in range(n):
        t=(i+.5)/n
        for j in range(n):
            a=(j+.5)/n
            target=v[0].lerp(v[1],a).lerp(v[3].lerp(v[2],a),t)
            ok,hit,_,fi,m,_=s.ray_cast(graph,eye,(target-eye).normalized(),distance=(target-eye).length+.001)
            assert ok
            if m==ob:
                assert (target-hit).length<.0001
                key='display'
            else:key=m.name
            samples.append((target,key))
    points[k]=samples
record=dict(source=h(src),frame=s.frame_current,script=h(__file__),optics=h(views.__file__),grid=n,
    source_grid=[1280,720],eye=views.EYE,fields={},
    note='Upper, menu and strip outlines only. Main faces have 31 x 31 first-hit samples at cell centres. Off-frame points are counted before occlusion. Geometry-only blocker counts ignore framing. The grid is uniform on the surface, not across the picture. No thresholds for readability.')
for name,(pitch,hfov) in framing.items():
    views.LOOKS[name]=(0,pitch,hfov)
    views.aim(cam,name)
    bpy.context.view_layer.update()
    assert (cam.matrix_world.translation-eye).length<1.e-6
    pose=root.matrix_world.inverted()@cam.matrix_world
    f=dict(pitch=pitch,hfov=hfov,transform=[list(row)for row in pose],geometry={},in_frame={},outlines={},blocked={})
    def project(p):
        x,y,z=world_to_camera_view(s,cam,p)
        assert z>0.
        return [round(1280*x,3),round(720*(1-y),3)]
    for k,(ob,v) in areas.items():
        f['outlines'][k]=[project(p)for p in v]
        if k not in main:continue
        total=collections.Counter()
        counted=collections.Counter()
        block=[]
        for p,first in points[k]:
            total[first]+=1
            x,y=project(p)
            inside=0<=x<1280 and 0<=y<720
            counted[first if inside else 'off_frame']+=1
            if inside and first!='display':block.append([x,y])
        f['geometry'][k]=dict(total)
        f['in_frame'][k]=dict(counted)
        f['blocked'][k]=block
        assert sum(total.values())==sum(counted.values())==n*n
    record['fields'][name]=f
    print(name,f['in_frame'])
print('Ignoring framing',record['fields']['panel']['geometry'])
assert h(src)==record['source'] and s.frame_current==373
(folder/'field.json').write_text(json.dumps(record,indent=1)+'\n')
