"""Compare the flight-frame family of Mk1 display bezels.
All distances and materials fit the artist's model. Only appearances are studied.
See the H01 notes for the source hierarchy, especially the three-unit exhibit.
"""
from math import sin,cos,radians
import bpy
from hardware import cut,root,scene,model,local,panel,prefix,Part,rect,round_outline,uv_name
from surface import Finish,plain,packed,tidy
from fasteners import large_slot,turned_metal
from controls import flutes,grip
from backlight import dial,glow,plate_tint
from bezel import group,top_button,side_button,enamel,trace

frames=(('left',-151.,-25.,26.,1.),('right',151.,-25.,26.,1.),('centre',0.,-104.,34.,140/145))

def coordinates(obj,frame):
    name,x0,y0,z0,scale=frame
    xf=root.matrix_world.inverted()@obj.matrix_world
    a=radians(11)
    m=obj.data
    existing=m.uv_layers.active
    def layer(name):
        return m.uv_layers.get(name) or m.uv_layers.new(name=name)
    uv=layer('UV_H01_Trim')
    frame_mesh=obj==model('In_Frame_'+name) or 'optical flange' in obj.name
    if frame_mesh:
        label=layer('UV_H01_BRT')
    if existing:
        m.uv_layers.active=existing
    xy=[]
    for v in m.vertices:
        x,y,z=xf@v.co
        u=(-y*1000-x0)/scale
        v=(((x-3.422)*sin(a)+(z-2.38)*cos(a))*1000-y0)/scale
        xy.append((u,v))
    for i,l in enumerate(m.loops):
        u,v=xy[l.vertex_index]
        # Only the left and right face projection is used for paint wear.
        uv.data[i].uv=(.5+u/168,.5+v/168)
        if frame_mesh:
            label.data[i].uv=(.5+(u-67.48)/10.03,.5+(v-54.71)/6.64)
    front=m.attributes.get('H01 source facing') or m.attributes.new(name='H01 source facing',domain='FACE',type='FLOAT')
    normals=xf.to_3x3().inverted().transposed()
    for f in m.polygons:
        x,y,z=(normals@f.normal).normalized()
        alignment=-cos(a)*x+sin(a)*z
        front.data[f.index].value=max(0.,min(1.,(alignment-.212)*1.95))

def inscription(mat,centre=False):
    f=Finish(existing=mat)
    lettering=f.map('switches.png','UV_H01_BRT')[2]
    attr=f.node('ShaderNodeAttribute','Front-facing paint')
    attr.attribute_name='H01 source facing'
    pointers=f.map('optical-edge.png','UV_H01_Trim')[int(centre)]
    text=f.mul(f.math('MAXIMUM',lettering,pointers),attr.outputs['Fac'])
    socket=f.bsdf.inputs['Base Color']
    base=socket.links[0].from_socket
    f.set(socket,f.lerp(text,base,(.573,.614,.564)))
    glow(f,'Bezel marks',text,plate_tint)
    tidy(f.tree,f.out)

def switch_face(title,con=False):
    f=Finish(title)
    type_ink=f.map('switches.png')[0 if con else 1]
    seed=f.noise(7613,1.786,.522)
    body=f.lerp(seed,(.074,.091,.112),(.167,.193,.213))
    scuff=f.mul(f.wear,f.ramp(f.noise(182,3.27),-.72,1.528,clamp=True))
    body=f.lerp(scuff,body,(.083,.086,.088))
    n=f.relief(seed,.226,.000018)
    n=f.relief(type_ink,.338,.000032,n)
    glow(f,'Bezel marks',type_ink,plate_tint)
    return f.finish(f.lerp(type_ink,body,(.539,.578,.54)),
                    f.add(f.ramp(seed,.362,.481),f.mul(scuff,-.161)),0.,n,.388)

def parts():
    mats={}
    for key,name in {'ring':'Blackened surround','gap':'Light trap','metal':'Graphite ferrules',
                     'edge':'Spun bevel','alloy':'Satin fastener','rubber':'Black elastomer'}.items():
        mats[key]=bpy.data.materials[prefix+name]
    mats.update(
        rim=enamel('Grey key edging',(.214,.23,.228)),
        grey=enamel('Dark square insert',(.052,.058,.062)),
        body=plain('Instrument casting',(.012,.015,.019),.51,.204,.28,4830),
        spigot=turned_metal('Dull grey ferrule',(.049,.063,.073),(.098,.082,.073),.402,.576),
        skirt=grip('Button apron',(.026,.031,.038),(.043,.039,.031)),
        knob=grip('Blue-grey fluting',(.079,.096,.119),(.055,.065,.072)),
        crown=enamel('Matt rotary crown',(.149,.174,.209)),
        bell=plain('Flange seal',(.003,.004,.005),.63,spec=.29),
        upper=switch_face('CON insert',True),
        lower=switch_face('Lower insert'),
    )
    for key in ('rim','grey','crown','knob','skirt','upper','lower'):
        trace(mats[key],.24)
    for key in ('body','spigot'):
        trace(mats[key],.686,.436)
    return mats

