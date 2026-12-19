"""Local Mac cockpit study. Run in background Blender with the verified root open.
-- trial NAME or -- candidate rNN. Neither mode writes to the parent or an existing branch.
Geometry is an editable visual estimate in model coordinates, never installation data.
"""
from pathlib import Path
import bpy, bmesh, hashlib, json, math, os, re, sys
from math import sin, cos, pi, radians
from mathutils import Vector as V, Matrix as M
ROOT=Path.cwd(); HERE=ROOT/'production/flight/cockpit'; TEMP=ROOT/'.research/mac-cockpit'
sys.path.insert(0,str(HERE))
import views
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
src=Path(bpy.data.filepath)
assert bpy.app.background and src==ROOT/'Tejas-Mk1.blend'
parent=json.loads((ROOT/'production/evidence/P5-r04/study.json').read_text())
assert sha(src)==parent['sha256']=='c22b597727600a9d73368fd9ebe55ef19679a5386745e100ab890b7847ba04c3'
mode,tag=sys.argv[sys.argv.index('--')+1:]
assert mode in ('trial','candidate') and re.fullmatch('r[0-9]{2}' if mode=='candidate' else '[a-z0-9]+',tag)
review=mode=='candidate'
revision='mac-cockpit-'+tag
folder=ROOT/'production/evidence'/revision if review else TEMP/'work'/tag
folder.mkdir(exist_ok=True,parents=True)
branch=folder/('Tejas-Mk1-cockpit-'+tag+'.blend')
assert not branch.exists() and not (folder/'study.json').exists()
s=bpy.context.scene;s.frame_set(1)
root=s.objects['TJ • Root']
assert root['revision']=='P5-r04'
assert len([i for i in bpy.data.images if i.packed_file])==8
reference_objects=set(s.objects.keys())
def collection(label,parent):
    obj=bpy.data.collections.new(label);parent.children.link(obj);return obj
interior=collection('11  |  Cockpit study · '+tag,bpy.data.collections['01  •  Tejas Mk1'])
interior['parent']=parent['sha256']
interior['intent']='Visual study. Provisional eye, controls and instrument layout. Static TEST DATA.'
groups={n:collection(n,interior) for n in ('11A · Shroud and main panel','11B · Display units','11C · Keypad and standbys','11D · Consoles and grips','11E · Recesses and trim')}
A,B,C,D,E=groups.values()
# Back faces of the single-surface exterior glass can go almost opaque when seen
# from the seat. Preserve the front response. Do not add a second sheet.
def inner_glass():
    original=bpy.data.materials['M_TJ_Optical']
    m=original.copy();m.name='M_TJ_Study_Optical'
    nt=m.node_tree
    back=nt.nodes.new('ShaderNodeNewGeometry');back.location=(-430,390)
    mix=nt.nodes.new('ShaderNodeMix');mix.data_type='FLOAT';mix.location=(0,390)
    mix.label='Underside · light reflection'
    nt.links.new(back.outputs['Backfacing'],mix.inputs[0]);nt.links.new(nt.nodes['Map Range'].outputs[0],mix.inputs[2])
    mix.inputs[3].default_value=.065
    nt.links.new(mix.outputs[0],nt.nodes['Mix Shader'].inputs[0])
    for name in ('Screen','Canopy'):
        o=s.objects['SM_TJ_'+name]
        assert o.data.materials[0]==original
        o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
inner_glass()

def srgb(h):
    def val(p):
        f=int(p,16)/255
        return f/12.92 if f<=.04045 else ((f+.055)/1.055)**2.4
    return (*(val(h[i:i+2]) for i in (0,2,4)),1)
mats={}
def finish(name,h,rough=.48,metal=.0):
    m=bpy.data.materials.new('M_TJ_Study_'+name);mats[name]=m
    m.diffuse_color=srgb(h)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    return m
