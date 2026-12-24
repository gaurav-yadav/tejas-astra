"""Visual seats for the optional still, projection heights and inherited support contacts.
Run on the two saved copies in background Blender. Writes evidence only.
"""
import bpy, sys, json, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from interfaces import Pose
import tail, fabric

E = Path(__file__).resolve().parents[3] / "evidence/h01-v1"
tag, = sys.argv[sys.argv.index("--")+1:]
assert bpy.app.background and tag in ("h01","v1","v1c")
ref = json.loads((E/("reopen-c.json" if tag=="v1c" else "reopen.json")).read_text())
file = Path(bpy.data.filepath).resolve()
assert file == E / (ref["file"] if tag!="h01" else "source/Tejas-Mk1.blend")
digest = hashlib.sha256(file.read_bytes()).hexdigest()
assert digest == ref["sha256" if tag!="h01" else "parent"]
scene = bpy.context.scene
layer = bpy.context.view_layer
report = dict(sha256=digest, samples={}, method="Mesh BVH triangle intersections and sampled vertex-to-surface proximity in model units. These are authoring checks only.")
def pose(frame):
    return Pose(scene, bpy.context.evaluated_depsgraph_get(), frame, set(scene.objects.keys()), [])
def base(name):
    return p.surface('SM_TJ_'+name)
def pair(a,b):
    m,n=base(a),base(b)
    return len(m.tree.overlap(n.tree))
def gap(a,b):
    m,n=base(a),base(b)
    def test(x,y):
        return min(y.tree.find_nearest(q)[3] for q in x.points)
    return dict(intersecting_pairs=pair(a,b),nearest_sample=min(test(m,n),test(n,m)))
def offsets(a,b):
    ink,host=base(a),base(b)
    distances=[]
    for q in ink.points:
        near, norm, face, d=host.tree.find_nearest(q)
        distances.append(d if (q-near).dot(norm)>=0 else -d)
    return dict(count=len(distances),signed_min=min(distances),signed_max=max(distances),intersecting_pairs=pair(a,b))

for f in (1,145,193,205,209,213,217,265,297,319,337,469,500,565,577,589,601,673):
    p=pose(f)
    strength=bpy.data.materials['M_TJ_Lens'].node_tree.nodes["Principled BSDF"].inputs['Emission Strength'].default_value
    report['samples'][str(f)] = dict(strength=strength,
        brace={b:pair('FrontBrace',b) for b in ('FrontPost', *['NoseBand'+str(i) for i in range(5)])})
if tag!="h01":
    inherited=json.loads((E/"tests/h01-options.json").read_text())["samples"]
    report['changes_to_contacts_or_lamps']=[f for f,x in report['samples'].items() if x!=inherited[f]]
    report['inks']={}
    for side in "LR":
        for ink,host in [('V1_Service_', 'Body'),('V1_HousingInk_', 'FinBase')]:
            report['inks'][ink+side]=offsets(ink+side,host)
    names=[o.name for o in scene.objects if o.name.startswith(('SM_TJ_V1_Fabric','SM_TJ_V1_Chute'))]
    def state():
        return {n: [scene.objects[n].hide_render,scene.objects[n].hide_viewport] for n in names}
    report['initial']=state()
    try:
        tail.set_open(True)
        fabric.set_visible(True)
        layer.update()
        p=pose(601)
        report['spread']=state()
        fan="V1_FabricFan"
        canopy="V1_FabricCanopy"
        peers=['FinBase','V1_ChuteOpen_L','V1_ChuteOpen_R',canopy]
        report['connections']={a+' to '+b:gap(a,b) for a,b in (
            *((fan,b) for b in peers), ('V1_ChuteOpen_L','FinBase'),('V1_ChuteOpen_R','FinBase'),
            ('V1_FabricTrail',canopy))}
        report['cloth_minimum_z']=min(point.z for point in base(canopy).points)
        report['strand_count_including_line']=len(base(fan).islands)
    finally:
        fabric.set_visible(False)
        tail.set_open(False)
        scene.frame_set(1)
        layer.update()
    assert report['initial']==state()
assert hashlib.sha256(file.read_bytes()).hexdigest()==digest
with (E/'tests'/(tag+'-options.json')).open('x') as stream:
    json.dump(report,stream,indent=2)
print(tag,digest,report.get('changes_to_contacts_or_lamps'))
