"""V25 • Local pigment and roughness for the pale cone.

Only the nose receives the new material. The similar pale details under
the wing and near the intakes retain their existing shader and UVs.
"""
from math import atan2, tau
from cutline import get
from coating import texture, attribute

UV = 'UV_V25_Cone'


def map_cone(ob):
    mesh = ob.data
    assert len(mesh.vertices) == 16 * 40 and mesh.users == 1
    bands = {}
    for first in range(0, len(mesh.vertices), 40):
        ring = [mesh.vertices[i].co for i in range(first, first + 40)]
        lo, hi = min(p.z for p in ring), max(p.z for p in ring)
        assert max(p.x for p in ring) - min(p.x for p in ring) < 1.e-4
        bands[first // 40] = (hi + lo) * .5

    def project(face, points):
        if len(points) == 40:
            assert max(face.vertices) == 39
            # The finish vanishes before the very small end cap.
            return [(1., .5) for _ in points]
        assert len(points) == 4
        vv = [(atan2(p.z - bands[i // 40], p.y) / tau + .25) % 1.
              for i, p in zip(face.vertices, points, strict=True)]
        # Keep seam loops separate. The two boundaries approach the same
        # texels from different sides of the cylindrical projection.
        if max(vv) - min(vv) > .5:
            vv = [v + 1 if v < .5 else v for v in vv]
        assert max(vv) - min(vv) < .05
        return [(max(0., min(1., (p.x - 4.82) / 1.78)), min(1., v))
                for p, v in zip(points, vv, strict=True)]

    attribute(ob, UV, project)


def finish(source, image):
    mat = source.copy()
    mat.name = 'M_TJ_V25_PaleNose'
    graph = mat.node_tree
    link = graph.links.new
    base = graph.nodes['Principled BSDF']
    floor = min(n.location.y for n in graph.nodes) - 500

    def new(kind, name, x, y):
        n = graph.nodes.new('ShaderNode' + kind)
        n.name = n.label = 'V25 · ' + name
        n.location = (base.location.x + x * 245, floor + y * 305)
        n.width = 196
        return n

    def wire(value, sock):
        if hasattr(value, 'node'):
            link(value, sock)
        else:
            sock.default_value = value

    def calc(tag, op, x, y, *values):
        n = new('Math', tag, x, y)
        n.operation = op
        for i, value in enumerate(values):
            wire(value, n.inputs[i])
        return n.outputs[0]

    def pigment(tag, op, x, y, alpha, rgb):
        n = new('MixRGB', tag, x, y)
        n.blend_type = op
        dest = base.inputs['Base Color']
        wire(alpha, n.inputs[0])
        link(dest.links[0].from_socket, n.inputs[1])
        wire(rgb, n.inputs[2])
        link(n.outputs[0], dest)

    uv = new('UVMap', 'Pale nose', -8, 0)
    uv.uv_map = UV
    read = new('TexImage', 'Wash, sheen, line and disc', -7, 0)
    read.image = image
    read.interpolation = 'Linear'
    read.extension = 'EXTEND'
    link(uv.outputs[0], read.inputs[0])
    split = new('SeparateColor', 'Pigments', -6, -.2)
    link(read.outputs['Color'], split.inputs[0])
    tint, rough, line = split.outputs[:3]
    ratio = calc('Soft marks', 'MULTIPLY', -5, .1, tint, 255. / 152.)
    pigment('Surface', 'MULTIPLY', -4, .05, 1., ratio)
    pigment('Disc', 'MIX', -3, .45, read.outputs['Alpha'], (.96, .425, .022, 1.))
    # Very faint grey on the port side. Keep the three rays inside
    # the discs red on both sides. Starboard carries a longer red mark.
    coords = new('SeparateXYZ', 'Angular coordinate', -7, 1.2)
    link(uv.outputs[0], coords.inputs[0])
    right = calc('Starboard', 'GREATER_THAN', -6, 1.3, coords.outputs[1], .5)
    red = calc('Ink region', 'MAXIMUM', -5, 1.3, right, read.outputs['Alpha'])
    palette = new('MixRGB', 'Grey and red', -3, 1.5)
    link(red, palette.inputs[0])
    palette.inputs[1].default_value = (.101, .098, .091, 1.)
    palette.inputs[2].default_value = (.271, .019, .017, 1.)
    pigment('Fine trace', 'MIX', -1, 0, line, palette.outputs[0])
    dest = base.inputs['Roughness']
    delta = calc('Scuff', 'SUBTRACT', -4, -1., rough, 128. / 255.)
    total = calc('Local finish', 'MULTIPLY_ADD', -2, -1., delta, 1.04,
                 dest.links[0].from_socket)
    total.node.use_clamp = True
    link(total, dest)
    return mat


def apply():
    ob = get('Nose')
    assert ob.matrix_local.is_identity
    source, = ob.data.materials
    assert source.name == 'M_TJ_PaleNose' and source.users > 1
    map_cone(ob)
    image = texture('TJ • V25 • Cone finish', 'V25-cone.png')
    image.alpha_mode = 'CHANNEL_PACKED'
    mat = finish(source, image)
    ob.data.materials[0] = mat
    return dict(part=ob.name, material=mat.name, channel=UV, original=source.name,
                finish=image.name, source=['0046', '0273', 'f06408', '0841', 'f20532'])
