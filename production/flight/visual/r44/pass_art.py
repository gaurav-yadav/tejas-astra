"""Shape options for the last wing section and the outer edge on 43.
The coordinates are visual choices in the local artwork. No flight data.
Keep the motion clips, scene and textures. Form the lens on the skin.
"""
from pathlib import Path
from math import sin,pi
import bpy,sys,bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
PARENT='3bc99225aca8c888c1e82e6e3385070b3f66d8693509c2358f22176943f3825d'
SCOPE=('Carry the moving edge out to the wingtip, round the fixed forecorner, seat a tapered lens on each side. '
       'Static port and starboard colour estimates, original keyed deflections and whole span retained.')
s=bpy.context.scene
root=s.objects['TJ • Root']
def object_for(k):
    return s.objects['SM_TJ_'+k]
def xf(ob):
    return root.matrix_world.inverted()@ob.matrix_world
def vec(v):
    return [round(x,7)for x in v]
def blend(t):
    t=max(0.,min(1.,t));return t*t*(3-2*t)
def lerp(a,b,t):
    return a+(b-a)*t
def topology(mesh):
    bm=bmesh.new()
    bm.from_mesh(mesh)
    stat=dict(points=len(bm.verts),faces=len(bm.faces),nonmanifold=sum(not e.is_manifold for e in bm.edges),
        min_area=min(f.calc_area()for f in bm.faces),signed_volume=bm.calc_volume(signed=True))
    bm.free()
    return stat
def solid(mesh,before):
    test=topology(mesh)
    assert before['nonmanifold']==test['nonmanifold']and before['points']==test['points']
    assert before['signed_volume']*test['signed_volume']>0 and test['min_area']>1.e-11
    return test
def options():
    return dict(e=(4.260,.131,.0027,4.040,.0034,.0021,True),
                f=(4.238,.147,.0021,4.001,.0025,.0018,True),
                g=(4.234,.172,.0022,3.997,.0022,.0016,True),
                h=(4.225,.157,.0021,3.991,.0026,.0017,True),
                i=(4.225,.161,.0022,4.046,.0023,.00165,True),
                j=(4.235,.165,.0023,4.027,.0022,.00165,True))[sys.argv[-1]]
def seam(y,end):
    return lerp(4.3068,end,(y-3.724)/.376)
