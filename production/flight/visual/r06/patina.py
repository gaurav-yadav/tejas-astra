"""Sparse, non-repeating grey-brown returns local to the aft painted skin.
The high-resolution LA-5018 port image M and V09 suggest varying streak contrast.
These illustrative strokes are anchored in the existing side UV. No photo samples.
"""
import bpy, numpy as np, hashlib

def brushes():
    width,height=3072,1024
    art=np.zeros((height,width,4),dtype=np.float32)
    art[:,:,3]=1.
    # Existing UV_Fuselage, lower texture half for positive Y.
    u=(np.arange(width,dtype=np.float32)+.5)/width
    z=(1.08+(np.arange(height//2,dtype=np.float32)+.5)*11.5/width)[:,None]
    for j,sign in enumerate((1,-1)):
        x=(5.15-u*11.5 if sign>0 else -6.35+u*11.5)[None,:]
        columns=np.nonzero(((x < -2.58)&(x > -5.75)).ravel())[0]
        ix=slice(columns.min(),columns.max()+1)
        x=x[:,ix]
        rng=np.random.default_rng(252+sign)
        f=np.zeros((height//2,x.size),dtype='f')
        gloss=np.zeros_like(f)
        def haze(px,pz,dx,dz):
            return np.exp(-(((x-px)/dx)**2+((z-pz)/dz)**2))
        # Soft irregular changes near panel returns, no continuous burnt band.
        for px,pz,a,b,wt in [(-4.572,2.358,.391,.155,.57),(-5.527,2.21,.179,.411,.62),
                            (-3.67,2.496,.336,.112,.39),(-4.01,2.297,.212,.059,.21),
                            (-4.34,1.729,.652,.126,.37),(-5.211,1.676,.354,.17,.26)]:
            gloss+=wt*haze(px,pz,a,b)
        pat=np.sqrt((x+5.691)**2+((z-2.12)*.037)**2)
        f+=.24*np.exp(-(pat/.065)**2)*haze(-5.651,2.157,.295,.447)
        # Narrow marks at selected joins. Brush heads are rounded. Most of
        # the variation dies out before the next panel, including below.
        for x0,z0,length,rad,angle,alpha in [
            (-5.215,2.477,.262,.011,-.009,.55),
            (-5.151,2.275,.203,.017,.004,.33),
            (-5.212,2.229,.164,.009,-.008,.34),
            (-5.157,2.158,.239,.026,-.019,.32),
            (-5.178,1.874,.263,.015,-.012,.43),
            (-4.784,2.414,.146,.013,-.004,.36),
            (-4.789,2.304,.206,.011,.012,.28),
            (-4.797,2.203,.139,.015,-.008,.32),
            (-4.258,2.252,.235,.009,-.019,.28),
            (-4.101,2.46,.224,.013,-.018,.39),
            (-4.07,2.375,.203,.023,-.009,.51),
            (-4.064,2.339,.183,.011,-.013,.34),
            (-4.084,1.89,.353,.035,-.037,.29),
            (-4.127,1.67,.240,.015,-.014,.31),
            (-4.653,1.819,.251,.011,.012,.44),
            (-3.729,2.446,.393,.031,-.007,.39),
            (-3.743,2.394,.181,.013,.003,.48),
            (-3.514,1.673,.366,.013,-.015,.28),
            (-3.116,2.397,.274,.033,.019,.29)]:
            if rng.random()<.17: continue
            length*=rng.uniform(.73,1.31)
            rad*=rng.uniform(.86,1.18)
            t=(x0-x)/length
            rise=(z-z0-rng.uniform(-.003,.003)-angle*t)/rad
            trail=np.exp(-(rise/(1+.42*np.clip(t,0,2)))**2)
            run=np.exp(-((t*np.where(t>0,1.,9.))**2)*1.87)
            f+=alpha*run*trail*rng.uniform(.76,1.34)
        # Local break-up at three different scales. No global tint.
        def noise(n,m):
            knots=rng.random((n,m))
            xx=np.linspace(0,m-1,x.size)
            yy=np.linspace(0,n-1,len(z))
            rows=np.array([np.interp(xx,np.arange(m),q)for q in knots])
            return np.array([np.interp(yy,np.arange(n),q)for q in rows.T],dtype='f').T
        wave=.49*noise(136,41)+.34*noise(63,20)+.17*noise(198,119)
        f*=.14+wave*1.89
        gloss=gloss*(.4+wave)+.84*f
        support=(np.clip((-x-2.70)/.31,0,1)*np.clip((x+5.727)/.054,0,1)*
                 np.clip((2.649-z)/.123,0,1)*np.clip((z-1.435)/.124,0,1))
        # Clear the old paint only over the three obsolete hatch shapes.
        # Blue controls both existing layers so their height and albedo agree.
        def box(cx,cz,w,h):
            delta=np.maximum(np.abs(x-cx)-w/2,np.abs(z-cz)-h/2)
            return np.clip((.009-delta)/.006,0,1)
        blank=np.maximum.reduce([box(-4.774,2.386,.747,.247),
                                 box(-4.277,2.454,.191,.113),
                                 box(-4.231,2.315,.216,.133),
                                 box(-4.726,2.206,.162,.047),
                                 box(-4.48,2.483,.275,.31)])
        # Follow the actual line objects. The outside cover frames and
        # the small tabs are existing geometry. R closes the short returns.
        a=-5.0288-(z-2.260)*.036
        b=-4.2476-(z-2.223)*.034
        band=np.clip((x-a+.004)*260,0,1)*np.clip((b-x+.004)*260,0,1)
        depth=np.clip((z-2.166)*260,0,1)*np.clip((2.509-z)*260,0,1)
        f*=.630
        for boundary in (2.169,2.505):
            f+=1.86*band*np.exp(-((z-boundary)/.0039)**2)
            for px in np.linspace(-5.01,-4.287,11):
                f+=.92*haze(px,boundary+(.009 if boundary<2.2 else -.009),.00375,.00375)
        for px in (a,b):
            f+=1.82*depth*np.exp(-((x-px)/.0042)**2)
        f+=.026*band*depth
        gloss+=.19*band*depth
        tile=art[j*height//2:(j+1)*height//2,ix]
        tile[:,:,0]=np.clip(f*support,0,1)
        tile[:,:,1]=np.clip(gloss*support,0,1)
        tile[:,:,2]=blank
    assert art[:,:2,:3].max()==art[:,-2:,:3].max()==art[[0,-1,height//2],:,:3].max()==0.
    return art

def apply(amount=1.):
    assert 0<amount<=1
    m=bpy.data.materials['M_TJ_Airframe']
    objects={o.name for o in bpy.context.scene.objects if any(slot.material==m for slot in o.material_slots)}
    assert objects=={'SM_TJ_Body','SM_TJ_Spine','SM_TJ_FinBase'}
    tree=m.node_tree
    nodes=tree.nodes
    uv=nodes['UV Map']
    assert uv.uv_map=='UV_Fuselage'
    bs=nodes['Principled BSDF']
    col=bs.inputs['Base Color']
    rough=bs.inputs['Roughness']
    paint=col.links[0].from_socket
    gloss=rough.links[0].from_socket
    assert paint.node==nodes['Mix (Legacy).002'] and gloss.node==nodes['Math.001']
    buf=brushes()
    h,w,_=buf.shape
    label='TJ • V06 Aft skin'
    assert label not in bpy.data.images
    im=bpy.data.images.new(label,width=w,height=h,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(buf.ravel())
    im.update()
    im.file_format='PNG'
    im.filepath_raw='//paint/V06-Aft.png'
    im.pack()
    assert im.packed_file
    def node(kind,label,x,y):
        n=nodes.new('ShaderNode'+kind)
        n.name='V06 · '+label
        n.location=x,y
        n.label=label
        return n
    link=tree.links.new
    tex=node('TexImage','Aft patina',-661,1591)
    tex.image=im
    tex.interpolation='Linear'
    tex.extension='EXTEND'
    link(uv.outputs['UV'],tex.inputs['Vector'])
    channels=node('SeparateColor','Tint and sheen',-247,1548)
    link(tex.outputs[0],channels.inputs[0])
    # Keep the original images packed. Restrict the old ink and height to
    # their still-valid area. Preserve grain, outer seams and every decal.
    pigment=nodes['Mix (Legacy).001']
    alpha=pigment.inputs[0].links[0].from_socket
    assert alpha.node==nodes['Image Texture']
    gate=node('Math','Original panels',-453,2130)
    gate.operation='SUBTRACT'
    gate.inputs[0].default_value=1
    link(channels.outputs[2],gate.inputs[1])
    factor=node('Math','Surviving ink',-122,2012)
    factor.operation='MULTIPLY'
    link(gate.outputs[0],factor.inputs[0])
    link(alpha,factor.inputs[1])
    link(factor.outputs['Value'],pigment.inputs[0])
    upper=nodes['Mix (Legacy).002']
    factor_top=node('Math','Deck ends at the opening',261,1951)
    factor_top.operation='MULTIPLY'
    link(gate.outputs[0],factor_top.inputs[0])
    link(upper.inputs[0].links[0].from_socket,factor_top.inputs[1])
    link(factor_top.outputs[0],upper.inputs[0])
    old_height=nodes['Image Texture.003']
    add_height=nodes['Math.002']
    target=nodes['Bump.001'].inputs['Height']
    assert target.links[0].from_node==add_height and old_height.outputs[0].is_linked
    height=node('MixRGB','Match underlying skin',-66,-1192)
    link(channels.outputs[2],height.inputs[0])
    link(add_height.outputs[0],height.inputs[1])
    height.inputs[2].default_value=(256/255,)*3+(1.,)
    link(height.outputs[0],target)
    tint=node('Math','Local tint',64,1306)
    tint.operation='MULTIPLY'
    tint.inputs[1].default_value=.387*amount
    link(channels.outputs[0],tint.inputs[0])
    mix=node('MixRGB','Aft streaks',480,1007)
    link(tint.outputs[0],mix.inputs[0])
    link(paint,mix.inputs[1])
    mix.inputs[2].default_value=(.071,.061,.055,1)
    link(mix.outputs[0],col)
    add=node('Math','Local sheen',459,467)
    add.operation='MULTIPLY_ADD'
    link(channels.outputs[1],add.inputs[0])
    add.inputs[1].default_value=.038*amount
    link(gloss,add.inputs[2])
    link(add.outputs[0],rough)
    bs.location=(858,685)
    nodes['Material Output'].location=(1190,685)
    return dict(plate=im.name,shape=[w,h],tint_limit=.387*amount,roughness_limit=.038*amount,
                sha256=hashlib.sha256(im.packed_file.data).hexdigest(),projection=uv.uv_map)