for rec in [('Panel','8B99A1',.46,.16),('Edge','55606A',.46,.24),('Hood','28313A',.67),('Black','101720',.6),
            ('Seal','182027',.74),('Ash','414B53',.54,.12),('Graphite','2B333D',.42,.22),('Bezel','1F272D',.38,.22),
            ('Key','4B555D',.33,.13),('Porcelain','C0C7C5',.36,.12),('Aluminium','95A1A7',.31,.64),
            ('Brite','D2D9D5',.25,.57),('Amber','E7A943',.39),('Red','A44433',.41),('Ruby','C05640',.33,.08),
            ('Teal','367975',.47),('Cobalt','476988',.39),('Honey','957337',.53),('Olive','414C38',.38),
            ('Rubber','22252A',.78),('Fabric','323D42',.82),('DarkGlass','10252B',.2,.32),('Lens','1D3739',.23,.33),
            ('Floor','3A454D',.65),('Inset','0C1217',.58),('Tag','A9B5B6',.57)]:
    finish(*rec)
# Group like parts per assembly while keeping reference planes, controls and consoles independently editable.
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
    def finish(self):
        name='SM_TJ_In_'+self.name
        assert name not in s.objects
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
# The inner frame is a continuous, narrow return under the P5 brow. No change to the outer moulding.
p=Part('Carrier',A,.0028,panel)
p.prism([(-.263,-.108),(-.266,.035),(-.203,.125),(-.185,.147),(.185,.147),(.203,.125),(.266,.035),(.263,-.108),(.081,-.108),(.081,-.181),(-.081,-.181),(-.081,-.108)],-.076,0,'Graphite')
p.finish()
p=Part('Fascia',A,.0016,panel)
for side in (-1,1):
    p.prism([(side*x,y)for x,y in [(.073,-.103),(.255,-.103),(.262,-.087),(.262,.033),(.186,.139),(.078,.139),(.073,.119)]],0,.008,'Panel')
p.box(0,-.026,.003,.154,.302,.013,'Edge',.007)
p.box(0,-.106,.011,.143,.14,.016,'Bezel',.005)
p.finish()
p=Part('Shade',A,.0028,panel)
p.box(0,.145,.010,.368,.012,.057,'Hood',.006)
for k in (-1,1):
    p.box(.224*k,.088,.009,.145,.013,.049,'Hood',.004,-k*.94)
    p.box(.264*k,-.022,.006,.014,.126,.035,'Hood',.003)
p.finish()
p=Part('CombinerFoot',A,.003,panel)
p.prism([(-.081,.025),(-.088,.126),(-.080,.148),(.080,.148),(.088,.126),(.081,.025)],-.024,.023,'Black')
p.box(0,.12,.029,.166,.049,.018,'Seal',.013)
p.box(0,.122,.04,.111,.018,.009,'Black',.005)
for j in range(-7,8):p.box(j*.006,.122,.0448,.003,.01,.002,'Ash',.0003,rot=.19)
p.box(0,.106,.043,.049,.006,.005,'Ash',.002)
for k in (-1,1):
    p.box(k*.074,.128,.038,.012,.044,.012,'Ash',.002)
    p.cyl(k*.074,.138,.046,.0036,.0025,'Aluminium')
p.finish()
# Short leading lip and two rails on the existing combiner body. The glass already exists in P5.
p=Part('Projector',A,.002)
p.box(3.546,0,2.59,.111,.167,.021,'Bezel',.018)
p.box(3.552,0,2.601,.084,.128,.004,'Lens',.019)
for k in (-1,1):
    p.box(3.551,k*.077,2.602,.112,.009,.012,'Graphite',.004)
p.finish()