def form(suffix,sign,cfg):
    end,roll,edge,rear,curve,trim,refit=cfg
    w=object_for('Wing'+suffix)
    assert w.parent==root and w.data.users==1
    m=w.data
    before=topology(m)
    assert (xf(w).translation).length<1.e-6
    # The first three of the six edited sections end at the dark joint.
    # The last three originally had a thin, fixed triangular extension
    # behind the edge. Fold that portion into a compact, closed return.
    cuts=[(378,3.724,0.),(393,3.98,.054),(408,4.004,.060),(423,4.028,.054),
          (438,4.052,.037),(455,4.076,-.006),(472,4.1,-.081)]
    if roll>.15:
        cuts[4]=(438,4.052,.021 if roll>.16 else .024)
        cuts[5]=(455,4.076,-.041 if roll>.16 else -.032)
    if sys.argv[-1] in ('i','j'):
        # A straighter run from the forward line, with a short round at the very end.
        v=[.010,.000,-.015,-.034,-.065] if rear>4.04 else [.026,.017,.004,-.014,-.057]
        for i,d in enumerate(v,1):cuts[i]=(*cuts[i][:2],d)
    front=[]
    wingtrace={}
    for start,y,delta in cuts:
        full=y>=4.052
        pts=[m.vertices[start+i].co for i in range(17 if full else 15)]
        assert all(abs(p.y-y*sign)<1.e-5 for p in pts)
        assert pts[0].x>pts[1].x>pts[7].x
        if start==378:
            front.append(pts[0].copy())
            continue
        old=-pts[0].x
        # Shorten the forward corner monotonically from the rounded leading line.
        corner=old+(-delta if start!=472 else roll)
        aft=seam(y,end)
        top=7;bottom=10 if full else 8
        # Small raised facet at the back of the fixed shell. Retain
        # the existing joint material and corner normals on neighbouring rows.
        last=aft-.015 if full else aft
        size=(last-corner)/(-pts[top].x-old)
        assert .15<size<1.12,(size,start)
        for i,p in enumerate(pts):
            if i not in (8,9)or not full:p.x=-corner-(-p.x-old)*size
        centre=(pts[top].z+pts[bottom].z)*.5
        sweep=blend((y-3.885)/.215)
        taper=1.-(.63 if roll<.14 else .70)*sweep
        for i,p in enumerate(pts):
            p.z=centre+(p.z-centre)*taper+(.007 if roll>.15 else .012)*sweep
        for i,j in [(6,top),(bottom+1,bottom)]:
            pts[i].x=pts[j].x+.014
        if full:
            for i,a,t in [(8,7,-1),(9,10,1)]:
                pts[i].x=-aft
                pts[i].z=pts[a].z+t*.004
        wingtrace[y]=[pts[top].copy(),pts[bottom].copy()]
        front.append(pts[0].copy())
    m.update()
    summary=dict(wing=solid(m,before),front=[vec(p)for p in front])
    cap=object_for('TipCap'+suffix)
    assert cap.data.users==1 and len(cap.data.splines)==1
    ring=cap.data.splines[0]
    assert ring.type=='POLY'and ring.use_cyclic_u and len(ring.points)==17
    for i,p in enumerate(ring.points):p.co.xyz=m.vertices[472+i].co
    cap.data.bevel_depth=trim
    cap.data.update_tag()
    # Follow the last visible shoulder only. No dark seam through the lens.
    for ix in (1,15):
        line=object_for('LeadingJoint'+str(ix)+suffix)
        assert line.data.users==1
        pts=line.data.splines[0].points
        a,b=[p.co.xyz.copy()for p in pts[-5:-3]]
        assert abs(abs(a.y)-3.724)<1e-5 and abs(abs(b.y)-3.98)<1e-5
        shift=xf(line).inverted()
        target=m.vertices[393+(1 if ix==1 else 13)].co.copy()
        for i,p in enumerate(pts[-4:]):
            y=lerp(3.724,3.893 if ix==1 else 3.885,(i+1)*.25)
            p.co.xyz=shift@(a.lerp(target,(y-3.724)/.256))
            p.radius=1.-i*.126
        line.data.update_tag()
    flap=object_for('OuterEdge'+suffix)
    holder=s.objects['FRAME_TJ_OuterEdge'+suffix]
    ctrl=flap.parent
    assert ctrl.parent==holder and holder.parent==root and abs(ctrl.rotation_euler.x)<1.e-6
    assert len(ctrl.children)==1 and flap.data.users==1
    mat=xf(flap);inv=mat.inverted()
    outer=flap.data
    assert len(outer.vertices)==40
    start=topology(outer)
    v=outer.vertices
    trail=object_for('OuterEdgeReturn'+suffix)
    assert len(trail.data.splines[0].points)==10
    split=[]
    for station,y in enumerate([3.98,4.028,4.076,4.099],6):
        zz=wingtrace[min(wingtrace,key=lambda i:abs(i-y))]
        a,b=zz[0].z,zz[1].z
        depth=seam(y,end)+.012
        back=lerp(4.89,4.846,(y-3.98)/.119)
        zedge=lerp(1.791,1.7855,(y-3.98)/.119)
        face=[(-depth,y*sign,a),(-back,y*sign,zedge+.00125),
              (-back,y*sign,zedge-.00125),(-depth,y*sign,b)]
        for i,p in enumerate(face):v[station*4+i].co=inv@V(p)
        point=V((-depth+.011,sign*y,(a+b)*.5))
        trail.data.splines[0].points[station].co.xyz=xf(trail).inverted()@point
        split.append(vec(point))
    trail.data.update_tag()
    outer.update()
    summary.update(edge=solid(outer,start),return_points=split)
    bpy.context.view_layer.update()
    if refit:
        # Keep the pose and key data, but put this visual rotation line
        # close to the straightened seam instead of inside the moving face.
        rest=flap.matrix_world.copy()
        first=sum([mat@v[i].co for i in (0,3)],V())*.5
        last=sum([mat@v[i].co for i in (36,39)],V())*.5
        axis=(last-first)*sign
        holder.location=(first+last)*.5
        holder.rotation_euler=axis.to_track_quat('X','Z').to_euler()
        bpy.context.view_layer.update()
        flap.matrix_parent_inverse=ctrl.matrix_world.inverted()@rest@flap.matrix_basis.inverted()
        bpy.context.view_layer.update()
        err=max(abs(a-b)for r,t in zip(rest,flap.matrix_world)for a,b in zip(r,t))
        assert err<2.e-6,err
        summary.update(axis=[vec(first),vec(last)],neutral_matrix_drift=err)
    summary['tip']=lamp(w,suffix,sign,front,edge,rear,curve)
    return summary
