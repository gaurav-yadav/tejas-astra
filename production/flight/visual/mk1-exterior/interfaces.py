"""Q2 local visual joins. From project root, reopen the isolated saved copy:
blender -b --disable-autoexec <copy.blend> --python-exit-code 1 -P production/flight/visual/mk1-exterior/interfaces.py -- <label>
"""
import ast
from functools import cached_property
import hashlib
import json
from pathlib import Path
import re
import sys


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            result.update(block)
    return result.hexdigest()


def paths(bpy):
    project = Path(__file__).resolve().parents[4]
    if Path.cwd().resolve() != project or not bpy.app.background or bpy.app.version != (5, 1, 1):
        raise ValueError("Run background Blender 5.1.1 from project root")
    if not bpy.data.filepath or bpy.data.is_dirty:
        raise ValueError("Reopen a saved V1 copy")
    label, = sys.argv[sys.argv.index("--") + 1:]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}", label):
        raise ValueError("Expected one filename label")
    base = project / ".research/mk1-exterior"
    tests = base / "tests"
    source = Path(bpy.data.filepath).resolve(strict=True)
    if (base.resolve(strict=True) != base or tests.resolve(strict=True) != tests
            or not tests.is_dir() or not source.is_file() or source.suffix.lower() != ".blend"
            or not (source.parent == base or source.is_relative_to(base / "models"))):
        raise ValueError("Expected a saved V1 candidate or iteration and local tests directory")
    output = tests / f"{label}-interfaces.json"
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    return source, output


def schedule():
    # H01 final36 motion and r11 brake keys. Include the hold and both seated ends.
    brakes = {1, *(i / 2 for i in range(565 * 2, 673 * 2 + 1))}
    sill = {1, 85, 673}
    for start in (25, 97):
        sill.update(range(start, start + 49))
        sill.update((start + .5, start + 47.5))
    gear = {1, 145, 157, 169, 181, 193, 205, 217, 337, 565, 577, 589, 601, 657, 673}
    for start in (241, 469):
        gear.update(range(start, start + 97, 12))
    return {"brakes": brakes, "sill": sill, "gear": gear, "rear": {1}}


def bounds(points):
    return [(min(axis), max(axis)) for axis in zip(*points)]


def nearby(a, b, pad=.015):
    return all(lo <= end + pad and start <= hi + pad
               for (lo, hi), (start, end) in zip(a, b))


class Surface:
    def __init__(self, obj, matrix, static=False):
        mesh = obj.data if static else obj.to_mesh()
        try:
            if not mesh or not mesh.polygons:
                raise ValueError("No surface for " + obj.name)
            # Reading loop_triangles uses Blender's tessellation, including ngons.
            mesh.calc_loop_triangles()
            self.points = [matrix @ vertex.co for vertex in mesh.vertices]
            self.faces = [tuple(t.vertices) for t in mesh.loop_triangles]
            if not self.faces:
                raise ValueError("No triangles for " + obj.name)
            self.box = bounds(self.points)
            if obj.name.startswith("SM_TJ_V1_Joint_"):
                self.caps = [tuple(poly.vertices) for poly in mesh.polygons
                             if len(poly.vertices) in (8, 12)]
        finally:
            if not static:
                obj.to_mesh_clear()

    @cached_property
    def tree(self):
        from mathutils.bvhtree import BVHTree
        return BVHTree.FromPolygons(self.points, self.faces, all_triangles=True)

    @cached_property
    def islands(self):
        # Separate tab pairs, reflector cups, trim marks and Joint shells.
        edges = [set() for _ in self.points]
        for face in self.faces:
            for vertex in face:
                edges[vertex].update(face)
        result = []
        for index, neighbours in enumerate(edges):
            if not neighbours:
                continue
            stack = [index]
            island = []
            while stack:
                i = stack.pop()
                if edges[i]:
                    island.append(i)
                    stack.extend(edges[i])
                    edges[i].clear()
            result.append(island)
        return result


