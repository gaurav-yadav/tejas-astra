"""V71 • Two rolls, a flat lower lip and a dark broken crown. The small
silhouette beneath the pairs of dots is shared on the two tank walls.
The 01:40 and Singapore views constrain the artwork. Thickness, unseen
faces, small breaks and marks are interpretations in model coordinates.
"""
from mathutils import Vector
from wall_edge import fairing
from tank_wall import top
from tank_paint import atwall,BOUNDS,WALL,KEY
from shell_finish import recoat
import bpy

# Trace the side shape starting at the shorter rounded end, following
# the flat lower edge then returning over the small rise at the front.
OUTLINE=[(-1.346,.036),(-1.344,.025),(-1.337,.017),(-1.318,.011),
         (-1.293,.009),(-1.202,.008),(-1.081,.008),(-.971,.008),
         (-.836,.008),(-.69,.009),(-.568,.011),(-.519,.014),
         (-.475,.017),(-.441,.021),(-.418,.026),(-.407,.034),
         (-.414,.044),(-.434,.053),(-.471,.062),(-.522,.071),
         (-.585,.078),(-.677,.082),(-.861,.083),(-.968,.082),
         (-1.132,.081),(-1.199,.077),(-1.260,.068),(-1.313,.058),
         (-1.334,.052),(-1.343,.045)]


def roll(mesh,start,sign):
    # Keep the first ring inside the flat wall. Roll the crown back
    # into the painted side near the two ends. No new face islands.
    rings=[(.083,.962,.74),(.096,1.,1.),(.107,.998,1.),(.118,.991,.946),
           (.123,.981,.863),(.125,.974,.724)]
    v=mesh.vertices
    for i,(d,sx,sz) in enumerate(rings):
        for j,(along,h) in enumerate(OUTLINE):
            x=-.908+(along+.908)*sx
            centre=.044-.009*(abs(x+.915)/.533)**4
            z=centre+(h-centre)*sz
            falloff=max(0.,(abs(x+.915)-.294)/.228)
            y=d-.016*falloff**1.72*min(1.,(d-.084)/.025)
            v[start+30*i+j].co=(x,sign*y,top(x)+z-1.17)
    for c,idx in [(start+180,start),(start+181,start+150)]:
        v[c].co=sum((v[j].co for j in range(idx,idx+30)),Vector())/30
    # Keep the light continuous where the final ring folds over the face.
    for poly in mesh.polygons:
        if start+181 in poly.vertices[:]:
            poly.use_smooth=True
    # Project only the two changed islands onto their own side of the
    # existing combined sheet. The main wall, tank and badge stay put.
    x0,y0,w,h=BOUNDS
    uv=mesh.uv_layers[KEY].uv
    loops=0
    for i,q in enumerate(mesh.loops):
        if start<=q.vertex_index<start+182:
            x,_,z=v[q.vertex_index].co
            u=atwall(x,sign)
            t=WALL-(z+1.17-top(x))
            uv[i].vector=((u-x0)/w,1-(t-y0)/h)
            loops+=1
    assert loops==780
    return loops


def apply():
    mesh=fairing()
    before=[v.co.copy() for v in mesh.vertices]
    loops=roll(mesh,572,1)+roll(mesh,846,-1)
    mesh.update()
    assert not mesh.validate()
    moved=[p.index for p,x in zip(mesh.vertices,before,strict=True) if (p.co-x).length>1e-7]
    assert all(572<=i<754 or 846<=i<1028 for i in moved)
    col=bpy.data.collections['10  |  Tank pair'].objects
    hosts=[col['SM_TJ_'+k+'_R'] for k in ('TankShell','TankBlend')]
    coat=recoat(hosts,'V58-bands.png','V71-strip.png','TJ • V9 • Tank finish')
    # The narrow crown sits in deep shade in both side views. Let the
    # folded edge pick up moving light with slightly paler side paint.
    strip=mesh.materials[5]
    assert strip.name=='M_TJ_V9Wall_V9_TankScallop' and strip.users==1
    nodes=strip.node_tree.nodes
    nodes['V9Wall · Pressed detail'].inputs['Strength'].default_value=.673
    nodes['V9Wall · Pressed detail'].inputs['Distance'].default_value=.0084
    nodes['V9Wall · Pigment variation'].inputs[1].default_value=255./134.
    return dict(moved=len(moved),loops=loops,finish=coat)
