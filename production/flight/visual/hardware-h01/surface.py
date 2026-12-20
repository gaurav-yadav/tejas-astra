"""Shared clean / handled surface control. Values are appearance choices in scene-linear RGB."""
import bpy
from hardware import edition, prefix, art, uv_name, root

def condition():
    if edition not in bpy.data.node_groups:
        tree = bpy.data.node_groups.new(edition,'ShaderNodeTree')
        tree.interface.new_socket(name='Wear',in_out='OUTPUT',socket_type='NodeSocketFloat')
        out = tree.nodes.new('NodeGroupOutput')
        knob = tree.nodes.new('ShaderNodeValue')
        knob.label = 'Clean 0  /  Used 1'
        knob.name = 'Condition'
        knob.location = (-230,0)
        knob.outputs[0].default_value = 1.
        tree.links.new(knob.outputs[0],out.inputs[0])
    return bpy.data.node_groups[edition]

def switch(value):
    assert 0 <= value <= 1
    condition().nodes['Condition'].outputs[0].default_value=value

def packed(file):
    name = prefix+file
    if name not in bpy.data.images:
        img = bpy.data.images.load(str(art/file),check_existing=False)
        img.name = name
        img.colorspace_settings.name='Non-Color'
        img.pack()
        img.filepath='//../../art/Tejas-Mk1/Hardware/'+file
    return bpy.data.images[name]

def tidy(tree, output):
    # Put the connected nodes in columns, leaving existing subgraphs intact.
    depth, heights = {}, {}
    def walk(n, level):
        if depth.get(n,-1)>=level:
            return
        depth[n]=level
        for i in n.inputs:
            for link in i.links:
                walk(link.from_node, level+1)
    walk(output,0)
    for n,d in depth.items():
        y = heights.get(d,0)
        n.location = ((1-d)*308,y)
        heights[d]=y-{'BSDF_PRINCIPLED':740,'TEX_IMAGE':390,'TEX_NOISE':550,
                      'TEX_COORD':362,'MIX':330,'BUMP':323}.get(n.type,234)

def assign(tree,sock,val):
    if hasattr(val,'node'):
        tree.links.new(val,sock)
    elif sock.type=='RGBA':
        sock.default_value=(*val[:3],1.)
    else:
        sock.default_value=val

class Finish:
    def __init__(self,name=None,existing=None):
        self.mat = existing if existing else bpy.data.materials.new(prefix+name)
        self.mat.use_nodes=True
        self.tree=self.mat.node_tree
        if existing is None:
            self.tree.nodes.clear()
            self.out=self.node('ShaderNodeOutputMaterial')
            self.bsdf=self.node('ShaderNodeBsdfPrincipled')
            self.set(self.out.inputs['Surface'],self.bsdf.outputs['BSDF'])
        else:
            self.out=next(n for n in self.tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
            self.bsdf=next((n for n in self.tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        self._wear=None
        self._coords=None
    def set(self,sock,val):
        assign(self.tree,sock,val)
    def node(self,kind,label=''):
        n=self.tree.nodes.new(kind)
        n.label=label
        return n
    @property
    def wear(self):
        if self._wear is None:
            g=self.node('ShaderNodeGroup','Surface condition')
            g.node_tree=condition()
            self._wear=g.outputs[0]
        return self._wear
    @property
    def coords(self):
        if self._coords is None:
            n=self.node('ShaderNodeTexCoord','Airframe space')
            n.object=root
            self._coords=n.outputs['Object']
        return self._coords
    def split(self,colour):
        n=self.node('ShaderNodeSeparateColor')
        self.set(n.inputs[0],colour)
        return tuple(n.outputs[:3])
    def map(self,name,channel=uv_name):
        n=self.node('ShaderNodeTexImage',name)
        n.image=packed(name)
        n.extension='EXTEND'
        uv=self.node('ShaderNodeUVMap')
        uv.uv_map=channel
        self.set(n.inputs[0],uv.outputs[0])
        return self.split(n.outputs[0])
    def math(self,op,*args,clamp=False,label=''):
        n=self.node('ShaderNodeMath',label)
        n.operation=op
        n.use_clamp=clamp
        for i,a in enumerate(args):
            self.set(n.inputs[i],a)
        return n.outputs[0]
    def mul(self,*a):
        value=a[0]
        for arg in a[1:]:
            value=self.math('MULTIPLY',value,arg)
        return value
    def add(self,*a):
        value=a[0]
        for arg in a[1:]:
            value=self.math('ADD',value,arg)
        return value
    def ramp(self,x,lo,hi,label='',clamp=False):
        return self.math('MULTIPLY_ADD',x,hi-lo,lo,label=label,clamp=clamp)
    def lerp(self,x,a,b,kind='MIX',label=''):
        n=self.node('ShaderNodeMixRGB',label)
        n.blend_type=kind
        for i,v in enumerate((x,a,b)):
            self.set(n.inputs[i],v)
        return n.outputs[0]
    def noise(self,scale,detail=2,rough=.52,coords=None,label=''):
        n=self.node('ShaderNodeTexNoise',label)
        self.set(n.inputs[0],coords if coords is not None else self.coords)
        for name,v in [('Scale',scale),('Detail',detail),('Roughness',rough)]:
            n.inputs[name].default_value=v
        return n.outputs[0]
    def relief(self,signal,amount,distance,normal=None):
        n=self.node('ShaderNodeBump')
        self.set(n.inputs['Height'],signal)
        self.set(n.inputs['Strength'],amount)
        self.set(n.inputs['Distance'],distance)
        if normal is not None:
            self.set(n.inputs['Normal'],normal)
        return n.outputs[0]
    def finish(self,color,rough,metal=0,normal=None,spec=.45,**kw):
        for name,val in {'Base Color':color,'Metallic':metal,'Roughness':rough,
                         'Specular IOR Level':spec,'Normal':normal,**kw}.items():
            if val is not None:
                self.set(self.bsdf.inputs[name],val)
        tidy(self.tree,self.out)
        return self.mat

def plain(name,color,rough,metal=0,amount=.13,scale=6900,spec=.44):
    if prefix+name in bpy.data.materials:
        return bpy.data.materials[prefix+name]
    f=Finish(name)
    n=f.noise(scale,1.7)
    nrm=f.relief(n,amount,.000013)
    return f.finish(color,f.ramp(n,rough-.055,rough+.055),metal,nrm,spec)
