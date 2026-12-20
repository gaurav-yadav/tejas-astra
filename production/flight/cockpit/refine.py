"""Author the r04 visual study only, from the saved r03 file in background Blender.

-- trial NAME   saves a single scratch branch inside this project
-- save         saves the r04 study once, without replacing any existing branch

Dimensions below are art coordinates chosen by eye inside this particular mesh.
References and uncertainty are in RESEARCH.md. All faces and fittings are inert.
No runtime, exporter, downloads or live Blender session.
"""
from pathlib import Path
import bpy, bmesh, hashlib, json, math, re, sys
from math import sin, cos, pi, radians, hypot, atan2
from mathutils import Vector as V

base = Path.cwd()
source = Path(bpy.data.filepath)
assert bpy.app.background and source.parent == base/'production/evidence/mac-cockpit-r03'
record = json.loads((source.parent/'study.json').read_text())
master = base/record['source']
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
assert source.name == record['file']
assert digest(source) == record['sha256'] == 'e4e1a6b3b7f8664b90dab1cf8fe48a1a0f8766959c4ab0755efa536aaa7587f8'
assert digest(master) == record['source_sha256']
args = sys.argv[sys.argv.index('--')+1:]
if args==['save']:
    out = base/'production/evidence/mac-cockpit-r04'
else:
    assert len(args)==2 and args[0]=='trial' and re.fullmatch('[a-z0-9]+',args[1])
    out = base/'.research/mac-r04/work'/args[1]
branch = out/'Tejas-Mk1-cockpit-r04.blend'
assert not branch.exists() and not (out/'study.json').exists()
s=bpy.context.scene
assert s.frame_current == 1 and s['Mac study']==source.parent.name
root=s.objects['TJ • Root']
assert root['revision']=='P5-r04'
parent_names=set(o.name for o in s.objects)
interior=bpy.data.collections['11  |  Cockpit study · r03']
A,B,C,D,E=(bpy.data.collections[n] for n in (
    '11A · Shroud and main panel','11B · Display units','11C · Keypad and standbys',
    '11D · Consoles and grips','11E · Recesses and trim'))
F=bpy.data.collections.new('11F · Head box and webbing')
interior.children.link(F)
touched=set()
retired=set()
def strip(*shorts):
    """Retire the superseded shapes in the new copy only."""
    for short in shorts:
        obj=s.objects['SM_TJ_'+short]
        assert obj.parent==root and not obj.animation_data and not obj.children
        retired.add(obj.name)
        bpy.data.objects.remove(obj,do_unlink=True)
def reshape(short,func):
    ob=s.objects['SM_TJ_'+short]
    assert ob.data.users==1 and ob.type=='MESH'
    m=root.matrix_world.inverted()@ob.matrix_world
    iv=m.inverted()
    for vert in ob.data.vertices:
        vert.co=iv@V(func(*(m@vert.co)))
    ob.data.update()
    if ob.name in parent_names:touched.add(ob.name)

# Basic closed-section mesh primitives follow study.py. The r01 generator never runs.
def srgb(h):
    def val(p):
        f=int(p,16)/255
        return f/12.92 if f<=.04045 else ((f+.055)/1.055)**2.4
    return (*(val(h[i:i+2]) for i in (0,2,4)),1)
mats={m.name[11:]:m for m in bpy.data.materials if m.name.startswith('M_TJ_Study_')}
def finish(name,h,rough=.48,metal=.0):
    m=bpy.data.materials.new('M_TJ_Study_'+name);mats[name]=m
    m.diffuse_color=srgb(h)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    return m
class Part:
    def __init__(self,name,group,bevel=.001,space=None):
        self.name=name;self.group=group;self.b=bevel;self.space=space;self.v=[];self.f=[];self.mat=[]
    def place(self,p):return self.space(*p) if self.space else V(p)
    def rows(self,rows,material):
        n=len(rows[0]);start=len(self.v)
        assert all(len(r)==n for r in rows)
        for row in rows:self.v.extend(self.place(p) for p in row)
        faces=[tuple(range(start,start+n))[::-1],tuple(range(len(self.v)-n,len(self.v)))]
        for j in range(len(rows)-1):
            for i in range(n):
                a=start+j*n+i;b=start+j*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
        self.f.extend(faces);self.mat.extend([material]*len(faces))
    def prism(self,outline,w1,w2,material):
        self.rows([[(x,y,z) for x,y in outline] for z in (w1,w2)],material)
    def box(self,x,y,z,w,h,d,material,ch=0,rot=0):
        a=w/2;b=h/2
        outline=[(-a,-b),(a,-b),(a,b),(-a,b)]
        if ch:
            t=min(ch,a*.92,b*.92)
            outline=[(-a+t,-b),(a-t,-b),(a,-b+t),(a,b-t),(a-t,b),(-a+t,b),(-a,b-t),(-a,-b+t)]
        self.prism([(x+u*cos(rot)-v*sin(rot),y+v*cos(rot)+u*sin(rot)) for u,v in outline],z-d/2,z+d/2,material)
    def cyl(self,x,y,z,r,d,material,n=12,top=None):
        self.rows([[(x+rr*cos(i*2*pi/n),y+rr*sin(i*2*pi/n),zz)for i in range(n)]for rr,zz in ((r,z-d/2),(top or r,z+d/2))],material)
    def loft(self,sections,material,n=12):
        self.rows([[(x+rx*cos(i*2*pi/n),y+ry*sin(i*2*pi/n),z)for i in range(n)]for x,y,z,rx,ry in sections],material)

    def rod(self,a,b,r,material,sides=12,tip=None):
        a,b=V(a),V(b)
        tangent=(b-a).normalized()
        u=tangent.orthogonal().normalized()
        v=tangent.cross(u).normalized()
        self.rows([[c+rad*(u*cos(i*2*pi/sides)+v*sin(i*2*pi/sides)) for i in range(sides)]
                   for c,rad in [(a,r),(b,tip or r)]],material)
    def bar(self,a,b,w,z,d,material):
        # Rectangular rail within the outline plane.
        dx,dy=b[0]-a[0],b[1]-a[1]
        self.box((a[0]+b[0])/2,(a[1]+b[1])/2,z,hypot(dx,dy),w,d,
                 material,min(w*.22,.002),atan2(dy,dx))
    def ring(self,x,y,z,r,inside,depth,material,n=16):
        start=len(self.v)
        for rr,zz in [(r,z-depth*.5),(r,z+depth*.5),(inside,z+depth*.5),(inside,z-depth*.5)]:
            for i in range(n):
                self.v.append(self.place((x+rr*cos(i*2*pi/n),y+rr*sin(i*2*pi/n),zz)))
        for j in range(4):
            for i in range(n):
                ix=(i+1)%n
                self.f.append(tuple(start+a*n+b for a,b in [(j,i),(j,ix),((j+1)%4,ix),((j+1)%4,i)]))
                self.mat.append(material)
    def finish(self):
        name='SM_TJ_In_'+self.name
        if name in s.objects:
            assert name in record['interior'] and name not in touched
            strip('In_'+self.name)
            retired.remove(name)
            touched.add(name)
        me=bpy.data.meshes.new('Interior · '+self.name)
        pivot=V(tuple((min(v[i] for v in self.v)+max(v[i] for v in self.v))/2 for i in range(3)))
        me.from_pydata([v-pivot for v in self.v],[],self.f)
        keys=list(dict.fromkeys(self.mat))
        for k in keys:me.materials.append(mats[k])
        for f,m in zip(me.polygons,self.mat):f.material_index=keys.index(m)
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(edge.is_manifold for edge in bm.edges) and all(f.calc_area()>1.e-10 for f in bm.faces),name
        bm.to_mesh(me);bm.free();me.update()
        o=bpy.data.objects.new(name,me);self.group.objects.link(o);o.parent=root;o.location=pivot
        if self.b:
            b=o.modifiers.new('Soft edge','BEVEL');b.width=self.b;b.segments=2;b.harden_normals=True
            b.limit_method='ANGLE';b.angle_limit=.49
            n=o.modifiers.new('Broad faces','WEIGHTED_NORMAL');n.keep_sharp=True;n.weight=45
        return o
def plane(x,z,tilt=11,y=0):
    a=radians(tilt)
    return lambda u,v,d:V((x+v*sin(a)-d*cos(a),y-u,z+v*cos(a)+d*sin(a)))
panel=plane(3.422,2.38)

