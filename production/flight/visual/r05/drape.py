"""Change only the loose lower sections of the existing web and their two tabs.
Use the original upper sections, independent artist-picked fall lines and actual
hardware geometry. The open seat arrangement is a visual hypothesis only.
"""
from math import radians,sin,cos
from mathutils import Matrix,Vector as V
import bpy,bmesh

s=bpy.context.scene
root=s.objects['TJ • Root']
def matrix(o):return root.matrix_world.inverted()@o.matrix_world
def part(n):return s.objects['SM_TJ_In_'+n]
def rotate(axis,degrees):return Matrix.Rotation(radians(degrees),3,axis)
def mid(points):return sum(points,V())/len(points)
def record(obj):
    w=matrix(obj)
    return [w@v.co for v in obj.data.vertices]

PROFILE=[(-.48,-.00186),(.48,-.00186),(.50,-.00087),(.50,.00084),(.471,.00185),
         (.433,.00223),(.405,.00209),(.363,.00231),(0,.00274),
         (-.363,.00231),(-.405,.00209),(-.433,.00223),(-.471,.00185),
         (-.50,.00084),(-.50,-.00087)]

def set_tab(side,sg):
    # Retain the actual asymmetric ends. Pitch each until the lowest corner
    # rests on the pan. Coordinates are in the authoring frame, not survey data.
    o=part('LapTab_'+side)
    assert not o.data.uv_layers and len(o.data.vertices)==(152 if sg>0 else 184)
    old=V((3.104,.090 if sg>0 else -.078,2.267))
    if sg>0:x,y,heading,pitch,bank=3.107,.056,-24.,4.65,2.15
    else:x,y,heading,pitch,bank=3.076,-.096,-9.6,2.2,-1.58
    rot=rotate('Z',heading)@rotate('Y',pitch)@rotate('X',bank)
    local=[rot@(p-old) for p in record(o)]
    level=2.25758-min(p.z for p in local)
    origin=V((x,y,level))
    inv=matrix(o).inverted()
    for v,t in zip(o.data.vertices,local):v.co=inv@(origin+t)
    o.data.update()
    def place(a,b,c):return origin+rot@V((a,sg*b,c))
    return place,dict(centre=list(origin),heading=heading,pitch=pitch,bank=bank)

def hermite(A,B,C,D,t):
    # Tangents scale with neighbouring chord lengths to avoid a kink where
    # the run crosses a tight fold and settles onto the flat cushion.
    d=(C-B).length
    m=(C-A)*(d/max((B-A).length+d,.00001))
    n=(D-B)*(d/max((D-C).length+d,.00001))
    return (2*t**3-3*t*t+1)*B+(t**3-2*t*t+t)*m+(-2*t**3+3*t*t)*C+(t**3-t*t)*n

def ribbons(points,sg):
    line=[p for p,w,f in points]
    shaped=[]
    for j in range(len(points)-1):
        B,C=line[j:j+2]
        A=line[j-1] if j>0 else B-(C-B)
        D=line[j+2] if j+2<len(line) else C+(C-B)
        steps=max(3,round((C-B).length/.0078))
        for i in range(steps):
            t=i/steps;r=t*t*(3-2*t)
            shaped.append((hermite(A,B,C,D,t),
                    *[(1-r)*u+r*v for u,v in zip(points[j][1:],points[j+1][1:])]))
    shaped.append(points[-1])
    rows=[]
    # A rolled profile with slightly darker binding. The cross vector
    # follows the local curve but its rate of turn is damped at the bends.
    for i,(p,w,a) in enumerate(shaped):
        tangent=(shaped[min(i+2,len(shaped)-1)][0]-shaped[max(0,i-2)][0]).normalized()
        lateral=V((0,sg,0))
        cross=(lateral-tangent*lateral.dot(tangent)).normalized()
        up=sg*tangent.cross(cross).normalized()
        axis=cross*cos(radians(a))+up*sin(radians(a))
        normal=up*cos(radians(a))-cross*sin(radians(a))
        rows.append([p+axis*(u*w)+normal*v for u,v in PROFILE])
    return rows

