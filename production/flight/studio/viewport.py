"""Session-only cameras, animated cockpit grips and dynamic display textures."""
import json
from hashlib import sha256
from math import radians

import bpy
import numpy as np
from mathutils import Matrix, Vector

from lights import Indicators
from glass import Glass, upper, keycaps
from exterior import Exterior
from views import VIEWS, view

EXTRA = {
    'Port light': ((-3.28,5.21,2.55),(-3.59,3.99,1.8),53),
    'Starboard light': ((-3.28,-5.21,2.55),(-3.59,-3.99,1.8),53),
    'Fin lights': ((-7.72,.47,4.66),(-6.33,0,4.37),45),
    'Nose lights': ((4.72,-.48,.8),(2.78,0,.77),53),
    'Rear rim': ((-9.81,1.12,2.25),(-6.23,0,1.99),48),
    'Door edges': ((-.73,0,-3.82),(-.73,.001,1.06),41),
    'HUD': ((3.025,0,2.636),(3.44,0,2.614),47),
    'Upper panel': ((3.078,0,2.552),(3.39,0,2.433),26),
    'Pilot': ((2.913, 0, 2.651), (3.42, 0, 2.463), 18),
    'Panel': ((3.06, 0, 2.65), (3.38, 0, 2.355), 27),
    'Chase': ((-16.2, 0, 6.6), (-1, 0, 1.94), 35),
    'Port wing': ((-5.9, 6.8, 3.87), (-1.2, 1.65, 1.9), 23),
    'Starboard wing': ((-5.9, -6.8, 3.87), (-1.2, -1.65, 1.9), 23),
}
SIDES = ('left', 'centre', 'right')
UPPER = ('standby','status','engine')
SEATED = ('Pilot','HUD','Upper panel','Panel')
# C08 angles in aircraft coordinates, with a little extra space for the
# 16:9 preview. The captured Windows views have a wider aspect ratio.
C08 = {
    'Look down': ((2.875,0,2.656),(3.375,0,2.221),13.52),
    'Throttle grip': ((3.065,.067,2.529),(3.221,.222,2.350),34),
    'Throttle slot': ((3.107,.268,2.615),(3.235,.231,2.320),27.5),
    'Footwells': ((3.021,0,2.462),(3.387,0,2.174),35),
    'Left console': ((3.197,.203,2.570),(3.330,.191,2.283),39),
    'Right console': ((3.171,-.184,2.562),(3.312,-.227,2.276),40),
    'Right rail': ((3.087,-.213,2.576),(3.124,-.272,2.301),29),
}


