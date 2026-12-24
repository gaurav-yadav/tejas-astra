"""V10. Two original finish marks on the body and local masking of inherited ink.

Use after aft_paint. RGB channels are for the old-print mask, the pale
accent and rub, and the red accent. Positions are photo-based estimates.
The V04 plates remain packed for future schemes.
"""
from pathlib import Path
from math import sin,cos,tau
from aft_paint import START, SPAN, HEIGHT, OFFSET


FILE='V10-shoulder-ink.png'


def artwork():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    from random import Random

    out=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'/FILE
    rng=Random(137)
    size=(2048,1024)
    scale=1500
    planes=[Image.new("L",tuple(i*3 for i in size))for _ in range(3)]
    clear,pale,red=[ImageDraw.Draw(i)for i in planes]

    def at(x,d,port):
        return (round((x-START)*scale),round((OFFSET+d+(0 if port else HEIGHT))*scale))

    for port in (True,False):
        # A faded number remained high on the right. There is a separate
        # yellow 2 down by the wing in 0841 and the IAF Singapore photo.
        # A broad, empty legacy panel crossed the raised AftJoin.
        # Isolate its area for the deck ink and the body ink together.
        clear.rectangle((*at(1.745,-.205,port),*at(2.345,.406,port)),fill=255)
        clear.rectangle((*at(3.807,.058,port),*at(3.941,.257,port)),fill=255)
        # The inherited deck line meets a second generic side line at
        # the little glint. Retain the former and its fasteners.
        clear.rectangle((*at(3.134,-.215,port),*at(3.369,.316,port)),fill=255)
        pen=red if port else pale
        x,d=(1.953,.093) if port else (2.270,.236)
        def oval(a,b,opacity):
            pen.ellipse((*at(x-a,d-b,port),*at(x+a,d+b,port)),fill=opacity)
        oval(.049,.045,165 if port else 99)
        oval(.046,.042,224 if port else 132)
        oval(.037,.034,236 if port else 142)
        for i in range(10):
            step=tau*(i+.13)/10
            if i in (6,7) and not port:
                continue
            u,v=at(x+.041*cos(step),d+.037*sin(step),port)
            pen.ellipse((u-4,v-4,u+4,v+4),fill=14)
        if port:
            oval(.018,.015,28)
            oval(.015,.012,0)
            red.line((at(x-.024,d-.003,True),at(x-.014,d-.003,True)),12,4)
        for i in range(130):
            theta=tau*rng.random()
            radius=rng.uniform(.019,.047)
            u,v=at(x+radius*cos(theta),d+.925*radius*sin(theta),port)
            pen.line((u,v,u+rng.randint(1,5),v),rng.randint(78,163),rng.randint(1,3))

    # Broad low-chroma mark behind the right side glint. Modulate
    # intensity inside the brush so the end fades before the brake tabs.
    yy,xx=np.mgrid[0:202,0:1190].astype('float32')
    dy=(yy-93+.013*xx)/82
    halo=np.exp(-dy*dy*1.97-(xx/630)**2.7)*.81
    field=(1.-np.exp(-np.maximum(xx-15.,0.)/67.))*halo
    dab=Image.fromarray(np.clip(np.rint(field*89),0,255).astype('uint8'))
    planes[1].paste(dab,at(3.102,-.024,False))
    planes[0]=planes[0].filter(ImageFilter.GaussianBlur(5))
    Image.merge('RGB',planes).resize(size,Image.Resampling.LANCZOS).save(out,compress_level=7)


def hide_wing_duplicate(scene):
    # Move the red disc at y .89 onto the body. The other discs, line
    # and later V7 roundel projection are deliberately left alone.
    left=scene.objects['SM_TJ_Wing_L'].material_slots[0]
    right=scene.objects['SM_TJ_Wing_R'].material_slots[0]
    assert left.material==right.material and left.material.name=='M_TJ_V1_SkinWingPrint'
    tree=left.material.node_tree
    print_node=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image and
                    n.image.name=='TJ • V04 • Wings')
    coord=next(n for n in tree.nodes if n.type=='UVMAP' and n.uv_map=='UV_Wings')
    original=print_node.outputs['Alpha']
    links=[e.to_socket for e in original.links]
    assert links
    y=min(n.location.y for n in tree.nodes)-424
    def op(kind,mode,x):
        node=tree.nodes.new('ShaderNode'+kind)
        node.location=(x,y)
        node.label='V10 · Disc transferred to the upper shoulder'
        node.operation=mode
        return node
    connect=tree.links.new
    distance=op('VectorMath','DISTANCE',-1588)
    distance.inputs[1].default_value=((5.56-2.015)/8.46,.5+.89/8.46,0.)
    connect(coord.outputs[0],distance.inputs[0])
    outside=op('Math','GREATER_THAN',-1356)
    outside.inputs[1].default_value=.066/8.46
    connect(distance.outputs['Value'],outside.inputs[0])
    alpha=op('Math','MULTIPLY',-1140)
    connect(original,alpha.inputs[0])
    connect(outside.outputs[0],alpha.inputs[1])
    for target in links:
        connect(alpha.outputs[0],target)
    return left.material.name


