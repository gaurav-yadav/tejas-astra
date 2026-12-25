"""Lower strip • original static silhouettes for the LA-5097 game skin.

The two roll sequences show the group and order of light and dark
features on 21. Shapes, sizes, colours and stand-off are approximations
in model space. The highlights belong to the light, not the texture.
"""
from math import cos, sin, copysign, tau
from mathutils.bvhtree import BVHTree
import bpy
from cutline import get


def make_finish(label, rgb, rough, metal):
    name='M_TJ_V27_'+label
    assert not bpy.data.materials.get(name)
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=m.diffuse_color=(*rgb,1.)
    b.inputs['Roughness'].default_value=m.roughness=rough
    b.inputs['Metallic'].default_value=m.metallic=metal
    return m


class Strip:
    """Closed rolled outlines with a skin-following base and separate caps."""
    def __init__(self,tree,materials):
        self.skin=tree
        self.palette=materials
        self.v=[]; self.faces=[]; self.uv=[]; self.attrs=[]
        self.tiles=0

    def point(self,x,y,h):
        p,n,_,_=self.skin.ray_cast((x,y,.965),(0,0,1),.67)
        assert p and n.z<-.94 and abs(y)<.131 and -5.36<x<-3.06
        self.v.append((x,y,p.z-h))
        return len(self.v)-1

    def add(self,face,uv,finish,smooth):
        self.faces.append(face)
        u,v=self.tiles%3,self.tiles//3
        self.uv.append([((u+.03+.94*x)/3,(v+.03+.94*y)/3)for x,y in uv])
        self.attrs.append((finish,smooth))

    def piece(self,x,y,levels,cap,n=16,tilt=0.):
        # Level = height above skin, half spans, shape exponent, band,
        # optional longitudinal offset. Clockwise when viewed from below.
        assert self.tiles<9
        def axis(t,power):return copysign(abs(t)**power,t) if abs(t)>1.e-9 else 0.
        band=[]
        for j,(h,rx,ry,power,tone,*dx) in enumerate(levels):
            current=[]
            for k in range(n):
                a=axis(cos(tau*k/n),power)*rx
                b=axis(sin(tau*k/n),power)*ry
                current.append(self.point(x+a+sum(dx),y+b*(1+tilt*a/rx),h))
            if band:
                lo=(j-1)/(len(levels)-1)*.47
                hi=j/(len(levels)-1)*.47
                prev=band[-1]
                for i in range(n):
                    k=(i+1)%n
                    self.add((prev[i],current[i],current[k],prev[k]),
                             [(i/n,lo),(i/n,hi),((i+1)/n,hi),((i+1)/n,lo)],
                             tone,True)
            band.append(current)
        for j,group in enumerate((band[0],band[-1])):
            h,rx,ry,*_=levels[0 if not j else -1]
            cx=sum(self.v[i][0] for i in group)/n
            cy=sum(self.v[i][1] for i in group)/n
            c=self.point(cx,cy,h)
            for i in range(n):
                a,b=group[i],group[(i+1)%n]
                tri=(c,b,a) if j else (c,a,b)
                self.add(tri,[(.25+.5*j+.217*(self.v[k][0]-cx)/rx,
                               .754+.19*(self.v[k][1]-cy)/ry)for k in tri],
                         cap if j else levels[0][4],False)
        self.tiles+=1

    def mesh(self,key,host=None):
        body=get('Body')
        if host is not None:
            o=get(key)
            m=o.data
            assert o.parent==body.parent and o.matrix_local.is_identity and m.users==1
            assert len(m.vertices)==host and not o.animation_data and not m.shape_keys
            m.clear_geometry()
            m.materials.clear()
        else:
            label='SM_TJ_'+key
            assert not bpy.data.objects.get(label)
            m=bpy.data.meshes.new(label)
            o=bpy.data.objects.new(label,m)
            get('LowerBezel').users_collection[0].objects.link(o)
            o.parent=body.parent
            o.matrix_world=body.matrix_world.copy()
        m.from_pydata(self.v,[],self.faces)
        uv=m.uv_layers.get('UV_Base') or m.uv_layers.new(name='UV_Base')
        for key in dict.fromkeys(k for k,smooth in self.attrs):
            m.materials.append(self.palette[key])
        for p,chart,(key,smooth) in zip(m.polygons,self.uv,self.attrs,strict=True):
            p.use_smooth=smooth
            p.material_index=m.materials.find(self.palette[key].name)
            for i,coord in zip(p.loop_indices,chart,strict=True):
                uv.data[i].uv=coord
        m.update()
        assert not m.validate() and not o.hide_render
        return dict(name=o.name,parts=self.tiles,triangles=sum(len(p)-2 for p in self.faces))

