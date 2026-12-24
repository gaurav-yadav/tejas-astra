"""V11. Refit the tail outline on the V10 game-art copy.

The narrow stagger is a visual interpretation of the two LA-5021
profiles and the front quarters of LA-5017 and LA-5025. All offsets
are in the existing asset frame. No dimensions taken from hardware.
"""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from nose_leg import Relief


def mat(name,colour,metal,rough):
    ma=bpy.data.materials.new('M_TJ_V11_'+name)
    ma.use_nodes=True
    ma.diffuse_color=(*colour,1)
    ma.metallic=metal
    ma.roughness=rough
    surface=ma.node_tree.nodes['Principled BSDF']
    for key,value in [('Base Color',ma.diffuse_color),('Metallic',metal),('Roughness',rough)]:
        surface.inputs[key].default_value=value
    return ma


def finishes():
    return [
        mat('Cowl',(.157,.202,.232),.13,.466),
        mat('Underturn',(.070,.096,.112),.24,.50),
        mat('Bead',(.279,.332,.357),.36,.40),
        mat('Counterbore',(.022,.030,.038),.29,.44),
        mat('Dome',(.042,.062,.080),.24,.29),
        mat('Sheen',(.682,.702,.669),.31,.233),
        mat('Lip',(.503,.537,.529),.49,.345),
        mat('RearEdge',(.126,.166,.187),.13,.54),
        mat('Inboard',(.075,.097,.117),.05,.58),
        mat('Rubbed',(.284,.321,.337),.27,.421),
        mat('Return',(.125,.165,.195),.1,.473),
    ]


def keyed(label):
    return bpy.context.scene.objects['SM_TJ_'+label]


def stitch(obj,sections,bands,ends=(0,0),flat=(),root_at_end=False):
    # Sections look along local -X. Rings follow the outside skin,
    # wrapping inwards near the two alternating end recesses.
    assert len(bands)==len(sections)-1
    start=len(obj.points)
    n=len(sections[0])
    for i,row in enumerate(sections):
        assert len(row)==n
        obj.points.extend(map(Vector,row))
        if i:
            lo=start+(i-1)*n
            for j in range(n):
                a=lo+j
                b=lo+(j+1)%n
                slot=bands[i-1] if isinstance(bands[i-1],int) else bands[i-1][j]
                obj.faces.append(((a,b,b+n,a+n),slot,j not in flat))
    end=len(obj.points)
    for contour,slot,is_root in [(tuple(reversed(range(start,start+n))),ends[0],not root_at_end),
                                 (tuple(range(end-n,end)),ends[1],root_at_end)]:
        # Cap the flat root with a fan to avoid coincident cuts through
        # the collinear points. The staggered outer face is concave.
        if is_root:
            middle=len(obj.points)
            obj.points.append(sum((obj.points[i] for i in contour),Vector())/n)
            obj.faces.extend([((a,b,middle),slot,False) for a,b in zip(contour,contour[1:]+contour[:1])])
        else:
            obj.faces.append((contour,slot,False))


def replace(label,detail,paints,root):
    ob=keyed(label)
    mesh=ob.data
    assert ob.parent==root and mesh.users==1
    matrix=ob.matrix_world.inverted() @ root.matrix_world
    mesh.clear_geometry()
    mesh.materials.clear()
    mesh.from_pydata([matrix@v for v in detail.points],[],[f[0] for f in detail.faces])
    slots=sorted({s for v,s,smooth in detail.faces})
    for i in slots:mesh.materials.append(paints[i])
    mesh.update()
    uv=mesh.uv_layers.new(name='UV_Base')
    for poly,(_,slot,smooth) in zip(mesh.polygons,detail.faces,strict=True):
        poly.material_index=slots.index(slot)
        poly.use_smooth=smooth
        axis=max(range(3),key=lambda j:abs(poly.normal[j]))
        for j in poly.loop_indices:
            v=detail.points[mesh.loops[j].vertex_index]
            uv.data[j].uv=(v[(axis+1)%3]*.5,v[(axis+2)%3]*.5)
    assert not mesh.validate(),label
    mesh.update()
    return len(mesh.loops)-2*len(mesh.polygons)


