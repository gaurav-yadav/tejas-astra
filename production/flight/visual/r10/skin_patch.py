"""Lift a patch from the actual 09 surfaces. Quad rings follow the same contours.
All parameters are artistic choices in the local mesh. No geometry is measured from a photograph.
"""
import bpy,bmesh
from mathutils import Vector as V
from math import hypot
from bisect import bisect_right

RINGS=(-5.032,-4.85,-4.48,-4.11)
LAYERS=('UV_Base','UV_Fuselage','UV_Deck')
OPEN_X=(-5.014,-4.261)
OPEN_T=(.044,4.946)
DEPTH=.108
# Two small cut-ins at the forward edge. The visible rectangles in M, P21
# and V09 guide their sizes. A shallow return gives the raised silhouette.
SLOTS={1:(-4.137,.938),2:(-4.137,2.218),3:(-4.166,2.757),4:(-4.166,4.)}

def key(p):return tuple(round(z,6) for z in p)
def perimeter(nx,ny):
    return ([(i,0)for i in range(nx-1)] + [(nx-1,j)for j in range(ny-1)] +
        [(i,ny-1)for i in range(nx-1,0,-1)] + [(0,j)for j in range(ny-1,0,-1)])
def between(values,x):
    j=min(len(values)-2,max(0,bisect_right(values,x)-1))
    return j,(x-values[j])/(values[j+1]-values[j])
def register(me):
    # Store the source shading at the outside of the cut. The new edge return
    # must not pull the smooth exterior highlights into the opening.
    normals={}
    for f in me.polygons:
        if not -5.6<f.center.x<-3.6:continue
        for li in f.loop_indices:
            v=me.vertices[me.loops[li].vertex_index]
            if v.co.z>1.99:normals[key(v.co)]=me.corner_normals[li].vector.copy()
    return normals