def compare(a, b, kind, seats=()):
    hits = a.tree.overlap(b.tree)
    row = {"kind": kind, "triangle_pairs": len(hits)}
    if seats:
        row["outside_seat"] = sum(not set(a.faces[i]).intersection(seats) for i, _ in hits)
    if hits:
        row["examples"] = hits[:3]
        row["affected_a_bounds"] = bounds(a.points[i] for t, _ in hits for i in a.faces[t])
    # Vertex samples complement overlaps at coplanar seats. Track each piece
    # independently so one touching tab cannot conceal a floating second tab.
    nearest = [b.tree.find_nearest(point) for point in a.points]
    row["a_to_b"] = min(item[3] for item in nearest)
    if kind != "clearance":
        row["island_gaps"] = [min(nearest[i][3] for i in island) for island in a.islands]
        row["near_vertices"] = sum(item[3] < .0001 for item in nearest)
        # Local indication only. Closest-face normals can flip at seams.
        offsets = [(point - item[0]).dot(item[1]) for point, item in zip(a.points, nearest)]
        row["normal_range"] = [min(offsets), max(offsets)]
        row["behind_0015"] = sum(value < -.0015 for value in offsets)
    if len(b.points) <= 5000:
        row["b_to_a"] = min(a.tree.find_nearest(p)[3] for p in b.points)
    return row


class Pose:
    def __init__(self, scene, graph, frame, visible, review):
        scene.frame_set(int(frame), subframe=frame % 1)
        self.frame = frame
        self.scene = scene
        self.graph = graph
        self.visible = visible
        self.inverse = scene.objects["TJ • Root"].evaluated_get(graph).matrix_world.inverted()
        self.cache = {}
        self.rows = []
        self.seats = []
        self.review = review

    def surface(self, name):
        if name not in self.cache:
            obj = self.scene.objects[name]
            if name.startswith("SM_TJ_V1_Chute") and (obj.hide_viewport or obj.hide_render):
                # Hidden variants may be absent from the evaluated graph.
                # tail.py installs plain meshes directly in root space.
                if (obj.parent != self.scene.objects["TJ • Root"] or obj.type != 'MESH'
                        or obj.modifiers or obj.constraints or obj.animation_data or obj.data.shape_keys):
                    raise ValueError("Cannot inspect hidden variant as a static mesh: " + name)
                # A disabled leaf can retain a stale world transform after
                # reopening. Recover the authored parent-relative placement.
                local = obj.matrix_parent_inverse @ obj.matrix_basis
                self.cache[name] = Surface(obj, local, static=True)
            else:
                if name not in self.visible:
                    raise ValueError("Unavailable surface: " + name)
                item = obj.evaluated_get(self.graph)
                self.cache[name] = Surface(item, self.inverse @ item.matrix_world)
        return self.cache[name]

    def pair(self, a, b, kind="clearance", seats=()):
        result = compare(self.surface(a), self.surface(b), kind, seats)
        result.update(a=a, b=b)
        self.rows.append(result)
        reason = None
        if kind == "clearance" and result["triangle_pairs"]:
            reason = "unexpected surface overlap"
        elif kind == "clearance" and min(result["a_to_b"], result.get("b_to_a", 1)) < .0005:
            reason = "close clearance sample"
        elif kind == "seat" and not result["triangle_pairs"] and min(
                result["a_to_b"], result.get("b_to_a", 1)) > .001:
            reason = "possible detached seat"
        elif kind == "overlay" and (not result["triangle_pairs"] or max(result["island_gaps"]) > .0015):
            reason = "check trim attachment"
        if result.get("outside_seat"):
            reason = "Joint crosses host outside end rings"
        if reason:
            self.review.append(dict(frame=self.frame, a=a, b=b, reason=reason))
        return result

    def neighbours(self, name, candidates, exclude):
        from mathutils import Vector
        box = self.surface(name).box
        for other in sorted(candidates - exclude - {name}):
            obj = self.scene.objects[other].evaluated_get(self.graph)
            matrix = self.inverse @ obj.matrix_world
            if nearby(box, bounds(matrix @ Vector(p) for p in obj.bound_box)):
                self.pair(name, other)


def brakes(pose):
    for side in "LR":
        plate = "SM_TJ_AirBrake_" + side
        lip = "SM_TJ_AirBrakeReturn_" + side
        for part in ("Side", "Line"):
            art = f"SM_TJ_V1_Brake{part}_{side}"
            pose.pair(art, plate)
            pose.pair(art, lip)
            pose.pair(art, "SM_TJ_AirBrakeDiagonal_" + side)
            if pose.frame == 1:
                # The applique lies on the body cutout wall. The bent line
                # is on the separate well floor. Inspect both adjacencies.
                pose.pair(art, "SM_TJ_AirBrakeLining_" + side,
                          "seat" if part == "Line" else "clearance")
                pose.pair(art, "SM_TJ_Body", "seat" if part == "Side" else "clearance")
        if "SM_TJ_V5_BrakePlate_" + side in pose.visible:
            brake_finish(pose,side,plate,lip)


