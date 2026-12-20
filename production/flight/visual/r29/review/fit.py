"""Verify the screen, original caps and nearby screw at the actual relief.
The trim sits on its backing. Ignore its deliberate overlap with the mount
and with the inboard striped cap. Check the independent hardware only."""
from pathlib import Path
import bpy,json,hashlib,sys
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pass_art as art
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=Path(bpy.data.filepath)
s=bpy.context.scene
study=json.loads(p.with_name('study.json').read_text())
assert study['revision']=='mac-visual-r29'and sha(p)==study['sha256']
piece=s.objects[art.NEW]
old=s.objects[art.NAME]
root=s.objects['TJ • Root']
dg=bpy.context.evaluated_depsgraph_get()
def surface(ob,take=None):
    xf=ob.matrix_world.copy()
    if take is None:ob=ob.evaluated_get(dg)
    m=ob.data
    pts=[xf@v.co for v in m.vertices]
    faces=[tuple(poly.vertices)for poly in m.polygons if take is None or set(poly.vertices)<=take]
    assert faces
    return BVHTree.FromPolygons(pts,faces),[pts[j]for j in set(x for f in faces for x in f)]
trim,points=surface(piece)
fitting,more=surface(old,set(range(96,152)))
summary={}
for name,body in {'screw':surface(old,set(range(392,428))),
                  'other_original_pieces':surface(old,set(range(492))-set(range(96,152))),
                  **{k:surface(s.objects['SM_TJ_In_'+k]) for k in
                    ('Standby_L','Frame_left','Keys_left','EndCaps_left','HousingSide_L','Shade')}}.items():
    tree,q=body
    hits=len(trim.overlap(tree))+len(fitting.overlap(tree))
    near=min(min(tree.find_nearest(v)[3]for v in points+more),
        min(min(trim.find_nearest(v)[3],fitting.find_nearest(v)[3])for v in q))
    summary[name]=dict(triangle_pairs=hits,vertex_to_surface_min=near)
    assert hits==0,(name,hits)
# Locate the adjacent details using the original panel coordinates.
def interval(obj,indexes):
    xf=root.matrix_world.inverted()@obj.matrix_world
    u=[art.project(xf@obj.data.vertices[j].co)[0]for j in indexes]
    return [min(u)*.001,max(u)*.001]
block=interval(piece,range(32));screw=interval(old,range(392,428))
gap=screw[0]-block[1]
assert gap>.001 and gap<.002
notes=dict(source=sha(p),script=sha(Path(__file__)),separation_across_panel=gap,block=block,screw=screw,
           comparison=summary,limit='Model units at rest. Evaluated new trim and separate neighbours, source mesh groups for the original cap and screw. Excludes intentional contact with support and trim. Vertex to surface distances are samples. No measured physical clearance.')
p.with_name('fit-check.json').write_text(json.dumps(notes,indent=1)+'\n')
print('Outboard gap',gap,'screw',summary['screw'])
