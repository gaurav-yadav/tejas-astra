"""Apply T01 on existing slots and UVs. Each named layer can be bypassed via
the Amount control. No changes to geometry, action data, cameras or display art.
"""
import bpy, math
from livery import mask

def wire(tree, value, socket):
    if isinstance(value,bpy.types.NodeSocket):
        tree.links.new(value,socket)
    else:
        socket.default_value=value

def previous(socket):
    return socket.links[0].from_socket if socket.is_linked else socket.default_value

def grey(x):
    return (x,x,x,1.)

class Layer:
    """Small shared node groups keep the inherited artwork intact upstream."""
    def __init__(self,title,joints=False):
        self.title=title
        self.tree=bpy.data.node_groups.new('T01 • '+title,'ShaderNodeTree')
        self.joints=joints
        ports=[('Paint','Color'),('Roughness','Float'),('Normal','Vector')]
        for label,kind in ports:
            self.tree.interface.new_socket(name=label,in_out='OUTPUT',socket_type='NodeSocket'+kind)
        for label,kind in ports+[('Amount','Float')]+([('Joints','Float')] if joints else []):
            s=self.tree.interface.new_socket(name=label,in_out='INPUT',socket_type='NodeSocket'+kind)
            if label=='Amount':
                s.default_value=1.
                s.min_value=0.
                s.max_value=1.
                s.subtype='FACTOR'
        self.source=self.tree.nodes.new('NodeGroupInput')
        self.out=self.tree.nodes.new('NodeGroupOutput')
        self.pigment,self.rough,self.normal,self.amount=self.source.outputs[:4]
        self.coords=self.node('TexCoord','Object space').outputs['Object']
    def node(self,kind,label):
        n=self.tree.nodes.new('ShaderNode'+kind)
        n.label=label
        return n
    def calc(self,op,*args,label=''):
        n=self.node('Math',label)
        n.operation=op
        for value,sock in zip(args,n.inputs):
            wire(self.tree,value,sock)
        return n.outputs[0]
    def mul(self,a,b):
        return self.calc('MULTIPLY',a,b)
    def add(self,a,b):
        return self.calc('ADD',a,b)
    def mad(self,x,a,b,label=''):
        return self.calc('MULTIPLY_ADD',x,a,b,label=label)
    def mix(self,t,a,b,op='MIX',label=''):
        n=self.node('MixRGB',label)
        n.blend_type=op
        for v,s in zip((t,a,b),n.inputs):
            wire(self.tree,v,s)
        return n.outputs[0]
    def tint(self,a,b,t=1.,label=''):
        return self.mix(t,a,b,'MULTIPLY',label=label)
    def sep(self,v):
        n=self.node('SeparateXYZ','')
        wire(self.tree,v,n.inputs[0])
        return n.outputs[:3]
    def xy(self,x,y):
        n=self.node('CombineXYZ','')
        wire(self.tree,x,n.inputs[0])
        wire(self.tree,y,n.inputs[1])
        return n.outputs[0]
    def uv(self,name):
        n=self.node('UVMap',name)
        n.uv_map=name
        return n.outputs[0]
    def data(self,im,v,repeat=False):
        n=self.node('TexImage',im.name)
        n.extension='REPEAT' if repeat else 'EXTEND'
        n.image=im
        wire(self.tree,v,n.inputs[0])
        return self.sep(n.outputs[0])
    def noise(self,scale,detail=3.,label=''):
        n=self.node('TexNoise',label)
        wire(self.tree,self.coords,n.inputs[0])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.64
        return n.outputs['Fac']
    def bump(self,height,depth,strength,label,origin=None):
        n=self.node('Bump',label)
        n.inputs['Strength'].default_value=strength
        n.inputs['Distance'].default_value=depth
        n.inputs['Filter Width'].default_value=.3
        wire(self.tree,height,n.inputs['Height'])
        wire(self.tree,self.normal if origin is None else origin,n.inputs['Normal'])
        return n.outputs['Normal']
    def finish(self,col,rgh,nrm,printing=None):
        for i,result in enumerate((col,rgh,nrm)):
            output=self.mix(self.amount,self.source.outputs[i],result,label='Layer strength')
            if i==0 and printing is not None:
                # Service printing is independent of the selected wear strength.
                red,black=printing
                output=self.mix(red,output,(.365,.017,.031,1.),label='Root boundary')
                output=self.mix(black,output,(.005,.009,.012,1.),label='No step')
            wire(self.tree,output,self.out.inputs[i])
        # Place each node upstream of all of its consumers, leaving space for edits.
        depths={}
        def walk(n,j):
            if depths.get(n,-1)>=j: return
            depths[n]=j
            for inp in n.inputs:
                for edge in inp.links:
                    walk(edge.from_node,j+1)
        walk(self.out,0)
        rows={}
        for n,j in depths.items():
            y=rows.get(j,0)
            n.location=(800-330*j,y)
            rows[j]=y-{'TEX_IMAGE':410,'TEX_NOISE':505,'BUMP':328,'TEX_COORD':310}.get(n.type,250)
        return self
    def place(self,name,amount=1.,spec=None,coat=None):
        m=bpy.data.materials['M_TJ_'+name]
        nt=m.node_tree
        p=nt.nodes['Principled BSDF']
        g=nt.nodes.new('ShaderNodeGroup')
        g.name=g.label='T01 • '+self.title
        g.node_tree=self.tree
        g.width=226
        g.location=(p.location.x-280,min(n.location.y for n in nt.nodes if n!=g)-440)
        g.inputs['Amount'].default_value=amount
        if self.joints:
            height=nt.nodes['Bump.001'].inputs['Height']
            wire(nt,previous(height),g.inputs['Joints'])
        for i,label in enumerate(('Base Color','Roughness','Normal')):
            socket=p.inputs[label]
            if i==2 and not socket.is_linked:
                geom=nt.nodes.new('ShaderNodeNewGeometry')
                geom.location=(g.location.x-260,g.location.y-76)
                wire(nt,geom.outputs['Normal'],g.inputs[2])
            else:
                wire(nt,previous(socket),g.inputs[i])
            wire(nt,g.outputs[i],socket)
        if spec is not None: p.inputs['Specular IOR Level'].default_value=spec
        if coat is not None: p.inputs['Coat Weight'].default_value=coat
        assert m.name not in changes
        changes[m.name]=dict(group=g.label,amount=amount,specular_level=spec,coat=coat)