faces=TEMP/'faces'
face_info=json.loads((faces/'presets.json').read_text()) if (faces/'presets.json').exists() else None
if review:assert face_info, 'Export the browser canvas portraits before integration.'
screens={}
def make_display(side,origin,face_width,offset):
    label='Display_'+side
    m=finish(label,'10292A',.24)
    file=faces/('level-'+side+'.png')
    if file.exists():
        im=bpy.data.images.load(str(file),check_existing=False);im.name='TEST DATA · '+side
        im.pack();im.filepath='//'+file.name
        nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.name='Test preset';t.interpolation='Linear'
        e=nt.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=2.05;e.location=(260,180)
        nt.links.new(t.outputs['Color'],e.inputs[0]);nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
        screens[side]={'sha256':sha(file),'file':file.name,'image':im.name}
    q=face_width/2;point=origin(0,0,offset)
    coords=[origin(x,y,offset)-point for x,y in [(-q,-q),(q,-q),(q,q),(-q,q)]]
    me=bpy.data.meshes.new('Test face · '+side);me.from_pydata(coords,[],[(0,1,2,3)])
    me.materials.append(m);uv=me.uv_layers.new(name='Face')
    for i,xy in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[i].uv=xy
    o=bpy.data.objects.new('SM_TJ_In_'+label,me);B.objects.link(o);o.parent=root;o.location=point
    o['intent']='Single-sided, unlit, packed TEST DATA image. Browser owns the presets.'
    o.visible_diffuse=False;o.visible_glossy=False
def mfd(tag,offset,w,active):
    x,y,d=offset
    def frame(u,v,z):return panel(x+u,y+v,z+d)
    bezel=Part('Frame_'+tag,B,.00125,frame)
    bezel.box(0,0,.009,w,w,.018,'Bezel',.0053)
    bezel.box(0,0,.018,w-.019,w-.019,.004,'Inset',.0032)
    for k in (-1,1):
        bezel.box(k*(active/2+.0028),0,.0215,.005,active+.009,.005,'Black',.0008)
        bezel.box(0,k*(active/2+.0028),.0215,active+.002,.005,.005,'Black',.0008)
    bezel.finish()
    keys=Part('Keys_'+tag,B,.00062,frame)
    for k in (-1,1):
        for j in range(-2,3):
            pos=j*active*.181
            keys.box(pos,k*(w/2-.0063),.0205,.0093,.0073,.0055,'Tag',.0012)
            keys.cyl(k*(w/2-.0062),pos,.019,.0041,.003,'Aluminium')
            keys.cyl(k*(w/2-.0062),pos,.0215,.00335,.003,'Black')
        for t in (-1,1):
            keys.box(t*(w/2-.0066),k*(w/2-.0084),.020,.008,.011,.004,'Key',.001)
            keys.cyl(t*(w/2-.0066),k*(w/2-.0084),.023,.0025,.002,'Brite',10)
    keys.finish()
    make_display(tag,frame,active,.0205)
mfd('left',(-.151,-.025,.008),.145,.1145)
mfd('right',(.151,-.025,.008),.145,.1145)
mfd('centre',(0,-.104,.016),.14,.11)
# Central keypad, neutral glass, two small upper displays and flanking switch strips.
p=Part('KeypadHousing',C,.0015,panel)
p.box(0,.024,.025,.15,.112,.038,'Black',.006)
p.box(0,.021,.045,.144,.103,.005,'Graphite',.004)
p.box(.014,.022,.048,.071,.065,.003,'Aluminium',.002)
p.box(.014,.022,.050,.067,.061,.003,'Olive',.002)
p.box(.014,.022,.052,.063,.057,.0016,'Lens',.001)
p.finish()
p=Part('KeypadButtons',C,.00066,panel)
for row in range(5):
    for j in range(3):
        u=-.059+j*.014;v=.048-row*.015
        p.box(u,v,.051,.012,.012,.006,'Key' if row<3 else 'Cobalt',.0015)

for j in range(9):
    p.cyl(-.06+.015*j,.064,.0515,.0058,.006,['Teal','Teal','Key','Ruby','Key','Key','Cobalt','Teal','Teal'][j])
for j in range(5):
    p.cyl(.060,.047-.015*j,.051,.0056,.006,'Cobalt' if j<3 else 'Ash',12)
for j in range(7):
    p.box(-.059+.014*j,-.023,.051,.0115,.009,.006,'Cobalt' if j<3 else 'Key',.0015)
for x in (.044,.061):
    p.cyl(x,-.023,.052,.005,.009,'Ash')