def brake_finish(pose,side,plate,lip):
    """Assembly contacts for the V5 details. The rod connects at its two ends."""
    name=lambda k:f"SM_TJ_{k}_{side}"
    well,bed,detail,rod,rail=[name(n) for n in
          ('V5_BrakeWell','AirBrakeLining','V5_BrakePlate','AirBrakeDiagonal','V5_Recess')]
    s=pose.scene.objects
    assert s[detail].parent==s[plate] and s[rail].parent==s[well].parent==s[bed].parent
    if pose.frame==1:
        seated_islands(pose,[detail],[plate])
        seated_islands(pose,[well,rail],[bed,name('V1_BrakeSide'),name('V1_BrakeLine')])
        if len(pose.surface(rod).islands)!=1:
            pose.review.append(dict(frame=1,a=rod,reason='shaft is discontinuous'))
    # A BVH pair reports triangle contact, including coincident boundaries.
    # Avoid slow nearest-point loops over the entire body on every frame.
    def overlap(a,b):
        x,y=pose.surface(a),pose.surface(b)
        return x.tree.overlap(y.tree) if nearby(x.box,y.box,.001) else []
    def clear(a,b):
        hits=overlap(a,b)
        pose.rows.append(dict(kind="moving trim",a=a,b=b,triangle_pairs=len(hits)))
        if hits:
            pose.review.append(dict(frame=pose.frame,a=a,b=b,reason='unexpected surface overlap'))
    for k in [plate,detail,rod,lip]:
        for h in [well,rail]:clear(k,h)
    for k in (bed,name("V1_BrakeSide"),name("V1_BrakeLine"),lip,rod):clear(detail,k)
    for k in (plate,detail,rod):clear(k,"SM_TJ_Body")
    clear(rod,plate)
    clear(plate,bed)
    if "SM_TJ_V6_Scoop_Brow" in pose.visible:
        new_surfaces=["SM_TJ_FinBase"]+[name(n) for n in
            ("AftStrip","AftStripEdge","AftTaper","CrownReturn","AftInset","CrownTrim","AftLip")]
        for a in (plate,detail,rod,lip):
            for b in new_surfaces:clear(a,b)
    if pose.frame==1:
        clear(well,"SM_TJ_Body")
        clear(rail,"SM_TJ_Body")

    # Only the existing foot and cap are allowed to meet this stroke.
    # For long triangles, screen the partner faces at the ends of the
    # edited surface. The nominal limits refer to its own mesh space.
    shaft=pose.surface(rod)
    for anchor,foot in [(bed,True),(lip,False)]:
        hits=overlap(rod,anchor)
        if not hits:
            pose.review.append(dict(frame=pose.frame,a=rod,b=anchor,reason="detached sleeve end"))
            continue
        matrix=(pose.inverse@s[rod].evaluated_get(pose.graph).matrix_world).inverted()
        local=[(matrix@shaft.points[k]).y for t,u in hits for k in shaft.faces[t]]
        pose.rows.append(dict(kind='shaft seat',a=rod,b=anchor,triangle_pairs=len(hits),
                              span=[min(local),max(local)]))
        if (foot and max(local)>.172)or(not foot and min(local)<.528):
            pose.review.append(dict(frame=pose.frame,a=rod,b=anchor,reason="check contact near sleeve"))


def sill(pose):
    trim = "SM_TJ_V1_SillBreaks_R"
    rim = "SM_TJ_CapRim_R"
    pose.pair(trim, "SM_TJ_Body")
    pose.pair(trim, rim, "overlay")
    pose.neighbours(trim, pose.visible, {rim, "SM_TJ_Body"})


def joint_reference():
    # Read only the four literal placements, never import or execute the artist module.
    path = Path(__file__).resolve().parent.parent/'h01-v1'/'links.py'
    code = path.read_bytes()
    body = next(node for node in ast.parse(code).body
                if isinstance(node, ast.FunctionDef) and node.name == "geometry")
    calls = [node.value for node in body.body if isinstance(node, ast.Expr)
             and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute)
             and node.value.func.attr in ("diagonal", "sweep")]
    lower, upper, foot, bow = calls
    axis = next(arg.value for arg in foot.keywords if arg.arg == "start_axis")
    placements = {
        "lower": (lower.args[1], lower.args[2]),
        "upper": (upper.args[1], upper.args[2]),
        "foot": (foot.args[0].elts[0], axis),
        "bow": (bow.args[0].elts[-1], bow.args[3]),
    }
    return dict(sha256=hashlib.sha256(code).hexdigest(), ends={
        name: dict(point=ast.literal_eval(point), direction=ast.literal_eval(direction))
        for name, (point, direction) in placements.items()})


