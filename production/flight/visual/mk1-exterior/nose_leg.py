"""V3 · Visible nose-leg relief after V2. AW f01134 gives the left outline, f01502
and V05/06 the paired wheel read. Depth and far-side relief estimated.
"""
from math import cos, sin, tau

import bpy
from mathutils import Vector


def finish(name, rgb, metal, rough):
    mat = bpy.data.materials.new("M_TJ_V3_NoseLeg_" + name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.metallic = metal
    mat.roughness = rough
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    return mat


class Relief:
    def __init__(self):
        self.points = []
        self.faces = []

    def sweep(self, path, radii, paint, sides=12, flat=1., closed=False, fixed=None):
        """Oriented sections, with independent paint per strip."""
        centres = list(map(Vector, path))
        start = len(self.points)
        strips = len(path) if closed else len(path)-1
        slots = [paint]*strips if isinstance(paint, int) else paint
        assert len(slots) == strips
        across = Vector((0, 1, 0))
        for i, (centre, radius) in enumerate(zip(centres, radii, strict=True)):
            before = centres[i-1] if i or closed else centre
            after = centres[(i+1) % len(path)] if closed else centres[min(i+1, len(path)-1)]
            axis = Vector(fixed).normalized() if fixed is not None else (after-before).normalized()
            assert axis.length > .999 and radius>0, (i, before, after)
            if abs(axis.dot(across)) > .98:
                across = Vector((1, 0, 0))
            up = axis.cross(across).normalized()
            across = up.cross(axis)
            for j in range(sides):
                a = tau*j/sides
                self.points.append(centre + radius*(cos(a)*across*flat + sin(a)*up))
        for i, slot in enumerate(slots):
            a = start + i*sides
            b = start + ((i+1) % len(path))*sides
            for j in range(sides):
                k = (j+1) % sides
                self.faces.append(((a+j, a+k, b+k, b+j), slot, sides > 6))
        if not closed:
            end = len(self.points)
            self.faces.append((tuple(reversed(range(start, start+sides))), slots[0], False))
            self.faces.append((tuple(range(end-sides, end)), slots[-1], False))

    def boss(self, x, z, sign, profile, paint, sides=12):
        # The profile can turn back toward the support at a recess.
        # Each circular section still lies in the same transverse plane.
        direction=sign if profile[-1][0]>profile[0][0] else -sign
        self.sweep([(x, sign*y, z) for y, r in profile], [r for y, r in profile],
                   paint, sides, fixed=(0,direction,0))

    def attach(self, name, parent, root, collection, materials):
        mesh = bpy.data.meshes.new(name)
        local = parent.matrix_world.inverted() @ root.matrix_world
        mesh.from_pydata([local @ p for p in self.points], [], [f[0] for f in self.faces])
        slots = sorted({slot for _, slot, _ in self.faces})
        for slot in slots:
            mesh.materials.append(materials[slot])
        mesh.update()
        uv = mesh.uv_layers.new(name="UVMap")
        for poly, (_, slot, smooth) in zip(mesh.polygons, self.faces, strict=True):
            poly.material_index = slots.index(slot)
            poly.use_smooth = smooth
            # Solid finishes. Project each face along its dominant normal.
            axis = max(range(3), key=lambda j: abs(poly.normal[j]))
            for index in poly.loop_indices:
                p = self.points[mesh.loops[index].vertex_index]
                uv.data[index].uv = (.25*(p[(axis+1)%3]+.5), .25*(p[(axis+2)%3]+.5))
        if mesh.validate():
            raise ValueError(name)
        obj = bpy.data.objects.new(name, mesh)
        obj.parent = parent
        collection.objects.link(obj)
        obj.hide_render = obj.hide_viewport = False
        return len(mesh.loops) - 2*len(mesh.polygons)


def slab(detail,a,b,w,d,paint,r=.0026,slope=1.,end=1.):
    # A shallow formed section with clipped corners and small edge returns.
    a,b=Vector(a),Vector(b)
    x=(b-a).normalized();y=Vector((0,1,0))
    if abs(x.dot(y))>.985:y=Vector((1,0,0))
    z=x.cross(y).normalized();y=z.cross(x)
    assert r<min(w,d)
    coords=[(w-r,d),(-w+r,d),(-w,d-r),(-w,-d+r),(-w+r,-d),(w-r,-d),(w,-d+r),(w,d-r)]
    e=min(.25,.0013/(b-a).length)
    start=len(detail.points)
    for i,(t,h) in enumerate(((0,.855),(e,1.),(1-e,end),(1,.855*end))):
        for u,v in coords:detail.points.append(a.lerp(b,t)+h*(u*y+v*z*(1+(slope-1)*t)))
        if i:
            idx=start+i*8
            for n in range(8):
                m=(n+1)%8
                detail.faces.append(((idx-8+n,idx-8+m,idx+m,idx+n),paint,False))
    detail.faces.append((tuple(range(start+7,start-1,-1)),paint,False))
    detail.faces.append((tuple(range(start+24,start+32)),paint,False))


def support():
    detail=Relief()
    for sign in (1,-1):
        # Horizontal step at the back of the light housing. The two
        # embedded cheeks flank the moving brace.
        slab(detail,(2.616,.036*sign,1.013),(2.537,.075*sign,1.012),.012,.014,0,.004)
        slab(detail,(2.604,.071*sign,1.035),(2.537,.074*sign,1.037),.010,.027,0,.004)
        detail.boss(2.537,1.034,sign,[
            (.061,.040),(.078,.042),(.084,.041),(.087,.034),
            (.092,.034),(.094,.030),(.095,.025),(.096,.019),(.0955,.009),(.096,.006)],
            [2,0,1,2,0,3,3,3,0],22)
        detail.boss(2.544,1.070,sign,[
            (.066,.022),(.078,.021),(.086,.017),(.090,.014)], [2,0,1],12)
        # Narrow connecting strap seated in the post. Keep the bright
        # nut near its rear end, visible in the left taxi frame.
        slab(detail,(2.598,.072*sign,1.137),(2.489,.072*sign,1.162),.011,.020,0,.004,end=.89)
        detail.boss(2.497,1.161,sign,[
            (.062,.026),(.083,.026),(.086,.023),(.087,.018),
            (.091,.015),(.092,.011),(.093,.008)],
            [0,1,4,1,2,1],6)
    detail.sweep([(2.587,.078,1.15),(2.56,.09,1.145),(2.539,.101,1.136),
                  (2.533,.105,1.121),(2.532,.103,1.106),(2.54,.094,1.094),
                  (2.544,.084,1.087),(2.54,.084,1.056)],
                 [.0051]*8,[2,2,1,2,2,2,2],8)
    detail.sweep([(2.54,.094,1.094),(2.544,.085,1.086),(2.54,.085,1.070),
                  (2.537,.085,1.064)],[.007,.009,.009,.008],[1,0,1],6)
    return detail

def carrier():
    detail=Relief()
    for sign in (1,-1):
        # The edge-on lower return and the small light-coloured face follow
        # the existing carrier. Keep the half-round elbow exposed.
        slab(detail,(2.554,.075*sign,.685),(2.652,.085*sign,.666),.009,.012,0,.0023,end=.78)
        detail.boss(2.632,.675,sign,[
            (.066,.016),(.094,.017),(.098,.016),(.100,.013),(.102,.008),(.103,.005)],
            [0,1,2,1,2],12)
        slab(detail,(2.531,.064*sign,.694),(2.579,.057*sign,.752),.018,.018,0,.003,end=.85)
        slab(detail,(2.513,.073*sign,.727),(2.563,.064*sign,.771),.014,.021,3,.0031)
        slab(detail,(2.545,.073*sign,.747),(2.571,.070*sign,.765),.016,.004,1,.0015)
        detail.boss(2.529,.687,sign,[(.073,.009),(.087,.009),(.091,.006)], [4,1],6)
        # Fine exposed edge and the dark line along the upper return.
        detail.sweep([(2.523,.069*sign,.680),(2.505,.072*sign,.686),
                      (2.501,.072*sign,.699),(2.519,.072*sign,.724),
                      (2.549,.072*sign,.753),(2.562,.069*sign,.756),
                      (2.574,.064*sign,.761),(2.573,.055*sign,.742)],
                     [.0036,.0034,.003,.003,.003,.0035,.004,.005],[2,2,2,1,4,2,2],7)
    return detail


def turned(part, x, z, sign, profile, steps=56):
    """Lathed shell. Each closed loop in profile follows the visible rim."""
    start=len(part.points)
    for y,r,mat in profile:
        for j in range(steps):
            a=sign*tau*j/steps
            part.points.append(Vector((x+r*cos(a),sign*y,z+r*sin(a))))
    for i,(y,r,mat) in enumerate(profile):
        a=start+i*steps
        b=start+((i+1)%len(profile))*steps
        for j in range(steps):
            k=(j+1)%steps
            part.faces.append(((a+j,b+j,b+k,a+k),mat,True))


def wheel(centre, sign):
    detail=Relief()
    x,y,z=centre
    # A shallow cream-painted face and a narrow shadow line in the outer rim.
    turned(detail,x,z,sign,[
        (.201,.095,5),(.211,.095,3),(.215,.094,3),(.217,.092,3),
        (.217,.090,5),(.215,.089,2),(.214,.087,5),(.217,.085,3),
        (.218,.082,3),(.218,.073,3),(.217,.071,3),(.215,.069,5),
        (.205,.064,5),(.201,.064,0)],64)
    # Warm inner centre with a shallow recess. Its tonal split is visible
    # through motion blur, but the small returns remain an approximation.
    turned(detail,x,z,sign,[
        (.209,.044,0),(.214,.044,5),(.216,.043,5),(.216,.037,5),
        (.221,.034,6),(.222,.032,5),(.222,.027,6),(.217,.023,1),
        (.217,.018,2),(.209,.018,2)],40)
    detail.boss(x,z,sign,[(.208,.019),(.224,.019),(.226,.017),
                          (.2266,.014),(.227,.011),(.2267,.008)], [5,6,1,3,5],16)
    for j in range(6):
        a=tau*j/6+.29
        detail.boss(x+.038*cos(a),z+.038*sin(a),sign,
                    [(.213,.0034),(.2167,.0034),(.2174,.0023)],[5,6],6)
    return detail


def flatten(obj,side,materials):
    # Keep each wheel's original centre and animation and both wheel UV sets.
    # Narrow the old decorative toroids above the new annular surfaces.
    for part,thickness,slot in [('FrontInset',.0049,5),('FrontBoss',.005,6),('FrontRim',.008,3)]:
        o=obj['SM_TJ_'+part+'_'+side]
        assert o.data.users==1
        o.data.bevel_depth=thickness
        o.material_slots[0].material=materials[slot]


def apply():
    scene = bpy.context.scene
    assert scene.frame_current == 1
    objects = scene.objects
    root = objects["TJ • Root"]
    leg = objects["SM_TJ_FrontLeg"]
    carrier_ctrl = objects["SM_TJ_Fork_L"].parent
    assert carrier_ctrl.parent == leg.parent
    groups = [("Cheeks", leg.parent, support()), ("Ears", carrier_ctrl, carrier())]
    for side, sign in (("L", 1), ("R", -1)):
        roll = objects["SM_TJ_Front_"+side+"Hub"].parent
        centre = (root.matrix_world.inverted() @ roll.matrix_world).translation
        assert roll.parent == carrier_ctrl
        assert (centre - Vector((2.725, sign*.119, .4535))).length < .0001
        groups.append(("Lip_"+side, roll, wheel(centre, sign)))
    prefix = "SM_TJ_V3_NoseLeg_"
    if any(prefix+key in bpy.data.objects for key, _, _ in groups):
        raise ValueError("Nose leg already detailed")
    materials = [
        finish("Cast", (.28,.30,.29), .47, .39),
        finish("Edge", (.55,.52,.44), .76, .25),
        finish("Graphite", (.026,.029,.032), .14, .52),
        finish("Ivory", (.575,.519,.412), .18, .48),
        finish("Gold", (.54,.36,.154), .61, .32),
        finish("Dust",(.182,.171,.135),.28,.52),
        finish("Warm",(.334,.272,.215),.61,.414),
    ]
    for side in 'LR':
        flatten(objects,side,materials)
    from weather import grain
    for index in [0,3,5,6]:
        grain(materials[index],amount=.31 if index in {5,6} else .18,scale=97,relief=.00016)
    counts = {prefix+key: part.attach(prefix+key, parent, root, leg.users_collection[0], materials)
              for key, parent, part in groups}
    return dict(added=list(counts), triangles=sum(counts.values()), id="nosegear")
