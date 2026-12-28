"""Optional review backdrop, appended in memory solely for a framed pilot study."""
from shared import bpy, source, protect

def restore():
    protect()
    scene=bpy.context.scene
    names=['Backdrop · '+k for k in ('Meadow','Tarmac','Shoulders','Ridge 0','Ridge 1','Ridge 2',
                                    'Distant sheds','Rooflines')]+['Studio • matte sweep']
    assert not any(k in bpy.data.objects for k in names)
    with bpy.data.libraries.load(str(source),link=False) as (available,wanted):
        assert set(names)<=set(available.objects)
        wanted.objects=names.copy()
    horizon=bpy.data.collections['Review • Horizon and fill']
    for obj in wanted.objects:
        assert obj.name in names and obj.type=='MESH' and not obj.parent
        (horizon if obj.name.startswith('Backdrop') else scene.collection).objects.link(obj)
    bpy.context.view_layer.update()
    assert all(k in scene.objects for k in names)
    protect()