def joint_seats(pose, joint, side, reference):
    # The two diagonals terminate on clipped octagons. Both sweeps have
    # twelve corners. The foot uses the reversed first cap, the others the
    # terminal face. links.py reverses right-hand winding after mirroring Y.
    from mathutils import Vector
    surface = pose.surface(joint)
    seats = {"MainDoorInset": set(), "MainHubLip": set()}
    for end, spec in reference["ends"].items():
        part = "MainHubLip" if end == "foot" else "MainDoorInset"
        host = "SM_TJ_" + part + "_" + side
        tree = pose.surface(host).tree

        def mirrored(xyz):
            x, y, z = xyz
            return Vector((x, y if side == "L" else -y, z))

        def centre(face):
            return sum((surface.points[i] for i in face), Vector((0, 0, 0))) / len(face)

        if pose.frame == 1:
            # Reference points are in the original parked root frame.
            # From V20 the whole support has a new parked pose. Check
            # the very same local seats and winding after that turn.
            from mathutils import Matrix
            base = Vector((-1.09, .62 if side == "L" else -.62, 1.776))
            ctrl = pose.scene.objects["CTRL_TJ_MainSupport_"+side]
            frame = pose.inverse @ ctrl.evaluated_get(pose.graph).matrix_world
            shift = frame @ Matrix.Translation(-base)
            point = shift @ mirrored(spec["point"])
            count = 8 if end in ("lower", "upper") else 12
            ring = min((f for f in surface.caps if len(f) == count),
                       key=lambda f: (centre(f) - point).length)
            delta = (centre(ring) - point).length
            a, b, c = (surface.points[i] for i in ring[:3])
            outward = (b - a).cross(c - a).normalized()
            agreement = outward.dot(-(shift.to_3x3() @ mirrored(spec["direction"])).normalized())
            spec[side] = dict(ring=ring, centre_error=delta, outward_dot=agreement)
            if delta > .0001 or agreement < .999:
                pose.review.append(dict(frame=1, a=joint, end=end, reason="check parked centre or winding"))

        ring = spec[side]["ring"]
        seats[part].update(ring)
        samples = [tree.find_nearest(surface.points[i])[3] for i in ring]
        mid = centre(ring)
        hit, normal, _, gap = tree.find_nearest(mid)
        pose.seats.append(dict(object=joint, end=end, host=host, centre_gap=gap,
                               centre_projection=(mid - hit).dot(normal), rim=[min(samples), max(samples)]))
        # The foot is intentionally buried within the hub lip. The other
        # three contact faces should sit flush against the door inset.
        if (end == "foot" and gap > .012) or (end != "foot" and max(samples) > .002):
            pose.review.append(dict(frame=pose.frame, a=joint, end=end, reason="check local seat gap"))
    for part, vertices in seats.items():
        host = "SM_TJ_" + part + "_" + side
        pose.pair(joint, host, "embedded foot" if part == "MainHubLip" else "seat", vertices)


