"""Local changes to the visible fixed shapes in the selected 16, in place.
No cue here identifies equipment. The lower rib count, colours, unsupported
outboard surfaces, wiring appearance and rearward depth are art estimates.
"""
import bpy, bmesh
from mathutils import Vector as V
import math
from parts import Part,finish,mats,s,root
PARENT='25c2fb82710c707f4b2519e90227a8667f367064dd5f55e1cf92e1051b6621c9'
SCOPE=('Separate the pale, sloping rear cover from the broad ribbed face below, '
       'bring out the dark seat rails and strengthen the existing shoulder weave. '
       'Use the unchanged front panel, empty seat, eye and animation.')
HOUSE=['In_RearCover','In_RearTop','In_RearFront','In_RearInset_L','In_RearInset_R','In_RearRuns_L','In_RearRuns_R','AftDeck','DeckTrim_L','DeckTrim_R']
RIBS=['ShelfBreak'+str(i) for i in range(3)]
LOCAL=['In_'+kind+'_'+side for side in 'LR'for kind in ('HeadCheek','ShoulderRail','ShoulderWeb','Adjuster')]
obj=lambda name:s.objects['SM_TJ_'+name]
def xy(o):return root.matrix_world.inverted()@o.matrix_world
def reshape(k,fn):
    o=obj(k);xf=xy(o);inv=xf.inverted()
    assert o.data.users==1 and o.parent==root
    for v in o.data.vertices:
        v.co=inv@fn(v.index,xf@v.co)
    o.data.update()
def form(k,bend=None):return Part(k,obj('In_'+k).users_collection[0],0,bend)
# Preserve the selected objects, their axes, parent and collection.
def refill(p):
    o=obj('In_'+p.name)
    assert o.parent==root and o.data.users==1 and not o.data.uv_layers
    mesh=o.data
    inv=xy(o).inverted()
    mesh.clear_geometry()
    mesh.from_pydata([inv@v for v in p.v],[],p.f)
    mesh.materials.clear()
    keys=list(dict.fromkeys(p.mat))
    for key in keys:mesh.materials.append(mats[key])
    for face,key in zip(mesh.polygons,p.mat):face.material_index=keys.index(key)
    bm=bmesh.new()
    bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert min(f.calc_area()for f in bm.faces)>1.e-10
    bm.to_mesh(mesh);bm.free();mesh.update()
    return o
def paint():
    # Small swatches are designed under studio and open skylight. No sampled pixels.
    colors=[('DeckGrey','a2abaf',.49,.19),('DeckCrown','bac4c7',.431,.26),
          ('DeckRecess','6c767b',.55,.18),('DeckShadow','313a40',.51,.22),
          ('DeckPin','aeb5b3',.33,.63),('DeckWarm','82715a',.39,.48)]
    for row in colors:finish(*row)
    return colors