def stagger(x,b,t,r,cut,split,cr):
    # In the front view the upper dark end is on port, the lower
    # on starboard. The centre web remains between the two.
    d=r-cut
    q=cr
    v=split
    a=min(.002,cut*.28)
    yz=[(-d,b+q),(-d+.30*q,b+.29*q),(-d+q,b),
        (r-q,b),(r-.30*q,b+.29*q),(r,b+q),
        (r,v-a),(r-a,v),(d+a,v),(d,v+a),
        (d,t-q),(d-.30*q,t-.29*q),(d-q,t),
        (-r+q,t),(-r+.30*q,t-.29*q),(-r,t-q),
        (-r,v+a),(-r+a,v),(-d-a,v),(-d,v-a)]
    if cut<=.0041:
        # The step ends at the recess. Leave the broader side continuous.
        yz[6:10]=[(r,v+u) for u in (-.011,-.004,.004,.011)]
        yz[16:20]=[(-r,v-u) for u in (-.011,-.004,.004,.011)]
        for i in (0,1,2):
            u,z=yz[i]
            yz[i]=(u-cut,z)
        for i in (10,11,12):
            u,z=yz[i]
            yz[i]=(u+cut,z)
    return [(x,y,z) for y,z in yz]


def fore():
    skin=Relief()
    rows=[(-5.572,4.426,4.524,.042,.004,4.469,.018),
          (-5.553,4.415,4.535,.062,.004,4.469,.023),
          (-5.509,4.392,4.547,.082,.004,4.469,.030),
          (-5.454,4.390,4.550,.085,.004,4.470,.028),
          (-5.286,4.391,4.550,.083,.004,4.470,.023),
          (-5.258,4.392,4.549,.082,.004,4.470,.021),
          (-5.254,4.392,4.549,.082,.007,4.470,.019),
          (-5.247,4.393,4.549,.082,.071,4.470,.011),
          (-5.238,4.393,4.549,.082,.073,4.470,.010),
          (-5.185,4.395,4.547,.081,.072,4.470,.010),
          (-5.177,4.398,4.544,.080,.071,4.470,.010),
          (-5.173,4.403,4.539,.075,.068,4.470,.008)]
    dark=[0 if i in (3,4,5,13,14,15) else 1 if i in (2,12) else 3 for i in range(20)]
    inside=[1 if i in (0,8,9,10,11,17,18,19) else 0 for i in range(20)]
    stitch(skin,[stagger(*row) for row in rows],[0,0,0,0,0,0,dark,inside,inside,0,0],
           (1,0),flat=(2,7,12,17))
    return skin


def bead(centre,y,z,direction,rad,pale):
    detail=Relief()
    # Thin rim and a rounded nose with a soft equator. No baked glint.
    dims=[(-1.66,1.01),(-1.4,1.02),(-1.26,1.13),(-1.12,1.15),(-1.05,1.07),
          (-1.01,.976),(-.87,.98),(-.32,.98),(-.18,.965),(.12,.919),
          (.39,.738),(.565,.485),(.641,.21)]
    c=5 if pale else 4
    detail.sweep([(centre+direction*rad*x,y,z) for x,r in dims],
                 [r*rad for x,r in dims],[3,1,2,1,3,3,c,c,c,c,c,c],16,fixed=(direction,0,0))
    return detail


def rear():
    skin=Relief()
    rows=[(-6.449,4.393,4.542,.039,.033,4.461,.005),
          (-6.445,4.389,4.546,.043,.036,4.461,.006),
          (-6.407,4.390,4.550,.043,.035,4.461,.007),
          (-6.401,4.391,4.550,.043,.034,4.461,.008),
          (-6.397,4.392,4.551,.042,.006,4.461,.011),
          (-6.392,4.393,4.551,.041,.004,4.461,.012),
          (-6.342,4.395,4.553,.032,.004,4.461,.012),
          (-6.273,4.399,4.556,.022,.004,4.461,.009),
          (-6.203,4.402,4.559,.013,.004,4.461,.005)]
    dark=[0 if i in (3,4,5,13,14,15) else 1 if i in (2,12) else 3 for i in range(20)]
    inside=[1 if i in (0,8,9,10,11,17,18,19) else 0 for i in range(20)]
    # Slope the rear edge toward the narrow projecting tip.
    rings=[[(x-.19*(z-4.451),y,z) for x,y,z in stagger(*row)] for row in rows]
    def face(ids):
        return [10 if v==0 else v for v in ids]
    # Tuck the upper wall into the fin and let the lower sill run on as
    # a slim, tapered return. Avoid a second bright band across the cheek.
    for i,ring in enumerate(rings):
        for j,(x,y,z) in enumerate(ring):
            amount=max(0.,min(1.,(x+6.40)/.089))
            blend=max(0.,min(1.,(z-4.404)/.018))
            rings[i][j]=(x,y*(1-.62*amount*blend),z)
    stitch(skin,rings,[10,face(inside),face(inside),face(dark),10,10,10,10],
           (10,10),flat=(2,7,12,17),root_at_end=True)
    return skin