def gear(pose, reference):
    for side in "LR":
        suffix = "_" + side
        frame, mask, face, glass, cover, tabs = [
            "SM_TJ_" + part + suffix for part in
            ("LightFrame", "LightMask", "LightFace", "LightGlass", "V1_LampCover", "V1_LampTabs")]
        lamps = {frame, mask, face, glass, cover, tabs}
        seats = [(tabs, "SM_TJ_FrontLeg"), (tabs, frame), (frame, mask),
                 (mask, face), (glass, face), (cover, face)]
        case = "SM_TJ_V3_NoseCase" + suffix
        if case in pose.visible:
            assert pose.scene.objects[case].parent == pose.scene.objects[frame].parent
            result = pose.pair(case, frame, "overlay")
        for a, b in seats:
            result = pose.pair(a, b, "seat")
            if result["behind_0015"]:
                pose.review.append(dict(frame=pose.frame, a=a, b=b, reason="check lamp seat depth"))
            if a in (tabs, glass) and max(result["island_gaps"]) > .001:
                pose.review.append(dict(frame=pose.frame, a=a, b=b, reason="check individual seat"))
        joint = "SM_TJ_V1_Joint" + suffix
        joint_seats(pose, joint, side, reference)
        pose.pair(joint, "SM_TJ_MainDoor" + suffix)
        if "SM_TJ_V4_MainFace" + suffix in pose.visible:
            for part in ("Tie", "Line"):
                name = "SM_TJ_V4_Main" + part + suffix
                # The fork cheek and the routed line both return onto the existing joint.
                assert pose.scene.objects[name].parent == pose.scene.objects[joint].parent
                pose.pair(joint, name, "seat")

        # Include moving subgroups nested under the same support.
        for control, targets in (("FrontSupport", lamps), ("MainSupport" + suffix, {joint})):
            group = {obj.name for obj in pose.scene.objects["CTRL_TJ_" + control].children_recursive
                     if obj.name in pose.visible}
            if not targets <= group:
                raise ValueError(f"Outside {control}: {sorted(targets - group)}")
            for name in sorted(targets):
                # Unordered internal lamp pairs only once. Keep every other neighbour.
                done = {row["b"] for row in pose.rows if row.get("a") == name}
                done.update(row["a"] for row in pose.rows if row.get("b") == name)
                pose.neighbours(name, group, done)
    # Decorative details on the nose support and moving lower carrier.
    group = {o.name for o in pose.scene.objects["CTRL_TJ_FrontSupport"].children_recursive
             if o.name in pose.visible}
    hosts = {
        "SM_TJ_V1_NoseTrim": {"SM_TJ_FrontPost"},
        "SM_TJ_V1_BraceTrim": {"SM_TJ_FrontBrace"},
        "SM_TJ_V1_ForkTrim": {"SM_TJ_"+p+"_"+side for p in ("UpperFork","ForkStay") for side in "LR"},
    }
    ears = "SM_TJ_V3_NoseLeg_Ears"
    if ears in group:
        # Recess and bright return on the existing carrier. This is a fixed
        # fit on the old fork trim, never a contact with the moving brace.
        assert pose.scene.objects[ears].parent == pose.scene.objects['SM_TJ_V1_ForkTrim'].parent
        hosts["SM_TJ_V1_ForkTrim"].add(ears)
        nose(pose)
    for name, seats in hosts.items():
        if name not in pose.scene.objects:
            continue  # A partial artist trial may not include this feature.
        assert name in group and seats <= group
        for host in sorted(seats):
            pose.pair(name,host,"seat")
        pose.neighbours(name, group, seats)
    for side in "LR":
        for part in ("ForkStay", "UpperFork"):
            name = "SM_TJ_" + part + "_" + side
            # On the same carrier, keep the reshaped diagonals off the tyre.
            pose.pair(name,"SM_TJ_Front_"+side+"Tyre")
            pose.pair(name,"SM_TJ_Front_"+side+"Hub")

    if "SM_TJ_V4_MainFace_L" in pose.visible:
        for side in "LR":
            mains(pose,side)


def seated_islands(pose, ornaments, anchors):
    """Each rigid shell should touch a host directly or via another attached shell."""
    import itertools
    graphs = {}
    labels = {}
    for key in ornaments:
        shape = pose.surface(key)
        labels[key] = {v: (key,i) for i,group in enumerate(shape.islands) for v in group}
        graphs.update({g:set() for g in set(labels[key].values())})
    reached = set()
    for k in ornaments:
        a = pose.surface(k)
        for h in anchors:
            b = pose.surface(h)
            if nearby(a.box,b.box,.001):
                reached.update(labels[k][a.faces[i][0]] for i,j in a.tree.overlap(b.tree))
    for k,h in itertools.combinations_with_replacement(ornaments,2):
        a = pose.surface(k)
        b = pose.surface(h)
        if nearby(a.box,b.box,.001):
            for i,j in a.tree.overlap(b.tree):
                x,y=labels[k][a.faces[i][0]],labels[h][b.faces[j][0]]
                if x!=y:
                    graphs[x].add(y)
                    graphs[y].add(x)
    stack=list(reached)
    while stack:
        for n in graphs[stack.pop()] - reached:
            reached.add(n)
            stack.append(n)
    for k,i in sorted(graphs.keys() - reached):
        pose.review.append(dict(frame=pose.frame,a=k,island=i,reason="no chain of contacts to support"))
    pose.rows.append(dict(kind="rigid islands",objects=ornaments,count=len(graphs),attached=len(reached)))


def mains(pose,side):
    # Fixed returns should not catch on the rolling disc or the hinged cover.
    s = pose.scene.objects
    support = s["CTRL_TJ_MainSupport_"+side]
    wheel = s["CTRL_TJ_MainWheel_"+side]
    door = s["CTRL_TJ_MainDoor_"+side]
    def objects(parent,children=False):
        return {o.name for o in (parent.children_recursive if children else parent.children)
                if o.name in pose.visible}
    def names(parts):
        return {"SM_TJ_"+key+"_"+side for key in parts.split()}
    arm = names("V4_MainTie V4_MainLine V4_MainReturn V4_MainArm V4_MainCast")
    if names("V46_Drum") <= pose.visible:
        arm |= names("V46_Drum MainLink MainLinkUpper")
    changed = names("Leg Cuff BrightCore MainBand0 MainBand1 MainBand2 MainCuffCatch0 MainCuffCatch1 MainCuffCatch2 Strut")
    rim = names("V4_MainFace")
    fixed, rolling, covers = objects(support), objects(wheel), objects(door,True)
    assert arm | changed <= fixed and rim <= rolling and len(covers) >= 5
    for name in sorted(arm | changed):
        pose.neighbours(name,rolling | covers,set())
    for name in rim:
        pose.neighbours(name,fixed | covers | {f"SM_TJ_Main_{side}Tyre"},arm|changed)
    if pose.frame == 1:
        seated_islands(pose, sorted(arm|changed), sorted(fixed-arm-changed))
        seated_islands(pose, sorted(rim), sorted(rolling-rim))


