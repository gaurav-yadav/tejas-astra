"""Colour the five existing H01 windows with fictional status cues."""
import json
import bpy


class Indicators:
    keys = ('battery','cautionLamp','starterLamp','runningLamp','fuelLamp')
    colors = ((.08,.95,.55), (1,.13,.025), (.16,.55,1), (.12,1,.31), (1,.6,.025))

    def __init__(self, folder):
        self.path = folder/'power.json'
        self.stamp = None
        self.power = {}
        self.lamps = None
        obj = bpy.data.objects['H01 • Five split windows']
        self.mesh = obj.data = obj.data.copy()
        self.materials = []
        first = len(self.mesh.materials)
        for key in self.keys:
            mat = bpy.data.materials.new('Studio • ' + key)
            self.mesh.materials.append(mat)
            self.materials.append(mat)
        used = set()
        for face in self.mesh.polygons:
            if face.material_index == 3:
                y = (obj.matrix_world @ face.center).y
                index = min(range(5),key=lambda i:abs(.1798-.0163*i-y))
                face.material_index = first+index
                used.add(index)
        assert len(used)==5
        self.paint((0,)*5)

    def paint(self, bits):
        self.lamps = bits
        for mat, color, on in zip(self.materials, self.colors, bits):
            mat.diffuse_color = (*(color if on else (.014,.022,.025)),1)
        self.mesh.update()

    def tick(self,active):
        try:
            stat = self.path.stat()
            stamp = (stat.st_ino, stat.st_mtime_ns) if active else None
            if stamp == self.stamp:
                return False
            power = json.loads(self.path.read_bytes()) if stamp else {}
        except FileNotFoundError:
            power, stamp = {}, None
        self.power, self.stamp = power, stamp
        bits = tuple(int(power.get(key)==1) for key in self.keys)
        if bits==self.lamps:
            return False
        self.paint(bits)
        return True
