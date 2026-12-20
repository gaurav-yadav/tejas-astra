"""Visual masses in the recess. The photographs support a pale diagonal,
a dark perimeter, a few silver reflections and two angular returns.
No replica linkage or claim about what is hidden behind them.
"""
from mathutils import Vector as V, Matrix
from math import ceil, sqrt
from parts import Part,finish
import bpy

def palette():
    finish('BrakeRail','596367',.39,.46)
    finish('BrakeGlint','989f9e',.32,.51)
    finish('BrakePaint','787e7e',.54,.17)
    finish('BrakeDeep','192226',.63,.15)
    finish('BrakePin','a5aaa5',.31,.53)

def temper(body,panels):
    """Blend out the superseded printed edge without altering the 36 packed images."""
    name='TJ_BrakeOverlap'
    for o in [body,*panels]:
        a=o.data.attributes.new(name,'FLOAT','POINT')
        for v,entry in zip(o.data.vertices,a.data):
            x,y,z=v.co
            # Leave adjacent streaks alone. The face has actual edge relief now.
            entry.value=1. if o!=body or (-5.085<x<-4.185 and 2.14<z<2.557 and abs(y)>.26)else 0.
    tree=body.active_material.node_tree
    tint=tree.nodes['V06 · Local tint']
    old=tint.inputs[1].default_value
    q=tree.nodes.new('ShaderNodeAttribute')
    q.name='V10 · Air brake return';q.attribute_name=name;q.location=(-488,1015)
    factor=tree.nodes.new('ShaderNodeMath');factor.name='V10 · Fade old hatch'
    factor.location=(-198,1014);factor.operation='MULTIPLY_ADD'
    factor.inputs[1].default_value=-old;factor.inputs[2].default_value=old
    tree.links.new(q.outputs['Fac'],factor.inputs[0])
    tree.links.new(factor.outputs[0],tint.inputs[1])
    # Ink, shallow normal relief and roughness have separate inputs.
    # Suppress the fine ghost crossing the new face under raking light.
    gate=tree.nodes['V06 · Original panels'].inputs[1]
    height=tree.nodes['V06 · Match underlying skin'].inputs[0]
    assert gate.links[0].from_socket==height.links[0].from_socket
    block=tree.nodes.new('ShaderNodeMath')
    block.operation='MAXIMUM';block.name='V10 · Replace old hatch relief';block.location=(-722,2120)
    tree.links.new(gate.links[0].from_socket,block.inputs[0])
    tree.links.new(q.outputs['Fac'],block.inputs[1])
    for dest in (height,gate):tree.links.new(block.outputs[0],dest)
    shine=tree.nodes['V06 · Local sheen'].inputs[1]
    gloss=tree.nodes.new('ShaderNodeMath')
    gloss.name='V10 · Fade old sheen';gloss.location=(176,439);gloss.operation='MULTIPLY_ADD'
    gloss.inputs[1].default_value=-shine.default_value;gloss.inputs[2].default_value=shine.default_value
    tree.links.new(q.outputs['Fac'],gloss.inputs[0]);tree.links.new(gloss.outputs[0],shine)
    return {'mask':name,'original_tint':old,'scope':'Fade the old printed ink, height and sheen on the rear cut and the two new panels.'}

