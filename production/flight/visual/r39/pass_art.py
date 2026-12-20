"""A visual junction study on the saved 38 model. All gradients and
points are choices in artwork space. The existing wing and fuselage,
vents, operating parts, lettering artwork and base UVs stay fixed.
"""
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
PARENT='98a174012205992c87a2cb760b066227eb6abb2d7658a13e701330f98df72a75'
SCOPE='Adjust the two intake shoulders below the inner wing, with a curved transition above the lips. Photo estimates only.'
SKINS=('Cheek','Lip','Mouth','InletBacking','Gap','ShoulderWeb','DividerHeel','DividerMarks')
CURVES=('CheekSeam','ShoulderShade','ShoulderReturn','ShoulderTop')
BANDS=()
DROP=.076
IN=.033
OUT=.155
def smooth(t):
    x=max(0.,min(1.,t))
    return x*x*(3.-2.*x)
def move(p,sign,k):
    x,y,z=p
    t=smooth((x-.72)/1.03)
    height=DROP*(.90+.20*smooth((z-1.35)/.68))
    cut=IN+(OUT-IN)*max(0.,min(1.,(abs(y)-.739)/.507))
    if k in ('ShoulderWeb','ShoulderReturn','ShoulderShade','ShoulderTop','DividerHeel'):
        height*=1.-smooth((z-1.74)/.38)
        cut=IN*smooth((abs(y)-.38)/.275)
    if k=='ShoulderWeb':
        cut+=.022*smooth((1.978-x)/.128)*smooth((1.668-z)/.204)
    if k=='Gap':cut+=.024
    return V((x,y-sign*t*cut,z-t*height))
def names(kinds):
    return sorted('SM_TJ_'+name+'_'+side for name in kinds for side in 'LR')
def tree(ob):
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=e.to_mesh()
    try:
        m.calc_loop_triangles()
        return BVHTree.FromPolygons([v.co for v in m.vertices],
                 [tuple(f.vertices)for f in m.loop_triangles],all_triangles=True)
    finally:e.to_mesh_clear()

