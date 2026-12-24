"""Map original V9 marks onto the paired meshes. No camera-dependent ink.

The hull is the original forty-point loft. The wrap breaks on the top
centreline. Both wings show the pale underside dot to one side in f20533.
"""
from math import pi,cos,sin
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from tank_wall import Forms,material,pair,top
from tank_paint import START,WRAP,WALL,BOUNDS,KEY,TONE,INK,atwall
from coating import texture,layer


def graphic(mesh,shell):
    # Keep the graphics object with the optional tanks. The previously
    # floating arrows now print directly on the hull. This object carries
    # the small raised pale disc in the underside marking.
    assert len(mesh.polygons)==18
    hull=BVHTree.FromPolygons([v.co for v in shell.vertices],
                              [list(p.vertices)for p in shell.polygons])
    a=pi*2.*.178/WRAP
    d=Vector((0.,sin(a),-cos(a)))
    p,n,i,r=hull.ray_cast(Vector((-1.520,0,0))+d,-d)
    assert p and n.dot(d)>.96
    ex=Vector((1,0,0))
    ey=d.cross(ex)
    rings=[]
    for scale,depth,slot in [(1.,-.003,0),(1.,.0012,0),(.954,.0025,1),
             (.802,.0038,1),(.757,.0038,0),(.695,.0037,2),(.639,.0042,2)]:
        v=[]
        for i in range(28):
            t=2*pi*i/28
            probe=p+scale*.029*(ex*cos(t)+ey*sin(t))
            q,normal,face,dist=hull.ray_cast(probe+d*.015,-d)
            assert q and dist<.022
            v.append(q+normal*depth+Vector((0.,0.,1.17)))
        rings.append((v,slot))
    art=Forms()
    art.loft(rings,.266)
    art.write(mesh,[material('DiskEdge',(.091,.102,.109),.53),
                    material('DiskRim',(.362,.385,.392),.361,.45),
                    material('DiskPrint',(.468,.451,.363),.428)])


def paint_uv(mesh,wall=False):
    old=mesh.uv_layers.active
    uv=mesh.uv_layers.new(name=KEY,do_init=False)
    x0,y0,w,h=BOUNDS
    def xy(x,y):
        assert x0<=x<=x0+w and y0<=y<=y0+h
        return ((x-x0)/w,1.-(y-y0)/h)
    for f in mesh.polygons:
        pts=[mesh.vertices[j].co for j in f.vertices]
        if wall:
            side=1 if f.center.y>0 else -1
            values=[xy(atwall(v.x,side),WALL-(v.z+1.17-top(v.x))) for v in pts]
        elif len(f.vertices)==4:
            # Indices of new seam cuts keep the same order as the base rings.
            phase=[(i-10)%40 for i in f.vertices]
            if max(phase)-min(phase)>1:
                phase=[40 if i==0 else i for i in phase]
            assert max(phase)-min(phase)==1
            values=[xy(v.x,START+WRAP*i/40.) for v,i in zip(pts,phase,strict=True)]
        else:
            # Existing tiny cap polygons. Keep this projection out of the ink.
            assert len(pts)==40
            values=[xy(-3.398+.023*cos(i*pi/20.),.071+.023*sin(i*pi/20.))for i in range(40)]
        for j,value in zip(f.loop_indices,values,strict=True):
            uv.uv[j].vector=value
    mesh.uv_layers.active=old
    mesh.update()


def screen(mat,marks,wall):
    nt=mat.node_tree
    shader=nt.nodes['Principled BSDF']
    def node(kind,x,y,label):
        q=nt.nodes.new('ShaderNode'+kind)
        q.name=q.label='V9 · '+label
        q.location=(shader.location.x+x,shader.location.y+y)
        return q
    uv=node('UVMap',-1550,-1980,'Tank stencil coordinates')
    uv.uv_map=KEY
    t=node('TexImage',-1350,-1980,'Tank paint masks')
    t.image=marks;t.extension='EXTEND'
    nt.links.new(uv.outputs[0],t.inputs['Vector'])
    channels=node('SeparateColor',-1010,-2020,'Red, charcoal, yellow')
    nt.links.new(t.outputs[0],channels.inputs[0])
    base=shader.inputs['Base Color']
    src=base.links[0].from_socket
    mixes=([(1,'Small marks',(.040,.051,.058)),(2,'Pale points',(.567,.378,.106))] if wall else
           [(1,'Charcoal print',(.009,.013,.019)),(0,'Signal red',(.457,.045,.043))])
    for i,(mask,label,c) in enumerate(mixes):
        mix=node('MixRGB',-802+221*i,-2045,label)
        nt.links.new(channels.outputs[mask],mix.inputs[0])
        nt.links.new(src,mix.inputs[1])
        mix.inputs[2].default_value=(*c,1.)
        src=mix.outputs[0]
    nt.links.new(src,base)


def apply():
    shell=pair('TankShell')
    side=pair('TankBlend')
    badge=pair('TankGraphic')
    assert len(shell.vertices)==2440 and len(shell.polygons)==2402
    assert side.materials[0].name=='M_TJ_V9_TankWall'
    graphic(badge,shell)
    tone=texture('TJ • V9 • Tank finish',TONE)
    marks=texture('TJ • V9 • Tank markings',INK)
    paint_uv(shell)
    paint_uv(side,True)
    # Move the colour discontinuities onto the original curved skin and
    # replace the three evenly dark bands with two fine, broken seams.
    for poly in shell.polygons:
        poly.material_index=int(poly.center.x>1.854)
    shell.materials[1]=material('TankCap',(.021,.032,.048),.307,.115,.042)
    source=shell.materials[0]
    assert source.name=='M_TJ_V1_TankShell'
    source.use_fake_user=True
    skin=layer(source,'V9Cylinder',KEY,tone,contrast=.973,rough=.43,relief=.0028,strength=.38)
    screen(skin,marks,False)
    shell.materials[0]=skin
    for k in (0,1,3,4,5):
        old=side.materials[k]
        ma=layer(old,'V9Wall',KEY,tone,contrast=.991,rough=.46,relief=.0035,strength=.415)
        screen(ma,marks,True)
        side.materials[k]=ma
    shell.update();side.update()
    return dict(finish=tone.name,artwork=marks.name,coordinate=KEY,
                scope='Two optional shells and their painted side faces. No change to original hull vertices.')