def row_mesh(o,rows,primary):
    data=o.data
    assert not data.uv_layers and not o.modifiers and data.users==1
    original=[slot.material.name for slot in o.material_slots]
    inv=matrix(o).inverted()
    n=len(PROFILE)
    verts=[inv@p for row in rows for p in row]
    faces=[list(reversed(range(n))),list(range(len(verts)-n,len(verts)))]
    for j in range(len(rows)-1):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.append([a,b,b+n,a+n])
    data.clear_geometry()
    data.from_pydata(verts,[],faces)
    def slot(name):return original.index('M_TJ_V03_'+name)
    for p in data.polygons:
        k=(p.index-2)%n
        p.use_smooth=p.index>=2
        key='WebEdge'if k in (5,10) and p.index>=2 else 'Belt' if k in (4,11)or not primary else 'Web'
        p.material_index=slot(key)
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    assert all(f.calc_area()>1e-10 for f in bm.faces)
    bm.to_mesh(data);bm.free()
    data.update()
    assert [slot.material.name for slot in o.material_slots]==original

def cloth_uv(o):
    d=o.data
    points=record(o)
    n=len(PROFILE)
    assert not d.uv_layers and len(points)%n==0
    rows=[points[i:i+n] for i in range(0,len(points),n)]
    centres=[(row[3]+row[13])*.5 for row in rows]
    lengths=[0.]
    for a,b in zip(centres,centres[1:]):lengths.append(lengths[-1]+(b-a).length)
    uv=d.uv_layers.new(name='UV_V05_Warp',do_init=False)
    for p in d.polygons:
        for j in p.loop_indices:
            k=d.loops[j].vertex_index
            u=PROFILE[k%n][0]+.5
            v=(lengths[k//n]-lengths[-1])/.042
            uv.data[j].uv=(u,v)
    return dict(rows=len(rows),arc=lengths[-1],end=list(centres[-1]))

def apply():
    records={}
    for side,sg in [('L',1),('R',-1)]:
        left=sg>0
        main=part('ShoulderWeb_'+side)
        old=record(main)
        assert len(old)==390
        fixed=[old[k:k+15]for k in range(0,195,15)]
        place,tab=set_tab(side,sg)
        def path(knots):return [(V((x,y*sg,z)),width,twist)for x,y,z,width,twist in knots]
        # Different lengths of slack and roll. Keep the top adjusters fixed.
        high=[(2.913,.107,2.471,.041,2)]
        if left:
            high += [(2.922,.105,2.436,.041,3),(2.938,.096,2.39,.041,8),
                     (2.948,.088,2.352,.041,4),(2.953,.090,2.322,.041,-7),
                     (2.961,.098,2.295,.042,-14),(2.977,.104,2.277,.042,-12),
                     (3.001,.103,2.265,.042,-6),(3.026,.094,2.262,.042,2),
                     (3.047,.083,2.266,.042,5),(3.065,.074,2.266,.042,1)]
            low=[(2.979,.180,2.280,.029,-18),(3.008,.154,2.270,.029,-11),
                 (3.026,.132,2.274,.029,1),(3.045,.111,2.282,.029,14),
                 (3.067,.088,2.276,.029,11)]
        else:
            high += [(2.925,.111,2.435,.041,-3),(2.936,.115,2.401,.041,-8),
                     (2.942,.111,2.362,.042,-5),(2.953,.101,2.332,.042,5),
                     (2.962,.092,2.313,.042,14),(2.975,.086,2.295,.042,18),
                     (2.994,.082,2.281,.042,13),(3.011,.081,2.271,.042,6),
                     (3.031,.086,2.263,.042,2)]
            low=[(2.971,.173,2.278,.029,-10),(2.989,.148,2.269,.029,-9),
                 (3.012,.133,2.277,.029,-12),(3.027,.116,2.278,.029,-5),
                 (3.042,.105,2.274,.029,6)]
        shoulder=path(high)+[(place(-.023,0,-.0015),.041,2),(place(-.010,0,-.0026),.041,2),(place(.003,0,-.0023),.040,2)]
        layer=path(low)+[(place(-.020,.003,.0047),.029,2),(place(-.011,.001,.0021),.029,2),(place(.001,.001,.00035),.029,2)]
        row_mesh(main,fixed+ribbons(shoulder,sg)[1:],True)
        edge=part('LapEdge_'+side)
        row_mesh(edge,ribbons(layer,sg),False)
        records[side]=dict(buckle=tab,shoulder=cloth_uv(main),layer=cloth_uv(edge),neck=cloth_uv(part('NeckFold_'+side)))
    return records