class Patch:
    def __init__(self,mesh,sg):
        self.sg=sg
        self.side='L'if sg==1 else 'R'
        assert list(mesh.uv_layers.keys())==list(LAYERS)
        self.indices={}
        for i,x in enumerate(RINGS):
            ring=[v for v in mesh.vertices if abs(v.co.x-x)<1e-5 and v.co.y*sg>.255 and 2.16<v.co.z<2.539]
            ring.sort(key=lambda v:v.co.z)
            assert len(ring)==6,(x,len(ring),[v.co[:]for v in ring])
            for j,v in enumerate(ring):self.indices[i,j]=v.index
        lookup=set(self.indices.values())
        self.outer={};self.original=set();self.base={}
        row={index:j for (i,j),index in self.indices.items()}
        for f in mesh.polygons:
            if not set(f.vertices)<=lookup:continue
            assert f.use_smooth and f.material_index==0 and len(f.vertices)==4
            self.original.add(f.index)
            upper=min(row[ix]for ix in f.vertices)>=4
            for li in f.loop_indices:
                i=mesh.loops[li].vertex_index
                sample=(mesh.vertices[i].co.copy(),mesh.corner_normals[li].vector.copy(),*[mesh.uv_layers[n].data[li].uv.copy()for n in LAYERS])
                if i in self.outer:assert all((a-b).length<.00001 for k,(a,b)in enumerate(zip(sample,self.outer[i]))if k!=2),i
                self.base[i,upper]=sample[2]
                self.outer[i]=sample
        assert len(self.original)==15 and len(self.outer)==24
    def sample(self,x,t,d=0.,upper=None):
        # Bilinear interpolation on the original 3 by 5 quads. Keep the tiny
        # longitudinal change of section rather than extruding a flat door.
        i,u=between(RINGS,x);j,v=between(range(6),t)
        # A pre-existing UV_Base island break crosses the fourth ring.
        high=j>=4 if upper is None or abs(t-4.)>1.e-6 else upper
        if abs(t-4.)<=1.e-6 and not high:j,v=3,1.
        def value(i,j):
            idx=self.indices[i,j]
            p,n,unused,*maps=self.outer[idx]
            return p,n,self.base[idx,high],*maps
        a,b,c,e=value(i,j),value(i+1,j),value(i,j+1),value(i+1,j+1)
        p,n,*uv=[q.lerp(r,u).lerp(s.lerp(z,u),v)for q,r,s,z in zip(a,b,c,e)]
        n.normalize()
        if d:p-=n*d
        return p,n,uv
    def local(self,x,t,d=0.):return self.sample(x,t,d)[0]
    def carve(self,bm,normalmap):
        # Remove the actual 15 faces. The entire exterior outside those faces
        # and its original split layout stay connected to the well.
        uv=[bm.loops.layers.uv.get(k) for k in LAYERS]
        indices=perimeter(4,6)
        ring=[self.bv[i]for i in indices]
        bmesh.ops.delete(bm,geom=self.bf,context='FACES')
        assert all(v.is_valid for v in ring)
        gx=(OPEN_X[0],RINGS[1],RINGS[2],OPEN_X[1])
        gt=(OPEN_T[0],1.,2.,3.,4.,OPEN_T[1])
        lookup={self.bv[i]:(RINGS[i[0]],i[1]) for i in indices}
        rev=self.sg==1
        # In increasing X and transverse parameter the normal points inboard on port.
        def make(verts,slot=0,smooth=True):
            f=bm.faces.new(list(reversed(verts))if rev else verts)
            f.smooth=smooth;f.material_index=slot
            upper=sum(lookup[v][1] for v in verts)/len(verts)>4.
            for l in f.loops:
                coords=self.sample(*lookup[l.vert],upper=upper)[2]
                for layer,coord in zip(uv,coords):l[layer].uv=coord
            return f
        def point(i,j,d,inside):
            x,t=gx[min(i,3)],gt[j]
            if i>=3 and j in SLOTS:
                if i==4:x=SLOTS[j][0]
                t=SLOTS[j][1]
            if inside:
                x+=inside*(1 if i==0 else -1 if i>=3 else 0)
                t+=inside*10*(1 if j==0 else -1 if j==5 else 0)
            p,n,maps=self.sample(x,t,d)
            v=bm.verts.new(p)
            lookup[v]=(x,t)
            if not d:normalmap[key(p)]=n
            return v
        # The old shell has no vertices between its last two rings.
        # Resolve the U turns on the new ring, without T joins or global cuts.
        boundary=[]
        for a,b in zip(indices,indices[1:]+indices[:1]):
            boundary.append(a)
            if a[0]==b[0]==3 and a[1] in (1,3):
                boundary.extend([(4,a[1]),(4,b[1])])
        for d,inset,slot in [(0.,0.,0),(.003,.0017,1),(.024,.002,2),(DEPTH,.014,3)]:
            new={ij:point(*ij,d,inset)for ij in boundary}
            current=[new[ij] for ij in boundary]
            if d==0.:
                for a,b in zip(indices,indices[1:]+indices[:1]):
                    va,vb=self.bv[a],self.bv[b]
                    if a[0]==b[0]==3:
                        j=a[1]
                        p=new.get((4,j),new[a])
                        q=new.get((4,j+1),new[b])
                        if j in (0,2,4):
                            if j==0:make([new[a],q,new[b]])
                            if j==4:make([p,new[b],new[a]])
                            if j==2:make([p,q,new[b],new[a]])
                        make([va,vb,q,p])
                    else:make([va,vb,new[b],new[a]])
                for i,v in enumerate(current):
                    bm.edges.get((current[i-1],v)).smooth=False
            else:
                for i in range(len(ring)):
                    k=(i+1)%len(ring)
                    make([ring[i],ring[k],current[k],current[i]],slot,False)
            ring=current
        for j in (1,3):make([new[3,j],new[4,j],new[4,j+1],new[3,j+1]],3,True)
        for i in range(1,3):
            for j in range(1,5):new[i,j]=point(i,j,DEPTH,0.)
        for i in range(3):
            for j in range(5):make([new[i,j],new[i+1,j],new[i+1,j+1],new[i,j+1]],3,True)

def cut(body,patches,mats):
    m=body.data
    assert m.users==1 and len(m.materials)==1 and not m.has_custom_normals
    normalmap=register(m)
    for mat in mats:m.materials.append(mat)
    bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    start=(len(bm.faces),sum(not e.is_manifold for e in bm.edges))
    for p in patches:
        p.bv={k:bm.verts[index]for k,index in p.indices.items()}
        p.bf=[bm.faces[i]for i in p.original]
    for p in patches:p.carve(bm,normalmap)
    bm.normal_update()
    new=[f for f in bm.faces if -5.043<f.calc_center_median().x<-4.11 and f.calc_center_median().z>2.16]
    assert all(f.calc_area()>1.e-9 for f in new)
    assert all(f.normal.y*f.calc_center_median().y>0 for f in new if f.material_index==0 and abs(f.calc_center_median().y)>.31)
    after=(len(bm.faces),sum(not e.is_manifold for e in bm.edges))
    assert start[1]==after[1] and after[0]-start[0]==162,(start,after)
    bm.to_mesh(m);bm.free();m.update()
    n=[(0.,0.,0.)]*len(m.loops)
    for f in m.polygons:
        if f.material_index:continue
        for i in f.loop_indices:
            k=key(m.vertices[m.loops[i].vertex_index].co)
            if k in normalmap:n[i]=normalmap[k]
    m.normals_split_custom_set(n)
    m.update()
    return dict(original_faces=start[0],new_faces=after[0],nonmanifold_edges_before=start[1],nonmanifold_edges_after=after[1],
        replaced_quads_per_side=15,local_rings=list(RINGS),normal_transfer='Sampled corner normals, matched at unmoved points',UVs=list(LAYERS))
