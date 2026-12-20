"""Retain the outline and lengthen the exposed top edge of the rudder.
Shift the decorative line, its two short returns and the presentation axis together.
The targets are screen proportions from photographs, never measured part data.
"""
import bpy,bmesh
from mathutils import Vector as V

def edit():
    scene=bpy.context.scene
    obj=lambda n:scene.objects['SM_TJ_'+n]
    root=scene.objects['TJ • Root']
    xf=lambda o:root.matrix_world.inverted()@o.matrix_world
    ctrl=scene.objects['CTRL_TJ_FinRear']
    holder=ctrl.parent
    trim=['Fin'+k+'_'+s for k in ('Boundary','FootBreak','TopBreak')for s in 'LR']
    assert {o.name for o in ctrl.children}=={'SM_TJ_'+k for k in ('FinRear',*trim)}
    assert ctrl.rotation_euler.x==0 and holder.parent==root and not holder.animation_data
    b,t=2.856262,4.169547
    d0,d1=-.166,.255
    def shift(z):
        return d0+(d1-d0)*(z-b)/(t-b)
    def fade(x,z):
        # Rear silhouette stays fixed. The forward boundary takes the full offset.
        a=(z-b)/(t-b)
        rear=-6.1212-.2984*a
        front=-5.3357-.7878*a
        w=min(1.,max(0.,(x-rear)/(front-rear)))
        return min(1.,w*1.09)
    def shift_curve(p):
        return p.x+shift(p.z)*fade(p.x,p.z)
    def topology(ob):
        bm=bmesh.new();bm.from_mesh(ob.data)
        result=dict(vertices=len(bm.verts),edges=len(bm.edges),faces=len(bm.faces),
            boundary=sum(not v.is_manifold for v in bm.edges),
            smallest_face=min(p.calc_area() for p in bm.faces),volume=bm.calc_volume(signed=True))
        bm.free()
        return result
    def mesh(k,fn,paint=False):
        ob=obj(k);me=ob.data;mat=xf(ob);inv=mat.inverted()
        assert not ob.modifiers and me.users==1
        prior=topology(ob)
        changes={}
        for v in me.vertices:
            p=mat@v.co
            dest=fn(v.index,p.copy())
            if (dest-p).length<1e-6:continue
            changes[v.index]=(dest-p,p)
            v.co=inv@dest
        if paint:
            # Integer offsets of the two UV islands and the UVs on cut returns
            # stay as authored. Move only the samples affected by the new outline.
            layer=me.uv_layers['UV_Fin']
            for loop in me.loops:
                if loop.vertex_index not in changes:continue
                du,old=changes[loop.vertex_index]
                q=layer.data[loop.index].uv
                if q.x<0:continue
                q.x+=du.x*(-.25 if old.y>0 else .25)
                assert 0<=q.x<=1
        me.update()
        after=topology(ob)
        assert after['smallest_face']>1e-10 and after['boundary']==prior['boundary']==0,(k,after)
        assert after['volume']*prior['volume']>0
        return {'modified':len(changes),'topology':after}
    report={}
    def fixed(i,p):
        if i>=54:
            p.x=shift_curve(p)
        elif i in (21,24):
            # Keep the surrounding n-gon clear of the longer upper edge.
            # Slide the inboard point along its existing cap contour.
            p.x+=.265
            p.y+=(1 if i==21 else -1)*.01467
        return p
    def mobile(i,p):
        p.x=shift_curve(p)
        return p
    def inside(i,p):
        p.x=shift_curve(p)
        if i in (1,2):p.z=2.8548
        if i in (5,6):p.z=2.8531
        if i in (13,14,17,18,21,22):p.z=4.1709
        return p
    report['Fin']=mesh('Fin',fixed,True)
    report['FinRear']=mesh('FinRear',mobile,True)
    report['FinInnerEdge']=mesh('FinInnerEdge',inside)
    for k in trim:
        ob=obj(k);tr=xf(ob)
        assert len(ob.data.vertices)==32
        offsets=[]
        for start in (0,16):
            pt=sum([tr@v.co for v in ob.data.vertices[start:start+16]],V())/16.
            offsets.append(shift_curve(pt)-pt.x)
        def trim_vertex(i,p):
            end=i//16
            dz=.0042 if 'Foot' in k else -.0038 if 'Top' in k else (.0042 if end==0 else -.0038)
            return p+V((offsets[end],0,dz))
        report[k]=mesh(k,trim_vertex)
    for k in ('FinFrontReturn','FinSillReturn'):
        ob=obj(k)
        for spline in ob.data.splines:
            for p in spline.points:
                p.co.x=shift_curve(p.co.xyz)
        ob.data.update_tag()
    bpy.context.view_layer.update()
    a=V((-5.30+shift(2.832),0,2.832))
    z=V((-6.048+shift(4.116),0,4.116))
    original={child:child.matrix_world.copy()for child in ctrl.children}
    holder.location=(a+z)*.5
    holder.rotation_euler=(z-a).to_track_quat('X','Z').to_euler()
    bpy.context.view_layer.update()
    for child,m in original.items():
        child.matrix_parent_inverse=ctrl.matrix_world.inverted()@m@child.matrix_basis.inverted()
    bpy.context.view_layer.update()
    residual=max(abs(j-k)for obj0,m in original.items()for u,v in zip(m,obj0.matrix_world)for j,k in zip(u,v))
    assert residual<.000005
    return dict(lower=d0,upper=d1,geometry=report,rest_pose_error=residual,
        note='Inclination and edge backing are visual estimates. The original animation keys remain untouched.')