def nose(pose):
    # Screen the revised central prongs against the rolling wheels, the trim
    # against the moving diagonal, and the post against the steered collar.
    names=lambda keys: ["SM_TJ_"+k for k in keys.split()]
    upper=names("V3_NoseLeg_Cheeks V3_Yoke_Lines V3_Yoke_Crown V3_Yoke_Seats V3_NoseCollar")
    lower=names("V3_NoseLeg_Ears V3_NoseStroke Fork_L Fork_R ForkEdge_L ForkEdge_R")
    for item in upper:
        pose.pair(item,"SM_TJ_FrontBrace")
    for item in lower + names("UpperFork_L UpperFork_R"):
        pose.pair(item,"SM_TJ_V3_NoseCollar")
    pose.pair("SM_TJ_V3_NoseStroke","SM_TJ_NoseBand0")
    pose.pair("SM_TJ_V3_NoseStroke","SM_TJ_FrontLeg","seat")
    for side in "LR":
        roller=names(f"Front_{side}Tyre Front_{side}Hub Front_{side}Centre FrontCentreCap_{side}")
        for item in lower:
            for wheel in roller:
                if nearby(pose.surface(item).box,pose.surface(wheel).box):
                    pose.pair(item,wheel)
        rim=f"SM_TJ_V3_NoseLeg_Lip_{side}"
        pose.pair(rim,roller[0])
        pose.pair(f"SM_TJ_Fork_{side}","SM_TJ_FrontAxle","seat")
        if pose.frame==1:
            if pose.scene.objects[rim].active_material.name=='M_TJ_V47_Shell':
                # The two circular returns meet the dish of a single outer
                # wheel face. All details must connect to this rotating wheel.
                stack=[rim]+names(f"FrontInset_{side} FrontBoss_{side}")
                assert all(pose.scene.objects[k].parent==pose.scene.objects[roller[0]].parent for k in stack)
                seated_islands(pose,stack,names(f"Front_{side}Hub Front_{side}Centre FrontRim_{side}"))
            else:
                seated_islands(pose,[rim],names(f"FrontRim_{side} Front_{side}Centre FrontBoss_{side}"))
    arm="SM_TJ_FrontBrace"
    if len(pose.scene.objects[arm].material_slots)==8:
        # The V14 stepped brace must remain connected to the post.
        # As in V1c this deliberately seats inside the dressed leg.
        seated_islands(pose,[arm],names("FrontPost FrontLeg"))
        if pose.frame==1:
            crossings(pose,names("FrontBrace FrontCowl FrontReturn_L FrontReturn_R V2_ChinPlate"))
    if pose.frame==1:
        seated_islands(pose,upper,names("FrontPost FrontLeg NoseBand0 NoseBand1 NoseBand2"))
        seated_islands(pose,lower,names("ForkStay_L ForkStay_R UpperFork_L UpperFork_R FrontAxle"))


def crossings(pose, names):
    """Ignore adjacent facets and intentional contact between distinct shells."""
    for n in names:
        a=pose.surface(n)
        island={v:k for k,group in enumerate(a.islands) for v in group}
        hits=[]
        for i,j in a.tree.overlap(a.tree):
            if i>=j:continue
            fa,fb=a.faces[i],a.faces[j]
            if island[fa[0]]==island[fb[0]] and not set(fa).intersection(fb):
                hits.append((i,j))
        pose.rows.append(dict(kind='self overlap',a=n,triangle_pairs=len(hits)))
        if hits:
            pose.review.append(dict(frame=pose.frame,a=n,reason='triangles cross within a shell',
                                    hits=hits[:3],count=len(hits)))