p.finish()
for sign,tag in ((-1,'L'),(1,'R')):
    p=Part('Standby_'+tag,C,.001,panel)
    u=sign*.133
    p.box(u,.086,.012,.083,.074,.011,'Graphite',.003)
    p.box(u,.086,.018,.069,.064,.005,'Black',.002)
    p.box(u,.086,.021,.06,.057,.002,'DarkGlass',.002)
    for row in (-1,0,1):
        p.box(u+sign*.036,.086+.012*row,.019,.004,.007,.0033,'Key',.0007)
    p.box(u,.052,.018,.037,.002,.0016,'Ash')
    for i in (-1,1):
        for j in (-1,1):
            p.cyl(u+i*.036,.086+j*.031,.0185,.0022,.0025,'Aluminium')
    for j in range(5):
        p.box(sign*(.1+j*.02),.037,.012,.017,.013,.009,'Black',.002)
        p.box(sign*(.1+j*.02),.037,.017,.010,.0016,.0013,'Tag')
    p.box(.243*sign,-.03,.012,.03,.116,.009,'Bezel',.003)
    p.box(.243*sign,-.03,.017,.021,.002,.002,'Aluminium')
    for k in (-1,1):
        p.box(.243*sign,-.03+k*.027,.017,.015,.034,.003,'Olive' if k==1 else 'Black',.0018)
        for t in (-1,1):
            for v in (-1,0,1):
                p.box(.243*sign+t*.011,-.03+k*.027+v*.009,.018,.0032,.005,.004,'Porcelain')
    p.finish()
    p=Part('ShoulderKeys_'+tag,C,.00082,panel)
    for j in range(4):
        x=sign*(.10+j*.022)
        p.box(x,.131,.011,.0185,.011,.012,'Bezel',.002)
        p.box(x,.131,.0175,.014,.007,.003,('Red' if sign<0 else 'Honey') if not j else 'Ash',.001)
    for x,y in ((.198,.074),(.229,.017)):
        if x==.198:
            p.cyl(x*sign,y,.010,.008,.005,'Bezel')
            p.cyl(x*sign,y,.016,.004,.010,'Aluminium')
            p.box(x*sign,y-.006,.024,.009,.015,.007,'Amber' if sign<0 else 'Key',.0013,.25)
        else:
            p.cyl(x*sign,y,.012,.009,.008,'Black')
            p.cyl(x*sign,y,.019,.007,.009,'Bezel',16,.0065)
            p.box(x*sign,y+.003,.0235,.0014,.006,.001,'Tag')
        p.box(x*sign,y-.0175,.009,.022,.003,.002,'Ash')
    for x,y in ((.248,-.095),(.251,.025),(.183,.106),(.086,.117)):
        p.cyl(x*sign,y,.009,.0026,.002,'Aluminium')
    p.finish()
# Small recesses and toe pads behind the two openings. Everything remains above the old cockpit floor.
for k,tag in ((1,'L'),(-1,'R')):
    p=Part('Footwell_'+tag,E,.0025)
    p.box(3.37,k*.135,2.142,.249,.105,.009,'Floor',.009)
    p.box(3.476,k*.137,2.187,.031,.118,.091,'Inset',.012)
    p.finish()
    p=Part('ToePad_'+tag,E,.0015,plane(3.444,2.186,19,k*.138))
    p.box(0,0,0,.079,.079,.018,'Ash',.008)
    p.box(0,0,.0095,.068,.069,.005,'Graphite',.007)
    for j in range(-2,3):
        p.box(0,.0115*j,.013,.056,.0035,.003,'Edge')
    p.finish()
