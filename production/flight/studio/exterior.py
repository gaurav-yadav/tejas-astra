"""Reversible, independent appearance comparisons on the Studio copy only."""
import json
from time import monotonic

import bpy
import numpy as np


class Rim:
    """Blend six visible skins from the same rest pose, never cumulatively."""
    def __init__(self):
        self.parts = []
        names = ['SM_TJ_' + name for name in
                 ('Rim', 'RimEdgeReturns', 'RimFoldedLining', 'RimInnerRoll', 'RearRecess')]
        names.append('H01 • Twenty sheet faces and folded edges')
        for name in names:
            obj = bpy.data.objects[name]
            mesh = obj.data = obj.data.copy()
            rest = np.empty(len(mesh.vertices)*3, dtype=np.float32)
            mesh.vertices.foreach_get("co", rest)
            world = np.asarray(obj.matrix_world, dtype=float)
            transform = world[:3,:3]
            points = rest.reshape(-1,3) @ transform.T + world[:3,3]
            weight = np.clip((-points[:,0]-5.87)/.71, 0, 1)
            delta = points - [0., 0., 1.99]
            delta[:,0] = 0
            # The liner has seven axial rings but the recess only two. A
            # quadratic falloff let the straight recess cut through the liner.
            delta *= (-.033*weight/np.linalg.norm(delta,axis=1))[:,None]
            offset = (delta @ np.linalg.inv(transform).T).astype(np.float32).ravel()
            self.parts.append((mesh, rest, offset))
        self.level = 0.

    def set(self, level):
        if self.level == level:
            return False
        for mesh, rest, offset in self.parts:
            mesh.vertices.foreach_set("co", rest + level * offset)
            mesh.update()
        self.level = level
        return True