# Visual materials for new parts only. No changes to the exterior paint or glass.
for spec in [('Gunmetal','262E35',.39,.35),('Oxide','3A444C',.42,.27),
             ('Lacquer','151F26',.25,.26),('RubberLip','30363C',.72),
             ('Spun','838D92',.32,.72),('Pearl','ABB9BA',.34,.12),
             ('Smoke','262F32',.19,.42),('BlueBlack','171E25',.54,.13),
             ('StripLens','37413A',.24,.31),('LCD','23302F',.19,.32),('LCDedge','535A4E',.35,.3),
             ('GreyKey','515C60',.48),('CoolKey','41566C',.39),
             ('SeaKey','325051',.47),('BrickKey','623D3E',.56),
             ('GreyBlue','919DA0',.5,.13),('Chalk','B1B7B4',.44),
             ('EdgeLit','626B71',.23,.53)]:
    finish(*spec)
def side(sign,depth=0):
    return lambda x,z,d:V((x,sign*(depth+d),z))

def truss(p,outline,holes,a,b,material):
    """Extrude a continuous plate with real negative space between the ribs."""
    from mathutils.geometry import tessellate_polygon
    rings=[outline]+holes
    loops=[];index={};count=0;start=len(p.v)
    for verts in rings:
        ring=[V((x,y,0)) for x,y in verts]
        loops.append(ring)
        for v in ring:
            index[tuple(v)] = count
            count+=1
    for w in (a,b):
        p.v.extend(p.place((x,y,w)) for verts in rings for x,y in verts)
    off=0
    def face(*inds):
        p.f.append(tuple(start+i for i in inds));p.mat.append(material)
    for ring in loops:
        for i in range(len(ring)):
            j=(i+1)%len(ring)
            face(off+i,off+j,off+j+count,off+i+count)
        off+=len(ring)
    for tri in tessellate_polygon(loops):
        ids=[v if isinstance(v,int) else index[tuple(v)] for v in tri]
        face(*ids)
        face(*(count+i for i in reversed(ids)))

def rolled(poly,r=.0018):
    # Corner softening in the section, with generous corners for painted lips.
    ring=list(map(V,poly))
    ans=[]
    for i,v in enumerate(ring):
        a,b=ring[i-1]-v,ring[(i+1)%len(ring)]-v
        t=min(r,a.length*.36,b.length*.36)
        a,b=v+a.normalized()*t,v+b.normalized()*t
        ans.extend([tuple(a),tuple((a+b)*.25+v*.5),tuple(b)])
    return ans

# A1–3, D1 and F1–2. Keep the original panels under the shroud. Pull the
# visible top of the three old fairings down together, preserving their order.
def deck(x,y,z):
    return (x,y,z-.050*max(0,min(1,(z-2.421)/.165)))
for item in ('Brow','GlareShield','Coaming'):
    reshape(item,deck)
strip('BrowEdge_L','BrowEdge_R','CabinBrowLayer',
      'CabinUpperBorder_L','CabinUpperBorder_R','CabinGlassRim_L','CabinGlassRim_R')

# The same single clear face survives in the branch. Re-angle its six corners.
o=s.objects['SM_TJ_CabinGlassEdge']
vertmap=[(3.521,-.085,2.558),(3.521,.085,2.558),
         (3.435,.084,2.717),(3.432,.073,2.722),
         (3.432,-.073,2.722),(3.435,-.084,2.717)]
xf=o.matrix_world.inverted()@root.matrix_world
for v,point in zip(o.data.vertices,vertmap):v.co=xf@V(point)
o.data.update();touched.add(o.name)
pane=bpy.data.materials['M_TJ_CabinGlint'].copy()
pane.name='M_TJ_Study_Combiner'
nt=pane.node_tree
nt.nodes['Transparent BSDF'].inputs[0].default_value=(.942,.902,.934,1)
nt.nodes['Map Range'].inputs['To Min'].default_value=.038
nt.nodes['Map Range'].inputs['To Max'].default_value=.18
o.material_slots[0].link='OBJECT';o.material_slots[0].material=pane

# Continuous cut-out sidewalls. The viewer can actually look through the struts.
# The diagonal follows the blank pane. Oblique photo 10 shows irregular
# relieved plates, with two openings on the aft edge and three ahead.
outline=[(3.369,2.548),(3.529,2.548),(3.535,2.560),(3.535,2.605),
         (3.540,2.615),(3.499,2.713),(3.487,2.722),(3.400,2.722),
         (3.394,2.712),(3.391,2.699),(3.379,2.687),(3.370,2.573)]
holes=[[(3.380,2.566),(3.399,2.561),(3.484,2.561),(3.449,2.626),(3.384,2.597)],
       [(3.387,2.611),(3.455,2.642),(3.415,2.698),(3.394,2.682)],
       [(3.436,2.707),(3.485,2.707),(3.499,2.678),(3.462,2.663)],
       [(3.468,2.651),(3.504,2.666),(3.523,2.620),(3.491,2.611)],
       [(3.496,2.599),(3.526,2.607),(3.524,2.565),(3.515,2.565)]]
for sg,tag in [(1,'L'),(-1,'R')]:
    p=Part('Brace_'+tag,A,.001,side(sg,.085))
    truss(p,rolled(outline,.0031),[rolled(q,.007) for q in holes],-.0028,.003,'Gunmetal')
    p.finish()
    p=Part('BraceFlanges_'+tag,A,.00065,side(sg,.085))
    p.bar((3.374,2.559),(3.384,2.688),.005,.0002,.009,'Lacquer')
    p.bar((3.506,2.557),(3.421,2.714),.011,.0035,.0015,'Oxide')
    p.bar((3.517,2.561),(3.434,2.711),.004,-.003,.0016,'Lacquer')
    for j in range(1,7):
        p.cyl(3.506-j*.0121,2.557+j*.0224,.0045,.0011,.0008,'BlueBlack',8)
    p.box(3.449,2.552,0,.174,.013,.021,'BlueBlack',.004)
    p.box(3.377,2.553,.002,.026,.017,.019,'Gunmetal',.005)
    p.box(3.405,2.714,0,.016,.013,.011,'Gunmetal',.004)
    p.box(3.491,2.714,0,.014,.013,.011,'Gunmetal',.004)
    for x,z,r in [(3.375,2.573,.0034),(3.378,2.604,.003),(3.381,2.645,.0032),(3.384,2.681,.0034),
                  (3.405,2.714,.0042),(3.492,2.714,.0039),(3.522,2.648,.003),
                  (3.523,2.565,.0034),(3.377,2.553,.0049)]:
        p.cyl(x,z,.0045,r,.0048,'Black')
        p.cyl(x,z,.007,r*.68,.0016,'Spun',10)
        p.cyl(x,z,.0079,r*.31,.0007,'Bezel',6)
    p.finish()
p=Part('TopRails',A,.00095)
p.box(3.405,0,2.716,.011,.177,.006,'Gunmetal',.002)
p.box(3.490,0,2.718,.009,.175,.005,'Oxide',.002)
for sg in (-1,1):
    p.rod((3.404,sg*.060,2.715),(3.405,sg*.085,2.695),.0024,'Oxide',8)
    p.cyl(3.404,sg*.085,2.722,.0037,.003,'Spun')
p.finish()

# A3. A shallow well and a single rounded lip over the keys replace the
# floating shelf, slotted rectangle and disconnected blocks on r03.
p=Part('Projector',A,.0017)
p.box(3.466,0,2.535,.193,.187,.022,'BlueBlack',.016)
p.box(3.456,0,2.545,.185,.182,.008,'Gunmetal',.012)
p.box(3.455,0,2.549,.146,.148,.004,'Black',.018)
p.box(3.457,0,2.551,.127,.139,.0022,'LCD',.022)
for sg in (-1,1):
    p.box(3.445,.093*sg,2.528,.148,.008,.036,'Bezel',.004)
    p.box(3.481,.096*sg,2.529,.035,.006,.032,'Oxide',.002)
p.finish()
p=Part('Shade',A,.0016,panel)
for sg in (-1,1):
    # A continuous folded shroud with a thin return and no mitre spikes.
    outside=[(.087,.152),(.189,.152),(.197,.151),(.204,.147),(.209,.141),
             (.264,.065),(.271,.052),(.273,.039),(.273,-.083)]
    inside=[(.087,.140),(.187,.140),(.193,.139),(.197,.136),(.201,.131),
            (.254,.059),(.259,.049),(.260,.038),(.260,-.083)]
    mid=[(x*.34+a*.66,y*.34+b*.66) for (x,y),(a,b) in zip(outside,inside)]
    p.prism([(sg*x,y)for x,y in outside+inside[::-1]],-.018,.040,'Hood')
    p.prism([(sg*x,y)for x,y in mid+inside[::-1]],.038,.043,'Seal')
p.finish()
p=Part('CombinerFoot',A,.0025)
p.rows([[(x,y,z) for y,z in [(-w+.009,a),(w-.009,a),(w,a+.016),(w,b-.006),
                 (w-.006,b),(-w+.006,b),(-w,b-.006),(-w,a+.016)]]
        for x,w,a,b in [(3.333,.077,2.372,2.547),(3.386,.081,2.366,2.546),
                        (3.432,.081,2.365,2.541),(3.483,.081,2.398,2.535)]],'BlueBlack')
