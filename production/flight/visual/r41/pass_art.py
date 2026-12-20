"""Recess the lower ends of the inherited shading curves that cross
the visible divider faces on 39 and 40. Keep the plates and lips fixed.
"""
import bpy
PARENT='06306e32098349202d4f65eb5eb63cae41c462a9629ca2747a3f3673a7b02149'
SCOPE='Seat the two short lower shading curves inside their divider plates. Local visual repair based on the low 39 trace.'
def apply():
    s=bpy.context.scene
    assert bpy.app.background and s['Mac study']=='mac-visual-r40' and s.frame_current==1
    changes={}
    for side,sign in [('L',1),('R',-1)]:
        plate=s.objects['SM_TJ_ShoulderWeb_'+side]
        line=s.objects['SM_TJ_ShoulderShade_'+side]
        assert line.parent==plate.parent==s.objects['TJ • Root'] and line.data.users==1
        assert not line.animation_data and len(plate.data.vertices)==85
        assert all((a-b).length<1.e-6 for a,b in zip(plate.matrix_world,line.matrix_world))
        points=line.data.splines[0].points
        assert len(points)==9
        move=[]
        # Sample the original 41% line on the reshaped web itself.
        # The first control lies on the end, so take a short step up
        # the same strip to keep the tip inside its host.
        def surface(row):
            v=plate.data.vertices
            return v[5*row+1].co.lerp(v[5*row+2].co,.64)
        for j in range(4):
            before=points[j].co.xyz
            p=surface(2*j)
            if j==0:p=p.lerp(surface(1),.18)
            p.y-=sign*.0055
            assert (p-before).length<.035
            points[j].co=(*p,1.)
            move.append(dict(index=j,from_point=list(before),to_point=list(p)))
        changes[line.name]=move
    return dict(curves=changes,limit='Placement relative to the existing model plate. No measured depth claimed.')
def validate(a,b):
    report={}
    for k,v in a.items():
        if k!='curves':assert v==b[k],k
        if not isinstance(v,dict):continue
        assert v.keys()==b[k].keys()
        modified=sorted(n for n in v if v[n]!=b[k][n])
        assert modified==(['SM_TJ_ShoulderShade_L','SM_TJ_ShoulderShade_R'] if k=='curves'else [])
        report[k]=dict(changed=modified,new=[],removed=[])
    return report