def materialize(part,side,parent):
    o=part.finish()
    o.name='SM_TJ_AirBrake'+part.name+'_'+side
    o.data.name='Air brake · '+part.name+' · '+side
    o.parent=parent;o.matrix_parent_inverse=Matrix.Identity(4)
    o['Base sheet']='Aft study'
    # Plain materials. Independent face islands for later inspection.
    m=o.data;uv=m.uv_layers.new(name='UV_Base')
    g=ceil(sqrt(len(m.polygons)))
    for f in m.polygons:
        a=f.normal.orthogonal().normalized();b=f.normal.cross(a)
        pts=[m.vertices[i].co for i in f.vertices]
        h=max((p-f.center).length for p in pts)
        for i,p in zip(f.loop_indices,pts):
            d=(p-f.center)*(.46/h)
            uv.data[i].uv=((.5+f.index%g+a.dot(d))/g,(.5+f.index//g+b.dot(d))/g)
    return o

def add(group,p,axis,leaf,offset):
    sg=p.sg
    def local(x,y,z):return V((x*sg,y+offset,z))
    A=Part('Lining',group,0.,local)
    # The dark side of the bay is broken by a few strips. Keep a strong
    # value difference between these and the outside face at normal scale.
    for z,length,xc,yc in [(-.136,.568,.056,.363),(-.135,.59,-.14,.369)]:
        A.rod((xc+.019,yc-length/2,z+.026),(xc-.025,yc+length/2,z-.022),.0105,'BrakeRail',8)
    for yf,zf in ((.122,-.104),(.302,-.126),(.530,-.148),(.636,-.153)):
        x=-yf*.066
        A.box(x,yf,zf-.013,.307,.024,.046,'BrakeWell',.004)
        A.box(x,yf,zf+.010,.237,.019,.009,'BrakeRail',.003)
    A.box(-.114,.407,-.128,.079,.327,.038,'BrakeRail',.009)
    A.box(-.122,.408,-.107,.052,.285,.009,'BrakeInner',.008)
    A.box(-.017,.164,-.103,.228,.121,.032,'BrakeDeep',.012)
    # A dark round patch and two short reflections show in the rear photograph.
    A.cyl(-.161,.593,-.145,.045,.031,'BrakePaint',16)
    A.cyl(-.161,.593,-.125,.035,.013,'BrakeDeep',16)
    A.rod((-.103,.645,-.128),(-.113,.390,-.107),.009,'BrakeGlint',8)
    A.rod((-.113,.390,-.107),(-.07,.352,-.108),.009,'BrakeGlint',8)
    A.rod((-.07,.352,-.108),(-.071,.249,-.101),.008,'BrakeGlint',8)
    for x,y,z in [(-.116,.409,-.108),(-.074,.306,-.102),(-.098,.607,-.122)]:
        A.rod((x,y-.013,z),(x,y+.013,z-.002),.013,'BrakePin',8)
    # High, broken glints on the inboard edge in the LA-5021 crop.
    # Keep them inside the dark recess, away from the outside paint.
    A.bar((-.164,.344),(-.154,.554),.054,-.129,.029,'BrakePaint')
    A.rod((-.171,.526,-.109),(-.123,.367,-.087),.0095,'BrakeGlint',8)
    A.box(-.13,.488,-.107,.051,.076,.018,'BrakeGlint',.006,-.31)
    A.box(-.102,.582,-.105,.03,.042,.018,'BrakePin',.006,.35)
    # Short angular masses behind the two front steps.
    for x in (.082,-.116):
        A.box(x,.045,-.095,.115,.067,.046,'BrakeRail',.007)
        A.box(x,.057,-.087,.083,.058,.038,'BrakeInner',.005)
        A.rod((x-.062,.034,-.078),(x+.062,.034,-.078),.012,'BrakeGlint',10)
    anchor=local(-.039,.639,-.106)
    A.box(-.039,.642,-.137,.104,.084,.061,'BrakeRail',.009)
    A.rod((-.107,.639,-.106),(.029,.639,-.106),.024,'BrakeGlint',12)
    A.rod((-.089,.639,-.106),(.01,.639,-.106),.027,'BrakeRail',12)
    pocket=materialize(A,p.side,axis)
    # The lighter edge under the moving panel carries the same pose with it.
    B=Part('Return',group,.0013,local)
    for x in (.082,-.116):
        B.box(x,.063,-.040,.062,.089,.027,'BrakePaint',.006)
        B.box(x,.110,-.046,.048,.111,.018,'BrakeRail',.005)
    B.box(-.010,.214,-.046,.105,.108,.023,'BrakeInner',.012)
    B.box(-.010,.216,-.058,.062,.068,.026,'BrakeGlint',.008)
    B.rod((-.052,.213,-.068),(.033,.213,-.068),.018,'BrakeRail',10)
    inner=materialize(B,p.side,leaf)
    # Single unkeyed graphic brace between visible highlights. A native
    # Stretch To keeps the stroke joined in manually selected still poses.
    end=bpy.data.objects.new('REF_TJ_AirBrakeSpot_'+p.side,None)
    group.objects.link(end);end.parent=leaf
    end.location=local(-.010,.213,-.068);end.empty_display_size=.012;end.empty_display_type='PLAIN_AXES'
    C=Part('Diagonal',group,0.)
    for lo,hi,r,mat in [(0.,.40,.018,'BrakeGlint'),(.38,.95,.022,'BrakeRail'),
            (.36,.411,.024,'BrakePaint'),(.076,.116,.021,'BrakeRail'),(.94,1.,.017,'BrakePin')]:
        C.rod((0,lo,0),(0,hi,0),r,mat,12)
    line=materialize(C,p.side,axis)
    # Move the origin to the base end of the artwork.
    for v in line.data.vertices:v.co+=line.location
    line.data.update();line.location=anchor
    con=line.constraints.new('STRETCH_TO');con.name='Static pose · keep endpoints together'
    con.target=end;con.rest_length=1.;con.volume='NO_VOLUME'
    return dict(recess=pocket.name,return_mesh=inner.name,diagonal=line.name,
        note='Simplified visual accents. The diagonal joins the two highlights in a static pose. No timing, linkage dimensions, driver or simulation.')
