"""Reopen V64. Compare the 502 retained faces and sample each new slot.

Run in background Blender from the project root on the local candidate.
The extra mesh data from the parent exists only in this test process.
"""
from pathlib import Path
from math import dist
import sys,hashlib,json
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cutline import get


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


w=Path.cwd()/'.research/mk1-exterior'
path=Path(bpy.data.filepath)
assert bpy.app.background and path.parent==w/'models'
web=get('V1_CentreSkin')
decal=get('V1_LowerSlots')
mesh=web.data
assert mesh.has_custom_normals
src=json.loads((w/'models'/f'{path.stem}.json').read_text())
assert sha(path)==src['sha256']
back=w/'models'/src['parent']
assert sha(back)==src['upstream']
with bpy.data.libraries.load(str(back),link=False) as (_,dst):
    dst.meshes=[mesh.name,decal.data.name]
old,flat=dst.meshes
assert len(flat.vertices)==423 and len(decal.data.vertices)==223
assert all(a.co==b.co for a,b in zip(flat.vertices[200:],decal.data.vertices))


def tree(m):
    m.calc_loop_triangles()
    return BVHTree.FromPolygons([v.co for v in m.vertices],[t.vertices[:] for t in m.loop_triangles],all_triangles=True)


def ray(t,x,y,h):
    q=t.ray_cast(V((x,y,h)),V((0,0,1)),1.)[0]
    assert q is not None
    return q.z
a,b=tree(old),tree(mesh)
assert all(a.co==b.co for a,b in zip(old.vertices,mesh.vertices))
assert len(mesh.uv_layers)==len(old.uv_layers)==3
keys=[u.name for u in mesh.uv_layers]


def faces(m):
    return {p.vertices[:]:p for p in m.polygons}
before=faces(old);after=faces(mesh)
removed=set(before)-set(after)
assert len(removed)==16 and all(119<=min(t) and max(t)<=153 for t in removed)
shared=set(before)&set(after)
assert len(shared)==502
nmax=0.
for k in shared:
    p,q=before[k],after[k]
    assert p.material_index==q.material_index and p.use_smooth==q.use_smooth
    for j,l in zip(p.loop_indices,q.loop_indices):
        assert all(old.uv_layers[t].uv[j].vector==mesh.uv_layers[t].uv[l].vector for t in keys)
        nmax=max(nmax,dist(old.corner_normals[j].vector,mesh.corner_normals[l].vector))
# Blender quantizes the custom split normals. Bound drift on untouched
# faces to under 0.03 degrees in unit-vector distance.
assert nmax<.00052,nmax
depths=[];clear=[]
for x0 in src['changes']['slot_inset']['stations']:
    for x in np.linspace(x0-.0089,x0+.0089,9):
        for y in np.linspace(-.119,.119,81):
            z=ray(b,x,y,.9)
            z0=ray(a,x,y,.9)
            depths.append(z-z0)
            clear.append(ray(b,x,y,z+.000015)-z)
print(len(shared),len(removed),nmax,len(clear),min(clear),min(depths),max(depths))
assert min(clear)>.00032 and min(depths)>.00046 and max(depths)<.003
out=dict(sha256=sha(path),predecessor=sha(back),max_unchanged_normal_error=nmax,
         preserved_faces=len(shared),replaced=len(removed),samples=len(clear),
         min_remaining=min(clear),lift=[min(depths),max(depths)])
(w/'tests'/f'{path.stem}-fixed64.json').write_text(json.dumps(out,indent=2))