class Studio:
    def __init__(self, rig, reader, areas):
        self.rig, self.reader, self.areas = rig, reader, areas
        self.folder = rig.path.parent
        self.indicators = Indicators(self.folder)
        self.view = 'Pilot'
        self.serial = 0
        self.receipt = 0
        self.stamp = None
        self.refresh = 0
        keycaps()
        self.exterior = Exterior(self.folder, reader, areas)
        # Solid texture mode shows a raw multichannel edge mask on this
        # single polygon. Keep the rails and look through the opening.
        bpy.data.objects['SM_TJ_CabinGlassEdge'].hide_set(True)
        self.faces, self.panes = [], []
        self.glass = Glass(self)
        self.hud_hash = None
        self.scenery = [o for o in rig.scene.objects if o.name.startswith('Backdrop ·')]
        self.colors = []
        self.camera = bpy.data.objects['Review • Eye'].copy()
        self.camera.data = self.camera.data.copy()
        self.camera.animation_data_clear()
        self.camera.data.animation_data_clear()
        self.camera.parent = None
        self.camera.name = 'Studio • camera'
        self.camera.data.passepartout_alpha = 1
        self.camera.data.show_passepartout = True
        self.camera.data.shift_x = self.camera.data.shift_y = 0
        self.camera.data.sensor_width = 36
        self.default_clip = self.camera.data.clip_start
        self.presets = {**EXTRA, **C08} if rig.scene.get('C08 revision')=='V81' else EXTRA
        rig.scene.collection.objects.link(self.camera)
        rig.scene.render.resolution_x, rig.scene.render.resolution_y = 1600, 900
        rig.scene.camera = self.camera
        self.grips = {}
        for name in ('CentreGrip', 'GripCap', 'GripCrown', 'ThumbRest', 'BootBand', 'PowerGrip'):
            obj = bpy.data.objects['SM_TJ_In_' + name]
            self.grips[name] = (obj, obj.matrix_world.copy())
        for side in SIDES + UPPER:
            if side in SIDES:
                obj = bpy.data.objects['SM_TJ_In_Display_' + side]
                mesh = obj.data = obj.data.copy()
                assert len(mesh.vertices) == 4
            else:
                obj = upper(side)
                mesh = obj.data
            self.panes.append(obj)
            ys = [v.co.y for v in mesh.vertices]
            zs = [v.co.z for v in mesh.vertices]
            uv = mesh.uv_layers.new(name='Studio')
            mesh.uv_layers.active = uv
            for i, loop in enumerate(mesh.loops):
                vertex = mesh.vertices[loop.vertex_index].co
                uv.data[i].uv = ((max(ys)-vertex.y)/(max(ys)-min(ys)),
                                 (vertex.z-min(zs))/(max(zs)-min(zs)))
            mat = bpy.data.materials.new('Studio • ' + side)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            size = 256 if side in SIDES else 128
            image = bpy.data.images.new('Studio • ' + side, size, size, alpha=False)
            texture = nodes.new('ShaderNodeTexImage')
            texture.image = image
            nodes.active = texture
            bsdf = nodes.get('Principled BSDF')
            mat.node_tree.links.new(texture.outputs['Color'],bsdf.inputs['Emission Color'])
            bsdf.inputs['Emission Strength'].default_value = 1.0
            mesh.materials.clear()
            mesh.materials.append(mat)
            self.faces.append(image)
        self.last = None
        self.animate()

    def animate(self):
        s = self.rig.state
        pose = s['pitch'], s['roll'], s['throttle']
        if self.last == pose:
            return False
        self.last = pose
        pivot = Matrix.Translation((3.282,0,2.19))
        tilt = (pivot @ Matrix.Rotation(radians(13*s['roll']),4,'X') @
                Matrix.Rotation(radians(-11*s['pitch']),4,'Y') @ pivot.inverted())
        for name, (obj, rest) in self.grips.items():
            motion = Matrix.Translation((.055*s['throttle'],0,0)) if name=='PowerGrip' else tilt
            obj.matrix_world = motion @ rest
        return True

    def place_camera(self):
        eye, focus, lens = self.presets[self.view]
        cam = self.camera
        if self.view in C08:
            root = self.rig.scene.objects['TJ • Root'].matrix_world
            eye, focus = root @ Vector(eye), root @ Vector(focus)
        cam.location = eye
        cam.rotation_euler = (Vector(focus)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens = lens
        cam.data.clip_start = .0017 if self.view in C08 else self.default_clip
        cam.data.clip_end = 1600

    def frame(self, area):
        space = area.spaces.active
        space.show_region_ui = False
        space.shading.color_type = 'TEXTURE' if self.view in SEATED or self.view in C08 else 'MATERIAL'
        for obj in self.scenery:
            obj.hide_set(self.view not in ('Pilot','HUD'))
        self.sky(area)
        if self.view not in self.presets:
            view(area,self.view)
            return
        self.place_camera()
        space.camera = self.camera
        region = space.region_3d
        region.view_camera_offset = (0,0)
        region.view_camera_zoom = 29.29
        region.view_perspective = 'CAMERA'
        area.tag_redraw()

    def sky(self, area):
        camera_sky = self.view in ('Pilot','HUD')
        tones = ((.43,.63,.81),(.43,.235,.21),(.012,.026,.061)) if camera_sky else (
            (.022,.038,.051),(.086,.046,.056),(.004,.008,.018))
        area.spaces.active.shading.background_color = tones[self.exterior.sky or 0]

    def update_faces(self):
        path = self.folder / 'displays.rgba'
        try:
            stat = path.stat()
            stamp = (stat.st_ino,stat.st_mtime_ns) if self.reader.active else None
        except FileNotFoundError:
            stamp = None
        if stamp == self.stamp:
            return False
        try:
            raw = path.read_bytes() if stamp else bytes(5*256*256*4)
        except FileNotFoundError:
            return False
        if len(raw)!=5*256*256*4:
            return False
        self.stamp = stamp
        pixels = np.frombuffer(raw,dtype=np.uint8).reshape(1280,256,4)
        tiles = [pixels[i:i+256] for i in (0,256,512)]
        tiles += [pixels[y:y+128,x:x+128] for x,y in [(0,768),(128,768),(0,896)]]
        keys = [sha256(data.tobytes()).hexdigest()[:16] for data in tiles]
        for i,(obj,image,data) in enumerate(zip(self.panes,self.faces,tiles)):
            if self.colors and keys[i]==self.colors[i]:
                continue
            values = np.ascontiguousarray(data[::-1],dtype=np.float32)/255
            values[:,:,3] = 1
            image.pixels.foreach_set(values.ravel())
            image.update()
            image.gl_free()
            obj.data.update()
            obj.active_material.update_tag()
            obj.update_tag(refresh={'DATA'})
        self.colors = keys
        hud = pixels[1024:]
        key = sha256(hud).hexdigest()[:16]
        if key != self.hud_hash:
            self.hud_hash = key
            self.glass.visible = int(np.count_nonzero(hud[:,:,3]))
            image = self.glass.image
            image.pixels.foreach_set((np.ascontiguousarray(hud[::-1],dtype=np.float32)/255).ravel())
            image.update()
            image.gl_free()
        return True

    def check_link(self):
        # Inspect the actual in-memory copy once per request. This reports
        # assigned art assets, not visible pixels or aircraft diagnostics.
        request = self.indicators.power.get('request', 0)
        if not request or request == self.receipt or not self.stamp:
            return
        faces = 0
        for pane, image in zip(self.panes, self.faces):
            obj = bpy.data.objects.get(pane.name)
            mat = obj and obj.active_material
            node = mat and mat.node_tree and mat.node_tree.nodes.active
            if node and getattr(node, 'image', None) == image and image.has_data:
                faces += 1
        grips = sum(bpy.data.objects.get('SM_TJ_In_' + name) == obj
                    for name, (obj, rest) in self.grips.items())
        lamps = sum(mat.name in self.indicators.mesh.materials for mat in self.indicators.materials)
        result = dict(request=request, faces=faces, grips=grips, lamps=lamps)
        path = self.folder/'receipt.tmp'
        path.write_text(json.dumps(result))
        path.replace(self.folder/'receipt.json')
        self.receipt = request

    def tick(self):
        changed = self.animate()
        path = self.folder / 'camera.json'
        if path.exists():
            data = json.loads(path.read_bytes())
            name = data['view']
            if data['serial']>self.serial and (name in self.presets or name in VIEWS):
                self.view,self.serial = name,data['serial']
                if bpy.app.background and name in self.presets:
                    self.place_camera()
                for area in self.areas():
                    self.frame(area)
                changed = True
        changed |= self.update_faces()
        changed |= self.indicators.tick(self.reader.active)
        previous_sky = self.exterior.sky
        changed |= self.exterior.tick()
        if self.exterior.sky != previous_sky:
            for area in self.areas():
                self.sky(area)
        self.check_link()
        if changed:
            self.refresh = 4
        if self.refresh:
            self.refresh -= 1
            for area in self.areas():
                area.tag_redraw()
        if self.reader.diagnostics:
            if changed or not (self.folder/'studio.json').exists():
                bpy.context.view_layer.update()
                message = dict(view=self.view,serial=self.serial,faces=self.colors[:3],upper=self.colors[3:],
                               hud=self.hud_hash,marks=self.glass.visible,draws=self.glass.draws,
                               effects=self.exterior.report(),
                               linked=bool(self.stamp),lamps=self.indicators.lamps,grips={name:list(obj.matrix_world.translation)
                               for name,(obj,rest) in self.grips.items()})
                if self.view in C08:
                    message['c08'] = dict(eye=list(self.camera.location),lens=self.camera.data.lens,
                                          clip=self.camera.data.clip_start)
                temp = self.folder/'studio.tmp'
                temp.write_text(json.dumps(message))
                temp.replace(self.folder/'studio.json')
            if (self.folder/'snap.json').exists() and not bpy.app.background:
                area = max(self.areas(),key=lambda a:a.width*a.height)
                with bpy.context.temp_override(window=bpy.context.window_manager.windows[0],area=area):
                    bpy.ops.screen.screenshot_area(filepath=str(self.folder/'screen.png'))
                    (self.folder/'screen.png').replace(self.folder/'viewport.png')
                    (self.folder/'snap.json').unlink()