def mount(part,place,sloped,phase,m):
    body=m['body']
    # Fastening points are a raised continuation of the frame, above the
    # functional-looking corner pieces. Offset ear shoulders, rounded top.
    def shape(amount):
        pts=[(-7.37,-4.601),(7.37,-4.601),(4.241,3.671),(3.07,4.517),(-3.07,4.517),(-4.241,3.671)]
        return round_outline(pts,amount,6,2)
    def ear(x,y,z):
        return place(sloped*x,sloped*y,z)
    part.loft(ear,[(shape(r),z,body) for r,z in [
        (.175,9.46),(.519,10.11),(.514,25.96),(.499,26.227),(.401,26.392),
        (.266,26.517),(.104,26.566),(.043,26.572)]])
    a=radians(phase)
    def screw(x,y,z):
        return place(.79*(x*cos(a)-y*sin(a)),.79*(y*cos(a)+x*sin(a)),26.726+.79*(z-35.56))
    large_slot(part,screw,m['alloy'],m['edge'],m['gap'])

def contrast(part,place,top,m):
    # One dark sleeve, a flexible surround and two shallow sloping faces.
    # Printed centres on the lower pair cannot be resolved in flight.
    ring,seal,body,inner=m['ring'],m['bell'],m['body'],m['skirt']
    ink=m['upper' if top else 'lower']
    def path(w,h,r):
        return rect(w,h,r,7,3)
    part.loft(place,[(path(w,h,r),z,mat)for w,h,r,z,mat in [
        (9.258,18.362,1.122,25.87,body),(9.244,18.349,1.116,26.595,body),
        (9.124,18.274,1.061,26.889,ring),(8.863,17.978,.981,27.057,ring),
        (8.454,17.593,.883,27.109,ring),(8.158,17.319,.781,27.043,seal),
        (7.945,17.084,.728,26.864,seal),(7.773,16.948,.679,26.457,seal)]])
    part.loft(place,[(path(w,h,r),z,mat)for w,h,r,z,mat in [
        (7.57,16.739,.634,26.324,seal),(7.548,16.686,.639,27.738,inner),
        (7.478,16.623,.63,28.154,inner),(7.176,16.357,.563,28.276,inner),
        (6.958,16.1,.507,28.373,inner)]])
    # Shape the face as three joined visual fields. The casting is provisional.
    for s in (-1,0,1):
        length=5.277 if s else 5.593
        mid=s*5.467
        def place_face(x,y,z):
            return place(x,y+mid,z+.118*s*y+(.315 if s else 0.))
        part.loft(place_face,[(path(w,length+t,r),z,k)for w,t,r,z,k in [
            (7.218,.012,.397,27.804,inner),(7.219,.01,.401,28.424,ink),
            (7.158,-.084,.369,28.545,ink),(7.026,-.191,.31,28.637,ink),
            (6.835,-.357,.251,28.694,ink),(6.628,-.522,.154,28.71,ink)]],
            lambda x,y:(.5+x/8.764,.5+(y+mid)/17.362))

def bright(part,place,m):
    # A shallow blue-grey grip over a dark skirt. Retain the small gap
    # between the projecting grip and the adjacent screen's inner flange.
    gap,metal,skirt,body,front=m['bell'],m['spigot'],m['skirt'],m['knob'],m['crown']
    part.turned(place,[(4.537,25.81,gap),(4.603,26.34,gap),
                       (4.581,26.631,metal),(4.42,26.851,metal),
                       (4.161,26.89,metal),(4.084,26.886,skirt),
                       (3.991,26.757,gap),(3.785,26.669,gap)])
    part.turned(place,[(3.572,26.478,gap),(3.642,27.664,metal),
                       (4.093,27.697,skirt),(4.27,27.886,skirt),
                       (4.334,31.883,skirt),(4.152,32.56,body)])
    # Extra roll at the edge of the cap keeps a narrow highlight at eye level.
    part.loft(place,[(flutes(r,a,32),z,mat)for r,a,z,mat in [
        (4.1,0.,31.786,skirt),(4.428,.0,32.115,skirt),
        (5.223,.04,32.499,body),(5.573,.123,32.771,body),
        (5.735,.206,33.184,body),(5.758,.246,33.556,body),
        (5.734,.242,37.171,body),(5.688,.186,37.651,body),
        (5.516,.058,37.967,body),(5.299,.012,38.056,front),
        (5.073,0.,38.113,front),(4.898,0.,38.111,body),
        (4.827,0.,38.091,body),(4.748,0.,38.132,front),
        (4.508,0.,38.146,front),(3.222,0.,38.201,front),
        (1.524,0.,38.243,front)]])