def top_marks(pose):
    """The upper printed dots sit just above the two evaluated skins."""
    for side in 'LR':
        sheet='SM_TJ_Wing_'+side
        mark='SM_TJ_V1_SkinWing_'+side
        arch=pose.surface(sheet)
        dots=pose.surface(mark)
        crossings(pose,[sheet,mark])
        # Include face interiors. A tiny disc placed across a ridge can
        # bury its centre even when all rim vertices are just above it.
        tests=dots.points+[(dots.points[a]+dots.points[b]+dots.points[c])/3.
                           for a,b,c in dots.faces]
        gaps=[]
        for p in tests:
            q,n,idx,d=arch.tree.find_nearest(p)
            gaps.append((p-q).dot(n))
        low=min(gaps);high=max(gaps)
        pose.rows.append(dict(kind='upper marks',a=mark,b=sheet,count=len(gaps),
                             low=low,high=high))
        if arch.tree.overlap(dots.tree) or min(gaps)<.00002 or max(gaps)>.00088 or len(dots.islands)!=33:
            pose.review.append(dict(frame=pose.frame,a=mark,reason='upper marks need seating check',
                                    low=low,high=high))

def strip_faces(pose):
    """Check all eight old curves against the new high and low edge slots."""
    for side in 'LR':
        host='SM_TJ_Wing_'+side
        skin=pose.surface(host)
        primary=pose.scene.objects[host].data
        primary.calc_loop_triangles()
        coords=primary.uv_layers['UV_V16_Band'].uv
        sign=1 if side=='L' else -1
        n=folds=0
        for tri in primary.loop_triangles:
            u,v,w=[coords[k].vector for k in tri.loops]
            if min(u.x,v.x,w.x)<.01:continue
            n+=1
            # Consistent face direction across each roll. Exclude the
            # unpainted border. The mirror has opposite UV winding.
            if ((u-v).cross(w-v)*sign>=0 or tri.normal.z*(u.y+v.y+w.y-1.5)<-.00001 or
                    tri.normal.dot(primary.polygons[tri.polygon_index].normal)<.70):
                folds+=1
        pose.rows.append(dict(kind='edge faces',a=host,count=n,flagged=folds))
        if not n or folds:
            pose.review.append(dict(a=host,reason='review rolled faces',faces=n,flagged=folds))
        for k in ('LeadingJoint1','LeadingJoint15','LeadingBreak16','LeadingBreak24'):
            name='SM_TJ_'+k+'_'+side
            obj=pose.scene.objects[name].evaluated_get(pose.graph)
            matrix=pose.inverse @ obj.matrix_world
            points=[matrix@pt.co.xyz for pt in obj.data.splines[0].points]
            samples=points+[(a+b)/2. for a,b in zip(points,points[1:])]
            gap=max(skin.tree.find_nearest(point)[3] for point in samples)
            crossings(pose,[name])
            hits=len(skin.tree.overlap(pose.surface(name).tree))
            pose.rows.append(dict(kind='edge ink',a=name,b=host,count=len(samples),high=gap,hits=hits))
            if not hits or gap>.00002:
                pose.review.append(dict(a=name,b=host,reason='check strip contrast line',high=gap))


def rear(pose):
    if pose.scene.objects["SM_TJ_Wing_L"].data.uv_layers.get("UV_V16_Band"):
        strip_faces(pose)
    if pose.scene.objects["SM_TJ_Wing_L"].data.uv_layers.get("UV_V15_Field"):
        top_marks(pose)
    base = "SM_TJ_FinBase"
    brow="SM_TJ_V6_Scoop_Brow"
    if "SM_TJ_V28_Dome" in pose.visible:
        dorsal=["SM_TJ_"+k for k in
                ("Blade","BladeFoot","WhiteBreak","AmberBreak","V28_Pale","V28_Dome","V28_Pads")]
        seated_islands(pose,dorsal,["SM_TJ_Spine"])
        crossings(pose,dorsal+["SM_TJ_Spine","SM_TJ_Body"])
    if brow in pose.visible:
        seated_islands(pose,[brow],[base,"SM_TJ_Spine"])
        crossings(pose,[base,brow])
        for side in "LR":
            for host,keys in [(base,"AftInset CrownReturn CrownTrim AftLip"),
                        ("SM_TJ_Body","BackInlet AftGlint AftGlintLens AftTaper AftStrip AftStripEdge")]:
                trim=[f"SM_TJ_{k}_{side}" for k in keys.split()]
                seated_islands(pose,trim,[host])
                crossings(pose,trim)
    leaves = {f"SM_TJ_V1_Chute{state}_{side}" for state in ("Closed", "Open") for side in "LR"}
    for state in ("Closed", "Open"):
        left, right = [f"SM_TJ_V1_Chute{state}_{side}" for side in "LR"]
        pose.pair(left, right, "inner seam" if state == "Closed" else "clearance")
        for leaf, sign in ((left, 1), (right, -1)):
            row = pose.pair(leaf, base, "seat")
            row["min_own_side_y"] = min(sign * v.y for v in pose.surface(leaf).points)
            if row["min_own_side_y"] < -.0001:
                pose.review.append(dict(frame=pose.frame, a=leaf, reason="crosses centre seam"))
            pose.neighbours(leaf, pose.visible, leaves | {base})


