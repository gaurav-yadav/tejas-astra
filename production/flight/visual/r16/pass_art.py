"""Slide only the two rear light strips and their outlines along the fixed artwork.
Use the installed body, preserve the local stand-off and the original border radius.
"""
import bpy
from mathutils import Vector
import fin_face

PARENT='eea8fb820fa79d84fc7cdd2edece331f8bd15abb0e1d3f7edbe6a8cfd6c800c0'
SCOPE=('Refit the fixed aft light strips towards the closed lower corners of both air brakes. '
       'Broaden the top of the rudder within the same fin outline and reduce the bright gap at its foot. Preserve timing.')
SHIFT=.205
def apply():
    scene=bpy.context.scene
    item=lambda n:scene.objects['SM_TJ_'+n]
    root=scene.objects['TJ • Root']
    body=item('Body')
    root_inv=root.matrix_world.inverted()
    def identity(o):
        mat=root_inv@o.matrix_world
        assert max(abs(float(i==j)-mat[i][j])for i in range(4)for j in range(4))<1.e-5
    identity(body)
    dg=bpy.context.evaluated_depsgraph_get()
    evaluated=body.evaluated_get(dg)
    details={}
    for side,sign in [('L',1),('R',-1)]:
        def surface(x,z):
            yes,p,n,face=evaluated.ray_cast((x,2*sign,z),(0,-sign,0),distance=2)
            assert yes and sign*p.y>.49 and sign*n.y>.58
            return p
        for group,pad in [('AftStrip_',.0034),('AftStripEdge_',.0026)]:
            ob=item(group+side)
            assert ob.parent==root and not ob.animation_data and not ob.constraints
            identity(ob)
            mesh=ob.data
            assert mesh.users==1
            if ob.type=='MESH':
                pts=list(mesh.vertices)
                assert len(pts)==26
            else:
                spline,=mesh.splines
                assert spline.type=='POLY' and spline.use_cyclic_u
                pts=list(spline.points)
                assert len(pts)==42
            prior=[]
            moved=[]
            for p in pts:
                old=Vector(p.co[:3])
                gap=(old.y-surface(old.x,old.z).y)*sign
                prior.append(gap)
                q=surface(old.x+SHIFT,old.z)
                q.y+=sign*pad
                p.co.x=q.x
                p.co.y=q.y
                moved.append(list(p.co[:3]))
            mesh.update() if ob.type=='MESH' else mesh.update_tag()
            details[ob.name]=dict(points=len(pts),original_offset=[min(prior),max(prior)],
                final_offset=pad,centre=[sum(x[i]for x in moved)/len(pts)for i in range(3)])
    bpy.data.texts['MAC • Motion review'].write('\nAFT STRIPS   /   16\n'
        'The two small pale strips stay on the fixed body below the air brakes. '
        'Check frame 1 against 601. Use 349–445 to inspect the wing edges and rudder.\n')
    return dict(shift_in_model_space=SHIFT,fit=details,fin=fin_face.edit())

def validate(old,new):
    result={}
    for area,before in old.items():
        after=new[area]
        if area in ('timeline','lighting','eyes'):
            assert before==after
            continue
        assert before.keys()==after.keys()
        changed=sorted(n for n in after if before[n]!=after[n])
        expect={'shapes':'AftStrip_','curves':'AftStripEdge_'}
        allowed=['SM_TJ_'+expect[area]+s for s in 'LR'] if area in expect else []
        affected=['SM_TJ_Fin'+k+'_'+s for k in ('Boundary','FootBreak','TopBreak')for s in 'LR']
        if area=='shapes':allowed+=affected+['SM_TJ_Fin','SM_TJ_FinRear','SM_TJ_FinInnerEdge']
        if area=='curves':allowed+=['SM_TJ_FinFrontReturn','SM_TJ_FinSillReturn']
        if area=='uvs':allowed+=['SM_TJ_Fin / UV_Fin','SM_TJ_FinRear / UV_Fin']
        if area=='objects':
            assert set(changed)<=set(affected+['SM_TJ_FinRear','FRAME_TJ_FinRear','CTRL_TJ_FinRear'])
            assert {'FRAME_TJ_FinRear','CTRL_TJ_FinRear'}<=set(changed)
        else:assert changed==sorted(allowed),(area,changed)
        result[area]=dict(new=[],changed=changed)
    return result
