"""Add three base UV sheets on disposable copies. All r02 UVs stay in place.
Shares the P5 base projection method. Linked artwork is unwrapped only once.
"""
def extend_uv():
    inv=root.matrix_world.inverted()
    active=bpy.context.view_layer.objects.active
    selected=list(bpy.context.selected_objects)
    seen=set();meshes=[]
    for o in sorted(sc.objects,key=lambda o:o.name):
        if o.type!='MESH' or o.name in existing:continue
        assert o.get('Artwork')==rev and o.get('Base sheet') in ('Cabin','Tank','Accents')
        if o.data.as_pointer() in seen:continue
        assert not o.data.uv_layers
        seen.add(o.data.as_pointer());meshes.append(o)
    records={};stats={}
    for tag in ('Accents','Cabin','Tank'):
        obs=[o for o in meshes if o['Base sheet']==tag]
        assert obs
        vs=[];fs=[];offsets={}
        for o in obs:
            A=inv@o.matrix_world
            offsets[o.name]=(len(fs),len(vs))
            fs.extend(tuple(len(vs)+j for j in p.vertices) for p in o.data.polygons)
            vs.extend(A@v.co for v in o.data.vertices)
        m=bpy.data.meshes.new('Temporary unwrap of '+tag)
        m.from_pydata(vs,[],fs);m.update()
        assert len(fs)==len(m.polygons)
        ghost=bpy.data.objects.new(tag,m)
        sc.collection.objects.link(ghost)
        bpy.ops.object.select_all(action='DESELECT')
        ghost.select_set(True)
        bpy.context.view_layer.objects.active=ghost
        m.uv_layers.new(name='Base')
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(53 if tag!='Tank' else 69),island_margin=.0019 if tag!='Tank' else .0025,area_weight=.17,margin_method='SCALED',correct_aspect=False,scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        uv=m.uv_layers.active
        uvco=np.empty((len(m.loops),2),np.float32)
        uv.data.foreach_get('uv',uvco.ravel())
        lo=uvco.min(axis=0);hi=uvco.max(axis=0)
        assert np.all(np.isfinite(uvco)) and max(hi-lo)>0
        uvco[:]=(uvco-lo)*(.961/max(hi-lo))+.004
        def area(a):
            b=np.roll(a,-1,axis=0)
            return abs((a[:,0]*b[:,1]-b[:,0]*a[:,1]).sum())*.5
        # Reserve a separate edge strip for empty projections from near-edge-on faces.
        repairs=[];rawzero=[];cov=0;islands=0
        for i,p in enumerate(m.polygons):
            a=uvco[p.loop_start:p.loop_start+p.loop_total].astype('float64')
            if area(a)<1e-12:
                repairs.append(i)
                pts=np.array([vs[j][:] for j in p.vertices],dtype=float)
                if p.area<=1e-11:rawzero.append(i)
                pts-=pts.mean(axis=0)
                rows=np.linalg.svd(pts,full_matrices=False)[2][:2]
                uvf=pts@rows.T
                if area(uvf)<1.e-13:
                    ang=np.arange(len(pts))*math.tau/len(pts)
                    uvf=np.column_stack([np.cos(ang),np.sin(ang)])
                uvf=(uvf-uvf.min(axis=0))/max(np.ptp(uvf,axis=0))
                u=(len(repairs)-1)%200
                v=(len(repairs)-1)//200
                assert v<5
                a=uvf*.0038+[u*.00496+.002,.969+v*.0056]
                uvco[p.loop_start:p.loop_start+p.loop_total]=a
            cov+=area(a)
        for o in obs:
            nf,nv=offsets[o.name]
            rec=np.zeros((len(o.data.loops),2),dtype=np.float32)
            for j,p in enumerate(o.data.polygons):
                other=m.polygons[nf+j]
                assert len(other.vertices)==len(p.vertices) and sorted(other.vertices)==sorted(nv+k for k in p.vertices)
                lookup={m.loops[k].vertex_index-nv:uvco[k]for k in other.loop_indices}
                for k in p.loop_indices:rec[k]=lookup[o.data.loops[k].vertex_index]
            records[o.name]=rec
        stats[tag]=dict(names=[o.name for o in obs],faces=len(fs),area_fraction_sum=round(float(cov),5),edge_on_reprojections=len(repairs),source_zero_area=len(rawzero))
        print(tag,len(obs),len(fs),round(cov,4),len(repairs),len(rawzero),flush=True)
        bpy.data.objects.remove(ghost,do_unlink=True);bpy.data.meshes.remove(m)
    assert len(records)==len(meshes)
    for o in meshes:
        uv=o.data.uv_layers.new(name='UV_Base')
        uv.data.foreach_set('uv',records[o.name].ravel())
        o.data.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in selected:o.select_set(True)
    bpy.context.view_layer.objects.active=active
    update()
    return stats
sheets=extend_uv()