p.box(3.366,0,2.541,.039,.176,.021,'Gunmetal',.008)
p.finish()
p=Part('Lip',A,0,plane(3.318,2.544,0))
# A narrow, rounded central crest blends into the broad rolled lip.
half=[(.000,-.0130),(.057,-.0130),(.068,-.0129),(.073,-.0117),
      (.076,-.0090),(.077,-.0055),(.077,.0080),(.0765,.0115),
      (.074,.0145),(.071,.0159),(.066,.0163),(.042,.0163),
      (.037,.0166),(.033,.0178),(.030,.0208),(.027,.0265),
      (.020,.0400),(.017,.0470),(.014,.0515),(.010,.0545),(.005,.0561),(.000,.0566)]
front=half+[(-u,v) for u,v in half[-2:0:-1]]
# Keep the shoulder highlight continuous at oblique camera angles.
def lip_loop(d,offset):
    loop=[]
    for j,(u,v) in enumerate(front):
        a,b=V(front[j-1]),V(front[(j+1)%len(front)])
        m=(V((u,v))-a).normalized()+(b-V((u,v))).normalized()
        n=V((-m.y,m.x)).normalized()
        loop.append((u+n.x*offset,v+n.y*offset,d))
    return loop
p.rows([lip_loop(d,off) for d,off in [(-.053,.003),(-.050,0),(.0005,0),(.005,.0008),
        (.0085,.0030),(.0105,.0055),(.0110,.0080)]],'RubberLip')
lip=p.finish()
for poly in lip.data.polygons:poly.use_smooth=True
p=Part('Crest',A,.0018)
p.rod((3.342,0,2.584),(3.372,0,2.584),.0144,'RubberLip',28)
p.rod((3.365,0,2.584),(3.386,0,2.584),.0146,'Gunmetal',24)
p.rod((3.386,0,2.584),(3.387,0,2.584),.0102,'LCD',20)
p.box(3.327,0,2.532,.020,.149,.005,'Black',.0024)
p.finish()

# A little more daylight below the upper span. Anchor the feet.
bpy.context.view_layer.update()
for name in ['CabinGlassEdge','In_TopRails','In_Brace_L','In_Brace_R',
             'In_BraceFlanges_L','In_BraceFlanges_R']:
    reshape(name,lambda x,y,z:(x,y,z+max(0,z-2.551)*.088))

# Stand-off side cheeks and the stepped underside visible in photo 10.
for sign,tag in [(1,'L'),(-1,'R')]:
    p=Part('HousingSide_'+tag,A,.0014,side(sign))
    p.prism([(3.324,2.394),(3.339,2.378),(3.393,2.373),(3.407,2.385),(3.407,2.533),
             (3.372,2.548),(3.341,2.544),(3.339,2.516)],.076,.081,'Gunmetal')
    p.prism([(3.345,2.426),(3.394,2.412),(3.398,2.484),(3.354,2.482)],.081,.083,'BlueBlack')
    p.box(3.377,2.511,.084,.047,.034,.004,'Black',.004)
    p.box(3.377,2.511,.086,.039,.026,.003,'Bezel',.005)
    p.bar((3.337,2.414),(3.356,2.534),.007,.084,.005,'Oxide')
    for x,z in [(3.338,2.414),(3.344,2.451),(3.350,2.491),(3.355,2.532),(3.391,2.460)]:
        p.cyl(x,z,.0845,.004,.005,'Oxide')
        p.cyl(x,z,.087,.0023,.0025,'Spun',10)
    p.finish()

# D3 gives the key groups and A2/A3 their handedness. No functions assigned.
face=plane(3.340,2.462,6)
p=Part('KeypadHousing',C,.00145,face)
p.box(0,0,.007,.153,.132,.024,'Black',.004)
p.box(0,-.001,.018,.148,.126,.006,'Gunmetal',.0025)
p.box(0,-.0005,.021,.145,.120,.0024,'BlueBlack',.002)
p.box(.0146,.0025,.022,.079,.078,.004,'Lacquer',.0035)
p.box(.0146,.0025,.024,.074,.073,.0025,'LCDedge',.003)
p.box(.0146,.0025,.025,.071,.070,.0026,'LCD',.002)
for sign in (-1,1):
    p.box(sign*.074,.017,.013,.008,.024,.009,'Oxide',.0008)
    p.cyl(sign*.075,.018,.018,.00245,.003,'Spun')
p.finish()
p=Part('KeypadButtons',C,.00048,face)
outline=Part('KeyCollars',C,.00023,face)
marks=Part('KeyMarks',C,.000085,face)
def button(x,y,mat,shape='s',angle=0):
    if shape=='o':
        for part,z,r,d,m in [(outline,.0229,.00680,.0017,'EdgeLit'),(p,.02465,.00612,.0034,mat)]:
            part.cyl(x,y,z,r,d,m,16)
    elif shape=='arrow':
        a,b=cos(angle),sin(angle)
        for part,z,r,m in [(outline,.0237,1.09,'EdgeLit'),(p,.0263,.94,mat)]:
            q=[(-6.3,-5.75),(6.3,-5.75),(6.3,-3.7),(1.4,6.35),(-1.4,6.35),(-6.3,-3.7)]
            part.prism([(x+(a*u-b*v)*r*.001,y+(b*u+a*v)*r*.001) for u,v in q],.0223,z,m)
        for u,v,w,h,rot in [(0,-.5,.84,6.5,0),(-1.05,1.51,.83,3.25,-.68),(1.05,1.51,.83,3.25,.68)]:
            marks.box(x+(a*u-b*v)*.001,y+(b*u+a*v)*.001,.0264,w*.001,h*.001,.00028,'Chalk',rot=angle+rot)
    else:
        outline.box(x,y,.0229,.01315,.01315,.0016,'EdgeLit',.00165)
        p.box(x,y,.02455,.01195,.01195,.0035,mat,.00165)

for j in range(9):
    button(-.064+.016*j,.0505,('SeaKey','GreyKey','SeaKey','BrickKey','BrickKey','BrickKey',
              'SeaKey','GreyKey','CoolKey')[j],'o' if j in (0,1,2,6,7) else 's')
for row in range(5):
    z=.0345-.016*row
    for j in range(3):
        u=-.064+j*.016
        if row==4 and j==1:
            button(u,z,'CoolKey','arrow')
        elif row<3 or j==1:
            button(u,z,'BrickKey' if row<3 else 'GreyKey')
        else:
            button(u,z,'CoolKey' if row==3 else 'SeaKey','o')
    button(.064,z,'CoolKey' if row<3 else 'GreyKey','s' if row<2 else 'o')
for j in range(9):
    u=-.064+j*.016
    if j<3:
        button(u,-.0455,'CoolKey','arrow',[pi/2,pi,-pi/2][j])
    elif j==3:
        button(u,-.0455,'BrickKey','o')
    else:
        button(u,-.0455,'GreyKey')
for j,mask in enumerate(['bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abfgcd','abcdef']):
    row,col=divmod(j,3)
    if j==9:col=1
    u=-.064+col*.016;v=.0345-row*.016
    for segment in mask:
        a,b,w,h={'a':(0,3,3.5,.68),'b':(1.85,1.48,.7,2.75),'c':(1.85,-1.48,.7,2.75),
             'd':(0,-3,3.5,.68),'e':(-1.85,-1.48,.7,2.75),'f':(-1.85,1.48,.7,2.75),'g':(0,0,3.5,.68)}[segment]
        marks.box(u+a*.001,v+b*.001,.02642,w*.001,h*.001,.00032,'Chalk')
for row in (1,2):
    marks.box(.064,.0345-.016*row,.02645,.0059,.0007,.00035,'Chalk')
    if row==1:marks.box(.064,.0345-.016*row,.02645,.0007,.0059,.00035,'Chalk')
for x1,x2,y in [(-.071,-.025,.0426),(-.024,.055,.0426),(-.071,-.025,-.0374),(.009,.071,-.0374),(-.072,.072,-.0547)]:
    outline.box((x1+x2)/2,y,.02255,x2-x1,.0006,.001,'Spun')
for x,z,h in [(-.024,.009,.065),(.056,.003,.078),(.008,-.045,.015)]:
    outline.box(x,z,.02255,.00058,h,.001,'Spun')