def profile(paints):
    # Outer boundary at rest stays clear of the seven animated parts.
    # The bright stud locations come from 0841, AFP and the port still.
    fin=keyed('Fin').data
    sel=fin.vertices
    assert len(sel)==70 and abs(sel[45].co.z-4.666)<.0001
    def move(points,dx,dz):
        for i in points:
            sel[i].co.x+=dx
            sel[i].co.z+=dz
    move((54,69),-.007,.011)
    move((56,66),-.012,0)
    move((61,68),-.026,-.009)
    move((55,60,57,62,64,65),0,.011)
    move((58,59,63,67),0,-.009)
    edge=keyed('FinInnerEdge').data
    for i,(dx,dz) in enumerate([(0,.011),(-.007,.011),(-.012,0),(-.026,-.009),(0,-.009),(0,-.009)]):
        for j in (0,3):
            p=edge.vertices[4*i+j].co
            p.x+=dx
            p.z+=dz
    edge.materials[0]=paints[8]
    edge.update()
    for side in 'LR':
        for stem in ('FinBoundary_','FinFootBreak_','FinTopBreak_'):
            ob=keyed(stem+side)
            ob.data.materials[0]=paints[7]
            if stem=='FinBoundary_':
                for v in ob.data.vertices:
                    v.co.x-=.0046
                    v.co.y*=.967
                ob.data.update()
        shelf=keyed('CapStrip_'+side).data
        for v in shelf.vertices:
            p=v.co
            p.x=-5.812+(p.x+5.954)*1.074
            p.y*=1.27
            p.z=4.503+(p.z-4.486)*.537
        shelf.materials[0]=paints[6]
        shelf.update()
    # Soften the abrupt top crease while keeping the same envelope.
    def place(ids,x,z):
        for i in ids:
            sel[i].co.x=x
            sel[i].co.z=z
    place((27,),-5.372,4.50988)
    place((28,35),-5.405,4.50988)
    place((29,34),-5.57,4.50988)
    place((36,),-5.545,4.5738)
    place((37,44),-5.572,4.5738)
    place((38,43),-5.701,4.5725)
    place((39,42),-6.166,4.55)
    place((40,41),-6.449,4.517)
    place((45,),-5.704,4.644)
    place((46,53),-5.760,4.662)
    place((47,52),-5.839,4.666)
    place((48,51),-6.245,4.594)
    place((49,50),-6.459,4.552)
    normals=[(0.,0.,0.)]*len(fin.loops)
    for face in fin.polygons:
        if face.index in (48,50,51,52) or abs(face.normal.y)<.02 and face.index!=49:
            continue
        face.use_smooth=True
        if face.index==49:
            for i in face.loop_indices:normals[i]=(.015,0,1.)
            continue
        side=1 if face.normal.y>0 else -1
        for i in face.loop_indices:
            j=fin.loops[i].vertex_index
            col=min(j%9,9-j%9) if j<54 else 3
            x,z=[(.66,.75),(.107,.184),(.003,.04),(-.054,.014),(-.117,.01)][col]
            if j>=45 and j<54:
                z+=.12
            if j>=54 or j in (3,4,5,6,12,13,14,15):
                x,z=-.061,.023
            normals[i]=Vector((x,side if col else 0,z)).normalized()[:]
    fin.normals_split_custom_set(normals)
    fin.update()


