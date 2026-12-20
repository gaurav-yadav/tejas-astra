"""Independent short-edge check. Sample both strokes at quarter intervals
and compare the adjusted moving returns with both shoulders, opposite
return, both front doors and visible brace. Use a separate record for
the broader gear and tank probe. This is art, with no real dimensions."""
from pathlib import Path
import bpy,hashlib,json,sys,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=Path(bpy.data.filepath)
s=bpy.context.scene
info=json.loads(p.with_name('study.json').read_text())
assert bpy.app.background and info['sha256']==sha(p) and s.frame_current==1
assert info['revision']in ('mac-visual-r29','mac-visual-r30')
keys=[t+'_'+side for t in ('FrontReturn','FrontShoulder','FrontDoor')for side in 'LR']+['FrontBrace']
items=[s.objects['SM_TJ_'+key]for key in keys]
source=[]
dg=bpy.context.evaluated_depsgraph_get()
for ob in items:
    tmp=ob.evaluated_get(dg)
    mesh=tmp.data
    source.append(([v.co.copy()for v in mesh.vertices],[tuple(f.vertices)for f in mesh.polygons]))
intervals=[(241,337),(469,565)]
frames=[1]+[i/4 for a,b in intervals for i in range(4*a,4*b+1)]+[673]
touched=[]
bounds={}
tests=0
cache={}
for f in frames:
    s.frame_set(int(f),subframe=f-int(f))
    def geom(i):
        xf=items[i].matrix_world
        h=tuple(t for row in xf for t in row)
        if i not in cache or cache[i][0]!=h:
            v,poly=source[i]
            points=[xf@t for t in v]
            cache[i]=(h,BVHTree.FromPolygons(points,poly),points)
        return cache[i][1:]
    for i in (0,1):
        a,pp=geom(i)
        for j in range(i+1,len(items)):
            if j in (3-i,):continue
            b,q=geom(j)
            k=keys[i]+' / '+keys[j]
            tests+=1
            if a.overlap(b):touched.append([k,f])
            if j==i+2:
                # Examine visible outside corners and the shoulder edge.
                # Distances are samples, not exact global minima.
                # Evaluated edge indices differ after bevel. Take samples
                # across the actual closest lateral band of the fixed strip.
                near=min(abs(x.y)for x in q)
                points=[x for x in q if abs(x.y)<near+.0026]
                gap=min(a.find_nearest(x)[3] for x in points)
                if k not in bounds or gap<bounds[k][0]:bounds[k]=[gap,f]
out=dict(sha256=sha(p),check=sha(Path(__file__)),frames=len(frames),ranges=intervals,increment=.25,tests=tests,
         contacts=touched,edge_samples=bounds,scope='Visual triangle check of two moving returns against one another, corresponding fixed shoulder, both forward plates and front diagonal. Includes 1 and 673. Local edge distances in scene units, sampled only.')
assert sha(p)==info['sha256']
print('Quarter steps',out['frames'],tests,len(touched),touched[:4],bounds)
p.with_name('join-check.json').write_text(json.dumps(out,indent=1)+'\n')
assert not touched