p.finish();outline.finish();marks.finish()
p=Part('LowerBead',C,.00085,face)
p.box(0,-.0645,.018,.149,.005,.012,'Gunmetal',.0016)
p.box(0,-.074,.008,.134,.018,.016,'Bezel',.002)
for i,x in enumerate([-.057,-.041,-.020,.002,.024,.053]):
    r=.0055 if i<2 or i==5 else .0076
    p.cyl(x,-.073,.0165,r,.004,'Spun',16)
    p.cyl(x,-.073,.020,r*.79,.006,'Black' if i!=5 else 'LCDedge',16)
    if i in [2,3,4]:
        p.cyl(x,-.073,.024,.0052,.006,'Gunmetal' if i!=2 else 'BrickKey',14,.0049)
        p.box(x+.0006,-.071,.0272,.00085,.0047,.0008,'Pearl',rot=-.48)
    elif i<2:
        p.cyl(x,-.073,.024,.0024,.007,'Oxide')
p.finish()

# Compare the lip in the over-shoulder shot and check eye-level readability.
# Keep the display planes fixed. Narrow the housing and reduce its forward throw.
bpy.context.view_layer.update()
def taper(x,y,z):
    return (x+.255*max(0,3.413-x),y*.920,2.532+(z-2.531)*.918)
for label in ['KeypadHousing','KeypadButtons','KeyCollars','KeyMarks','LowerBead',
              'HousingSide_L','HousingSide_R','CombinerFoot','Lip','Crest']:
    reshape('In_'+label,taper)

# One configuration for 09 and 10. Two small stacked windows outboard of each
# main display. A2 establishes the right side. The left follows E1 provisionally.
for sg,tag in [(-1,'L'),(1,'R')]:
    u=sg*.141
    p=Part('Standby_'+tag,C,.001,panel)
    p.box(u,.096,.012,.075,.071,.011,'Gunmetal',.003)
    p.box(u,.096,.018,.066,.063,.005,'Black',.003)
    p.box(u,.096,.021,.059,.056,.0026,'Smoke',.002)
    p.box(u,.096,.022,.056,.053,.0019,'DarkGlass',.002)
    for row in (-1,0,1):
        p.box(u+sg*.034,.096+.012*row,.019,.004,.007,.0033,'Oxide',.0007)
    for i in (-1,1):
        for j in (-1,1):
            p.cyl(u+i*.0335,.096+j*.031,.0185,.0022,.0025,'Spun')
    p.finish()
    p=Part('WindowStrip_'+tag,C,.0007,panel)
    w=sg*.2407
    p.box(w,-.009,.011,.032,.117,.009,'Bezel',.0022)
    p.box(w,-.009,.016,.030,.114,.005,'Black',.0015)
    for idx in (1,-1):
        centre=-.009+idx*.0266
        p.box(w,centre,.019,.018,.046,.002,'Gunmetal',.0014)
        p.box(w,centre,.0202,.0155,.043,.002,'StripLens',.0007)
        for lane in (-1,1):
            for j in (-1,0,1):
                p.box(w+lane*.0121,centre+j*.012,.0205,.00365,.0078,.004,'Tag',.00045)
    for x in (-.013,.013):
        for y in (-.064,.046):
            p.cyl(w+x,y,.0172,.00148,.0028,'Spun',8)
    p.box(w,-.009,.0195,.011,.003,.0035,'Oxide')
    p.finish()
    # The two upper switch surrounds differ. No text or behaviour inferred.
    p=Part('ShoulderKeys_'+tag,C,.00078,panel)
    if tag=='L':
        for j in range(3):
            a=.114+j*.018
            p.box(-a,.054,.012,.015,.009,.010,'Bezel',.0012)
            p.box(-a,.054,.018,.009,.005,.004,'GreyKey',.001)
        p.box(-.188,.077,.012,.017,.021,.010,'Gunmetal',.0016)
        p.cyl(-.188,.077,.018,.0058,.007,'Black')
        p.box(-.188,.078,.022,.003,.008,.003,'Amber',.0008,-.25)
    else:
        for j in range(2):
            z=.092-.022*j
            p.box(.189,z,.012,.017,.020,.009,'Gunmetal',.002)
            p.box(.189,z,.017,.013,.015,.004,'BrickKey' if not j else 'Black',.0012)
        p.box(.140,.054,.012,.065,.010,.009,'Black',.001)
    for i in [-1,1]:
        x=sg*(.241+i*.0065)
        p.box(x,-.083,.011,.012,.021,.007,'Oxide',.001)
        p.cyl(x,-.083,.017,.0048,.009,'Gunmetal')
        p.box(x,-.081,.0215,.001,.005,.00075,'Pearl',rot=.25)
    for x,y in ((.249,-.097),(.242,.056),(.182,.115),(.090,.118),(.211,.064)):
        p.cyl(x*sg,y,.009,.0025,.0024,'Spun',12)
        p.cyl(x*sg,y,.0103,.001,.0006,'Oxide',6)
    p.finish()

# E1/10 show raised corner ears and circular side keys. Preserve the exact
# active squares, their packed images and the centres of the inherited bezels.
for tag,x,y,d,w,active in [('left',-.151,-.025,.008,.145,.1145),
                           ('right',.151,-.025,.008,.145,.1145),
                           ('centre',0,-.104,.016,.140,.110)]:
    def frame(u,v,z):return panel(x+u,y+v,z+d)
    p=Part('Keys_'+tag,B,.00042,frame)
    ends=Part('EndCaps_'+tag,B,.00085,frame)
    k=w*.5-.0063
    for i in (-1,1):
        for j in range(-2,3):
            t=j*active*.177
            p.box(t,i*k,.0194,.011,.0083,.0034,'Oxide',.001)
            p.box(t,i*k,.0214,.0081,.0066,.0046,'Pearl',.00095)
            p.cyl(i*k,t,.0189,.0047,.0037,'BlueBlack',14)
            p.cyl(i*k,t,.0206,.00393,.0028,'Spun',14)
            p.cyl(i*k,t,.022,.0031,.0027,'Black',14)
        for j in (-1,1):
            q=i*(w*.5-.0069)
            top=w*.5
            ends.prism([(q+i*a,j*(top+b)) for a,b in [(-.007,-.010),(-.006,.001),(-.004,.0065),
                        (.004,.0065),(.007,.001),(.007,-.015),(-.007,-.015)]],.005,.026,'Bezel')
            ends.box(q,j*(top-.005),.025,.009,.015,.005,'Gunmetal',.0015)
            ends.cyl(q,j*(top-.003),.028,.0032,.004,'Spun',12)
            ends.cyl(q,j*(top-.003),.0305,.0025,.002,'Oxide',8)
            ends.box(q,j*(top-.003),.0317,.0036,.00068,.0004,'Graphite',rot=.7)
            p.cyl(i*k,j*.052,.0197,.00225,.005,'Spun',10)
            p.cyl(i*k,j*.052,.023,.0013,.002,'Gunmetal',8)
            p.box(i*.053,j*k,.0197,.007,.008,.0044,'Oxide',.001)
            p.box(i*.053,j*k,.0225,.0045,.0045,.002,'GreyKey',.0008)
    p.finish();ends.finish()

# Visible dark, mirror-like fittings on the inner bow in A1–A3. No rendered
# instrument imagery or mirror system. Centre and right observed, left inferred.
finish('DarkSilver','353F42',.134,.81)
finish('OuterRim','606F73',.31,.48)
canopy_parent=s.objects['SM_TJ_CanopyArchLiner'].parent
def on_bow(ob):
    bpy.context.view_layer.update()
    keep=ob.matrix_world.copy()
    ob.parent=canopy_parent;ob.matrix_world=keep
    ob['note']='Decorative only. Follows the existing canopy parent.'
def mirror(side_id,sg,cy,cz,angle,w,h,bend):
    a=radians(angle)
    sign=sg or 1
    def local(u,v,d):
        z=v-bend*(2*u/w)**2
        return V((3.449-d-u*(.126 if sg else 0)-v*(.09 if sg else .159),
                  -cy-sign*(u*cos(a)-z*sin(a)),cz+u*sin(a)+z*cos(a)))
    def rim(p,xrad,yrad,d1,d2,key):
        # A thin convex edge with lightly rolled corners.
        fr=w*.5-xrad;to=h*.5-yrad
        rx=.012 if not sg else .016
        xy=[(fr-rx,-to),(-fr+rx,-to),(-fr+.003,-to+.004),(-fr,-to+.010),
            (-fr,to-.010),(-fr+.003,to-.004),(-fr+rx,to),(fr-rx,to),
            (fr-.003,to-.004),(fr,to-.010),(fr,-to+.010),(fr-.003,-to+.004)]
        edge=rolled(xy,.005)
        # The long edges follow the curvature of the bow.
        samples=[]
        for i,q in enumerate(edge):
            end=edge[(i+1)%len(edge)]
            count=9 if abs(q[0]-end[0])>.08 else 1
            for j in range(count):
                t=j/count
                samples.append(tuple((1-t)*V(q)+t*V(end)))
        p.prism(samples,d1,d2,key)
    p=Part('Visor_'+side_id,E,.0007,local)
    rim(p,0,0,-.010,.001,'Black')
    rim(p,.001,.001,.0005,.002,'OuterRim')
    rim(p,.0028,.0028,.0017,.0032,'DarkSilver')
    on_bow(p.finish())
    # Short necks meet the arch. Both ends of the thin frame remain free.
    p=Part('VisorMount_'+side_id,E,.0012)
    if sg:
        end=V((3.48,-sg*.296,2.632))
    else:
        end=V((3.48,0,2.793))
    start=local(0,.009,-.005)
    p.rod(start,end,.009,'Gunmetal',12,.012)
    p.rod(end.lerp(start,.44),end,.014,'BlueBlack')
    p.rod(start.lerp(end,.16),start.lerp(end,.33),.012,'Oxide')
    on_bow(p.finish())