# Both sides occupy the same recesses at the front. The left grip and the right switch bank differ.
for k,tag in ((1,'L'),(-1,'R')):
    p=Part('Sidebox_'+tag,D,.0035)
    stations=[(2.955,.238,2.236),(3.154,.235,2.248),(3.224,.235,2.257),(3.242,.183,2.261),(3.426,.183,2.273)]
    p.rows([[(x,k*y,z) for y,z in [(inner,2.136),(.271,2.136),(.271,top),(inner+.005,top),(inner,top-.007)]]
            for x,inner,top in stations],'Graphite')
    p.box(3.345,k*.227,2.196,.097,.083,.115,'Edge',.008)
    p.finish()
    top=lambda x,y,z:V((x,k*y,2.264+(x-3.29)*.065+z))
    p=Part('SidePanel_'+tag,D,.001,top)
    for x,w in [(3.275,.056),(3.343,.073)]:
        p.box(x,.227,.003,w,.076,.009,'Black' if tag=='R' else 'Edge',.003)
        for u in (-1,1):
            for v in (-1,1):p.cyl(x+u*(w*.5-.0055),.227+.032*v,.008,.00195,.002,'Aluminium',8)
    for j in range(3):
        x=3.258+j*.016
        p.box(x,.225,.009,.012,.039,.004,'Key',.0016)
        for v in (-1,1):
            p.box(x,.225+.0095*v,.012,.008,.012,.004,('Honey' if j==2 and v==1 else 'Bezel'),.0008)
    for x in (3.327,3.357):
        for i in (-1,1):
            y=.228+.016*i
            if tag=='R' and x>3.33:
                p.box(x,y,.011,.019,.021,.009,'Ash',.002)
                p.box(x,y,.016,.013,.014,.005,'Teal' if i==1 else 'Key',.002)
                p.box(x,y,.019,.002,.009,.002,'Tag')
                continue
            p.cyl(x,y,.010,.008,.004,'Aluminium' if i==1 else 'Key')
            p.cyl(x,y,.016,.0058,.012,'Graphite',12,.005)
            p.box(x+.002,y,.022,.006,.0015,.0015,'Tag')
    p.finish()
    p=Part('ConsoleRail_'+tag,D,.0012)
    p.rows([[(x,k*y,z+t) for y,t in [(.282,-.012),(.314,-.012),(.313,.002),(.29,.006),(.282,.001)]]
            for x,z in [(2.86,2.333),(3.0,2.324),(3.208,2.316),(3.468,2.298)]],'Seal')
    p.rows([[(x,k*y,z+t) for y,t in [(.285,-.004),(.301,-.004),(.301,.001),(.285,.001)]]
            for x,z in [(2.95,2.333),(3.208,2.323),(3.418,2.308)]],'Ash')
    for x in (3.035,3.10,3.22,3.335,3.40):
        p.cyl(x,k*.293,2.323+(.04 if x<3.208 else .07)*(3.208-x),.003,.0035,'Aluminium')
    p.finish()
    p=Part('AftBank_'+tag,D,.001)
    p.box(3.092,k*.253,2.247,.202,.030,.015,'Black',.004)
    if tag=='R':
        for i in range(6):
            p.box(3.034+i*.026,k*.253,2.258,.019,.021,.009,'Key',.002)
            p.cyl(3.034+i*.026,k*.253,2.265,.0045,.01,'Red' if i==3 else 'Tag')
    else:
        p.box(3.144,k*.253,2.257,.166,.016,.008,'Edge',.002)
        p.box(3.144,k*.253,2.261,.154,.008,.003,'Inset',.001)
    p.finish()
# Top of each sidewall. The two banks use different blank switch groups.
for k,tag in ((1,'L'),(-1,'R')):
    p=Part('InnerRail_'+tag,D,.0013)
    p.rows([[(x,k*y,z+t) for y,t in [(.298,-.024),(.335,-.024),(.334,.001),(.317,.004),(.302,.0)]]
          for x,z in [(2.778,2.353),(3.095,2.336),(3.31,2.317),(3.427,2.31)]],'Graphite')
    p.finish()
    def rail(x,y,d):return V((x,k*(.317+(y-.336)*.84),2.336+(3.095-x)*(.055 if x<=3.095 else .087)+d))
    p=Part('RailInsert_'+tag,D,.0006,rail)
    for j,(x,w) in enumerate([(2.958,.121),(3.087,.113),(3.225,.139),(3.359,.104)]):
        p.box(x,.336,.0045,w,.038,.005,'Bezel',.003)
        for step in (-1,1):
            p.cyl(x+step*(w/2-.005),.336,.0075,.0021,.0018,'Aluminium')
        if k<0 and j in (1,2):
            for t in range(4):
                a=x+(t-1.5)*.022
                p.box(a,.336,.009,.018,.026,.006,'Key',.001)
                p.box(a,.338,.013,.012,.016,.005,'Teal' if j==2 and t==2 else 'Black',.002)
                p.box(a,.338,.016,.006,.0016,.001,'Tag')
        elif j==3 or k==1 and j==2:
            for t in (-1,0,1):
                a=x+t*.026
                p.cyl(a,.336,.008,.008,.004,'Edge')
                p.cyl(a,.336,.011,.0063,.005,'Graphite')
                p.box(a,.336,.015,.003,.012,.006,'Aluminium',.001,.4 if t==1 else 0)
        else:
            p.box(x,.336,.008,w*.72,.022,.004,'Ash',.003)
            p.box(x,.336,.010,w*.61,.011,.003,'Inset',.0015)
    p.finish()