def lamp(wing,suffix,side,front,edge,rear,curve):
    """A shallow coloured lens returning just around the leading lip.
    Sample the actual evaluated surface. Keep a slim edge below it.
    """
    o=object_for('TipGlass'+suffix)
    assert o.parent==root and len(o.modifiers)==1 and o.modifiers[0].type=='SOLIDIFY'
    assert o.data.users==1 and o.active_material.name=='M_TJ_Break'
    dg=bpy.context.evaluated_depsgraph_get()
    tree=BVHTree.FromObject(wing,dg)
    def section(y):
        a,b=next((a,b)for a,b in zip(front,front[1:])if abs(a.y)<=y<=abs(b.y))
        return a.lerp(b,(y-abs(a.y))/(abs(b.y)-abs(a.y)))
    def hit(x,y,d):
        h=tree.ray_cast(V((x,y,1.8+.55*d)),V((0,0,-d)),1.1)[0]
        assert h is not None,(x,y,d)
        return h
    rows=[3.887,3.898,3.904,3.916,3.929,3.949,3.966,3.98,4.004,4.028,4.052,4.066,4.076,4.081,4.088]
    if rear<4.:rows[-2:]=[4.079,4.084]
    sharp=sys.argv[-1] in ('i','j')
    if sharp:
        rows=[3.897,3.906,3.912,3.92,3.932,3.95,3.967,3.98,4.004,4.028,4.052,4.066,4.076,4.081,4.0855]
    vertices=[];uv=[];faces=[];indices=[]
    for j,y in enumerate(rows):
        t=(y-rows[0])/(rows[-1]-rows[0])
        fp=section(y)
        depth=rear+(.070 if rear>=4. else .079)*t-(.074 if rear>=4. else .052)*(1.-blend(t*9.))
        if sharp:depth=rear+(4.09-rear)*t-.043*(1.-blend(t*10.))
        width=depth+fp.x
        assert width>.043,(t,width)
        below=min(.020,width*.11)
        # A short grey return under the leading lip then the curved red or
        # green top. The bright narrow band is a separate material region.
        samples=[-.03,-.016,-.005,0,.007,.021,.05,.10,.18,.30,.45,.60,.74,.86,.93,1.-.012/width,1.]
        samples[:3]=[-below,-below*.51,-below*.15]
        samples[-2]=1.-min(.014/width,.057)
        path=[fp if u==0 else hit(fp.x-(width*u if u>0 else -u),fp.y,1 if u>0 else -1)for u in samples]
        cols=len(path)
        for i,p in enumerate(path):
            tan=path[min(i+1,cols-1)]-path[max(i-1,0)]
            n=V((tan.z,0,-tan.x)).normalized()
            crown=sin(pi*t)*sin(pi*i/(cols-1))
            q=p+n*(edge+curve*crown)
            vertices.append(q[:])
            uv.append((i/(cols-1),t))
            if i>0 and j>0:
                k=i+j*cols
                f=(k-cols-1,k-1,k,k-cols)
                faces.append(f if side==1 else tuple(reversed(f)))
                indices.append(0 if j in (1,len(rows)-1)or i in (1,cols-1) else 1)
    mesh=bpy.data.meshes.new('TJ • Tip window '+suffix[-1]+' • 44')
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    assert not mesh.validate()
    layer=mesh.uv_layers.new(name='UV_Base')
    for loop in mesh.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
    rim=bpy.data.materials.get('M_TJ_V44_WindowRim')
    if rim is None:
        rim=bpy.data.materials['M_TJ_Line'].copy();rim.name='M_TJ_V44_WindowRim'
        tune(rim,(.47,.513,.523,1),.35,.48,.10)
    glass=o.data.materials[1]
    assert glass.users==1
    glass.name='M_TJ_V44_'+('Green'if side<0 else 'Red')+'Tip'
    tune(glass,(.002,.041,.035,1)if side<0 else (.154,.002,.005,1),(.201 if sharp or rear<4. else .184),.61,.125)
    seal=glass.copy()
    seal.name=glass.name+'Lip'
    tune(seal,(.003,.014,.018,1)if side<0 else (.041,.002,.004,1),.252,.32,.22)
    mesh.materials.append(rim);mesh.materials.append(glass);mesh.materials.append(seal)
    for face,slot in zip(mesh.polygons,indices):
        j,i=divmod(face.index,cols-1)
        face.material_index=2 if slot==1 and (i==cols-3 or j==len(rows)-3 or (j==1 and i>7))else slot
        face.use_smooth=True
    old=o.data
    o.data=mesh
    assert old.users==0
    bpy.data.meshes.remove(old)
    o.modifiers[0].thickness=.0054
    o.modifiers[0].offset=-1.
    return dict(name=o.name,upper=glass.name,trim=rim.name,shape=topology(mesh),
                picks=[vec(V(vertices[i])) for i in (3,cols-1,-1,-cols+3)],dimensions=[cols,len(rows)])
