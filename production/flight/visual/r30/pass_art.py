"""Narrow only the two heavy short joins seen at 337. Work on the saved
trim and moving return meshes. Keep pivots, actions, centre gap and the
lengthwise boundaries identical. All dimensions are visual study units."""
import bpy,bmesh
PARENT='22d224871ef3fa65d1ebbcd227c94e40942e0fba4f93b6ded2686ecb90d2a7d8'
SCOPE='Narrow both dark divisions either side of the short stowed nose-gear return. Keep the rest of the aircraft and the existing travel.'
ROOT='SM_TJ_Front'
NEW_LIP=.09925
NEW_FIXED=.10325
CHANGED={ROOT+t+'_'+side for t in ('Return','Shoulder') for side in 'LR'}
def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r29'and s.frame_current==1
    report={}
    for side,sense in [('L',1),('R',-1)]:
        lip,back=[s.objects[ROOT+t+'_'+side]for t in ('Return','Shoulder')]
        assert lip.parent==s.objects['CTRL_TJ_FrontReturn_'+side]
        assert back.parent==s.objects['TJ • Root']
        assert all(len(o.data.vertices)==690 and o.data.users==1 for o in (lip,back))
        a,b=[o.data.vertices for o in (lip,back)]
        checks=[]
        for sheet in (0,345):
            for j in range(23):
                i=sheet+j
                o=i+14*23
                left=a[o].co.copy();right=b[i].co.copy()
                assert abs(left.x-right.x)<1.e-6 and abs(left.y*sense-.095)<1.e-6 and abs(right.y*sense-.107)<1.e-6
                for points,target,edge,direction in [(a,NEW_LIP,o,-1),(b,NEW_FIXED,i,1)]:
                    # Move the edge and two neighbouring loops. Carry the
                    # height along the section between the two old edges.
                    dest=left.lerp(right,(target-.095)/.012)
                    offset=dest-points[edge].co
                    for k,gain in enumerate([1.,.63,.27]):
                        v=points[edge+k*23*direction]
                        v.co+=gain*offset
                checks.append(sense*(b[i].co.y-a[o].co.y))
        assert max(abs(g-(NEW_FIXED-NEW_LIP))for g in checks)<1.e-6
        for ob in (lip,back):
            mesh=ob.data
            mesh.update()
            bm=bmesh.new();bm.from_mesh(mesh)
            assert all(e.is_manifold for e in bm.edges)
            assert min(f.calc_area()for f in bm.faces)>1.e-8
            bm.free()
        report[side]=[min(checks),max(checks)]
    bpy.context.view_layer.update()
    return dict(stowed_panel_interval=report,prior=.012,limit='Provisional visible line weight in the artwork. No measured gap or hidden construction is asserted.')
def validate(a,b):
    delta={}
    for k,v in a.items():
        if not isinstance(v,dict):
            assert v==b[k],k
            continue
        assert v.keys()==b[k].keys()
        changed=sorted(j for j in v if v[j]!=b[k][j])
        assert set(changed)==(CHANGED if k=='shapes'else set()),(k,changed)
        delta[k]=dict(changed=changed,new=[],removed=[])
    return delta
