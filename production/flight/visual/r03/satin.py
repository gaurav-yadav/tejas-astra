"""Shared collar plus editable, low-frequency sheen at existing atlas boundaries.
Coordinates are in local art units from production/assembly/paint.py. Vertical
returns outside the atlas pick up the neutral edge value. No photographic pixels.
"""
import bpy
import numpy as np
from parts import srgb

def field(key):
    # Texture rows run bottom to top in Blender. A fin top row is the
    # starboard side. A wing top row is the upper surface on both wings.
    wing=key=='Wings'
    n,x0,span,h0=(2048,-5.56,8.46,0.) if wing else (1024,-6.60,4.,2.465)
    scale=n/span
    x=x0+(np.arange(n,dtype='f')[None,:]+.5)/scale
    y=h0+(np.arange(n//2,dtype='f')[:,None]+.5)/scale
    arr=np.zeros((n//2,n),dtype='f')
    def facet(pts,value):
        # Intersect half-planes of a convex region, fading at the boundary.
        edges=list(zip(pts,pts[1:]+pts[:1]))
        sign=np.sign(sum(u*v2-v*u2 for (u,v),(u2,v2) in edges))
        assert sign
        lo,hi=np.array(pts).min(0),np.array(pts).max(0)
        col=np.s_[np.searchsorted(x[0],lo[0]-2/scale):np.searchsorted(x[0],hi[0]+2/scale)]
        row=np.s_[np.searchsorted(y[:,0],lo[1]-2/scale):np.searchsorted(y[:,0],hi[1]+2/scale)]
        sub=arr[row,col]
        d=np.ones_like(sub)
        for (u,v),(u2,v2) in edges:
            dx,dy=u2-u,v2-v
            cross=dx*(y[row,:]-v)-dy*(x[:,col]-u)
            np.minimum(d,sign*cross/np.hypot(dx,dy),out=d)
        sub+=np.clip(.5+d*scale,0,1)*(value-sub)
    if wing:
        leading=[(2.44,.79),(2.26,.946),(2.04,1.102),(1.72,1.272),(1.24,1.456),(.78,1.64),
                 (-.15,2.064),(-1.03,2.488),(-1.45,2.7),(-2.39,3.212),(-3.29,3.724),(-3.78,4.004),(-3.93,4.1)]
        for i,r in [(1,-.024),(3,.022),(5,-.034),(7,-.019),(9,.034)]:
            (a,b),(c,d)=leading[i:i+2]
            facet([(a+.04,b),(c+.04,d),(c-.232,d),(a-.232,b)],r)
        facet([(-4.34,2.485),(-3.09,2.513),(-3.30,1.64),(-4.52,1.605)],.028)
        facet([(-3.296,1.646),(-3.093,2.51),(-1.491,2.494),(-1.683,1.697)],-.034)
        facet([(-4.595,1.12),(-3.432,1.12),(-3.302,1.633),(-4.518,1.599)],-.021)
        # Break the common leading-edge response across the aft movable panels.
        facet([(-5.44,1.346),(-4.569,1.332),(-4.343,2.855),(-4.979,2.88)],-.026)
        facet([(-4.975,2.882),(-4.314,2.858),(-4.156,3.949),(-4.683,3.949)],.023)
        upper=arr.copy()
        for u,v,w,h,r in [(-3.71,2.367,.24,.132,-.067),(-2.88,1.407,.33,.214,.055),
                          (-1.64,1.941,.232,.127,.058),(-2.132,2.27,.165,.102,-.044)]:
            facet([(u-w/2,v-h/2),(u+w/2,v-h/2),(u+w/2,v+h/2),(u-w/2,v+h/2)],r)
        lower=arr
    else:
        facet([(-5.839,4.18),(-5.268,3.111),(-5.212,2.870),(-6.518,2.87)],.026)
        facet([(-5.829,4.126),(-5.392,4.119),(-4.604,3.602),(-5.262,3.115)],-.027)
        facet([(-6.125,4.008),(-5.945,4.257),(-5.662,4.224),(-5.806,4.014)],.062)
        facet([(-4.05,2.829),(-3.903,2.829),(-3.903,2.917),(-4.05,2.917)],-.051)
        upper,lower=arr,arr[:,::-1]
    both=np.concatenate([lower,upper])
    assert not both[[0,-1],:].any() and not both[:,[0,-1]].any()
    assert -.095<both.min()<-.03 and .03<both.max()<.095
    return both

def roughness(key,users):
    amount=field(key)
    n=amount.shape[0]
    rgb=np.ones((n,n,4),dtype=np.float32)
    rgb[:,:,:3]=(np.rint(128+1020*amount)/255.)[:,:,None]
    name='TJ • '+key+' sheen'
    assert name not in bpy.data.images
    image=bpy.data.images.new(name,width=n,height=n,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(rgb.ravel());image.update()
    image.filepath_raw='//paint/'+key+'-sheen.png'
    image.file_format='PNG'
    image.pack()
    assert image.packed_file
    for stem in users:
        mat=bpy.data.materials['M_TJ_'+stem]
        nodes=mat.node_tree.nodes;connect=mat.node_tree.links.new
        uv=next(i for i in nodes if i.type=='UVMAP' and i.uv_map=='UV_'+key)
        socket=nodes['Principled BSDF'].inputs['Roughness']
        old=socket.links[0].from_socket
        assert old.node==nodes['Map Range']
        tex=nodes.new('ShaderNodeTexImage')
        tex.image,tex.extension,tex.label,tex.location=image,'EXTEND','Packed • local sheen',(-686,-578)
        ramp=nodes.new('ShaderNodeMath')
        ramp.operation,ramp.label,ramp.location='MULTIPLY_ADD','Panel variation',(-328,-547)
        ramp.inputs[1].default_value=.25;ramp.inputs[2].default_value=-32/255.
        add=nodes.new('ShaderNodeMath')
        add.operation,add.label,add.location='ADD','Satin + panels',(-71,8)
        connect(uv.outputs[0],tex.inputs[0]);connect(tex.outputs[0],ramp.inputs[0])
        connect(old,add.inputs[0]);connect(ramp.outputs[0],add.inputs[1]);connect(add.outputs[0],socket)
    return dict(image=name,space='Non-Color',size=[n,n],uv='UV_'+key,materials=list(users),
        min_max=[round(float(v),4) for v in (amount.min(),amount.max())],
        neutral=128,affected_pixels=int((np.abs(amount)>.0005).sum()))

def apply():
    # Both narrow bands meet the petals. Soften hot glints without flattening
    # the alternating outer panel rhythm visible in V09 / V10.
    r={}
    for k,swatch,metal,low,high in [('ShoulderBand','62666a',.72,.31,.49),('SteelBand','777b7d',.71,.32,.51)]:
        m=bpy.data.materials['M_TJ_'+k]
        users={o.name for o in bpy.data.objects if any(s.material==m for s in o.material_slots)}
        if k=='SteelBand':
            keep={'SM_TJ_Rim','SM_TJ_CollarEdge'}
            assert users==keep|{'SM_TJ_NoseFineCuff','SM_TJ_BentCapPale','SM_TJ_Tip'}
            parent=m
            m=parent.copy();m.name='M_TJ_V03_RearBand'
            for ob in keep:
                for slot in bpy.data.objects[ob].material_slots:
                    if slot.material==parent:
                        slot.link='OBJECT';slot.material=m
            users=keep
        assert users<= {'SM_TJ_Collar','SM_TJ_Rim','SM_TJ_CollarEdge'},(k,users)
        n=m.node_tree.nodes
        n['Color'].outputs[0].default_value=m.diffuse_color=srgb(swatch)
        n['Map Range'].inputs[3].default_value=low
        n['Map Range'].inputs[4].default_value=high
        n['Bump'].inputs['Strength'].default_value=.088
        n['Principled BSDF'].inputs['Metallic'].default_value=m.metallic=metal
        m.roughness=(low+high)*.5
        r[k]=dict(swatch=swatch,roughness=[low,high],metallic=metal,users=sorted(users))
    r['Wings']=roughness('Wings',('Delta','EdgePanels'))
    r['Fin']=roughness('Fin',('FinPaint','Rudder'))
    return r