mirror('C',0,0,2.777,0,.139,.041,.005)
for sg,tag in [(-1,'L'),(1,'R')]:
    mirror(tag,sg,sg*.276,2.623,-53,.183,.045,.010)

# B2 and the lower half of the oblique panel photograph. A broad asymmetric cap,
# curved overhanging front wall and a creased boot. Hidden surfaces are estimates.
for spec in [('Bakelite','262D32',.37,.15),('GraphiteCap','393F45',.34,.26),
             ('DarkRubber','1E2226',.64),('Gaiter','313137',.61),
             ('DustBlue','536E7F',.39),('Linen','807861',.78)]:
    finish(*spec)
def power(v,a):
    return math.copysign(abs(v)**a,v)
def shell(p,levels,material,n=28):
    # x, y, z, radii, exponent, slight lateral fall, fore-aft rake.
    rings=[]
    for x,y,z,rx,ry,e,lat,fore in levels:
        pts=[]
        for j in range(n):
            a=2*pi*j/n;u=power(cos(a),e);v=power(sin(a),e)
            pts.append((x+rx*u,y+ry*v,z+lat*v+fore*u))
        rings.append(pts)
    p.rows(rings,material)
def smooth(p):
    obj=p.finish()
    for f in obj.data.polygons:f.use_smooth=len(f.vertices)<6
    return obj

p=Part('GripPlinth',D,.0012)
p.box(3.289,0,2.161,.120,.113,.050,'Graphite',.009)
p.box(3.289,0,2.187,.118,.111,.011,'Oxide',.007)
p.box(3.289,0,2.193,.113,.104,.005,'Gunmetal',.006)
p.box(3.289,0,2.195,.103,.095,.004,'Seal',.007)
for sx in (-1,1):
    for sy in (-1,1):
        x=3.289+sx*.049;y=sy*.045
        p.cyl(x,y,2.196,.0039,.003,'Spun',12)
        p.cyl(x,y,2.1977,.0023,.001,'Graphite',6)
p.finish()
p=Part('Boot',D,0)
# Offset creases and broad planar folds, avoiding stacked cones.
rings=[]
for x,z,rx,ry,e,crease in [(3.287,2.195,.049,.044,.43,0),(3.287,2.199,.049,.044,.45,.11),
              (3.284,2.206,.042,.038,.61,.83),(3.278,2.219,.029,.026,.75,1),
              (3.275,2.225,.025,.023,.81,.62),(3.273,2.229,.023,.021,.9,.18),
              (3.272,2.235,.022,.021,.94,0)]:
    row=[]
    for j in range(36):
        a=j*pi/18
        fold=1+crease*(.094*sin(6*a+z*34)+.05*cos(9*a+.89)+.043*sin(3*a))
        row.append((x+rx*power(cos(a),e)*fold,ry*power(sin(a),e)*fold,
                    z+crease*(.0025*sin(5*a)+.003*cos(4*a+1.1))))
    rings.append(row)
p.rows(rings,'Gaiter')
smooth(p)
p=Part('BootBand',D,.0008)
p.rod((3.274,0,2.229),(3.271,0,2.237),.0225,'DarkRubber',24,.0218)
p.rod((3.273,0,2.231),(3.272,0,2.233),.0231,'Oxide',24,.0227)
p.finish()

p=Part('CentreGrip',D,0)
shell(p,[(3.272,.000,2.229,.017,.017,.91,0,0),
         (3.269,.000,2.236,.018,.018,.88,0,0),
         (3.264,.000,2.240,.022,.026,.70,0,.001),
         (3.260,-.002,2.244,.024,.028,.66,-.001,.001),
         (3.257,-.002,2.249,.024,.028,.68,-.001,.001),
         (3.254,-.001,2.256,.020,.022,.80,-.001,.001),
         (3.249,-.001,2.268,.017,.016,.87,.000,.001),
         (3.243,.000,2.282,.016,.015,.92,.001,.002),
         (3.239,.000,2.296,.016,.016,.92,.002,.002),
         (3.236,.001,2.306,.018,.018,.92,.003,.002),
         (3.235,.002,2.317,.019,.020,.84,.003,.002),
         (3.235,.002,2.320,.018,.020,.83,.003,.002)],'Bakelite')
smooth(p)
p=Part('GripCap',D,0)
shell(p,[(3.235,.001,2.300,.016,.015,.83,.000,.000),
         (3.232,.003,2.306,.019,.020,.78,-.002,.002),
         (3.231,.003,2.313,.022,.029,.70,-.003,.004),
         (3.230,.002,2.317,.024,.036,.56,-.004,.004),
         (3.229,.001,2.321,.025,.039,.52,-.006,.003),
         (3.230,.000,2.329,.025,.039,.52,-.007,.002),
         (3.231,-.001,2.336,.024,.037,.55,-.007,.001),
         (3.231,-.002,2.342,.021,.033,.64,-.006,0),
         (3.232,-.005,2.346,.017,.025,.70,-.004,0),
         (3.233,-.007,2.347,.012,.020,.78,-.003,0)],'GraphiteCap',36)
smooth(p)
p=Part('GripCrown',D,.00073)
p.prism([(3.209,-.016),(3.210,-.024),(3.217,-.029),(3.245,-.025),
         (3.247,-.008),(3.224,-.008),(3.217,-.009)],2.342,2.350,'Oxide')
p.box(3.227,-.018,2.350,.021,.011,.0026,'Black',.0025,.10)
p.box(3.228,-.018,2.352,.012,.010,.0032,'Gunmetal',.002,.1)
for j in range(4):
    p.box(3.225+.002*j,-.018,2.3537,.00095,.009,.0009,'Oxide',.00026,.10)
for x,y,z in [(3.217,-.004,2.345),(3.242,-.004,2.345)]:
    p.cyl(x,y,z,.0021,.0026,'Spun')
    p.cyl(x,y,z+.0014,.001,.00085,'Black',6)
p.box(3.212,-.027,2.340,.014,.011,.0041,'DustBlue',.0018,.21)
p.box(3.215,-.027,2.344,.018,.0114,.004,'Gunmetal',.002,.21)
p.finish()

# Stagger the three visible bosses. The centre has a shallow polygonal cap.
p=Part('ThumbRest',D,.00048,plane(3.208,2.325,16))
p.box(.004,.002,-.006,.039,.037,.016,'Bakelite',.011,.19)
p.cyl(.004,.005,.002,.015,.007,'DarkRubber',28)
p.cyl(.004,.005,.0051,.014,.005,'Graphite',28)
p.cyl(.004,.005,.0074,.0118,.0025,'Bakelite',28)
p.box(.004,.005,.010,.015,.015,.005,'Oxide',.0035,.18)
for j in range(5):
    p.box(.004-.00029*(j-2),.005+.00172*(j-2),.0124,.012,.0008,.0009,'Gunmetal',.00022,.18)
p.cyl(.004,.005,.013,.0015,.0012,'Spun',10)
p.cyl(-.023,-.003,.000,.0117,.006,'DarkRubber',20)
p.cyl(-.023,-.003,.005,.0085,.007,'Black',16)
p.cyl(-.023,-.003,.011,.0069,.007,'Gunmetal',12,.008)
p.cyl(-.023,-.003,.014,.0078,.0036,'Graphite',20)
for i in range(4):
    a=pi*.5*i
    p.box(-.023+.0046*cos(a),-.003+.0046*sin(a),.015,.0064,.0058,.0033,'GraphiteCap',.0015,a)
p.cyl(-.023,-.003,.0155,.0044,.0022,'Bakelite',16)
p.cyl(-.023,-.003,.0165,.0014,.0012,'Spun',10)
p.cyl(-.014,-.022,-.011,.0076,.028,'Bakelite',16,.0067)
p.cyl(-.014,-.022,.0035,.0054,.005,'Black',16)
p.cyl(-.014,-.022,.007,.0034,.005,'Oxide',14)
p.finish()