p=Part('PowerGrip',D,.002,lambda x,y,z: V((x+.067,y-.019,z+.008+max(0,z-2.259)*.24)))
p.loft([(3.153,.262,2.24,.012,.007),(3.15,.258,2.294,.019,.009),(3.142,.25,2.33,.017,.009)],'Ash')
p.box(3.14,.248,2.343,.069,.038,.041,'Bezel',.009)
p.box(3.144,.244,2.361,.052,.039,.015,'Rubber',.006)
p.box(3.142,.251,2.331,.056,.047,.017,'Graphite',.004)
p.box(3.14,.226,2.348,.039,.01,.019,'Ash',.003)
p.box(3.16,.225,2.340,.012,.009,.013,'Black',.002)
for j in (-1,0,1):p.box(3.142+j*.004,.254,2.369,.00155,.016,.002,'Key')
p.box(3.14,.228,2.345,.046,.009,.028,'Graphite',.003)
p.cyl(3.157,.238,2.369,.006,.006,'Red')
p.cyl(3.127,.243,2.369,.007,.007,'Key')
p.finish()
# Centre grip between the two leg spaces. It can overlap the low screen, never the active pair.
p=Part('GripPlinth',D,.0032)
p.box(3.289,0,2.164,.123,.114,.056,'Graphite',.013)
p.box(3.286,0,2.196,.113,.101,.013,'Ash',.012)
p.loft([(3.286,0,2.2,.048,.044),(3.285,0,2.218,.044,.039),(3.283,0,2.222,.046,.04),
        (3.28,0,2.231,.037,.031),(3.279,0,2.238,.039,.033),(3.276,0,2.249,.026,.025),
        (3.271,0,2.263,.02,.019)],'Rubber',16)
p.finish()
def grip(point):
    x,y,z=point
    t=(z-2.248)/.142
    return V((x-.028*t,y*.85-.007*t,z-.047*t))
p=Part('CentreGrip',D,.0023,lambda *p:grip(p))
p.loft([(3.273,0,2.248,.017,.018),(3.268,0,2.27,.023,.023),(3.261,0,2.289,.022,.018),
        (3.259,0,2.327,.017,.018),(3.263,0,2.343,.018,.025),(3.263,.003,2.364,.025,.036),
        (3.263,.003,2.385,.025,.032),(3.262,.003,2.39,.018,.022)],'Bezel',16)
p.box(3.244,.003,2.366,.024,.060,.042,'Graphite',.01)
p.finish()
thumb=plane(3.233,2.366,17,.003)
p=Part('ThumbRest',D,.00115,lambda *p:grip(thumb(*p)))
p.cyl(.009,.002,.003,.013,.008,'Black',16)
p.cyl(.009,.002,.009,.01,.006,'Key',12,.008)
p.cyl(-.017,.006,.003,.007,.008,'Cobalt',12)
p.cyl(-.009,-.013,.003,.0055,.006,'Ash',12)
p.finish()