def deck():
    # The old high shelf masked the lower edge. Keep side and rear seams fixed.
    def recess(i,p):
        if i in [14,15,16,17,24,25,26,27]:p.z=2.487 if i<20 else 2.478
        return p
    reshape('AftDeck',recess)
    # Conform the existing shelf breaks to the newly lowered top. Keeping their
    # old z would draw a dark curved line through the new ribbed silver surface.
    bpy.context.view_layer.update()
    deck=obj('AftDeck')
    xf=xy(deck);inv=xf.inverted()
    surf=deck.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def level(x,y):
        hit,pt,n,idx=surf.ray_cast(inv@V((x,y,2.84)),inv.to_3x3()@V((0,0,-1)))
        assert hit and (xf.to_3x3()@n).z>.21
        return (xf@pt).z
    for k in RIBS:
        ob=obj(k)
        tx=xy(ob);back=tx.inverted()
        ob.data.bevel_depth=.0034
        ob.data.use_fill_caps=True
        for point in ob.data.splines[0].points:
            pos=tx@point.co.xyz
            pos.z=level(pos.x,pos.y)-.0019
            point.co.xyz=back@pos
        ob.data.update_tag()
    def support(i,p):
        p.z=2.467 if i<4 else 2.493
        return p
    for side in 'LR':
        reshape('DeckTrim_'+side,support)
        for mod in obj('DeckTrim_'+side).modifiers:
            if mod.type=='BEVEL':mod.width=.0046
    # Remap only the lighter part of the prior block. Keep the top slope and pull.
    def roof(i,p):
        p.x=2.194+(p.x-2.194)*.789
        if p.z<2.60:p.z=2.655+(.010 if i%30 in (2,29)else 0)
        return p
    reshape('In_RearCover',roof)
    reshape('In_RearTop',roof)
    # Frontal face looking forward. Five grouped bands are a readable compromise
    # between a flat block and unresolved sub-pixel verticals in the source.
    q=form('RearFront',lambda y,z,x:V((x,y,z)))
    q.box(0,2.571,2.299,.373,.168,.175,'DeckGrey',.009)
    q.box(0,2.562,2.389,.356,.139,.007,'DeckRecess',.005)
    q.box(0,2.651,2.304,.394,.009,.194,'DeckCrown',.003)
    q.box(0,2.485,2.304,.365,.024,.182,'DeckShadow',.003)
    q.box(0,2.501,2.391,.354,.012,.014,'DeckGrey',.002)
    q.box(0,2.638,2.389,.355,.012,.011,'DeckGrey',.002)
    for mid in [-.14,-.070,0,.070,.14]:
        q.box(mid,2.565,2.394,.065,.123,.007,'DeckGrey',.003)
        for j in range(-3,4):
            q.box(mid+.0085*j,2.565,2.3979,.0041,.119,.00246,'DeckCrown',.0012)
        q.box(mid,2.627,2.397,.064,.008,.009,'DeckCrown',.002)
        for z in (2.514,2.57,2.636):
            q.cyl(mid+.032,z,2.4,.0024,.0062,'DeckShadow',8)
            q.cyl(mid+.032,z,2.403,.00124,.00163,'DeckPin',8)
    q.box(0,2.660,2.374,.255,.010,.012,'DeckShadow',.002)
    refill(q)
    for side,sg in [('L',1),('R',-1)]:
        end=form('RearInset_'+side,lambda x,z,y:V((x,sg*y,z)))
        end.box(2.301,2.57,.1873,.162,.149,.0066,'DeckCrown',.009)
        end.box(2.302,2.57,.1911,.148,.136,.0035,'DeckGrey',.006)
        end.box(2.246,2.561,.194,.029,.084,.0061,'DeckCrown',.004)
        end.box(2.349,2.541,.194,.016,.048,.006,'DeckRecess',.002)
        for x in (2.23,2.369):
            for z in (2.514,2.629):
                end.cyl(x,z,.192,.0037,.004,'DeckShadow',10)
                end.cyl(x,z,.194,.0025,.0037,'DeckPin',10)
        for a,(x,z,radius)in enumerate([(2.324,2.594,.023),(2.28,2.623,.011),(2.326,2.632,.009)]):
            end.cyl(x,z,.193,radius*1.16,.009,'DeckRecess',10)
            end.cyl(x,z,.199,radius,.009,'DeckWarm'if a==0 else'DeckPin',12)
            end.cyl(x,z,.206,radius*.76,.012,'DeckShadow',12)
            end.cyl(x,z,.212,radius*.62,.009,'RearFitting',10)
        end.box(2.286,2.51,.198,.082,.012,.015,'DeckShadow',.003)
        end.box(2.286,2.512,.206,.060,.006,.008,'DeckPin',.001)
        refill(end)
        runs=form('RearRuns_'+side)
        def arch(pts,radius,colour,segments=16):
            a,b,c,d=[V((x,y*sg,z))for x,y,z in pts]
            rows=[]
            last=None
            for j in range(segments+1):
                t=j/segments;w=1.-t
                centre=w**3*a+3*w*w*t*b+3*w*t*t*c+t**3*d
                direction=(w*w*(b-a)+2*w*t*(c-b)+t*t*(d-c)).normalized()
                if last is None:last=direction.orthogonal()
                u=(last-direction*last.dot(direction)).normalized()
                v=direction.cross(u)
                rows.append([centre+radius*(math.cos(k*math.pi/4)*u+math.sin(k*math.pi/4)*v)for k in range(8)])
                last=u
            runs.rows(rows,colour)
        arch([(2.324,.212,2.594),(2.324,.262,2.595),(2.368,.224,2.54),(2.417,.203,2.449)],.0067,'RearCable')
        arch([(2.28,.213,2.623),(2.28,.248,2.619),(2.335,.213,2.577),(2.305,.207,2.511)],.003,'RearCable')
        arch([(2.326,.213,2.632),(2.326,.261,2.63),(2.271,.218,2.61),(2.28,.207,2.514)],.0034,'DeckRecess')
        arch([(2.308,.206,2.513),(2.362,.254,2.508),(2.40,.202,2.536),(2.456,.188,2.45)],.0032,'RearCable')
        for x,z,radius in [(2.324,2.594,.0124),(2.28,2.623,.0059),(2.326,2.632,.0057)]:
            runs.rod((x,.212*sg,z),(x,.223*sg,z),radius,'DeckPin',10,tip=radius*.78)
        o=refill(runs)
        for face in o.data.polygons:face.use_smooth=len(face.vertices)==4