def skin(key,wing,letters,flank):
    is_wing=key=='Wings'
    panels=key in ('Wings','Airframe','Cheeks','Fin')
    g=Layer(key+' satin',panels)
    # Large and medium finish variation under a finer, low amplitude grain.
    broad=g.noise(3.66,4,'Paint fades')
    mist=g.noise(25.,3.4,'Spray variation')
    grain=g.noise(212.,2.5,'Paint grain')
    printing=None
    var=g.mad(broad,.285,g.mad(mist,.149,.783)) if is_wing else g.mad(broad,.361,g.mad(mist,.204,.716))
    pigment=g.tint(g.pigment,var,label='Uneven pigment')
    base=.842 if panels else .949
    pigment=g.tint(pigment,(base*.976,base,base*.985,1))
    rough=g.mad(g.rough,.44,g.mad(broad,.185,g.mad(mist,.146,.255)),'Satin paint')
    finish=grain
    if key in ('Airframe','Wings'):
        if is_wing:
            u,v,_=g.sep(g.uv('UV_Wings'))
            top=g.calc('GREATER_THAN',v,.5)
            side=g.calc('LESS_THAN',g.sep(g.coords)[1],0.)
            # Positive Y is port. Both plates have separate left and right fields.
            uv=g.xy(u,g.add(g.add(v,-.5),g.mul(side,.5)))
            val,gloss,warm=g.data(wing,uv)
            left,right,red=g.data(letters,g.xy(u,g.mad(v,2.,-1.)))
            word=g.add(g.mul(left,g.mad(side,-1.,1.)),g.mul(right,side))
            mask=top
        else:
            wall=g.uv('UV_Fuselage')
            val,gloss,warm=g.data(flank,wall)
            mask=g.calc('GREATER_THAN',g.sep(wall)[0],0.)
        pigment=g.tint(pigment,g.mad(val,1.27,.365),mask,'Airframe variations')
        tint=(1.124,.958,.732,1.) if is_wing else (1.105,.975,.81,1.)
        pigment=g.tint(pigment,tint,g.mul(warm,mask),'Warm surface film')
        rough=g.mix(g.mul(mask,.78),rough,gloss,label='Local sheen')
        finish=g.add(finish,g.mul(g.mul(mask,gloss),.64))
        if is_wing:
            printing=(g.mul(red,g.mul(top,.81)),g.mul(word,g.mul(top,.94)))
    if panels:
        # Keep the r10 blanking of superseded hatches. The body has two additive
        # relief plates, so its neutral input is twice the 8-bit midpoint.
        neutral=(2 if key=='Airframe' else 1)*128/255
        dist=g.calc('ABSOLUTE',g.add(g.source.outputs['Joints'],-neutral))
        joint=g.calc('MINIMUM',.57,g.mul(dist,9.23 if is_wing else 7.85))
        pigment=g.tint(pigment,(.096,.108,.118,1.),joint,'Dust in existing joins')
        rough=g.add(rough,g.mul(joint,.105))
    normal=g.bump(finish,.00079,.185,'Fine sprayed coat')
    return g.finish(pigment,rough,normal,printing)

