"""Read the actual base sheet and the live artwork projections, separately.
Check texel centres, including stacked faces. Shared mesh edges count once.
This is a sampling test. It does not guarantee gutters or subtexel clearance.
"""
from pathlib import Path
from collections import Counter
import hashlib, json, bpy
import numpy as np

src=Path(bpy.data.filepath)
root=Path.cwd()
code=src.stem[-2:]
assert bpy.app.background and src.name=='Tejas-Mk1-visual-r'+code+'.blend' and code.isdigit() and int(code)>=3
assert src.parent==root/('production/evidence/mac-visual-r'+code) or src.parent.parent==root/('.research/mac-visual-r'+code+'/work')
digest=hashlib.sha256(src.read_bytes()).hexdigest()
assert digest==json.loads((src.parent/'study.json').read_text())['sha256']
assert bpy.context.scene.frame_current==1


def samples(t,w,h):
    """Half-open boundary rule, positive area for counterclockwise triangles."""
    lo,hi=np.maximum(np.ceil(t.min(axis=0)-.5).astype(int),0), np.minimum(np.floor(t.max(axis=0)-.5).astype(int)+1,(w,h))
    if np.any(lo>=hi):
        return
    x,y=np.arange(lo[0],hi[0])[None,:]+.5,np.arange(lo[1],hi[1])[:,None]+.5
    mask=np.ones((y.size,x.size),dtype=bool)
    for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
        dx,dy=b-a
        positive = dy>0 or (dy==0 and dx<0)
        origin=a if positive else b
        edge=dx*(y-origin[1])-dy*(x-origin[0])
        mask &= (edge>=0 if positive else edge>0)
    return np.s_[lo[1]:hi[1],lo[0]:hi[0]],mask


def sanity():
    # A split square, once, then duplicated, including centres on its diagonal.
    sample=np.zeros((8,8),np.int16)
    for i in (1,2):
        for t in [[(0,0),(8,0),(8,8)],[(8,8),(0,8),(0,0)]]:
            box,mask=samples(np.array(t),8,8)
            sample[box]+=mask
        assert (sample==i).all()
sanity()


def stats(o, tris, coords):
    """Area-weighted geometric mean density and principal stretch in artist units."""
    xy=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
    face=xy[np.array([t.vertices[:] for t in tris])]
    a,b=face[:,1]-face[:,0],face[:,2]-face[:,0]
    u,v=coords[:,1]-coords[:,0],coords[:,2]-coords[:,0]
    length=np.linalg.norm(a,axis=1)
    area2=np.linalg.norm(np.cross(a,b),axis=1)
    paint2=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    painted=(np.abs(paint2)>1.e-8) & (area2>1.e-12)
    box=np.all(coords>=0,axis=(1,2))
    take=painted & box
    if not np.any(take):
        return {'triangles':len(tris),'eligible':0},paint2
    a,b,u,v,length,ar=(q[take] for q in [a,b,u,v,length,area2])
    du=u/length[:,None]
    dv=(v-du*(np.sum(a*b,axis=1)/length)[:,None])*(length/ar)[:,None]
    sv=np.linalg.svd(np.stack([du,dv],axis=2),compute_uv=False)
    density=np.sqrt(abs(paint2[take])/ar)
    ratio=sv[:,0]/sv[:,1]
    def percentiles(x):
        order=x.argsort()
        cumul=np.cumsum(ar[order])
        ids=np.searchsorted(cumul,np.array([.1,.5,.9])*cumul[-1])
        return [round(float(v),2) for v in x[order[ids]]]
    return dict(triangles=len(tris),eligible=int(take.sum()),
                outside_or_parked=int((~box).sum()),zero_mapping=int((~painted & box).sum()),
                area_weighted_density_p10_50_90=percentiles(density),
                area_weighted_stretch_p10_50_90=percentiles(ratio),
                area_over_2x_stretch_pct=round(100.*float(ar[ratio>2].sum()/ar.sum()),2)), paint2