def apply():
    import bpy
    import coating
    scene=bpy.context.scene
    m=scene.objects['SM_TJ_Body'].material_slots[0].material
    assert m.name.startswith('M_TJ_V10Quarter_')
    # Keep the existing join seated but bring its width closer to
    # the fine line across 0104 instead of a dark hoop.
    seam=scene.objects['SM_TJ_AftJoin'].data
    assert seam.users==1 and abs(seam.bevel_depth-.005)<1e-6
    assert seam.materials[0].name=='M_TJ_Line'
    seam.bevel_depth=.0017
    line=seam.materials[0].copy()
    line.name='M_TJ_V10_QuarterJoin'
    line.diffuse_color=(.139,.174,.204,1.)
    line.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=line.diffuse_color
    seam.materials[0]=line
    old=hide_wing_duplicate(scene)
    tex=coating.texture('TJ • V10 • Shoulder finish',FILE)
    tree=m.node_tree
    connect=tree.links.new
    floor=min(n.location.y for n in tree.nodes)-604
    def new(kind,label,x,y=0):
        n=tree.nodes.new('ShaderNode'+kind)
        n.name=n.label='V10 · '+label
        n.location=x,floor+y
        return n
    u=new('UVMap','Shoulders',-2210)
    u.uv_map='UV_V10Quarter'
    read=new('TexImage','Body ink',-1976)
    read.image=tex
    read.extension='CLIP'
    connect(u.outputs[0],read.inputs['Vector'])
    rgb=new('SeparateColor','Erase, buff and red',-1660)
    connect(read.outputs[0],rgb.inputs[0])
    fade=new('Math','Keep previous ink',-1340,25)
    fade.operation='SUBTRACT'
    fade.inputs[0].default_value=1.
    connect(rgb.outputs[0],fade.inputs[1])
    paint=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image and
               n.image.name=='TJ • V04 • Fuselage')
    alpha=paint.outputs['Alpha']
    dest,=[q.to_socket for q in alpha.links]
    opacity=new('Math','Keep adjacent panels',-1090,45)
    opacity.operation='MULTIPLY'
    connect(alpha,opacity.inputs[0])
    connect(fade.outputs[0],opacity.inputs[1])
    connect(opacity.outputs[0],dest)
    depth=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image and
               n.image.name=='TJ • V05 • Fuselage relief').outputs[0]
    taps=[q.to_socket for q in depth.links]
    relief=new('MixRGB','Recess mask',-1080,-242)
    connect(rgb.outputs[0],relief.inputs[0])
    connect(depth,relief.inputs[1])
    relief.inputs[2].default_value=(.502,.502,.502,1.)
    for socket in taps:
        connect(relief.outputs[0],socket)
    split=new('SeparateXYZ','Aft coordinate',-2300,-730)
    connect(u.outputs[0],split.inputs[0])
    front=new('Math','Forward portion only',-2000,-720)
    front.operation='LESS_THAN'
    front.inputs[1].default_value=(2.402-START)/SPAN
    connect(split.outputs[0],front.inputs[0])
    keep=new('Math','Edge of the old panel',-1780,-720)
    keep.operation='MULTIPLY'
    connect(front.outputs[0],keep.inputs[0])
    connect(rgb.outputs[0],keep.inputs[1])
    count=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image and
               n.image.name=='TJ • Deck • LA-5097').outputs['Alpha']
    taps=[q.to_socket for q in count.links]
    assert taps
    clip=new('Math','Keep deck',-1460,-740)
    clip.operation='SUBTRACT'
    clip.inputs[0].default_value=1.
    connect(keep.outputs[0],clip.inputs[1])
    ink=new('Math','Adjacent deck printing',-1170,-740)
    ink.operation='MULTIPLY'
    connect(clip.outputs[0],ink.inputs[0])
    connect(count,ink.inputs[1])
    for socket in taps:
        connect(ink.outputs[0],socket)
    depth=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image and
               n.image.name=='TJ • V05 • Deck relief').outputs[0]
    taps=[q.to_socket for q in depth.links]
    assert taps
    flat=new('MixRGB','Clear that recess',-1150,-1039)
    connect(keep.outputs[0],flat.inputs[0])
    connect(depth,flat.inputs[1])
    flat.inputs[2].default_value=(.502,.502,.502,1.)
    for socket in taps:
        connect(flat.outputs[0],socket)
    shade=tree.nodes['Principled BSDF'].inputs['Base Color']
    source=shade.links[0].from_socket
    for i,(name,tone) in enumerate([('Rub and pale patch',(.504,.465,.39,1.)),
                                     ('Port circle',(.493,.021,.039,1.))],1):
        n=new('MixRGB',name,-980+i*251,117)
        connect(rgb.outputs[i],n.inputs[0])
        connect(source,n.inputs[1])
        n.inputs[2].default_value=tone
        source=n.outputs[0]
    connect(source,shade)
    return dict(mesh='SM_TJ_Body',join=seam.bevel_depth,inks=tex.name,wing_mask=old,source='0104, 0296, f02530, 0841, f20180 and LA-5017')


if __name__=='__main__':
    artwork()