def highlights(side):
    sg=1 if side=='L' else -1
    detail=Relief()
    mesh=keyed('Fin').data
    mesh.calc_loop_triangles()
    tree=BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],
                              [tuple(t.vertices) for t in mesh.loop_triangles],all_triangles=True)
    for x,z,r in ((-5.778,4.175,.0145),(-5.575,3.371,.0136)):
        hit=tree.ray_cast((x,sg,z),(0,-sg,0),1)[0]
        h=hit.y*sg
        assert .02<h<.09
        detail.boss(x,z,sg,[(h+r*t,r*a) for t,a in (
            (-.29,1.11),(.05,1.13),(.16,1.06),(.19,.92),(.61,.87),(.82,.75),(.98,.48),(1.01,.26)
        )],[3,1,2,2,6,6,5],12)
    # Two short supports and the narrow bead under the upper glint in 0841.
    detail.sweep([(-5.891,sg*.073,4.522),(-5.882,sg*.073,4.522),
                  (-5.73,sg*.073,4.522),(-5.721,sg*.073,4.522)],
                 [.002,.004,.004,.002],2,8,flat=1.52)
    for x in (-5.862,-5.747):
        detail.sweep([(x,sg*.073,z) for z in (4.501,4.511,4.518,4.522)],
                     [.01,.008,.007,.007],[1,2,1],8)
    return detail


def nib():
    piece=Relief()
    piece.sweep([(x,0,z) for x,z in (
        (-6.425,4.540),(-6.469,4.544),(-6.483,4.544),(-6.492,4.544),(-6.539,4.544))],
        [.009,.008,.006,.0033,.0025],[1,2,1,7],10)
    return piece


def trailing(side,root):
    # A narrow, raised glint turns the corner low on the starboard
    # face in AFP and 0841. The return on the left is lower contrast.
    panel=keyed('FinRear')
    xf=root.matrix_world.inverted() @ panel.matrix_world
    panel.data.calc_loop_triangles()
    tree=BVHTree.FromPolygons([xf@p.co for p in panel.data.vertices],
                              [tuple(t.vertices) for t in panel.data.loop_triangles],all_triangles=True)
    sg=1 if side=='L' else -1
    def on(x,z):
        p=tree.ray_cast((x,sg,z),(0,-sg,0),1.)[0]
        assert p is not None,(x,z)
        return p
    p=Relief()
    # Ring axes follow the angled return. Sink the inner half of
    # the lip into the existing rudder face.
    path=[(-5.553,2.866),(-5.562,2.870),(-5.577,2.886),(-5.592,2.895),
          (-5.611,2.896),(-5.855,2.894),(-6.089,2.891),(-6.104,2.894),
          (-6.111,2.910),(-6.203,3.36),(-6.317,3.922),(-6.382,4.247),(-6.386,4.264)]
    r=[.0015,.003,.0036,.0037,.0039,.0041,.004,.004,.0036,.0028,.0022,.0025,.003]
    roll=[9 if sg<0 else 2]*8+[2 if sg<0 else 7]*4
    p.sweep([on(x,z) for x,z in path],r,roll,10,flat=.74)
    hit=on(-6.382,4.273)
    h=abs(hit.y)
    p.boss(hit.x,hit.z,sg,[(h-.002,.012),(h+.002,.012),(h+.004,.009),
                             (h+.0043,.007),(h+.001,.0065)],[2,6,3,4],14)
    return p


def apply():
    scene=bpy.context.scene
    root=scene.objects['TJ • Root']
    collection=keyed('Fin').users_collection[0]
    paints=finishes()
    profile(paints)
    counts={}
    def place(name,model):
        counts[name]=model.attach('SM_TJ_V11_'+name,root,root,collection,paints)
    counts['FinCap']=replace('FinCap',fore(),paints,root)
    place('CrownBack',rear())
    place('CrownPin',nib())
    for side,sign in [('L',1),('R',-1)]:
        place('CrownFront_'+side,bead(-5.184,.041*sign,4.470+.037*sign,1,.029,False))
        k='FinGlint_'+side
        counts[k]=replace(k,bead(-6.445-.007*sign,.026*sign,4.461+.034*sign,-1,.027,True),paints,root)
        place('Cheek_'+side,highlights(side))
        rim='RudderLip_'+side
        counts[rim]=trailing(side,root).attach('SM_TJ_V11_'+rim,keyed('FinRear').parent,root,collection,paints)
    return dict(triangles=counts,unchanged_height=4.666,
                sources='AFP and port LA-5021, AW 0841, LA-5017 Singapore, LA-5025 Jodhpur')