def tune(material,rgb,rough,metal,coat):
    material.diffuse_color=rgb
    p=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in [('Base Color',rgb),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',.117)]:
        assert not p.inputs[k].is_linked
        p.inputs[k].default_value=v
def apply():
    assert bpy.app.background and s['Mac study']=='mac-visual-r43' and s.frame_current==1
    cfg=options()
    return dict(option=sys.argv[-1],parameters=list(cfg),port=form('_L',1,cfg),starboard=form('_R',-1,cfg))
def validate(a,b):
    allow=dict(objects=['CTRL_TJ_OuterEdge','FRAME_TJ_OuterEdge','SM_TJ_OuterEdge'],
               shapes=['SM_TJ_Wing','SM_TJ_OuterEdge','SM_TJ_TipGlass'],
               curves=['SM_TJ_OuterEdgeReturn','SM_TJ_TipCap','SM_TJ_LeadingJoint1','SM_TJ_LeadingJoint15'],
               uvs=['SM_TJ_TipGlass'],slots=['SM_TJ_TipGlass'])
    delta={}
    for k,old in a.items():
        if not isinstance(old,dict):
            assert old==b[k],k
            continue
        assert old.keys()==b[k].keys(),k
        changed=sorted(id for id,v in old.items()if v!=b[k][id])
        authorised={n+'_'+side+(' / UV_Base'if k=='uvs'else '')for n in allow.get(k,[])for side in 'LR'}
        assert set(changed)<=authorised,(k,set(changed)-authorised)
        if k in ('shapes','curves','uvs','slots'):assert set(changed)==authorised,(k,changed)
        delta[k]=dict(new=[],removed=[],changed=changed)
    return delta
