"""Dull, soft seat covers and directional warp on the straps.
B1 guides the broad shoulder contrast. Stitch timing, creases, loose webbing
and colours are artist choices. All three channels are independent data.
"""
import bpy
import numpy as np
from math import tau,sin,cos
from drape import part,record,matrix
from parts import srgb

def packed(name,channels):
    h,w=channels[0].shape
    a=np.ones((h,w,4),np.float32)
    for j,c in enumerate(channels):a[:,:,j]=c
    assert np.isfinite(a).all()
    np.clip(a,0,1,out=a)
    key='TJ • V05 • '+name
    assert key not in bpy.data.images
    image=bpy.data.images.new(key,width=w,height=h,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(a.ravel())
    image.update();image.filepath_raw='//paint/V05-'+name+'.png'
    image.file_format='PNG'
    image.pack()
    assert image.packed_file
    return image

def grid(n):
    a=(np.arange(n,dtype=np.float32)+.5)/n
    return a[None,:],a[:,None]
def belt_maps():
    u,v=grid(768)
    # A repeat in both directions, with a heavier selvedge. Two slightly
    # staggered lines of thread run with the length of the strap.
    x=u*56+.023*np.sin(tau*(5*v+u))+.012*np.sin(tau*(17*v-9*u))
    y=v*62+.026*np.cos(tau*(7*u+v))
    w=np.cos(tau*x);f=np.cos(tau*y)
    over=.5+.48*np.cos(.5*tau*x)*np.cos(.5*tau*y)
    rib=np.cos(tau*16*u+.036*np.cos(tau*(u-2*v)))
    mass=np.zeros_like(x)
    groove=np.zeros_like(x)
    for j,c in enumerate([.109,.891]):
        a=(u-c)+.0015*np.sin(tau*(3*v+j*.25))+.00066*np.sin(12*tau*v)
        b=(v*12+.42*j+.020*np.sin(tau*v))%1.-.5
        stitch=np.exp(-((a+.0015*b)/.0075)**2-(b/.356)**8)
        hole=np.exp(-((a/.010)**2+((np.abs(b)-.354)/.075)**2))
        mass+=stitch
        groove+=np.exp(-((a/.015)**2))*.20+hole*.75
    woven=.116*w+.041*f+.047*w*over+.032*f*(1.-over)+.039*rib
    height=.5+woven+.265*mass-.25*groove
    pigment=.51+.45*woven+.063*rib+.394*mass-.24*groove
    spec=.49+.22*w-.082*f+.125*mass+.09*rib
    return packed('Web grain',[height,pigment,spec])

def seat_maps():
    u,v=grid(768)
    warp=92*u+.065*np.sin(tau*(4*u+7*v))+.041*np.sin(tau*(13*u-3*v))
    fill=84*v+.062*np.sin(tau*(2*u-6*v))+.019*np.sin(tau*(19*v+18*u))
    top=.5+.5*np.cos(tau*.5*warp)*np.cos(tau*.5*fill)
    yarn=np.cos(tau*warp)*(.052+.126*top)+np.cos(tau*fill)*(.052+.126*(1-top))
    slub=.65*np.cos(tau*(5*u+9*v))+.29*np.cos(tau*(8*u-v))
    return packed('Upholstery',[.5+yarn+.035*slub,.5+.47*yarn+.027*slub,.5+.64*yarn+.085*slub])

def compression():
    # Padding is softer near the seams. Heights make shallow creases whose
    # contrast moves with a light. There are no painted-in occlusion shadows.
    u,v=grid(768)
    plate=.5+.112*np.sin(np.pi*u)*np.sin(np.pi*v)
    for x,y,angle,l,w,amplitude,bend in [
            (.074,.244,.195,.227,.014,.198,.47),(.067,.299,.05,.158,.011,.102,-.6),
            (.058,.594,-.31,.192,.015,.168,.21),(.041,.778,.18,.225,.016,.121,.79),
            (.925,.719,2.85,.209,.011,.179,.37),(.916,.742,3.07,.117,.008,.141,.52),
            (.94,.162,3.28,.249,.016,.202,.31),(.88,.321,2.78,.129,.009,.113,.81),
            (.372,.968,-1.21,.124,.012,.105,.43),(.683,.043,1.224,.191,.013,.158,-.42),
            (.656,.068,1.75,.115,.010,.141,-.26),(.812,.895,-1.949,.129,.012,.094,.05)]:
        t=(u-x)*cos(angle)+(v-y)*sin(angle)
        d=(v-y)*cos(angle)-(u-x)*sin(angle)+bend*t*t
        env=np.exp(-((t-.031)/l)**2*2.43)
        plate+=amplitude*env*(.43*np.exp(-((d+w*1.14)/(w*1.69))**2)-np.exp(-(d/w)**2))
    edge=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
    plate=.5+(plate-.5)*np.clip(edge/.06,0,1)
    return packed('Cushion folds',[plate,plate,plate])

def assign(o,index,key,cache):
    slot=o.material_slots[index]
    if key not in cache:
        m=slot.material.copy()
        m.name='M_TJ_V05_'+key
        assert m.name=='M_TJ_V05_'+key
        cache[key]=m
    slot.link='OBJECT';slot.material=cache[key]

def tint(m,colour,lo,hi,sheen):
    n=m.node_tree.nodes
    shader=n['Principled BSDF']
    ramp=n['Color Ramp'].color_ramp
    m.diffuse_color=srgb(colour)
    for i,p in enumerate(ramp.elements):p.color=(*(a*(.909+.182*i)for a in m.diffuse_color[:3]),1)
    n['Map Range'].inputs[3].default_value=lo
    n['Map Range'].inputs[4].default_value=hi
    n['Bump'].inputs['Strength'].default_value=.086
    shader.inputs['Sheen Weight'].default_value=sheen
    shader.inputs['Sheen Roughness'].default_value=.53

def pattern(m,uvname,texture,strap=False,pad=None):
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    p=nodes['Principled BSDF']
    def node(k,x,y,label):
        n=nodes.new('ShaderNode'+k);n.location=p.location[0]+x,p.location[1]+y;n.label=label
        return n
    def stamp(layer,im,y):
        uv=node('UVMap',-1690,y,layer);uv.uv_map=layer
        tex=node('TexImage',-1458,y,im.name);tex.image=im;tex.interpolation='Linear'
        if layer=='UV_V05_Crease':tex.extension='EXTEND'
        link(uv.outputs[0],tex.inputs['Vector'])
        return tex.outputs[0]
    def emboss(value,weight,depth,y,label):
        b=node('Bump',-348,y,label)
        b.inputs['Strength'].default_value=weight
        b.inputs['Distance'].default_value=depth
        b.inputs['Filter Width'].default_value=.32
        link(value,b.inputs['Height'])
        link(p.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
        link(b.outputs['Normal'],p.inputs['Normal'])
    def scale(src,a,b,x,y,label):
        n=node('MapRange',x,y,label)
        n.inputs['To Min'].default_value=a;n.inputs['To Max'].default_value=b
        link(src,n.inputs[0])
        return n.outputs[0]
    def mult(socket,value,y):
        n=node('MixRGB',-701,y,'Textile variation')
        n.blend_type='MULTIPLY';n.inputs[0].default_value=1.
        link(socket.links[0].from_socket,n.inputs[1]);link(value,n.inputs[2])
        link(n.outputs[0],socket)
    rgb=node('SeparateColor',-1150,-821,'Height · fibre · finish')
    link(stamp(uvname,texture,-803),rgb.inputs[0])
    mult(p.inputs['Base Color'],scale(rgb.outputs[1],.44 if strap else .565,1.54 if strap else 1.422,-954,-724,'Tone'),-673)
    mult(p.inputs['Roughness'],scale(rgb.outputs[2],.829,1.17,-954,-1040,'Highlight'),-1017)
    emboss(rgb.outputs[0],.421 if strap else .346,.000344 if strap else .00047,-840,'Woven grain')
    if pad:emboss(stamp('UV_V05_Crease',pad,-1403),.67,.00266,-1290,'Soft creases')

def upholstery(o):
    d=o.data;pts=record(o)
    prev=d.uv_layers.active_index
    uv=d.uv_layers.new(name='UV_V05_Fabric',do_init=False)
    broad=d.uv_layers.new(name='UV_V05_Crease',do_init=False)
    uv=d.uv_layers['UV_V05_Fabric']
    bounds=[(min(q),max(q))for q in zip(*pts)]
    for poly in d.polygons:
        n=(matrix(o).to_3x3()@poly.normal)
        axis=max(range(3),key=lambda j:abs(n[j]))
        a,b=[(1,2),(0,2),(0,1)][axis]
        for loop in poly.loop_indices:
            v=pts[d.loops[loop].vertex_index]
            uv.data[loop].uv=(v[a]/.108,v[b]/.108)
            u,w=[(v[i]-bounds[i][0])/(bounds[i][1]-bounds[i][0])for i in (a,b)]
            if o.name.endswith('_R'):u=1-u
            if axis==0 and n[0]>.7 and ('Backrest' in o.name or 'HeadPad' in o.name):broad.data[loop].uv=(u,w)
            elif axis==2 and n[2]>.7 and o.name=='SM_TJ_Cushion':broad.data[loop].uv=(1-w,u)
            else:broad.data[loop].uv=(0,0)
    d.uv_layers.active_index=prev

def hardware():
    fitted={}
    for side in ['L','R']:
        for stem in ['WebSlider','Adjuster','LapTab']:
            ob=part(stem+'_'+side)
            for i,slot in enumerate(ob.material_slots):
                k=slot.material.name
                if k in ['M_TJ_V03_Lock','M_TJ_V03_Spun','M_TJ_V03_SeatMetal']:
                    assign(ob,i,'Buckle'+k.split('_')[-1],fitted)
    for key,col,metal,rough in [('BuckleLock','525e63',.654,.31),('BuckleSpun','768487',.71,.376),('BuckleSeatMetal','313b3e',.48,.361)]:
        m=fitted[key];p=m.node_tree.nodes['Principled BSDF']
        if p.inputs['Base Color'].is_linked:
            assert key=='BuckleSeatMetal'
            m.node_tree.nodes['Color Ramp'].color_ramp.elements[0].color=srgb('273234')
            m.node_tree.nodes['Color Ramp'].color_ramp.elements[1].color=srgb('333e42')
        else:p.inputs['Base Color'].default_value=m.diffuse_color=srgb(col)
        p.inputs['Metallic'].default_value=metal
        if not p.inputs['Roughness'].is_linked:p.inputs['Roughness'].default_value=rough
        p.inputs['Anisotropic'].default_value=.276
    return sorted(fitted)

def apply():
    records={};cloth={}
    straps=belt_maps();seat=seat_maps();soft=compression()
    for side in ('L','R'):
        for kind in ('ShoulderWeb','NeckFold','LapEdge'):
            o=part(kind+'_'+side)
            assert o.data.uv_layers.get('UV_V05_Warp')
            for j,sl in enumerate(o.material_slots):
                key=sl.material.name.removeprefix('M_TJ_V03_')
                assert key in ('Web','WebEdge','Belt')
                assign(o,j,key,cloth)
    for key,pigment,lo,hi,sheen in [('Web','434e50',.44,.603,.187),('Belt','3b4340',.579,.734,.137),('WebEdge','69716b',.544,.692,.128)]:
        tint(cloth[key],pigment,lo,hi,sheen)
        pattern(cloth[key],'UV_V05_Warp',straps,True)
        records[key]=dict(colour=pigment,roughness=[lo,hi],sheen=sheen)
    for key,users,colour in [('HeadCloth',['HeadPad'],'494b45'),('PanCloth',['Cushion'],'434639'),('DeepCloth',['Backrest'],'313a38'),
                             ('SideCloth',['ShoulderPad_L','ShoulderPad_R','Bolster_L','Bolster_R'],'3c463b')]:
        for n in users:
            o=bpy.context.scene.objects['SM_TJ_'+n]
            assert len(o.material_slots)==1 and 'Cloth' in o.material_slots[0].material.name
            assign(o,0,key,cloth)
            upholstery(o)
        tint(cloth[key],colour,.675,.829,.162)
        pattern(cloth[key],'UV_V05_Fabric',seat,False,soft if key!='SideCloth' else None)
        records[key]=dict(colour=colour,users=users,folds=key!='SideCloth')
    records['fittings']=hardware()
    return records
