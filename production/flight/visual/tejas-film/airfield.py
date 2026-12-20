"""A fictional strip in low sunlight. Blender nodes, geometry and CC0 light maps.
Nothing here changes the source aircraft or supplies real flight data.
"""
from math import sin,cos,pi,radians
from random import Random
from pathlib import Path
from mathutils import Vector as V
import bpy
from hardware import scene as sc,root
from cut import UP

def feed(nt,socket,v):
    if hasattr(v,'is_output'):
        nt.links.new(v,socket)
    else:
        socket.default_value=v

def node(nt,kind,values=None,**kw):
    n=nt.nodes.new('ShaderNode'+kind)
    for key,value in kw.items():
        setattr(n,key,value)
    for k,v in (values or {}).items():
        feed(nt,n.inputs[k],v)
    return n

class Paint:
    def __init__(self,name,albedo=(.07,.08,.09),rough=.65):
        self.mat=m=bpy.data.materials.new(name)
        m.use_nodes=True
        self.nt=m.node_tree
        self.body=self.nt.nodes['Principled BSDF']
        self.put('Base Color',(*albedo,1.))
        self.put('Roughness',rough)
        self.pos=self.op('NewGeometry',None,0)
    def put(self,slot,value):
        feed(self.nt,self.body.inputs[slot],value)
    def op(self,kind,values=None,index=0,**kw):
        return node(self.nt,kind,values,**kw).outputs[index]
    def math(self,op,a,b=0,clamp=False):
        return self.op('Math',{0:a,1:b},operation=op,use_clamp=clamp)
    def mul(self,a,b):
        return self.math('MULTIPLY',a,b)
    def add(self,a,b):
        return self.math('ADD',a,b)
    def vector(self,v,scale):
        return self.op('VectorMath',{0:v,1:scale},operation='MULTIPLY')
    def tint(self,a,b,w=1.,op='MIX'):
        return self.op('MixRGB',{0:w,1:a,2:b},blend_type=op)
    def noise(self,v,scale,detail=4,rough=.64):
        return self.op('TexNoise',{'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough})
    def fit(self,a,lo,hi,newlo=0.,newhi=1.):
        return self.op('MapRange',{0:a,1:lo,2:hi,3:newlo,4:newhi},clamp=True)
    def photo(self,name,vec,data=False):
        img=bpy.data.images.load(str(name),check_existing=True)
        if data:
            img.colorspace_settings.name='Non-Color'
        return self.op('TexImage',{0:vec},image=img)
    def glow(self,c,e):
        self.put('Emission Color',(*c,1))
        self.put('Emission Strength',e)
        self.mat.cycles.emission_sampling='NONE'
        return self.mat

def backdrop(kit,alt):
    w=bpy.data.worlds.new('Dawn • '+('high' if alt else 'field'))
    w.use_nodes=True
    n=w.node_tree
    sky=n.nodes.get('Background')
    name='wasteland_clouds' if alt else 'grasslands_sunset'
    im=bpy.data.images.load(str(kit.folder/(name+'_8k.hdr')),check_existing=True)
    vec=node(n,'TexCoord').outputs['Generated']
    rotation=node(n,'Mapping',{0:vec,1:(0.,0.,.176 if alt else 0.),2:(0,0,0)})
    tex=node(n,'TexEnvironment',{0:rotation.outputs[0]},image=im)
    # Keep the photographed sky for the lens. A separate broad sun gives
    # a clean, stable key on the metal, including the moving canopy.
    light=node(n,'LightPath')
    lower=node(n,'MixRGB',{0:1.,1:tex.outputs[0],2:(3.4,3.2,3.4,1)},blend_type='DARKEN')
    skycolor=node(n,'MixRGB',{0:light.outputs['Is Camera Ray'],1:lower.outputs[0],2:tex.outputs[0]}).outputs[0]
    if alt:
        # Atmospheric distance hides the terrestrial horizon on the high passes.
        z=node(n,'SeparateXYZ',{0:vec}).outputs[2]
        wgt=node(n,'MapRange',{0:z,1:-.029,2:.078,3:0.,4:1.},clamp=True,interpolation_type='SMOOTHSTEP')
        skycolor=node(n,'MixRGB',{0:wgt.outputs[0],1:(1.282,1.468,1.681,1.),2:skycolor}).outputs[0]
    feed(n,sky.inputs[0],skycolor)
    sky.inputs[1].default_value=.616 if alt else .59
    return w,rotation

def tarmac(folder):
    a=Paint('Apron • wet aggregate')
    v=a.pos
    x,y,z=node(a.nt,'SeparateXYZ',{0:v}).outputs
    y=a.math('ABSOLUTE',y)
    vec=a.vector(v,(.38,.38,1.))
    diffuse=a.photo(folder/'asphalt_02_diff_2k.jpg',vec)
    grit=a.photo(folder/'asphalt_02_rough_2k.jpg',vec,True)
    wide=a.noise(v,.289,6,.67)
    ripple=a.noise(a.vector(v,(.233,1.53,1)),.843,4)
    ink=a.noise(a.vector(v,(.031,4.87,1)),1.9,3)
    skid=a.mul(a.fit(y,.25,.91),a.fit(y,4.1,1.39))
    skid=a.mul(skid,a.fit(ink,.312,.679,.01,.79))
    wet=a.fit(a.add(wide,a.mul(.32,ripple)),.428,.83)
    pencil=a.mul(a.math('LESS_THAN',y,.212),
                 a.math('LESS_THAN',a.math('FLOORED_MODULO',a.add(x,9.),24.),12.2))
    edge=a.mul(a.math('GREATER_THAN',y,16.5),a.math('LESS_THAN',y,16.89))
    bars=a.mul(a.math('GREATER_THAN',y,6.27),a.math('LESS_THAN',y,7.47))
    bar=a.mul(bars,a.math('LESS_THAN',a.math('FLOORED_MODULO',a.add(x,64.),173.),17.))
    lines=a.add(pencil,a.add(edge,bar))
    opacity=a.fit(grit,.18,.86,.295,.831)
    base=a.tint(diffuse,(.054,.067,.084,1.),.441)
    color=a.tint(base,(.562,.563,.508,1.),a.mul(lines,opacity))
    color=a.tint(color,(.42,.468,.516,1.),a.mul(.62,wet),'MULTIPLY')
    color=a.tint(color,(.17,.168,.17,1.),skid,'MULTIPLY')
    color=a.tint(color,(.085,.088,.093,1.),a.mul(.289,a.fit(wide,.31,.68)),'MULTIPLY')
    a.put('Base Color',color)
    rough=a.add(a.fit(grit,.33,.97,.087,.238),a.mul(.458,a.math('SUBTRACT',1.,wet)))
    a.put('Roughness',rough)
    a.put('Specular IOR Level',.37)
    a.put('Coat Weight',a.mul(.377,wet))
    a.put('Coat Roughness',a.fit(wide,.535,.72,.247,.081))
    normal=a.op('Bump',{'Height':grit,'Strength':.283,'Distance':.00129})
    a.put('Normal',normal)
    return a.mat

def grass():
    a=Paint('Infield • short straw',rough=.796)
    broad=a.noise(a.vector(a.pos,(.219,1.,1.)),.095,5,.713)
    fine=a.noise(a.pos,7,3,.71)
    a.put('Base Color',a.tint((.036,.033,.019,1),(.281,.213,.079,1),
                              a.fit(a.add(broad,a.mul(fine,.43)),.51,.931)))
    return a.mat

class Set:
    """Shared world-space geometry with just one mesh per material."""
    def __init__(self,title):
        self.collection=bpy.data.collections.new(title)
        sc.collection.children.link(self.collection)
        self.batches={}
    def poly(self,mat,points,faces):
        verts,polys=self.batches.setdefault(mat,([],[]))
        offset=len(verts)
        verts.extend(points)
        polys.extend(tuple(offset+k for k in f)for f in faces)
    def plane(self,m,x,y,z,w,h):
        self.poly(m,[(x+i*w*.5,y+j*h*.5,z)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)])
    def box(self,m,x,y,z,w,h,d):
        self.poly(m,[(x+i*w*.5,y+j*h*.5,z+k*d*.5)for k in (-1,1)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
                  [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def post(self,m,x,y,z,r,h,r2=None,sides=8):
        if r2 is None:
            r2=r
        n=sides
        points=[(x+rr*cos(j*2*pi/n),y+rr*sin(j*2*pi/n),z+k*h)
                for k,rr in enumerate((r,r2))for j in range(n)]
        faces=[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]+[tuple(range(n,2*n))]
        self.poly(m,points,faces)
    def build(self):
        for mat,(v,p) in self.batches.items():
            mesh=bpy.data.meshes.new(mat.name)
            mesh.from_pydata(v,[],p)
            mesh.materials.append(mat)
            ob=bpy.data.objects.new(mat.name,mesh)
            self.collection.objects.link(ob)
        self.batches.clear()
        return self.collection

def runway(kit):
    field=Set('First light • strip')
    rng=Random(97)
    field.plane(tarmac(kit.folder),0,0,0,3200,38)
    field.plane(grass(),0,0,-.004,4500,2400)
    lamp=Paint('Ceramic • white').glow((1.,.812,.523),24.)
    blue=Paint('Ceramic • blue').glow((.178,.62,1.),10.)
    red=Paint('Tower • position').glow((1.,.025,.008),52.)
    footing=Paint('Edge • foot',(.04,.05,.07)).mat
    amber=Paint('Edge • ochre',(.517,.260,.036)).mat
    flush=Paint('Inset',(.064,.075,.081),.45).mat
    for j in range(-55,56):
        for sign in (-1,1):
            x,y=j*26.,sign*18.1
            field.post(footing,x,y,.001,.193,.021)
            field.post(amber,x,y,.022,.063,.134,.048)
            field.post(lamp,x,y,.156,.065,.081,.038)
            field.post(blue,x-12,sign*60.,-.041,.091,.18)
    for j in range(-119,120):
        x=j*12.+5.
        field.post(flush,x,0.,.001,.14,.006,.118,12)
        field.box(lamp,x,0.,.008,.073,.074,.009)
    # A few distant silhouettes, softened by the morning haze.
    def hazy(name,color,strength):
        return Paint(name,color,.67).glow((.252,.292,.354),strength)
    pine=[hazy('Scrub • %s'%i,c,t) for i,(c,t) in enumerate([
        ((.025,.036,.029),.236),((.038,.047,.032),.199),((.057,.056,.032),.266),((.019,.029,.023),.18)])]
    for shrub in pine:
        bs=shrub.node_tree.nodes['Principled BSDF']
        bs.inputs['Specular IOR Level'].default_value=.01
        bs.inputs['Roughness'].default_value=1.
    for sign in (-1,1):
        for i in range(850):
            x=rng.uniform(-1550,1550)
            y=sign*rng.uniform(290,366)
            h=rng.uniform(2.6,9.6)*(1.04+.28*sin(x*.05)+.13*cos(x*.147))
            r=h*rng.uniform(.32,.99)
            tone=rng.choice(pine)
            # Low leafy crowns with a broken outline, well beyond the hangars.
            for j in range(3):
                px=x+rng.uniform(-r*.65,r*.65)
                d=h*rng.uniform(.64,1.12)
                points=[];polys=[]
                for n in range(23):
                    a=pi*n/22
                    points.extend([(px+r*.914*cos(a),y+j,-.04),
                                   (px+r*.914*cos(a),y+j,d*(.199+.71*sin(a)**.699)*rng.uniform(.893,1.047))])
                    if n:
                        k=2*n
                        polys.append((k-2,k-1,k+1,k))
                field.poly(tone,points,polys)
    deck=hazy('Distant roofs',(.158,.185,.21),.194)
    steel=hazy('Hangars',(.268,.249,.21),.209)
    seam=hazy('Ribs',(.121,.143,.145),.19)
    void=hazy('Apertures',(.018,.024,.036),.142)
    glass=hazy('Control • tinted strip',(.035,.058,.082),.154)
    mast=hazy('Field aerial • warm',(.261,.072,.036),.114)
    white=hazy('Field aerial • white',(.433,.406,.334),.124)
    beacon=Paint('Porch').glow((1,.527,.224),5.1)
    for sign in (-1,1):
        pos=-1040.
        while pos<950:
            pos+=rng.uniform(87.,238.)
            y=sign*rng.uniform(176,262)
            for i in range(rng.randrange(1,4)):
                w=rng.uniform(34.,64.)
                x=pos
                h=rng.uniform(5.,10.)
                pos+=w+6.
                field.box(steel,x,y,h*.5,w,39,h)
                field.box(deck,x,y,h+.06,w+2,41,.36)
                field.box(rng.choice([void,deck,seam]),x,y-sign*19.66,h*.407,w*.728,.41,h*.811)
                field.box(glass,x,y-sign*19.82,h*.885,w*.877,.12,.45)
                for j in range(-6,7):
                    field.box(seam,x+w*j*.0691,y-sign*19.94,h*.485,.23,.13,h*.962)
                for a in (-.367,0,.367):
                    field.box(beacon,x+w*a,y-sign*20.1,h*.814,.42,.2,.236)
        for x in [-609.,-147.,172.,545.]:
            y=sign*rng.uniform(114.,153.)
            h=rng.uniform(13.,21.)
            for j in range(7):
                field.post(mast if j%2==0 else white,x,y,h*j/7,.173,h/7)
            field.post(red,x,y,h,.118,.21)
            for j in [-1,1]:
                field.box(seam,x+j*.86,y,h-.64,1.81,.16,.13)
        x,y=(-404.,135.)if sign>0 else (253.,-153.)
        field.box(deck,x,y,1.5,23,12,3)
        field.post(deck,x,y,0.,3.91,13.4,3.26)
        field.post(seam,x,y,13.4,3.26,2.61,6.12)
        field.post(white,x,y,16.,6.13,.449)
        field.post(glass,x,y,16.449,4.64,3.1,5.98)
        field.post(deck,x,y,19.549,6.46,.429)
        field.post(seam,x,y,19.978,3.6,.84)
        for j in (-2.,0.,1.6):
            field.post(seam,x+j,y,20.7,.111,6.-abs(j)*1.44)
        field.post(red,x,y,26.7,.15,.21)
    return field.build()

def stage(kit,name):
    high=name in UP
    label='air' if high else 'ground'
    if label not in kit.sets:
        world,rot=backdrop(kit,high)
        if high:
            from heights import country
            field=country()
        else:
            field=runway(kit)
        kit.sets[label]=(world,rot,field)
    for k,(world,rot,field) in kit.sets.items():
        field.hide_render=k!=label
    sc.world,rot,_=kit.sets[label]
    # Artistic lighting directions for each lens.
    azimuth={'eye':15.5,'canopy':21,'pair':158,'jetpipe':54,'rotate':72,
             'fold':-36,'pass':64,'edges':18,'delta':-111,'extend':-97,
             'short':127,'settle':81,'brakes':23,'coast':-29,'home':139}[name]
    elevation=10.2 if high else 5.6
    rot.inputs[2].default_value=(0,0,radians(-35.95-azimuth))
    az,el=radians(azimuth),radians(elevation)
    toward=(cos(az)*cos(el),sin(az)*cos(el),sin(el))
    sun=kit.lamp('Low sun','SUN',toward,(0,0,0),3.73 if high else 3.86,
                 (1.,.724,.479) if high else (1.,.609,.329))
    sun.data.angle=radians(1.78 if high else 1.48)
    sc.view_settings.exposure={'eye':-.52,'canopy':-.479,'home':-.31}.get(name,-.48 if high else -.345)

    cap=sc.objects['SM_TJ_Back'].material_slots[0]
    if hasattr(kit,'original_cap'):
        cap.material=kit.original_cap
    if name=='eye':
        return
    if name in ('jetpipe','rotate','fold','pass','edges','delta'):
        core=kit.lamp('Warm bounce','POINT',(-5.991,0.,2.02),(-5.811,0.,2.02),16.,(1.,.242,.048),parent=root)
        core.data.shadow_soft_size=.121
        kit.hot=core
        if not hasattr(kit,'ember'):
            kit.original_cap=cap.material
            kit.ember,kit.flow,kit.warm_cap=ember()
        cap.material=kit.warm_cap
    spec={
        'canopy':(3.,1.,115.),'pair':(1.9,-1.,166.),'jetpipe':(-6.,-1.,113.),
        'rotate':(1.,-1.,352.),'short':(.63,-1.,259.),'settle':(-1.8,-1.,221.),
        'brakes':(-4.8,1.,83.),'coast':(-4.32,1.,174.),'home':(.52,-1.,316.),
        'fold':(.4,-1.,187.),'pass':(.16,-1.,160.),'edges':(-2.,-1.,116.),
        'delta':(.2,-1.,167.),'extend':(-.3,1.,419.)}
    xx,side,watts=spec[name]
    kit.box(V((xx,0,1.96)),V((xx+1.85,4.62*side,4.461)),10.8,4.79,watts,(.716,.865,1.),-7)
    if name=='extend':
        kit.box(V((-.4,0.,1.8)),V((-.46,2.6,-3.786)),10.7,5.6,262.,(1.,.844,.629),6.)
    if name in ('short','pair','settle','rotate','fold','extend','home'):
        x=4.14 if name in ('short','pair','home') else -.63
        kit.box(V((x,0,1.23)),V((x+2.,3.96*side,.713)),7.86,1.23,43.7,(1.,.762,.483),6)

def ember():
    """An optical warmth cue on the existing black end face, local to the film."""
    a=Paint('First light • core',(.002,.003,.004),.82)
    v=a.op('TexCoord',index='Generated')
    p=a.op('VectorMath',{0:v,1:(.5,.5,.5)},operation='SUBTRACT')
    yz=a.vector(p,(0.,2.,2.))
    radius=a.op('VectorMath',{0:yz},index='Value',operation='LENGTH')
    flow=node(a.nt,'Value').outputs[0]
    wobble=a.op('TexNoise',{'Vector':yz,'W':flow,'Scale':5.45,'Detail':4.36,'Roughness':.617},noise_dimensions='4D')
    r=a.add(radius,a.mul(wobble,.096))
    ring=a.math('ABSOLUTE',a.math('SINE',a.mul(r,12.08)))
    streak=a.math('POWER',ring,11.)
    p=a.mul(a.fit(r,1.17,.24,.23,1.12),a.fit(wobble,.312,.687,.25,.96))
    fire=a.mul(a.fit(radius,.82,1.037,1.,.195),a.add(a.mul(streak,.218),p))
    a.put('Emission Color',a.tint((.217,.021,.003,1.),(1.,.387,.117,1.),fire))
    knob=node(a.nt,'Value').outputs[0]
    a.put('Emission Strength',a.mul(knob,fire))
    a.mat.cycles.emission_sampling='NONE'
    return knob,flow,a.mat