def apply():
    body=get('Body')
    assert bpy.app.background and bpy.context.scene.frame_current==1
    m=body.data
    assert body.matrix_local.is_identity and body.parent.name=='TJ • Root'
    m.calc_loop_triangles()
    skin=BVHTree.FromPolygons([v.co.copy()for v in m.vertices],
                              [t.vertices[:]for t in m.loop_triangles],all_triangles=True)
    finish={
        'seal':bpy.data.materials['M_TJ_Line'],
        'gold':bpy.data.materials['M_TJ_Amber'],
        'lit':bpy.data.materials['M_TJ_ClearLens'],
        'shadow':make_finish('Shadow',(.011,.018,.022),.43,.19),
        'plate':make_finish('Pewter',(.246,.275,.294),.399,.39),
        'trim':make_finish('Nickel',(.516,.535,.519),.282,.634),
        'pale':make_finish('Pale',(.784,.786,.733),.264,.142),
        'band':make_finish('Brass',(.394,.138,.012),.277,.27),
        'amber':make_finish('Amber',(.926,.422,.035),.243,.099),
        'glass':make_finish('Tint',(.152,.21,.219),.159,.272),
    }
    # Preserve the three inherited hosts and the amber piece's existing
    # edge modifier. The new profile has its own explicit bevels.
    parts=[]
    a=Strip(skin,finish)
    a.piece(-4.871,0.,[
        (-.004,.088,.036,.53,'seal'),(.003,.088,.036,.53,'seal'),
        (.007,.082,.034,.58,'plate'),(.008,.073,.030,.58,'trim'),
        (.010,.070,.027,.60,'band'),(.029,.064,.025,.62,'gold'),
        (.033,.058,.022,.69,'amber'),(.035,.047,.017,.72,'amber'),
    ],'amber',20)
    parts.append(a.mesh('LowerAmber',12))
    get('LowerAmber').modifiers['Edge catch'].width=.00058
    b=Strip(skin,finish)
    b.piece(-4.667,0.,[
        (-.005,.083,.050,.32,'seal'),(.003,.083,.050,.32,'seal'),
        (.007,.079,.047,.36,'trim'),(.008,.073,.044,.36,'plate'),
        (.0085,.071,.036,.89,'trim'),(.011,.069,.034,.93,'trim'),
        (.012,.067,.031,1.,'plate'),(.010,.062,.028,1.,'shadow')
    ],'shadow',20,.108)
    parts.append(b.mesh('LowerBezel',48))
    g=Strip(skin,finish)
    g.piece(-4.667,0.,[
        (.007,.060,.026,1.,'shadow'),(.012,.060,.026,1.,'shadow'),
        (.017,.052,.024,1.,'trim'),(.020,.039,.018,1.,'glass',.003),
        (.021,.022,.010,1.,'glass',.003),
    ],'glass',20,.14)
    for x,y,r in ((-.016,.006,.011),(.024,-.008,.010)):
        g.piece(-4.667+x,y,[
            (.014,r,r,1.,'glass'),(.023,r*.94,r*.94,1.,'lit'),
            (.026,r*.68,r*.68,1.,'pale')
        ],'pale',10)
    parts.append(g.mesh('LowerGlass',64))
    # Three distinct pale areas and two subdued dark points ahead of the
    # glass. Their silhouettes matter most under a glancing light.
    p=Strip(skin,finish)
    p.piece(-5.164,0.,[
        (-.004,.042,.012,.43,'seal'),(.007,.041,.012,.46,'plate'),
        (.011,.038,.010,.49,'trim'),(.027,.036,.009,.5,'pale'),
        (.029,.034,.008,.5,'pale')
    ],'pale',12,-.21)
    p.piece(-4.052,0.,[
        (-.004,.089,.041,.31,'seal'),(.004,.087,.039,.31,'seal'),
        (.007,.081,.036,.38,'plate'),(.009,.074,.032,.44,'trim'),
        (.012,.071,.030,.48,'seal'),(.013,.067,.026,.52,'trim'),
        (.023,.062,.023,.58,'trim'),(.036,.058,.021,.59,'pale'),
        (.038,.053,.016,.62,'lit'),
    ],'pale',20)
    for j in (-1,1):
        r=.021 if j<0 else .042
        p.piece(-4.052+j*.071,.054,[
            (-.002,r+.002,.009,.32,'seal'),(.002,r,.009,.33,'plate'),
            (.005,r-.002,.008,.33,'trim')
        ],'pale',12)
    for x,r in ((-3.799,.018),(-3.183,.016)):
        p.piece(x,0.,[
            (-.003,r*1.39,r*1.39,1.,'seal'),(.003,r*1.38,r*1.38,1.,'plate'),
            (.005,r*1.11,r*1.11,1.,'trim'),(.007,r,r,1.,'seal'),
            (.023,r*.88,r*.88,1.,'shadow'),(.025,r*.77,r*.77,1.,'shadow')
        ],'shadow',12)
    parts.append(p.mesh('V27_FloorMarks'))
    return dict(parts=parts,source=['f20532','f20533','f17478'],
                scope='Cosmetic forms fitted between collar and paired triangular panels.')