class Exterior:
    def __init__(self, folder, reader, areas):
        self.path = folder/'effects.json'
        self.reader, self.areas = reader, areas
        self.rim = Rim()
        self.stamp, self.state = None, {}
        self.previous = self.spin = None
        self.clock = monotonic()
        self.groups, self.falloff = {}, {}
        def bind(key, objname, name):
            obj = bpy.data.objects['SM_TJ_' + objname]
            slot = obj.material_slots.find(name)
            assert slot >= 0, (key, objname, name)
            target = obj.material_slots[slot]
            mat = target.material.copy()
            target.link = 'OBJECT'
            target.material = mat
            self.groups.setdefault(key, []).append(mat)
            if not (objname.startswith(('V1_LampCover','TipGlass','FinGlint')) and key!='trim'):
                return
            # Use the existing curved panels as the shade divisions. No light
            # object, projected beam or global material edits on other lenses.
            mesh = obj.data = obj.data.copy()
            slots = {}
            for face in mesh.polygons:
                if face.material_index != slot:
                    continue
                x,y,z = obj.matrix_world @ face.center
                if key=='nose':
                    gain = 1-.36*((abs(y)-.143)/.042)**2-.37*((z-.8)/.10)**2
                elif key=='fin':
                    gain = 1-.63*((x+(.469 if objname.endswith('_L') else .455)+6)/.041)**2
                else:
                    gain = 1-.42*((x+3.59)/.25)**2-.36*((z-1.788)/.031)**2
                bucket = round(16*max(.27,min(1,gain)))
                if bucket>=16:
                    continue
                if bucket not in slots:
                    shade = mat.copy()
                    slots[bucket] = len(mesh.materials)
                    mesh.materials.append(shade)
                    self.groups[key].append(shade)
                    self.falloff[shade] = bucket/16
                face.material_index = slots[bucket]
            mesh.update()
        for side, color in [('L','Red'),('R','Green')]:
            bind(side,'TipGlass_'+side,'M_TJ_V44_'+color+'Tip')
            bind('fin','FinGlint_'+side,'M_TJ_V11_Sheen')
            bind('nose','V1_LampCover_'+side,'M_TJ_V1_LampClear')
            bind('nose','LightGlass_'+side,'M_TJ_Lens')
            bind('trim','V1_LampCover_'+side,'M_TJ_V1_LampSilver')
        bind('glow','Back','M_TJ_EndShadow')
        bind('walls','RearRecess','M_TJ_InnerPetal')
        bind('walls','RearRecess','M_TJ_InnerPetalLight')
        # Keep light and shadow on the folds when comparing the warm appearance.
        for key,index in [('fold',0),('foldShadow',1),('foldEdge',2),('foldLight',3)]:
            self.groups[key] = [bpy.data.objects['SM_TJ_RimFoldedLining'].data.materials[index]]
        # An independent soft inner patch stays behind the visible sheet ends.
        self.patch, self.bands = self.warm_patch()
        self.palette = [(m,m.diffuse_color[:]) for m in bpy.data.materials if m.users and m!=reader.rig.lens]
        self.sky = None

    def warm_patch(self):
        from math import cos, sin, tau
        rings, pieces = 56, 80
        verts = [(-5.884,0,1.99)]
        faces = []
        mesh = bpy.data.meshes.new("Studio • reflected warmth")
        bands = []
        for row in range(rings):
            radius = .354*(row+1)/rings
            for k in range(pieces):
                a = tau*k/pieces
                verts.append((-5.884,radius*cos(a),1.99+radius*sin(a)))
                j = row*pieces+1
                u, v = j+k, j+(k+1)%pieces
                faces.append((0,v,u) if not row else (u-pieces,v-pieces,v,u))
            mat = bpy.data.materials.new("Studio • warmth %02d"%row)
            x = (row+.5)/rings
            core = np.exp(-4*x**2)
            rim = np.exp(-((x-.74)/.12)**2)
            mat.diffuse_color = (.48+.49*core+.28*rim, .033+.24*core+.066*rim, .012+.06*core+.02*rim,1.)
            mesh.materials.append(mat)
            bands.append((mat,mat.diffuse_color[:]))
        mesh.from_pydata(verts,[],faces)
        for face in mesh.polygons:
            face.material_index = face.index//pieces
        obj = bpy.data.objects.new("Studio • rear colour comparison",mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.hide_set(True)
        obj.hide_render = True
        return obj, bands

    def paint(self, sky, nav, nose, glow):
        # Workbench material colours are art swatches, with no photometric units.
        tint = [(1.,1.,1.),(.51,.36,.34),(.08,.14,.24)][sky]
        if sky != self.sky:
            self.sky = sky
            for area in self.areas():
                shading = area.spaces.active.shading
                shading.background_color = [(.022,.038,.051),(.086,.046,.056),(.004,.008,.018)][sky]
                shading.show_specular_highlight = sky != 2
        for mat, color in self.palette:
            mat.diffuse_color = (*(x*y for x,y in zip(color,tint)),color[3])
        def light(key, color):
            for mat in self.groups[key]:
                scale = self.falloff.get(mat,1.)
                mat.diffuse_color = (*(c*scale for c in color),1)
        # The cover material is almost white with the lamp off in Workbench.
        light('nose',tuple(a*b for a,b in zip((.135,.17,.21),tint)))
        light('fin',tuple(a*b for a,b in zip((.21,.22,.23),tint)))
        if nav:
            light('L',(1,.014,.01))
            light('R',(.01,1,.09))
            light('fin',(1,1,1))
        if nose:
            light('nose',(.29,.32,.30) if nose==1 else (1.,1.,1.))
            light('trim',(.095,.11,.12) if nose==1 else (.26,.28,.33))
        self.patch.hide_set(not glow)
        if glow:
            for mat,color in self.bands:
                mat.diffuse_color = color
            light('glow',(.45,.03,.012))
            light('walls',(.21,.05,.022))
            light('fold',(.38,.105,.044))
            light('foldShadow',(.235,.053,.02))
            light('foldLight',(.5,.153,.047))
            light('foldEdge',(.13,.028,.018))

    def tick(self):
        now = monotonic()
        dt, self.clock = min(.08, now-self.clock), now
        old_stamp = self.stamp
        try:
            stat = self.path.stat()
            stamp = (stat.st_ino, stat.st_mtime_ns) if self.reader.active else None
            if stamp != self.stamp:
                self.state = json.loads(self.path.read_bytes()) if stamp else {}
                self.stamp = stamp
        except FileNotFoundError:
            self.state, self.stamp = {}, None
        s = self.state
        self.reader.roller = bool(s.get('rolling'))
        self.reader.frozen = bool(s.get('freeze'))
        if self.reader.frozen:
            dt = 0
        change = self.spin != self.reader.spin or old_stamp != self.stamp
        self.spin = self.reader.spin
        target = s.get('rim',0)
        level = self.rim.level
        new = min(target,level+dt*1.6) if target>level else max(target,level-dt*1.6)
        change |= self.rim.set(new)
        self.nose = 2 if self.reader.rig.state['light'] else s.get('taxi',0)
        palette = (s.get('sky',0),s.get('nav',0),self.nose,s.get('glow',0))
        if palette != self.previous:
            self.paint(*palette)
            self.previous = palette
            change = True
        return change

    def report(self):
        return dict(**self.state, nose=self.nose, spin=self.spin, opening=self.rim.level,
                    colors={k:[round(c,3) for c in v[0].diffuse_color[:3]] for k,v in self.groups.items()})