def nozzle(image):
    g=Layer('Petal finish')
    # Angular lookup around the existing oval. The original seam plate remains
    # on UV_Metal, while the new finish wraps once around all twenty petals.
    x,y,z=g.sep(g.coords)
    phase=g.calc('ARCTAN2',g.mad(z,1/.937,-2.02/.937),y)
    v=g.mad(phase,1/(2*math.pi),1.)
    value,rough,oxide=g.data(image,g.xy(g.add(x,6.63),v),True)
    tone=g.mad(value,1.196,.182)
    col=g.tint(g.pigment,tone,label='Individual petals')
    col=g.tint(col,(.968,.992,1.03,1))
    col=g.tint(col,(.938,.864,.795,1),oxide,'Oxide at returns')
    r=g.mad(rough,.48,g.mad(g.rough,.28,.196))
    n=g.bump(value,.00089,.31,'Drawn metal grain')
    return g.finish(col,r,n)

def clamp(g,x):
    return g.calc('MINIMUM',1.,g.calc('MAXIMUM',0.,x))

def powder(g,grain,patches):
    # Dry graphite with a broken warm grey film. Exposure is applied by lights.
    field=g.mad(patches,.905,g.mad(grain,.491,.314))
    return g.tint(g.pigment,field,label='Graphite grain')

def buttons(plate,bezel):
    g=Layer('Key caps')
    touch,lip,_=g.data(plate,g.uv('UV_V04_Labels'))
    fleck=g.noise(925.,2.2,'Moulded face grain')
    spot=g.noise(189.,3.,'Cap to cap variation')
    # Reduce saturation slightly, preserving the four existing families.
    grey_node=g.node('RGBToBW','Cap value')
    wire(g.tree,g.pigment,grey_node.inputs[0])
    pigment=g.mix(.266,g.pigment,grey_node.outputs[0])
    colour=g.mad(spot,.941,g.mad(fleck,.503,.292))
    col=g.tint(pigment,colour,label='Uneven base colour')
    col=g.tint(col,(.792,.784,.749,1),touch,'Rubbed centres')
    col=g.mix(g.mul(lip,.625),col,(.32,.311,.286,1),label='Broken lip polish')
    r=g.mad(touch,-.246,g.mad(fleck,.321,.445),'Finger contact')
    r=g.mad(lip,-.13,r)
    n=g.bump(fleck,.000188,.21,'Pressed polymer')
    caps=g.finish(col,r,n)

    g=Layer('Key recesses')
    _,_,seat=g.data(plate,g.uv('UV_V04_Labels'))
    m=g.noise(79.,3.,'Handling')
    speck=g.noise(804.,2.,'Coating stipple')
    col=powder(g,speck,m)
    dust=g.mul(seat,clamp(g,g.mad(speck,2.9,-1.06)))
    col=g.mix(g.mul(dust,.563),col,(.145,.126,.109,1.),label='Dust around caps')
    col=g.tint(col,(.924,.894,.838,1.))
    n=g.bump(speck,.000183,.24,'Rough housing')
    housing=g.finish(col,g.mad(seat,.139,g.mad(m,.434,.343)),n)

    g=Layer('Display surrounds')
    contact,edge,touch=g.data(bezel,g.uv('UV_V04_Surround'))
    dust=g.noise(116.,2.5,'Dry film')
    grit=g.noise(669.,2.8,'Finish stipple')
    col=powder(g,grit,dust)
    abrasion=g.mul(edge,clamp(g,g.mad(dust,3.21,-1.172)))
    pale=g.add(g.mul(contact,g.mad(grit,.302,.112)),g.mul(abrasion,.862))
    col=g.mix(pale,col,(.166,.155,.13,1.),label='Dust and edge wear')
    n=g.bump(grit,.000217,.231,'Fine enamel')
    frames=g.finish(col,g.mad(dust,.33,g.mad(contact,.093,.42)),n)

    g=Layer('Bezel keys')
    seat,wear,touch=g.data(bezel,g.uv('UV_V04_Surround'))
    skin=g.noise(656.,2.6,'Mould grain')
    tone=g.noise(186.,2.6,'Subtle colour variation')
    col=g.tint(g.pigment,g.mad(tone,.51,g.mad(skin,.419,.363)))
    col=g.tint(col,(1.,.98,.926,1))
    col=g.tint(col,(.799,.79,.786,1.),touch,'Contact centres')
    col=g.mix(g.mul(seat,.185),col,(.302,.27,.232,1.),label='Outer rims')
    r=g.mad(touch,-.254,g.mad(skin,.34,.403))
    rims=g.finish(col,r,g.bump(skin,.000167,.152,'Key surface'))
    return caps,housing,frames,rims