# Seat silhouette. B1 gives the inclined cushion and separated shoulder hardware.
# F1, F2, A, D and exterior photo 08 show the uprights against the canopy.
# No pilot. No mechanism or dimension is inferred from these shapes.
for spec in [('BlueIron','34424A',.43,.39),('SeatMetal','252D32',.48,.24),
             ('Marker','AC643D',.55),('Piping','44453E',.73),
             ('HeadCloth','444740',.82),('DeepCloth','333A37',.85),
             ('SideCloth','414B43',.85),('SideHem','5D6356',.78),
             ('Hide','242927',.62),('Web','454B43',.82),
             ('WebEdge','666757',.77),('Belt','323935',.8),
             ('Stitch','888578',.8),('Lock','4A5252',.35,.47)]:
    finish(*spec)
def weave(key,scale,amount,variation):
    mat=mats[key]
    tree=mat.node_tree
    n=tree.nodes
    shader=n['Principled BSDF']
    origin=n.new('ShaderNodeTexCoord');origin.location=(-960,230)
    noise=n.new('ShaderNodeTexNoise');noise.location=(-720,200)
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=2.0
    noise.inputs['Roughness'].default_value=.58
    tree.links.new(origin.outputs['Object'],noise.inputs['Vector'])
    bump=n.new('ShaderNodeBump');bump.location=(-400,-80)
    bump.inputs['Strength'].default_value=amount
    bump.inputs['Distance'].default_value=.00065
    tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    tree.links.new(bump.outputs[0],shader.inputs['Normal'])
    tint=n.new('ShaderNodeValToRGB');tint.location=(-410,242)
    for i,point in enumerate(tint.color_ramp.elements):
        point.position=[.22,.78][i]
        point.color=(*(k*(1+variation*(2*i-1))for k in mat.diffuse_color[:3]),1)
    tree.links.new(noise.outputs['Fac'],tint.inputs[0])
    tree.links.new(tint.outputs[0],shader.inputs['Base Color'])
for key in ('Web','Belt','WebEdge','HeadCloth','SideCloth','DeepCloth'):
    weave(key,340 if key in ('Web','Belt','WebEdge') else 198,.28,.157)
for key in ('Gaiter','DarkRubber','RubberLip','Bakelite','GraphiteCap'):
    weave(key,298,.092,.083)
def dress(name,mat,width=None,segs=6):
    o=s.objects['SM_TJ_'+name]
    assert o.type=='MESH'
    for slot in o.material_slots:
        slot.link='OBJECT';slot.material=mats[mat]
    if width:
        mod=next(m for m in o.modifiers if m.type=='BEVEL')
        mod.width=width;mod.segments=segs;mod.harden_normals=True
        for f in o.data.polygons:f.use_smooth=True
        if not any(m.type=='WEIGHTED_NORMAL'for m in o.modifiers):
            normals=o.modifiers.new('Preserve broad faces','WEIGHTED_NORMAL')
            normals.keep_sharp=True
    touched.add(o.name)

reshape('Headrest',lambda x,y,z:(2.609+(x-2.565)*.829-(z-2.5555)*.230,
       y*.944,2.566+(z-2.5555)*1.033))
dress('Headrest','SeatMetal',.016)
reshape('HeadPad',lambda x,y,z:(2.752+(x-2.7365)*1.166-(z-2.576)*.324,
       y*(1.012+.52*(z-2.576)),2.592+(z-2.576)*1.138))
dress('HeadPad','HeadCloth',.017,8)
dress('Seat','SeatMetal',.029)
dress('Backrest','DeepCloth',.031,8)
dress('Cushion','HeadCloth',.035,8)
for sg,tag in [(1,'L'),(-1,'R')]:
    strip(*[name+'_'+tag for name in ('HeadPadSide','HeadSeam')])
    dress('SeatRail_'+tag,'BlueIron',.005)
    dress('SeatSide_'+tag,'SeatMetal',.019)
    dress('ShoulderPad_'+tag,'SideCloth',.016)
    dress('Bolster_'+tag,'SideCloth',.021)

# Shallow casing behind the cloth. Contrasting rolled perimeter and small side
# panels give a readable edge when viewed through closed glass.
head=lambda x,y,z:V((x-(z-2.592)*.283,y,z))
p=Part('CushionBacking',F,.006,head)
p.box(2.751,0,2.679,.029,.246,.172,'BlueIron',.013)
p.box(2.767,0,2.676,.012,.238,.170,'Hide',.011)
a=p.finish()
for m in a.modifiers:
    if m.type=='BEVEL':m.segments=5
p=Part('PadBinding',F,.001,head)
for sg in (-1,1):
    p.box(2.775,sg*.115,2.673,.013,.008,.141,'Piping',.003)
    p.box(2.774,sg*.115,2.658,.012,.0085,.045,'SideHem',.003)
p.box(2.774,0,2.758,.012,.211,.0065,'Piping',.003)
p.finish()
for sg,tag in [(1,'L'),(-1,'R')]:
    # Keep a real hole at the tip. The crossbar sits behind it in profile.
    p=Part('CrownUpright_'+tag,F,.0012,side(sg,.109))
    top=[(2.569,2.690),(2.657,2.689),(2.643,2.856),(2.644,2.886),
         (2.641,2.895),(2.634,2.898),(2.626,2.896),(2.623,2.888),
         (2.569,2.768),(2.562,2.743)]
    hole=[(2.633+.0056*cos(i*pi/8),2.884+.0056*sin(i*pi/8)) for i in range(16)]
    truss(p,rolled(top,.003),[hole],-.005,.006,'SeatMetal')
    p.finish()
    p=Part('CrownBushing_'+tag,F,.00065,side(sg,.109))
    p.ring(2.633,2.884,.006,.0084,.0057,.0025,'Oxide',18)
    p.box(2.608,2.738,0,.055,.058,.020,'Gunmetal',.004)
    for x in [2.592,2.622]:
        p.cyl(x,2.755,.010,.0048,.005,'Spun')
        p.cyl(x,2.755,.013,.0024,.002,'Black',6)
    p.cyl(2.630,2.862,.006,.005,.004,'BlueIron')
    p.cyl(2.630,2.862,.008,.0027,.002,'Spun')
    p.finish()

    p=Part('HeadCheek_'+tag,F,.0018,side(sg))
    p.prism([(2.621,2.613),(2.711,2.612),(2.702,2.677),(2.681,2.744),
             (2.621,2.736),(2.603,2.690)],.115,.145,'BlueIron')
    p.prism([(2.632,2.622),(2.702,2.619),(2.675,2.733),(2.623,2.729),
             (2.615,2.697)],.144,.149,'Gunmetal')
    p.box(2.646,2.679,.151,.029,.082,.005,'SeatMetal',.004,.18)
    p.box(2.645,2.682,.154,.011,.057,.003,'BrickKey',.001,.18)
    for j in range(3):
        p.box(2.642+.002*j,2.697-.011*j,.156,.011,.003,.002,'Linen',.001,-.51)
    p.box(2.674,2.701,.150,.014,.028,.003,'Tag',.002,.239)
    p.box(2.674,2.701,.152,.004,.016,.002,'SeatMetal',.001,.239)
    for x,z in [(2.625,2.702),(2.682,2.637),(2.660,2.718),(2.631,2.633)]:
        p.cyl(x,z,.15,.003,.004,'Spun')
        p.cyl(x,z,.152,.0013,.0016,'Black')
    p.finish()

    # Upper exposed rail layers. Visible side detail follows the B1 silhouette.
    p=Part('ShoulderRail_'+tag,F,.0014,side(sg))
    p.bar((2.658,2.661),(2.721,2.380),.033,.240,.029,'Gunmetal')
    p.bar((2.658,2.661),(2.721,2.380),.015,.254,.010,'BlueIron')
    p.bar((2.666,2.653),(2.726,2.381),.004,.259,.004,'Spun')
    p.bar((2.679,2.639),(2.733,2.402),.009,.245,.012,'Black')
    p.box(2.670,2.664,.235,.047,.034,.043,'BlueIron',.005,.24)
    p.box(2.680,2.676,.220,.041,.011,.051,'SeatMetal',.004,.19)
    p.cyl(2.665,2.659,.257,.009,.008,'Gunmetal')
    p.cyl(2.665,2.659,.262,.005,.005,'Spun')
    for j in range(6):
        x=2.665+.0091*j;z=2.627-.041*j
        p.cyl(x,z,.259,.0037,.004,'Oxide')
        p.cyl(x,z,.261,.0022,.003,'Spun',10)
    p.finish()
    p=Part('ShoulderTrim_'+tag,F,.0014,side(sg))
    p.bar((2.699,2.642),(2.748,2.446),.025,.219,.029,'Black')
    p.rod((2.703,2.64,.231),(2.742,2.478,.231),.011,'BlueIron')
    p.rod((2.697,2.627,.231),(2.701,2.610,.231),.013,'Lock')
    p.bar((2.699,2.628),(2.679,2.664),.009,.231,.010,'Spun')
    p.box(2.694,2.607,.230,.017,.012,.015,'Marker',.003,.069)
    p.finish()