# Sparse fastener heads on the back of the movable inner bow. Keep existing transforms.
liner=s.objects['SM_TJ_CanopyArchLiner']
p=Part('ArchFixings',E,.0004,plane(3.475,0,0))
for j in range(2,40,3):
    a,b=[liner.data.vertices[j+i].co for i in (0,41)]
    pt=a.lerp(b,.55)
    p.cyl(-pt.y,pt.z,.0008,.0052,.0038,'Graphite')
    p.cyl(-pt.y,pt.z,.003,.0038,.002,'Aluminium',8)
    p.box(-pt.y,pt.z,.004,.0046,.0009,.00045,'Ash',rot=-.5)
a=p.finish()
bpy.context.view_layer.update()
world=a.matrix_world.copy();a.parent=liner.parent;a.matrix_world=world
# Small lettering is intentionally confined to keypad digits. No inferred system labels.
# Build simple original seven-segment strokes so the faces do not depend on external fonts.
p=Part('KeyMarks',C,.00009,panel)
for j,mask in enumerate(['bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abfgcd','abcdef']):
    row,col=divmod(j,3)
    if j==9:col=1
    u=-.059+col*.014;v=.048-row*.015
    for segment in mask:
        a,b,w,h={'a':(0,3,3.5,.68),'b':(1.85,1.48,.7,2.75),'c':(1.85,-1.48,.7,2.75),
             'd':(0,-3,3.5,.68),'e':(-1.85,-1.48,.7,2.75),'f':(-1.85,1.48,.7,2.75),'g':(0,0,3.5,.68)}[segment]
        p.box(u+a*.001,v+b*.001,.05417,w*.001,h*.001,.00045,'Porcelain')
p.finish()
stage=views.stage(s)
camera=views.place_camera(s,stage,'Review • Eye')
camera['purpose']='Mac eye test, seated frame 1. +X is forward. Static screens use the level test preset.'
s['Mac study']=revision
s.render.resolution_x=views.W;s.render.resolution_y=views.H;s.render.resolution_percentage=100
s.render.filepath='//eye-test-'
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.cycles.samples=20;s.cycles.seed=5;s.cycles.use_denoising=True
s.frame_set(1)
bpy.context.view_layer.update()
assert s.camera==camera and set(s.objects.keys())>=reference_objects
assert s.frame_current==1 and s.frame_end==601
assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude
# Open at the new camera in the saved copy. The original camera and actions are still present.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.camera=camera;space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.region_3d.view_camera_zoom=15
            space.region_3d.view_camera_offset=(0,0)
            space.shading.color_type='TEXTURE'
msg=bpy.data.texts.new('MAC • Seated review')
msg.write('TEJAS   /   '+revision+'\n\nF12 renders the parked eye test with static TEST DATA.\nThe main authoring file remains Tejas-Mk1.blend at project root.\n\n11 holds the blockout. The collection Review • Horizon and fill holds the camera, illustrative skyline and two bounce lights.\nThe original studio camera and timeline remain. The original exterior manual describes the parent file.\n\nThe seat, HUD pane, bow and canopy use existing geometry. The inward glass has lower reflection.\nEye and console placement are estimates. The switches are shapes. No live data or simulator integration.\n')
if review:assert len(screens)==3
bpy.ops.wm.save_as_mainfile(filepath=str(branch),compress=True,relative_remap=False,copy=True)
assert sha(src)==parent['sha256']
record=dict(revision=revision,source='Tejas-Mk1.blend',source_sha256=sha(src),file=branch.name,sha256=sha(branch),
    blender=bpy.app.version_string,eye_root=list(views.EYE),horizontal_fov_degrees=views.FOV,forward_pitch_degrees=views.LOOKS['forward'][1],
    resolution=[views.W,views.H],cameras=views.LOOKS,exterior_cameras=views.ORTHO,
    interior=sorted(o.name for o in interior.all_objects),screens=screens,presets=face_info,frame=1,
    glass='Same surfaces. Object-level material on screen and canopy. Back-face reflection mix 0.065.',
    review_only=sorted(o.name for o in stage.all_objects))
(folder/'study.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
print('SAVED',branch,record['sha256'],len(record['interior']),'new cockpit objects')
