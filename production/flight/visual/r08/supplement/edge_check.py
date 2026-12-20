"""Discrete checks at the fixed and moving fin seam on one already saved visual study.
No Blender writes. Records evaluated mesh intersections and vertex clearances.
Blender -- 08 writes beside the independent profiles. -- 09 goes beside the
trial or selected study. -- 10 is a clean reopen record at handover.
"""
from pathlib import Path
import bpy,sys,hashlib,json,itertools,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
assert bpy.app.background
code,=sys.argv[sys.argv.index('--')+1:]
assert code in ['08','09','10']
src=Path(bpy.data.filepath); ev=Path.cwd()/'production/evidence'
meta=json.loads((src.parent/'study.json').read_text())
dest=ev/'mac-visual-r08/near' if code=='08'else ev/'mac-visual-r10' if code=='10'else src.parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(src)==meta['sha256']
if code!='09':
    study=json.loads((dest.parent/'study.json' if code=='08'else dest/'study.json').read_text())
    assert study['sha256']==meta['sha256']
scene=bpy.context.scene
assert scene.frame_current==1
root=scene.objects['TJ • Root']
ctrl=scene.objects['CTRL_TJ_FinRear']
fixed=['Fin','FinBase','FinSillReturn','FinFrontReturn','CrownCapSeam','CapStrip_L','CapStrip_R','FinGlint_L','FinGlint_R','FinStrip_L','FinStrip_R']
mobile=sorted(o.name[6:] for o in ctrl.children)
assert len(mobile)==7
def obj(k):return scene.objects['SM_TJ_'+k]
def evaluate(k):
    o=obj(k).evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.to_mesh()
    xf=root.matrix_world.inverted()@o.matrix_world
    m.calc_loop_triangles()
    pts=[xf@v.co for v in m.vertices]
    faces=[tuple(t.vertices)for t in m.loop_triangles]
    o.to_mesh_clear()
    return pts,BVHTree.FromPolygons(pts,faces,all_triangles=True)
def snap(k):
    p,t=evaluate(k)
    return [[round(min(x),7),round(max(x),7)]for x in zip(*p)]
def skin(k,t):
    points,_=evaluate(k);sg=1 if k.endswith('_L')else -1
    def offset(p):
        hit=t.ray_cast((p.x,sg*1.92,p.z),(0,-sg,0),1.92)[0]
        return round((p.y-hit.y)*sg,6) if hit else None
    values=[offset(p)for p in points]
    # A vertex alone can miss a corner penetrating a non-planar face.
    xf=root.matrix_world.inverted()@obj(k).matrix_world
    m=obj(k).data
    m.calc_loop_triangles()
    def grid():
        for f in m.loop_triangles:
            a,b,c=[xf@m.vertices[i].co for i in f.vertices]
            for i in range(7):
                for j in range(7-i):yield offset(a+(b-a)*(i/6.)+(c-a)*(j/6.))
    def stats(v):
        u=[x for x in v if x is not None]
        return [len(v),len(u),min(u)if u else None,max(u)if u else None]
    return dict(vertices=stats(values),samples=stats(list(grid())))
fixed_mesh={k:evaluate(k)for k in fixed}
skin_tree=evaluate('Body')[1]
decal={}
for end in ['L','R']:
    for k in ['StripSeat_','ForwardStrip_','FinStrip_']:
        name=k+end
        decal[name]=dict(**skin(name,fixed_mesh['Fin'][1]if k=='FinStrip_'else skin_tree),bounds=snap(name))
touch={}
for k in ['FinGlint_L','FinGlint_R','CapStrip_L','CapStrip_R']:
    touch[k]=len(fixed_mesh[k][1].overlap(fixed_mesh['Fin'][1]))
frame_data={}
closest={}
tested=0
for ix in range(349*4,445*4+1):
    scene.frame_set(ix//4,subframe=(ix%4)*.25)
    moving={k:evaluate(k)for k in mobile}
    contacts={}
    for a,(pts,ta)in moving.items():
        for b,(p,tb)in fixed_mesh.items():
            tested+=1
            n=len(ta.overlap(tb))
            if n:contacts[a+' / '+b]=n
            if b in ['Fin','FinBase','FinSillReturn','FinFrontReturn']:
                gap=min(tb.find_nearest(v)[3] for v in pts)
                row=a+' / '+b
                if row not in closest or closest[row][0]>gap:closest[row]=[gap,ix*.25]
    if contacts or ix%16==0 or ix%4==0 and (ix//4)in [349,373,397,421,445]:
        frame_data[str(ix*.25)]=dict(turn=round(math.degrees(ctrl.rotation_euler.x),4),intersections=contacts)
scene.frame_set(1)
hits={f:d['intersections']for f,d in frame_data.items()if d['intersections']}
report=dict(file=src.name,sha256=sha(src),script=sha(Path(__file__)),fin=snap('Fin'),panel=snap('FinRear'),fixed=fixed,moving=mobile,
    camera=scene.camera.name,checks=tested,poses=385,range=[349,445,.25],recorded=frame_data,
    frames_with_contacts=len(hits),nearest_vertex_estimates={k:[round(v[0],7),v[1]]for k,v in closest.items()},
    accents_contact_triangle_pairs=touch,strip_skin_offset=decal,
    note='Checks evaluated triangles in the local artwork, fixed against moving only. Records every fourth frame, the five key poses and any detected intersections. Distances sample moving vertices only. Strip arrays give sample count, valid count and minimum and maximum offsets along the local transverse axis. The cap and lens intentionally seat into the upper outline. None of these checks guarantee continuous clearance or physical behaviour.')
assert report['sha256']==meta['sha256']
with (dest/'edge-check.json').open('x') as f:json.dump(report,f,indent=1)
print('RESULT',len(hits),tested,touch,'closest',sorted(closest.items(),key=lambda row:row[1][0])[:3])
print('SKIN',{k:v['samples'] for k,v in decal.items()})