def flange(frame,xy,m):
    # Form a thin continuous face with a seal around the existing screen.
    # Its corners cover the old four-part frame joins. Keep the source
    # display quads, film and UV positions untouched.
    name,x0,y0,z0,scale=frame
    cut('In_Frame_'+name,96,[(32,96)])
    casting=m['narrow' if name=='centre' else 'wide']
    edge=m['spigot']
    shadow=m['bell']
    lip=Part(group,name+'  /  optical flange')
    shape=[
        (144.54,2.94,22.9,casting),
        (144.83,3.05,26.12,casting),
        (144.794,3.04,26.935,casting),
        (144.749,3.012,27.473,casting),
        (144.524,2.94,27.777,casting),
        (144.172,2.812,27.994,casting),
        (143.859,2.681,28.156,casting),
        (143.387,2.471,28.258,casting),
        (142.714,2.241,28.285,casting),
        (126.468,3.81,28.285,casting),
        (125.719,3.756,28.30,casting),
        (124.92,3.83,28.41,casting),
        (123.287,3.929,28.654,casting),
        (118.689,4.219,28.856,casting),
        (117.256,4.114,28.911,casting),
        (116.753,4.179,28.938,casting),
        (116.262,4.123,28.912,edge),
        (115.932,4.127,28.853,shadow),
        (115.55,4.067,28.781,shadow),
        (114.256,3.882,28.719,shadow),
        (113.96,3.826,28.646,shadow),
        (113.752,3.723,28.541,shadow),
        (113.742,3.723,27.864,shadow),
        (113.742,3.723,22.87,shadow)]
    lip.loft(xy,[(rect(w,w,r,12,8),z-2.285,mat)for w,r,z,mat in shape],closed=True)
    return lip.finish()

def one_bezel(frame,m):
    name,x0,y0,z0,scale=frame
    def xy(x,y,z):
        return panel(x0+scale*x,y0+scale*y,z0+z-26.+2.285)
    for old in ['In_Keys_','In_EndCaps_']:
        ob=model(old+name)
        ob.hide_render=ob.hide_viewport=True
    select=Part(group,name+'  /  Ten square keys')
    paired=Part(group,name+'  /  Eight annular keys')
    corner=Part(group,name+'  /  Shelf and fixings')
    thumb=Part(group,name+'  /  Three rockers')
    dial=Part(group,name+'  /  BRT wheel')
    base=m['ring'],m['gap'],m['metal']
    for s in (-1,1):
        for i in (-2,-1,0,1,2):
            dx=(19.47/scale if name=='centre' else 16.8)*i
            top_button(select,local(xy,dx,67.68*s),*base,m['rim'],m['grey'],narrow=True)
        for i in (-3,-1,1,3):
            def side(x,y,z):
                return xy(s*67.72+.891*x,12.325*i+.891*y,z)
            side_button(paired,side,*base,m['edge'],m['rubber'],False)
        for sign in (-1,1):
            edge=local(xy,60.7*s,75.37*sign)
            mount(corner,edge,sign,(-26,7,21)[['left','right','centre'].index(name)]+43*s-32*sign,m)
            if s>0 and sign>0:
                bright(dial,local(xy,67.58,65.357),m)
            else:
                contrast(thumb,local(xy,67.62*s,61.73*sign),sign>0,m)
    frame_object=model('In_Frame_'+name)
    if name!='left':
        frame_object.material_slots[0].material=model('In_Frame_left').material_slots[0].material
    objects=[frame_object,flange(frame,xy,m),select.finish(),paired.finish(),corner.finish(),thumb.finish(),dial.finish()]
    bpy.context.view_layer.update()
    for ob in objects:
        coordinates(ob,frame)

def build():
    for old in ['Legend keys and square pockets','Concentric side buttons','Slotted and socket heads']:
        ob=scene.objects[prefix+old]
        ob.hide_render=ob.hide_viewport=True
    m=parts()
    for name in ('wide','narrow'):
        mat=model('In_Frame_left').material_slots[0].material.copy()
        mat.name=prefix+'Display trim  /  '+name
        inscription(mat,name=='narrow')
        m[name]=mat
    for frame in frames:
        one_bezel(frame,m)
    for mat in bpy.data.materials:
        if not mat.name.startswith(prefix) or not mat.node_tree:
            continue
        for n in mat.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.image.name==prefix+'frame.png':
                n.image=packed('surround.png')
                n.label='Display edge wear'
    scene['Control study']='MFD visual comparison. Lower rocker captions unresolved.'