def topcoat():
    g=Layer('Panel coating')
    broad=g.noise(81.,3.4,'Handling and dust')
    speck=g.noise(585.,2.5,'Coating grain')
    film=g.noise(22.,3.2,'Low contrast wear')
    tone=g.mad(film,.562,g.mad(speck,.725,g.mad(broad,.751,.003)))
    col=g.tint(g.pigment,tone,label='Powdercoat pigment')
    col=g.tint(col,(1.065,1.021,.95,1))
    col=g.mix(g.mul(clamp(g,g.mad(speck,5.63,-3.051)),.133),col,(.161,.151,.13,1),label='Small dry flecks')
    r=g.mad(g.rough,.405,g.mad(speck,.33,g.mad(broad,.238,.095)))
    return g.finish(col,r,g.bump(speck,.000232,.235,'Powder texture'))

changes={}
def apply(amount=1.,scope='sample'):
    # The light study and operational study use the same patterns.
    changes.clear()
    wing,words,body=mask('Upper paint'),mask('Wing type'),mask('Flank returns')
    def coat(key,names,level=1.,spec=.29,clear=.009):
        group=skin(key,wing,words,body)
        for name in names.split():
            group.place(name,level*amount,spec,clear)
    coat('Wings','Delta EdgePanels')
    coat('Airframe','Airframe')
    coat('Fin','FinPaint Rudder',.872)
    coat('Cheeks','Shoulders',.93)
    metal=nozzle(mask('Petal grain'))
    for letter in 'ABCD':
        metal.place('Titanium'+letter,amount)
    caps,housing,frames,rims=buttons(mask('Key contacts'),mask('Bezel contact'))
    for key in ('Grey','Brick','Cool','Sea'):
        caps.place('V04_'+key+'Key',amount)
    housing.place('V04_KeypadInk',amount)
    for side in ('left','centre','right'):
        frames.place('V04_Leader_'+side,amount)
    for name in ('V35_SquareBorders','V01_KeyRings'):
        rims.place(name,amount,.334)
    painted=topcoat()
    for name in ('V01_DisplayPaint','V03_Bezel','V03_Oxide','V03_Gunmetal','V03_Graphite','Study_GreyKey',
                 'V03_Edge','Study_EdgeLit','V01_KeyBorders','V03_Panel','Study_Pearl','V03_Key'):
        weight={'V01_KeyBorders':.65,'Study_Pearl':.53,'V03_Panel':.436}.get(name,1.)
        painted.place(name,amount*weight,.349,.008)
    import hood
    hood.hood(Layer,amount)
    if scope=='full':
        import tanks, gear, cloth
        tanks.tanks(Layer,amount)
        gear.gear(Layer,amount)
        cloth.cloth(Layer,amount)
        coat('Accessories','Satin V03_FramePaint Study_BrakePaint Study_BrakeEdge V20_Cap',.69)
        coat('Light paint','PaleNose DoorPaint DoorDigits IntakeLip',.525)
    return dict(changes)