p=Part('CrownLink',F,.00063)
p.rod((2.630,-.113,2.862),(2.630,.113,2.862),.0048,'Gunmetal',16)
for sg in (-1,1):p.rod((2.630,sg*.099,2.862),(2.630,sg*.106,2.862),.0068,'Oxide')
p.finish()

# Replace the coarse intersecting exterior ribbons in this copy with continuous
# curved strips. The occupied reference does not establish an empty strap lay.
def webbing(name,sg,line,finishkey):
    p=Part(name,F,0)
    rows=[]
    # The centre is slightly crowned. The narrow selvage changes colour.
    profile=[(-.48,-.002),(.48,-.002),(.50,-.001),(.50,.001),(.471,.0021),
            (.433,.00245),(.405,.00232),(.363,.00256),(0,.00305),
            (-.363,.00256),(-.405,.00232),(-.433,.00245),(-.471,.0021),
            (-.5,.001),(-.5,-.001)]
    for i,(x,y,z,w,roll) in enumerate(line):
        a,b=line[max(0,i-1)],line[min(len(line)-1,i+1)]
        u=V((b[0]-a[0],0,b[2]-a[2])).normalized()
        out=V((-u.z,0,u.x))
        offset=V((0,sg,0))
        angle=radians(roll)
        tangent=offset*cos(angle)+out*sin(angle)
        normal=out*cos(angle)-offset*sin(angle)
        centre=V((x,sg*y,z))
        rows.append([centre+tangent*u*w+normal*h for u,h in profile])
    p.rows(rows,finishkey)
    for j in range(len(rows)-1):
        for k in (4,5,10,11):p.mat[2+j*len(profile)+k]='WebEdge' if k in (5,10) else 'Belt'
    return smooth(p)

def frame_box(p,u,v,w,h,z,r,d,key):
    # One open rectangular slider with a rounded outer edge.
    outer=rolled([(u-w/2,v-h/2),(u+w/2,v-h/2),(u+w/2,v+h/2),(u-w/2,v+h/2)],r*1.3)
    inner=rolled([(u-w/2+r,v-h/2+r),(u+w/2-r,v-h/2+r),
                  (u+w/2-r,v+h/2-r),(u-w/2+r,v+h/2-r)],r*.8)
    truss(p,outer,[inner],z-d*.5,z+d*.5,key)

for sg,tag in [(1,'L'),(-1,'R')]:
    strip(*[name+'_'+tag for name in ('SeatFold','SeatWeb','SeatTrim','CabinLapFold',
                                        'CabinDrape','CabinShoulder','SeatCushionSeam')])
    reshape('ShoulderPad_'+tag,lambda x,y,z:(x-.031,y+sg*.005,z))
    # The upper strap follows the cushion into a looser tail on the seat pan.
    drift=.008 if sg>0 else -.004
    belt=[(2.713,.161,2.591,.038,0),(2.729,.160,2.611,.038,1),(2.762,.154,2.622,.039,5),
          (2.796,.148,2.629,.040,6),(2.822,.137,2.628,.041,4),(2.845,.127,2.622,.041,3),
          (2.865,.120,2.614,.041,1),(2.876,.115,2.600,.041,-2),(2.882,.113,2.584,.041,-3),
          (2.888,.111,2.569,.041,0),(2.894,.110,2.544,.041,0),(2.904,.110,2.502,.041,0),
          (2.913,.107,2.471,.041,2),(2.920,.103,2.442,.041,3),(2.933,.100,2.395,.042,1),
          (2.941,.102,2.356,.042,-3),(2.947,.104,2.330,.042,-8),(2.954,.110,2.310,.042,-11),
          (2.963,.119,2.293,.042,-6),(2.975,.123,2.278,.042,-3),(2.992,.121,2.269,.042,1),
          (3.017,.116+drift,2.263,.042,4),(3.046,.111+drift,2.261,.042,2),
          (3.067,.096+drift,2.262,.042,2),(3.092,.084+drift,2.265,.042,0),
          (3.113,.082+drift,2.265,.042,0)]
    webbing('ShoulderWeb_'+tag,sg,belt,'Web')
    webbing('NeckFold_'+tag,sg,[(2.716,.162,2.603,.045,4),(2.763,.153,2.629,.045,2),
        (2.811,.141,2.636,.045,2),(2.841,.130,2.631,.044,1),(2.862,.122,2.622,.044,2),
        (2.882,.115,2.603,.044,0),(2.887,.113,2.580,.044,0)],'Belt')

    # A dark shoulder adjuster, two rolled bars and a pale inset matching B1.
    def clip(x,z,d):
        return V((2.851+x*.857+d*.515,sg*(.126+z-.22*x),2.627-x*.515+d*.857))
    p=Part('WebSlider_'+tag,F,.0007,clip)
    frame_box(p,0,0,.040,.058,.005,.0057,.008,'SeatMetal')
    p.rod((-.009,-.025,.0075),(-.009,.025,.0075),.0043,'Lock',24)
    p.rod((.010,-.025,.0075),(.010,.025,.0075),.0042,'Spun',24)
    p.box(.003,0,.008,.015,.042,.005,'Belt',.002)
    p.box(.003,-.002,.0105,.009,.026,.0012,'Linen',.001)
    p.box(-.019,0,.005,.004,.043,.010,'Gunmetal',.001)
    p.finish()
    # Secondary slider on the upper chest run. The two tails rest differently.
    def chest(u,v,d):
        v+=-drift
        return V((2.900-.244*v+d*.970,sg*(.109+u),2.522+v*.970+d*.244))
    p=Part('Adjuster_'+tag,F,.001,chest)
    frame_box(p,0,.0,.057,.040,.003,.005,.007,'Lock')
    p.box(0,.009,.006,.047,.009,.009,'SeatMetal',.002)
    p.box(0,.002,.007,.043,.011,.005,'Belt',.001)
    p.rod((-.023,-.010,.005),(.023,-.010,.005),.0037,'Spun',20)
    p.box(0,.038,.003,.042,.009,.003,'Belt',.002)
    p.finish()
    # The loose lap web, woven edges and unlabelled ends are illustrative.
    def loose(x,y,z):return V((3.104+x,sg*(.082+drift+y),2.267+z))
    p=Part('LapTab_'+tag,F,.0009,loose)
    frame_box(p,0,0,.034,.055,.001,.0047,.007,'Lock')
    p.box(-.011,0,.004,.012,.044,.005,'Belt',.001)
    p.rod((.004,-.023,.003),(.004,.023,.003),.0032,'Spun')
    if sg>0:
        frame_box(p,.031,.0,.038,.032,.001,.007,.004,'Spun')
        p.box(.017,.0,.002,.010,.039,.005,'Oxide',.0013)
    else:
        p.box(.031,.0,.001,.044,.039,.013,'SeatMetal',.004)
        p.box(.031,.0,.008,.030,.032,.004,'Gunmetal',.005)
        p.box(.033,.0,.010,.013,.025,.005,'Lock',.003)
        for slot in (-1,1):
            p.cyl(.018,slot*.012,.009,.002,.003,'Spun')
    p.finish()

    # Side seam, additional folded fabric and edge binding.
    webbing('LapEdge_'+tag,sg,[(2.993,.173,2.281,.028,-6),(3.010,.159,2.273,.028,-13),
          (3.032,.141,2.269,.028,-11),(3.054,.129,2.267,.029,-6),
          (3.071,.118,2.266,.029,-4),(3.092,.101,2.266,.029,-4),
          (3.105,.091+drift,2.266,.029,0)],'Belt')
    p=Part('SideHem_'+tag,F,.0012)
    p.box(2.951,sg*.199,2.394,.339,.027,.004,'DeepCloth',.008)
    p.box(2.955,sg*.187,2.395,.333,.002,.0028,'SideHem',.0008)
    p.box(2.955,sg*.211,2.395,.333,.002,.0028,'SideHem',.0008)
    p.box(3.121,sg*.199,2.393,.010,.029,.003,'Web',.0029)
    p.finish()
    p=Part('TrimPanel_'+tag,F,.002,side(sg))
    p.prism([(2.816,2.596),(2.829,2.588),(2.897,2.413),(2.852,2.366),
             (2.801,2.466),(2.774,2.581)],.171,.185,'SeatMetal')
    p.bar((2.829,2.581),(2.889,2.399),.014,.173,.009,'BlueIron')
    for x,z in [(2.833,2.567),(2.879,2.426)]:
        p.cyl(x,z,.168,.006,.005,'Oxide')
        p.cyl(x,z,.166,.0033,.004,'Spun',10)
    p.finish()