def marks(ob,web,body,sign):
    # Follow the changed plate at one end and the unchanged body at the
    # other. Retain each cap's shape and the four rows of the previous mesh.
    plate=tree(web)
    skin=tree(body)
    def ends(p):
        a=plate.ray_cast((p.x,0,p.z),(0,sign,0))[0]
        b=plate.ray_cast((p.x,sign*1.2,p.z),(0,-sign,0))[0]
        q=[skin.ray_cast((p.x,sg*1.2,p.z),(0,-sg,0))[0]for sg in (1,-1)]
        assert a and b and all(q),(p,a,b,q)
        return (.5*(a.y+b.y),sign*(.5*(q[0].y-q[1].y)-.007))
    for i,v in enumerate(ob.data.vertices):
        p=move(v.co,sign,'ShoulderWeb')
        t=[0.,.22,.29,1.][i%32//8]
        if i//32==3:p.z+=.031*t-.006
        if i//32==1:p.x+=.043
        a,b=ends(p)
        p.y=a+(b-a)*t
        v.co=p
    ob.data.update()

def lip(m):
    # Narrow the light on the forward roll. Preserve both joining rings.
    for k in range(40):
        base=m.vertices[k].co
        for i,weight in enumerate((.62,.54,.62,.80),1):
            p=m.vertices[40*i+k].co
            p.y=base.y+(p.y-base.y)*weight
            p.z=base.z+(p.z-base.z)*weight
            p.x=base.x+(p.x-base.x)*(.76 if i<3 else .70)
    m.update()

def blend(s,side,sign):
    def obj(name):return s.objects['SM_TJ_'+name+'_'+side]
    for name in SKINS+CURVES:
        ob=obj(name)
        assert ob.parent==s.objects['TJ • Root'] and ob.data.users==1 and not ob.animation_data
        assert all((a-b).length<.00001 for a,b in zip(ob.matrix_world,ob.parent.matrix_world))
        if name=='DividerMarks':continue
        if ob.type=='MESH':
            for v in ob.data.vertices:
                if v.co.x>.72:v.co=move(v.co,sign,name)
            ob.data.update()
        else:
            for spline in ob.data.splines:
                for p in spline.points:p.co=(*move(p.co.xyz,sign,name),p.co.w)
    lip(obj("Lip").data)
    bpy.context.view_layer.update()
    marks(obj('DividerMarks'),obj('ShoulderWeb'),s.objects['SM_TJ_Body'],sign)
    return band(obj,side,sign)

def warnings(m,sign):
    # Reproject the *existing* single-sided warning artwork on each
    # shoulder. It keeps a clear margin to the angled rim seam.
    layer=m.uv_layers['UV_V04_Intake']
    count=0
    for f in m.polygons:
        i=f.loop_start
        if layer.data[i].uv.x<-.5:continue
        q=[m.vertices[m.loops[j].vertex_index].co for j in f.loop_indices]
        if max(p.x for p in q)<.32:continue
        for j,p in zip(f.loop_indices,q):
            x=(p.x-1.668)/.897+1.65
            z=(p.z-1.704)/.876+1.758
            u=(x-.45)/1.5 if sign<0 else (1.95-x)/1.5
            v=((z-1.345)/.75+int(sign<0))*.5
            layer.data[j].uv=(u,v)
        count+=1
    assert count>10
    return count

def band(obj,side,sign):
    # Lift six of the existing rings at the forward shoulder. Row zero
    # belongs to the lip. Index order runs in opposite ways either side.
    cheek=obj('Cheek').data
    seam=obj('CheekSeam').data.splines[0]
    for j,(dx,dz)in enumerate([(.110,.034),(.239,.120),(.237,.137),(.184,.111),(.102,.063),(.033,.022)],1):
        for k in range(2,19):
            i=k if sign<0 else (20-k)%40
            v=cheek.vertices[40*j+i]
            t=smooth((k-2.)/3.4)*smooth((17.-k)/5.)
            front=t*smooth((17.-k)/7.)
            v.co.x+=dx*front
            v.co.z+=dz*t
            if j==1:seam.points[i].co=(*v.co,1.)
    cheek.update()
    return dict(part=obj('Cheek').name,warning_faces=warnings(cheek,sign),rows=6,mouth_drop_art=DROP,inboard_art=IN,outboard_art=OUT)

def pair(s):
    # A few inherited points differ in width near the crown. Centre
    # their widths together before deforming the two front sections.
    a,b=[s.objects['SM_TJ_Cheek_'+k].data for k in 'LR']
    counts=[]
    for j in range(1,8):
        for i in range(40):
            m=40*j+i
            n=40*j+(20-i)%40
            p=a.vertices[m].co
            q=b.vertices[n].co
            if abs(p.y+q.y)<1.e-6:continue
            assert abs(p.x-q.x)<1.e-6 and abs(p.z-q.z)<1.e-6
            assert abs(p.y+q.y)<.012
            counts.append([m,n,abs(p.y+q.y)])
            y=(p.y-q.y)*.5
            p.y=y
            q.y=-y
            if j==1:
                for k,t,v in [('L',i,p),('R',n%40,q)]:
                    s.objects['SM_TJ_CheekSeam_'+k].data.splines[0].points[t].co=(*v,1.)
    for d in (a,b):d.update()
    return counts

def apply():
    s=bpy.context.scene
    assert bpy.app.background and s['Mac study']=='mac-visual-r38'and s.frame_current==1
    widths=pair(s)
    results={side:blend(s,side,sign)for side,sign in [('R',-1),('L',1)]}
    bpy.context.view_layer.update()
    return dict(edits=results,widths=widths,limit='Upper band, narrowing, depth and taper are visual choices. No measured local dimensions.')
def validate(a,b):
    expected=dict(shapes=names(SKINS),curves=names(CURVES),uvs=[k+' / UV_V04_Intake'for k in names(('Cheek',))])
    delta={}
    for name,v in a.items():
        if not isinstance(v,dict):
            assert v==b[name]
            continue
        assert not v.keys()-b[name].keys()
        added=sorted(b[name].keys()-v.keys())
        assert added==(names(BANDS)if name in ('objects','shapes','slots')else []),(name,added)
        changed=sorted(k for k,value in v.items()if value!=b[name][k])
        assert changed==expected.get(name,[]),(name,changed)
        delta[name]=dict(changed=changed,new=added,removed=[])
    return delta
