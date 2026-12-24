"""Paint placement on the V6 body, after shoulder.py.

Two channels of a small local atlas suppress the older generic shoulder
printing and set the yellow 2 beside the new hood. The third channel
masks the old relief. Feed the original ink and height chains. No changes
to the packed originals. Run the drawing step with project Python.
"""
from pathlib import Path

FILE='V6-shoulder.png'
X0,Z0=-4.12,2.18
DX,DZ=2.048,.512


def artwork():
    from PIL import Image,ImageDraw
    scale=3
    size=(2048,1024)
    mask,ink,depth=[Image.new('L',tuple(i*scale for i in size),0) for j in range(3)]
    source=ImageDraw.Draw(mask)
    relief=ImageDraw.Draw(depth)
    paint=ImageDraw.Draw(ink)
    for index,sg in enumerate((1,-1)):
        def at(x,z):
            return (round(1000*(x-X0)*scale),round(1000*(DZ*(index+1)-z+Z0)*scale))
        def rect(left,right,low,high,erase=False):
            box=(*at(left,high),*at(right,low))
            source.rectangle(box,fill=255)
            if erase:relief.rectangle(box,fill=255)
        # Earlier artwork had identical outlined cards and text in both
        # areas. 0104 and 0841 show a more open shoulder at these points.
        for x in (-2.37,-3.55):
            rect(x-.120,x+.120,2.322,2.413,True)
            rect(x-.056,x+.095,2.408,2.461)
        rect(-2.572,-2.506,2.419,2.475)
        if sg==1:rect(-3.904,-3.837,2.319,2.378)
        # A small painted 2 with a short underline. Observed in both
        # projections. Align to the fuselage rather than to the wing.
        def glyph(points,opacity):
            paint.polygon([at(-2.562-sg*u*.001,2.312+v*.001)
                           for u,v in points],fill=opacity)
        glyph([(-14,6),(-14,12),(-11,17),(-6,19),(4,19),(10,17),(13,12),
               (13,6),(11,1),(4,-4),(-4,-9),(14,-9),(14,-15),(-14,-15),
               (-14,-10),(-11,-6),(-5,-2),(3,4),(5,7),(5,11),(2,14),
               (-4,13),(-6,10),(-6,6)],216)
        glyph([(-22,-17),(23,-17),(23,-21),(-22,-21)],190)
    target=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'/FILE
    rgb=Image.merge('RGB',(mask,ink,depth))
    rgb.resize(size,Image.Resampling.LANCZOS).save(target,compress_level=8)


def suppress_duplicate(scene):
    # The same number was also printed upside down on the existing wing
    # map right at the shoulder seam. Gate only that small piece of ink.
    mat=scene.objects['SM_TJ_Wing_L'].material_slots[0].material
    assert mat==scene.objects['SM_TJ_Wing_R'].material_slots[0].material
    g=mat.node_tree
    plate=next(n for n in g.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name=='TJ • V04 • Wings')
    coord=plate.inputs['Vector'].links[0].from_socket
    assert coord.node.uv_map=='UV_Wings'
    original=plate.outputs['Alpha']
    links=[e.to_socket for e in original.links]
    assert links
    y=min(n.location.y for n in g.nodes)-478
    def op(kind,mode,x):
        q=g.nodes.new('ShaderNode'+kind)
        q.location=x,y
        q.label='V6 · One shoulder numeral'
        q.operation=mode
        return q
    distance=op('VectorMath','DISTANCE',-1610)
    g.links.new(coord,distance.inputs[0])
    distance.inputs[1].default_value=((5.56-2.624)/8.46,.5+.891/8.46,0.)
    outside=op('Math','GREATER_THAN',-1390)
    outside.inputs[1].default_value=.047/8.46
    g.links.new(distance.outputs['Value'],outside.inputs[0])
    opacity=op('Math','MULTIPLY',-1170)
    g.links.new(original,opacity.inputs[0])
    g.links.new(outside.outputs[0],opacity.inputs[1])
    for socket in links:g.links.new(opacity.outputs[0],socket)


def apply():
    import bpy
    import coating
    import hashlib
    suppress_duplicate(bpy.context.scene)
    body=bpy.context.scene.objects['SM_TJ_Body']
    src=body.material_slots[0].material
    mat=src.copy()
    mat.name='M_TJ_V6_Airframe'
    body.material_slots[0].material=mat
    uv='UV_V6_Shoulder'
    def coordinates(poly,verts):
        lane=.5 if poly.center.y>=0. else 0.
        out=[((v.x-X0)/DX,lane+(v.z-Z0)/DZ*.5)for v in verts]
        # Do not wrap the opposite side print onto a different height.
        if max(v.z for v in verts)<Z0 or min(v.z for v in verts)>Z0+DZ:
            return [(-.05,-.05) for v in verts]
        return out
    coating.attribute(body,uv,coordinates)
    img=coating.texture('TJ • V6 • Shoulder marks',FILE)
    graph=mat.node_tree
    link=graph.links.new
    y=min(n.location.y for n in graph.nodes)-590
    def node(t,x,h,label):
        n=graph.nodes.new('ShaderNode'+t)
        n.location=x,y+h
        n.name=n.label='V6 · '+label
        return n
    def image(key):
        return next(n for n in graph.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name==key)
    colour=image('TJ • V04 • Fuselage')
    relief=image('TJ • V05 • Fuselage relief')
    sample=node('UVMap',-1900,0,'Shoulder coordinates')
    sample.uv_map=uv
    texture=node('TexImage',-1660,0,'Body inks')
    texture.image=img
    texture.extension='CLIP'
    link(sample.outputs[0],texture.inputs[0])
    channels=node('SeparateColor',-1350,0,'Clear, print, relief')
    link(texture.outputs[0],channels.inputs[0])

    def redirect(sock,mask,val,level,label):
        targets=[e.to_socket for e in sock.links]
        assert len(targets)==1
        mix=node('MixRGB',-1040,level,label)
        link(mask,mix.inputs[0])
        link(sock,mix.inputs[1])
        mix.inputs[2].default_value=(*val,1.)
        link(mix.outputs[0],targets[0])
    opacity=colour.outputs['Alpha']
    dest,=[e.to_socket for e in opacity.links]
    clip=node('Math',-1030,170,'Unprinted surface')
    clip.operation='SUBTRACT'
    clip.inputs[0].default_value=1.
    link(channels.outputs[0],clip.inputs[1])
    base=node('Math',-790,170,'Retain other stencils')
    base.operation='MULTIPLY'
    link(clip.outputs[0],base.inputs[0])
    link(opacity,base.inputs[1])
    ink=node('Math',-545,170,'Stencil opacity')
    ink.operation='MAXIMUM'
    link(base.outputs[0],ink.inputs[0])
    link(channels.outputs[1],ink.inputs[1])
    link(ink.outputs[0],dest)
    yellow=node('Math',-1280,-446,'Bound ink colour')
    yellow.operation='MULTIPLY'
    yellow.use_clamp=True
    link(channels.outputs[1],yellow.inputs[0])
    yellow.inputs[1].default_value=12.
    redirect(colour.outputs[0],yellow.outputs[0],(.958,.571,.037),-100,'Warm yellow')
    redirect(relief.outputs[0],channels.outputs[2],(.502,)*3,-430,'Clear old card')
    return dict(image=img.name,sha=hashlib.sha256(img.packed_file.data).hexdigest(),
                host=body.name,reference=['0100','0104','0841'],
                limits='Original game stencil. Placement, mark design and brightness approximate.')


if __name__=='__main__':artwork()