def inspect(key, *, evaluated=False, diagnostic=False):
    base=key=='Base'
    layer='UV_'+key
    sheen=key.endswith(' sheen')
    layer=layer.removesuffix(' sheen')
    image=None if base else bpy.data.images['TJ • '+key+('' if sheen else ' • LA-5097')]
    w,h=(4096,4096) if base else tuple(image.size)
    objects=sorted([o for o in bpy.context.scene.objects if o.type=='MESH' and layer in o.data.uv_layers
                    and (not base or o.get('Base sheet')=='Airframe')],key=lambda o:o.name)
    assert objects
    if evaluated:
        dg=bpy.context.evaluated_depsgraph_get()
        objects=[o.evaluated_get(dg) for o in objects]
    hits=np.zeros((h,w),np.uint16)
    first=np.zeros((h,w),np.int32)
    pairs=Counter()
    examples={}
    rows={}
    faces=[None]
    for o in objects:
        m=o.data
        m.calc_loop_triangles()
        uv=m.uv_layers[layer]
        coords=np.empty((len(m.loops),2),np.float32)
        uv.data.foreach_get('uv',coords.ravel())
        assert np.isfinite(coords).all()
        short=o.name[6:]
        tris=m.loop_triangles
        faces_uv=coords[np.asarray([t.loops[:] for t in tris])].astype(np.float64)*[w,h]
        rec,areas=stats(o,tris,faces_uv)
        rec['range']=[coords.min(axis=0).tolist(),coords.max(axis=0).tolist()]
        rows[short]=rec
        # Some face projections are intentionally collapsed at (-1,-1).
        for tri,t,area in zip(tris,faces_uv,areas):
            if abs(area)<1.e-8:continue
            test=samples(t if area>0 else t[::-1],w,h)
            if test is None:continue
            window,mask=test
            counts=hits[window]
            owners=first[window]
            conflicts=mask & (counts>0)
            if np.any(conflicts):
                ids,ns=np.unique(owners[conflicts],return_counts=True)
                for k,num in zip(ids,ns):
                    other,face=faces[k]
                    pair=' + '.join(sorted((other,short)))
                    pairs[pair]+=int(num)
                    examples.setdefault(pair,[[other,face],[short,int(tri.polygon_index)]])
            faces.append((short,int(tri.polygon_index)))
            owners[mask & (counts==0)]=len(faces)-1
            counts+=mask
    overlap=hits>1
    report=dict(probe_size=[w,h],texels_covered=int(np.count_nonzero(hits)),
                covered_multiple_times=int(overlap.sum()),maximum_coverage=int(hits.max()),
                collisions_by_pair=dict(pairs.most_common()),example_polygons=examples,objects=rows)
    if not base:
        rgba=np.empty(w*h*4,np.float32)
        image.pixels.foreach_get(rgba)
        pixels=rgba.reshape(h,w,4)
        if sheen:
            data=pixels[:,:,0]
            if key!='Wings sheen':assert np.allclose(data[:h//2,::-1],data[h//2:,:])
            else:assert not np.allclose(data[:h//2,:],data[h//2:,:])
            assert np.allclose(data[:,0],128./255.) and np.allclose(data[:,-1],128./255.)
            ink=np.abs(data-128./255.)>.002
            report['offset_min_max']=[round(float((val-128./255.)*.25),4) for val in (data.min(),data.max())]
            report['changed_samples_by_first_owner']=dict(Counter(faces[v][0] for v in first[ink & (hits>0)]))
            report['changed_samples_outside_any_face']=int(np.count_nonzero(ink & (hits==0)))
            report['shared_examples']=[{'x':int(x),'y':int(y),'first':faces[first[y,x]]} for y,x in np.argwhere(ink & overlap)[:4]]
        else:ink=pixels[:,:,3]>.01
        report.update(ink_texels_sampled=int(np.count_nonzero((hits>0)&ink)),
                      ink_texels_shared=int(np.count_nonzero(overlap&ink)))
    print(key,len(rows),report['texels_covered'],report['covered_multiple_times'],report.get('ink_texels_shared'),pairs.most_common(4),flush=True)
    if diagnostic:
        assert not base
        return report,hits,ink
    return report

if __name__=='__main__':
    # Original colour artwork stays packed. Data sheets can be shared between both wings,
    # tyre faces and repeated petal trims. Classify those differently from type.
    data=dict(revision=src.name,sha256=digest,script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        method='Raw authoring triangles at frame 1, pixel centres with half-open edges. Independent of render sampling. Parent artwork, local satin and base projection are tested separately. Excluded tanks and interpolation beyond texel centres are outside this test.',
        scale='Geometric mean px per model metre weighted by area. Noncollapsed triangles in the positive quadrant. Ratios describe the artist model only.',
        sheets={k:inspect(k) for k in ['Base','Fuselage','Cheeks','Deck','Wings','Fin','Covers','Metal','Wheels','Fuselage sheen','Cheeks sheen','Wings sheen','Fin sheen']})
    assert hashlib.sha256(src.read_bytes()).hexdigest()==digest
    with (src.parent/'uv.json').open('x') as f:
        json.dump(data,f,indent=2,ensure_ascii=False)
        f.write('\n')