def motion_checks(samples, review):
    # Check the actual evaluated surfaces, independent of rotation channels.
    boxes = {row["frame"]: row["bounds"] for row in samples}
    checks = []
    for name in boxes[1]:
        if "AirBrake" in name:
            start, peak, hold, end = 577, 601, 625, 657
        elif "Sill" in name:
            start, peak, hold, end = 25, 73, 97, 145
        else:
            start, peak, hold, end = 241, 337, 469, 565

        def change(first, second):
            return max(abs(x - y) for a, b in zip(boxes[first][name], boxes[second][name])
                       for x, y in zip(a, b))

        travel = change(start, peak)
        drift = change(peak, hold)
        closure = change(start, end)
        checks.append(dict(object=name, start=start, peak=peak, hold=hold, end=end,
                           excursion=travel, hold_delta=drift, return_delta=closure))
        if travel < .01 or drift > .0001 or closure > .0001:
            review.append(dict(a=name, reason="check motion endpoints or hold"))
    return checks


def inspect(bpy):
    scene = bpy.context.scene
    layer = bpy.context.view_layer
    visible = {obj.name for obj in layer.objects if obj.type in {"MESH", "CURVE", "SURFACE", "FONT"}
               and not obj.hide_render and not obj.hide_viewport}
    if (scene.frame_start, scene.frame_end) != (1, 673):
        raise ValueError("Expected saved H01 timeline 1–673")
    frames = schedule()
    samples = []
    review = []
    reference = joint_reference()
    saved = scene.frame_current, scene.frame_subframe
    try:
        graph = bpy.context.evaluated_depsgraph_get()
        for frame in sorted(set.union(*frames.values())):
            pose = Pose(scene, graph, frame, visible, review)
            probes = []
            if frame in frames["brakes"]:
                brakes(pose)
                probes.extend("SM_TJ_AirBrake" + part + "_" + side
                              for side in "LR" for part in ("", "Return"))
            if frame in frames["sill"]:
                sill(pose)
                probes.append("SM_TJ_V1_SillBreaks_R")
            if frame in frames["gear"]:
                gear(pose, reference)
                probes.extend("SM_TJ_" + part + "_" + side for side in "LR"
                              for part in ("V1_Joint", "LightFrame"))
            if frame in frames["rear"]:
                rear(pose)
            samples.append(dict(frame=frame, pairs=pose.rows, joint_seats=pose.seats,
                                bounds={name: pose.surface(name).box for name in probes}))
    finally:
        scene.frame_set(saved[0], subframe=saved[1])
    return dict(scene=scene.name, layer=layer.name, frames={k: sorted(v) for k, v in frames.items()},
                joint_reference=reference, motion=motion_checks(samples, review), neighbours=sorted(visible),
                samples=samples, review=review)


def main():
    import bpy

    source, output = paths(bpy)
    sha = digest(source)
    report = inspect(bpy)
    if sha != digest(source):
        raise RuntimeError("Saved input changed during inspection")
    report.update(revision="H01-V1", file=str(source.relative_to(Path.cwd().resolve())),
                  sha256=sha, script_sha256=digest(Path(__file__)), blender=bpy.app.version_string,
                  screens={"clearance_near": .0005, "seat_gap": .001, "joint_rim_gap": .002, "embedded_foot_gap": .012,
                           "overlay_gap": .0015, "lamp_negative_projection": -.0015},
                  method="Root-space evaluated triangles. Hidden static rear alternatives use their "
                         "unmodified mesh and local transform. Opposite states never compared. "
                         "Sill and rear screen renderable view-layer neighbours by bounds padded .015. "
                         "Gear screens within support groups. Overlap counts include touches. "
                         "Distances are vertex-to-surface samples in scene units, upper bounds on gaps. "
                         "Normal ranges are signed nearest-face projections, not penetration depths. "
                         "Review seats even when touching. No containment or continuous-motion proof.")
    data = json.dumps(report, allow_nan=False, separators=(",", ":"))
    with output.open("x", encoding="utf-8") as stream:
        stream.write(data + "\n")


if __name__ == "__main__":
    main()
