"""Transparent review marks for the seated cameras only."""
import bpy
from mathutils import Vector
from bpy_extras.view3d_utils import location_3d_to_region_2d


class Glass:
    def __init__(self, studio):
        self.studio = studio
        self.image = bpy.data.images.new("Studio • transparent overlay",256,256,alpha=True)
        self.image.colorspace_settings.name = 'Non-Color'
        self.visible = self.draws = 0
        self.shader = None
        if not bpy.app.background:
            self.handler = bpy.types.SpaceView3D.draw_handler_add(
                self.draw, (), 'WINDOW', 'POST_PIXEL')

    def draw(self):
        import gpu
        from gpu_extras.batch import batch_for_shader
        context = bpy.context
        if (not self.visible or self.studio.view not in ('Pilot','HUD') or
                context.region_data.view_perspective!='CAMERA' or
                context.space_data.camera!=self.studio.camera or
                context.scene!=self.studio.rig.scene):
            return
        # The projected rectangle is a visual registration inside H01's
        # open supports. There is no optical or head tracking calculation.
        uv = ((0,0),(1,0),(1,1),(0,1))
        points = [location_3d_to_region_2d(context.region,context.region_data,
                  Vector((3.432, (.5-u)*.133, 2.555+v*.123))) for u,v in uv]
        if any(p is None for p in points):
            return
        if not self.shader:
            self.shader = gpu.shader.from_builtin('IMAGE')
        batch = batch_for_shader(self.shader,'TRI_FAN',{"pos":points,"texCoord":uv})
        old = gpu.state.blend_get()
        try:
            gpu.state.blend_set('ALPHA')
            self.shader.bind()
            self.shader.uniform_sampler("image",gpu.texture.from_image(self.image))
            batch.draw(self.shader)
            self.draws += 1
        finally:
            gpu.state.blend_set(old)


def upper(label):
    """Fit a private display polygon immediately in front of the existing bezel."""
    name,slot = {'standby':('Standby_L',3), 'engine':('Standby_R',3),
                 'status':('KeypadHousing',5)}[label]
    frame = bpy.data.objects['SM_TJ_In_'+name]
    front = max((p for p in frame.data.polygons if p.material_index==slot),key=lambda p:p.area)
    points = [frame.matrix_world @ frame.data.vertices[i].co for i in front.vertices]
    # Use the rearward face of the glass, facing the seated eye.
    if (frame.matrix_world.to_3x3() @ front.normal).x>0:
        front = max((p for p in frame.data.polygons if p.material_index==slot and
                     (frame.matrix_world.to_3x3() @ p.normal).x<-.9),key=lambda p:p.area)
        points = [frame.matrix_world @ frame.data.vertices[i].co for i in front.vertices]
    mesh = bpy.data.meshes.new('Studio • '+label)
    mesh.from_pydata([p-Vector((.00065,0,0)) for p in points],[],[list(range(len(points)))])
    obj = bpy.data.objects.new(mesh.name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def keycaps():
    """Read the existing H01 glyph channel instead of displaying a shader mask."""
    import numpy as np
    mask = bpy.data.images['H01 • key-moulds.png']
    w,h = mask.size
    raw = np.empty(w*h*4,dtype=np.float32)
    mask.pixels.foreach_get(raw)
    glyph = raw.reshape(h//2,2,w//2,2,4)[:,:,:,:,0].mean(axis=(1,3))
    del raw
    colors = {'Wine':(.16,.045,.052), 'Slate blue':(.05,.10,.16),
              'Slate':(.095,.11,.125), 'Smoke green':(.058,.14,.107)}
    for mat in bpy.data.materials:
        if not mat.name.startswith('H01 • Window key'):
            continue
        color=colors[mat.name.split('  /  ')[-1]]
        mat.diffuse_color = (*color,1)
        tex = bpy.data.images.new('Studio • '+mat.name,w//2,h//2,alpha=False)
        values = np.ones((h//2,w//2,4),dtype=np.float32)
        for channel,c in enumerate(color):
            values[:,:,channel] = c**.5 + (.89-c**.5)*glyph
        tex.pixels.foreach_set(values.ravel())
        tex.update()
        nodes = mat.node_tree.nodes
        for node in list(nodes):
            if node.type=='TEX_IMAGE':
                nodes.remove(node)
        node=nodes.new('ShaderNodeTexImage')
        node.image=tex
        nodes.active=node