def seat():
    # Never change the common gunmetal, woven grain or metal used by other components.
    # Existing webbing UVs, texture and routing are retained.
    clones={}
    def localize(a):
        src=a.name
        tag=src.split('_')[-1]
        if tag in clones:return clones[tag]
        b=a.copy();clones[tag]=b
        b.name='M_TJ_V17_'+tag
        node=b.node_tree.nodes
        main=node['Principled BSDF']
        if tag in ('Web','BlueIron','Gunmetal'):
            lo,hi={'Web':(.80,1.185),'BlueIron':(1.20,1.63),'Gunmetal':(1.04,1.225)}[tag]
            for pos,scale in enumerate([lo,hi]):
                ramp=node['Color Ramp'].color_ramp.elements[pos]
                ramp.color=tuple([q*scale for q in ramp.color[:3]]+[1])
            if tag=='Web':
                main.inputs['Sheen Weight'].default_value=.129
                bump=max([n for n in node if n.type=='BUMP'],key=lambda n:n.inputs['Strength'].default_value)
                bump.inputs['Strength'].default_value=.53
            else:
                main.inputs['Metallic'].default_value=.385 if tag=='BlueIron'else .24
        else:
            assert tag in ('BuckleSpun','BuckleLock','Spun')
            main.inputs['Metallic'].default_value=.674
            main.inputs['Roughness'].default_value=.307 if tag=='Spun'else .36
            v=main.inputs['Base Color']
            assert not v.is_linked
            v.default_value=[min(1,q*(.85 if tag=='Spun'else 1.16))for q in v.default_value[:3]]+[1]
        return b
    choices=['V05_BuckleSpun','V05_BuckleLock','V05_Web','V03_BlueIron','V03_Gunmetal','V03_Spun']
    changes={}
    for k in LOCAL:
        o=obj(k);assert o.data.users==1
        for slot in o.material_slots:
            a=slot.material
            if a.name[5:] in choices:
                m=localize(a)
                changes.setdefault(k,[]).append([a.name,m.name])
                slot.material=m
    assert set(changes)==set(LOCAL),(changes,LOCAL)
    return changes
def apply():
    assert s.frame_current==1
    palette=paint()
    deck()
    tones=seat()
    return dict(casing=HOUSE,shelf_curves=RIBS,finish=tones,swatches=palette,
        visual_basis=['LA-5014 343.40 s','LA-5015 113 s','IAF 32.8 s','WAC open'],
        choices='The stationary lower face, exposed rib bands, end highlights and short curved lines are appearance estimates. Hidden geometry, exact count and side symmetry are uncertain.')
def validate(old,new):
    results={}
    for area,before in old.items():
        now=new[area]
        if area in ('timeline','lighting','eyes'):
            assert now==before
            continue
        assert before.keys()==now.keys()
        diff=sorted(k for k in now if now[k]!=before[k])
        allow={'shapes':HOUSE,'curves':RIBS,'slots':[n for n in HOUSE if n not in ('AftDeck','DeckTrim_L','DeckTrim_R','In_RearCover','In_RearTop')]+LOCAL}.get(area,[])
        assert diff==sorted('SM_TJ_'+k for k in allow),(area,diff,allow)
        results[area]=dict(new=[],changed=diff)
    return results
