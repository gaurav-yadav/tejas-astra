"""Reopen an exterior save and inspect the tail silhouette, attachments and moving edges.
Frame convention follows r08/supplement/edge_check.py. No scene saves.
"""
from pathlib import Path
import hashlib,json
import bpy
from mathutils.bvhtree import BVHTree

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def surface(part):
    obj=bpy.context.scene.objects['SM_TJ_'+part]
    view=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=view.to_mesh()
    xf=root.matrix_world.inverted() @ view.matrix_world
    mesh.calc_loop_triangles()
    points=[xf @ v.co for v in mesh.vertices]
    tris=[tuple(t.vertices) for t in mesh.loop_triangles]
    view.to_mesh_clear()
    return points,BVHTree.FromPolygons(points,tris,all_triangles=True)


def sample():
    names=['Fin','FinBase','FinInnerEdge','FinFrontReturn','FinSillReturn','FinCap',
           'CrownCapSeam',*[part+'_'+side for part in ('FinGlint','FinStrip','CapStrip') for side in 'LR']]
    extras=sorted(o.name[6:] for o in scene.objects if o.name.startswith('SM_TJ_V11_') and o.parent==root)
    locks={k:surface(k) for k in names+extras}
    ctrl=scene.objects['CTRL_TJ_FinRear']
    mobile=sorted(o.name[6:] for o in ctrl.children_recursive if o.type in {'MESH','CURVE'})
    rims=['V11_RudderLip_'+side for side in 'LR'] if 'V11_RudderLip_L' in mobile else []
    assert len(mobile)==7+len(rims)
    touches={label:len(surface(label)[1].overlap(surface('FinRear')[1])) for label in rims}
    pairs={}
    for key in [k for k in names if k.startswith(('FinGlint','CapStrip','FinCap'))]+extras:
        pairs[key]={}
        for other,(pts,tree) in locks.items():
            if key==other:continue
            hits=len(tree.overlap(locks[key][1]))
            if hits:pairs[key][other]=hits
    seats={}
    for k in ('FinStrip_L','FinStrip_R'):
        pts=locks[k][0]
        d=[locks['Fin'][1].find_nearest(v)[3] for v in pts]
        seats[k]=[len(d),min(d),max(d)]
    apex=max(p.z for pts,_ in locks.values() for p in pts)
    held={k:surface(k)[0] for k in mobile}
    clashes={}
    count=0
    closest={}
    for ix in range(4*349,4*445+1):
        scene.frame_set(ix//4,subframe=ix%4*.25)
        for k in mobile:
            pts,mover=surface(k)
            for other,(fixed,tree) in locks.items():
                count+=1
                n=len(mover.overlap(tree))
                if n:clashes.setdefault(str(ix*.25),{})[k+'/'+other]=n
                if ix%4 or other not in ('Fin','FinInnerEdge','FinBase'):continue
                gap=min(tree.find_nearest(p)[3] for p in pts)
                pair=k+'/'+other
                if gap<closest.get(pair,[1e4])[0]:closest[pair]=[gap,ix*.25]
    scene.frame_set(1)
    drift=max((p-q).length for k in mobile for p,q in zip(held[k],surface(k)[0],strict=True))
    print('FIN',round(apex,6),'frames with overlaps',len(clashes),'return error',drift)
    print('CLOSEST',sorted(closest.items(),key=lambda row:row[1][0])[:4])
    print('FIXED',pairs,'STRIPS',seats)
    if clashes:print('CONTACTS',list(clashes.items())[:2])
    return dict(sha256=sha(file),source=sha(Path(__file__)),poses=385,span=[349,445,.25],
                checks=count,apex=apex,contacts=clashes,nearby_vertices=closest,strip_vertices=seats,
                fixed_touch=pairs,moving_touch=touches,moving=mobile,return_drift=drift,
                note='Triangle overlaps against named fixed parts at quarter frames. Proximity estimates use moving vertices on whole frames.')


file=Path(bpy.data.filepath)
scene=bpy.context.scene
root=scene.objects['TJ • Root']
assert bpy.app.background and scene.frame_current==1
assert file.parent.resolve()==Path.cwd()/'.research/mk1-exterior/models'
assert sha(file)==json.loads(file.with_suffix('.json').read_text())['sha256']
dest=file.parent.parent/'tests'/(file.stem+'-fin.json')
with dest.open('x') as log:
    json.dump(sample(),log,indent=1)
    log.write('\n')
