"""Blend the outer returns of the existing hood. All control points, eye and
display positions stay fixed. Do not move the pilot-facing panel or its keys.
"""
import bpy, math, hashlib, array

PARENT='02a9001c1c1f2449d5043f4be6fda3cc4684b17de45719a0c54ec09faddf5ac6'
SCOPE='Softer light across the two glare-shield shoulders, on the original hood. The screens, brow opening, canopy travel, eye and all actions stay in place.'
NAMES=['SM_TJ_'+p for p in ('In_Shade','Brow')]
def digest(mesh,key='co'):
    data=array.array('f',[0.])*(len(mesh.vertices)*3)
    mesh.vertices.foreach_get(key,data)
    return hashlib.sha256(data.tobytes()).hexdigest()
def eval_shape(ob):
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    return dict(vertices=len(mesh.vertices),points=digest(mesh),polygons=len(mesh.polygons),
                smooth=sum(p.use_smooth for p in mesh.polygons))
def apply():
    edits={}
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r23'
    for name in NAMES:
        ob=s.objects[name]
        me=ob.data
        assert me.users==1 and not me.has_custom_normals and not any(f.use_smooth for f in me.polygons)
        bev,norm=ob.modifiers
        assert bev.type=='BEVEL' and bev.segments==2 and bev.harden_normals and norm.type=='WEIGHTED_NORMAL'
        original=eval_shape(ob)
        pts=digest(me)
        # The lip has distinct front and back faces. Smooth shallow angle
        # changes along its section. Keep the steep returns crisp.
        faces={e.index:[]for e in me.edges}
        for p in me.polygons:
            for i in p.loop_indices:faces[me.loops[i].edge_index].append(p)
        sharp=[]
        for e in me.edges:
            a,b=faces[e.index]
            assert not e.use_edge_sharp
            if a.normal.dot(b.normal)<math.cos(math.radians(43)):
                sharp.append(e.index)
        for p in me.polygons:p.use_smooth=True
        for j in sharp:me.edges[j].use_edge_sharp=True
        bevel_before=(bev.width,bev.segments,bev.angle_limit)
        if name=='SM_TJ_Brow':
            bev.width=.016
            bev.angle_limit=.33
            bev.segments=5
        me.update()
        bpy.context.view_layer.update()
        after=eval_shape(ob)
        assert pts==digest(me) and (original['points']!=after['points'])==(name=='SM_TJ_Brow')
        edits[name]=dict(base=pts,before=original,after=after,original_bevel=bevel_before,bevel=[bev.width,bev.segments,bev.angle_limit],sharp=len(sharp),angle=43)
    return edits
def validate(a,b):
    result={}
    for k,old in a.items():
        if k!='shapes':assert old==b[k],k
        if not isinstance(old,dict):continue
        assert old.keys()==b[k].keys()
        changed=sorted(n for n in old if old[n]!=b[k][n])
        assert changed==(sorted(NAMES)if k=='shapes'else []),(k,changed)
        result[k]=dict(changed=changed,new=[],removed=[])
    return result