p=Part('CushionSeam',F,.0011)
p.box(3.172,0,2.2573,.0034,.325,.0032,'Piping',.0016)
p.box(3.178,0,2.2571,.0016,.320,.0026,'SideHem',.0007)
for sg in (-1,1):
    p.box(3.09,sg*.143,2.257,.164,.0025,.003,'Piping',.00095)
    p.box(3.051,sg*.154,2.257,.242,.004,.003,'DeepCloth',.001)
p.finish()

# Sharper shoulder transitions and separate piping on the upholstered head pad.
# Keep both tips level. A single oblique shot cannot settle left/right heights.
p=Part('HeadBorder',F,0,head)
path=[(0,2.743),(.070,2.743),(.080,2.7425),(.087,2.7395),(.092,2.7335),
      (.094,2.727),(.097,2.689),(.100,2.654),(.101,2.624),(.100,2.602)]
profile=[(-y,z)for y,z in path[:0:-1]]+path
rows=[]
for i,(y,z) in enumerate(profile):
    a,b=profile[max(0,i-1)],profile[min(len(profile)-1,i+1)]
    yz=V((0,b[1]-a[1],a[0]-b[0])).normalized()
    c=V((2.8132,y,z))
    rows.append([c+yz*(.00135*cos(j*pi/5))+V((.00132*sin(j*pi/5),0,0))for j in range(10)])
p.rows(rows,'Piping')
smooth(p)
p=Part('HeadCorners',F,.0018,head)
for sg in (-1,1):
    p.prism([(2.710,sg*.085),(2.727,sg*.120),(2.750,sg*.120),(2.766,sg*.096),
             (2.770,sg*.089),(2.767,sg*.073),(2.721,sg*.075)],2.742,2.762,'SeatMetal')
p.finish()
bpy.context.view_layer.update()
for item in ['CrownUpright_L','CrownUpright_R','CrownBushing_L','CrownBushing_R','CrownLink']:
    reshape('In_'+item,lambda x,y,z:(x+.020*min(1,max(0,(z-2.753)/.108)),y*1.053,z-.006))

# Keep the review branch free of artificial canopy changes. Existing Fresnel,
# parent motion and the provisional eye remain part of the comparison.

# The Udayblr high view and photo 10 expose only the leading ends of the
# console banks. Add a pale border to the left ledge and a dark recessed
# plate on the right. The inherited throttle and switch layout remain estimates.
for key,tag in [(1,'L'),(-1,'R')]:
    def ledge(x,y,d):
        return V((x,key*y,2.264+(x-3.29)*.065+d))
    p=Part('ConsoleReturn_'+tag,D,.0008,ledge)
    m='GreyBlue' if tag=='L' else 'Oxide'
    p.box(3.31,.187,.002,.135,.007,.011,m,.002)
    p.box(3.31,.2673,.002,.138,.005,.011,m,.0017)
    p.box(3.305,.227,.002,.005,.079,.011,m,.0012)
    p.box(3.247,.227,.001,.005,.077,.011,m,.001)
    for i in (-1,1):
        p.cyl(3.305,.225+i*.034,.0075,.0016,.001,'Spun')
    p.finish()
    p=Part('ToePad_'+tag,E,.0016,plane(3.444,2.186,19,key*.138))
    p.prism([(-.037,.041),(.037,.041),(.039,.031),(.036,-.029),(.030,-.039),
             (-.030,-.039),(-.036,-.029),(-.039,.031)],-.010,.007,'Oxide')
    p.prism([(-.033,.038),(.033,.038),(.035,.032),(.032,-.026),(.027,-.033),
             (-.027,-.033),(-.032,-.026),(-.035,.032)],.006,.011,'Edge')
    p.box(0,.003,.011,.058,.059,.003,'Key',.007)
    p.finish()

# Pale stepped return below the main displays and a dark recess beneath
# the centre face. The exact depth and under-panel fittings are unknown.
p=Part('LowerReturn',A,.001,panel)
for sg in (-1,1):
    p.box(sg*.075,-.134,.013,.009,.091,.018,'GreyBlue',.002)
    p.box(sg*.141,-.104,.007,.130,.010,.013,'GreyBlue',.0015)
    p.box(sg*.206,-.104,.006,.009,.011,.014,'Edge',.002)
    p.box(sg*.087,-.108,.010,.010,.017,.009,'Panel',.001)
    p.cyl(sg*.079,-.105,.020,.0022,.002,'Spun')
    p.cyl(sg*.210,-.101,.014,.0024,.002,'Spun')
p.box(0,-.178,.011,.153,.009,.019,'GreyBlue',.002)
p.box(0,-.187,-.012,.137,.013,.036,'Gunmetal',.003)
p.finish()

# Keep edge breaks narrower than the smallest authored feature they act on.
# Tiny labels need no second bevel. Retain the broad upholstery radii.
bevel_only=set()
old_trim={'RailInsert_L','RailInsert_R','ArchFixings','SidePanel_L','SidePanel_R',
          'PowerGrip','ConsoleRail_R','ConsoleRail_L','AftBank_L'}
for ob in s.objects:
    if not ob.name.startswith('SM_TJ_In_') or ob.type!='MESH':continue
    key=ob.name[len('SM_TJ_In_'):]
    if ob.name in parent_names and ob.name not in touched and key not in old_trim:continue
    bevel=next((m for m in ob.modifiers if m.type=='BEVEL'),None)
    if not bevel:continue
    verts=ob.data.vertices
    shortest=min((verts[e.vertices[0]].co-verts[e.vertices[1]].co).length for e in ob.data.edges)
    if key=='KeyMarks':
        ob.modifiers.clear()
    else:
        bevel.width=min(bevel.width,shortest*.32)
        if bevel.width<.001:bevel.segments=1
    if key in old_trim:
        touched.add(ob.name)
        bevel_only.add(ob.name)

# Seat the six existing rotary bases in the sloping side plates. The older
# plates stop at local height .0075, just below the foot rings at .008.
for tag in ('L','R'):
    short='In_SidePanel_'+tag
    fixed_points=[]
    def seat_foot(x,y,z):
        height=z-2.264-(x-3.29)*.065
        centres=[(xx,yy) for xx in ((3.327,3.357) if tag=='L' else (3.327,))
                 for yy in (.212,.244)]
        if abs(height-.008)<.00001 and any(hypot(x-xx,abs(y)-yy)<.0081 for xx,yy in centres):
            fixed_points.append((x,y))
            z-=.00085
        return x,y,z
    reshape(short,seat_foot)
    assert len(fixed_points)>=16
    bevel_only.discard('SM_TJ_'+short)

# A new study has its own evidence record. Preserve the parent review's references,
# camera and test images, and label the inherited r03-only checks as historical.
bpy.context.view_layer.update()
s['Mac study']='mac-cockpit-r04'
interior.name='11  |  Cockpit study · r04'
interior['direct_parent']=record['sha256']
current_names=set(o.name for o in s.objects)
assert parent_names-current_names==retired
added=current_names-parent_names
assert all(n.startswith('SM_TJ_In_') for n in added)
notes=bpy.data.texts['MAC • Seated review']
notes.from_string(notes.as_string().replace(source.parent.name,'mac-cockpit-r04').replace(
    '11 holds the blockout.','11 holds the interior study.').replace(
    'The seat, HUD pane, bow and canopy use existing geometry.',
    'This branch revises the seat, shroud and HUD. The bow and canopy retain the original surfaces.')+
    'r04 | FOC-era visual interpretation. Flying Mk1 right strip, provisional left.\n'
    'Revised upper assembly, grip and seat silhouette. Static, no pilot or systems.\n'
    'See production/flight/cockpit/RESEARCH.md for the evidence and uncertainties.\n')
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(branch),compress=True,relative_remap=False,copy=True)
record['r03_liner_check']=record.pop('liners')
record.update(revision='mac-cockpit-r04',direct_parent=str(source.relative_to(base)),
    direct_parent_sha256=record['sha256'],file=branch.name,sha256=digest(branch),
    interior=sorted(n for n in current_names if n.startswith('SM_TJ_In_')),
    r04_edits=dict(new=sorted(added),replaced_or_reshaped=sorted(touched),retired=sorted(retired),
                   bevel_only=sorted(bevel_only)),
    estimate='Tejas Mk1 art. No measured dimensions. Evidence and visual limits in RESEARCH.md.')
assert digest(source)==record['direct_parent_sha256'] and digest(master)==record['source_sha256']
(out/'study.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('SAVED',branch,record['sha256'])
print('EDIT RECORD',len(added),'new',len(touched),'reshaped',len(retired),'retired')
