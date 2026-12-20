"""Visual control families under the UFCP. No behaviour is modelled."""
from math import pi, cos, sin, radians
from hardware import Part,key,local,cut,model,root,disc,rect,uv_name
from layout import plate_x
from surface import Finish,plain
from backlight import glow,plate_tint,dial
from fasteners import turned_metal

section='01  /  Nine keys'

def backing():
    # The r45 lower ledge and its bevel stay in the file.
    obj=cut('In_LowerBead',572,[(32,572)])
    shade=Finish('Engraved strip')
    text=shade.map('lower-type.png','UV_H01_Lower')[0]
    grain=shade.noise(4370,2.7)
    cloud=shade.noise(227,3.42)
    stamp=shade.lerp(text,shade.lerp(grain,(.007,.008,.009),(.024,.025,.03)),(.66,.71,.618))
    glow(shade,'Lightplate',text,plate_tint)
    dirty=shade.mul(shade.wear,shade.ramp(cloud,-.728,1.431,clamp=True))
    stamp=shade.lerp(shade.mul(dirty,.232),stamp,(.049,.042,.027))
    normal=shade.relief(grain,.251,.000043)
    normal=shade.relief(shade.ramp(text,1,0),.485,.000045,normal)
    obj.material_slots[1].material=shade.finish(stamp,shade.ramp(cloud,.397,.599),.193,normal)
    xf=root.matrix_world.inverted()@obj.matrix_world
    uv=obj.data.uv_layers.new(name='UV_H01_Lower')
    da=radians(6)
    for l in obj.data.loops:
        q=xf@obj.data.vertices[l.vertex_index].co
        x=(q.x-.255*3.413)/.745-3.340
        z=(q.z-2.532)/.918+2.531-2.462
        u,v=-q.y/.920,x*sin(da)+z*cos(da)
        uv.data[l.index].uv=(.5+u/.160,1.+(v-.006)/.16)

def grip(name,basal,accent):
    f=Finish(name)
    n=f.noise(6761,2.344)
    touch=f.mul(f.wear,f.ramp(f.noise(397,3.26,.636),-.65,1.25,clamp=True))
    c=f.lerp(n,[v*.871 for v in basal],[v*1.247 for v in basal])
    c=f.lerp(touch,c,accent)
    return f.finish(c,f.add(f.ramp(n,.407,.564),f.mul(touch,-.124)),.013,
                    f.relief(n,.265,.00003),.422)

def index_paint():
    f=Finish('Pale index')
    glow(f,'Lightplate',.73,plate_tint)
    return f.finish((.542,.576,.54),.477,spec=.39)

def flutes(r,offset,flute_count=18):
    pts=[]
    for k in range(flute_count*6):
        a=2*pi*k/(flute_count*6)
        length=r-offset*(.5+.5*cos(flute_count*a))**.72
        pts.append((length*cos(a),length*sin(a)))
    return pts

def dial_body(part,loc,j,materials):
    lacquer,gasket,mount,steel,edge,black,red,ivory=materials
    cap=red if j==0 else black
    # Thin shoulder, captive dark rubber, bright lower edge, recessed black washer.
    part.turned(loc,[
        (6.913,15.79,gasket),(6.91,16.263,gasket),(6.833,16.414,mount),
        (6.651,16.547,mount),(6.468,16.575,steel),(6.299,16.527,edge),
        (6.193,16.402,steel),(6.034,16.389,steel),(5.981,16.574,mount),
        (5.913,16.777,mount),(5.847,17.101,steel),(5.782,17.264,steel),
        (5.529,17.346,edge),(5.239,17.346,mount),(5.162,17.252,gasket),
        (4.952,17.149,gasket),(4.937,16.902,gasket),(3.708,16.902,gasket)])
    # A flared skirt and a small index at the front are distinct silhouettes.
    part.turned(loc,[
        (4.633,16.813,gasket),(4.752,17.257,black),(5.09,17.614,black),
        (5.484,18.026,black),(5.624,18.283,black),(5.611,18.543,black),
        (5.491,18.798,black),(5.291,18.934,black),(4.336,19.583,black),
        (3.759,19.582,black)])
    selected=4.193 if j!=0 else 3.706
    rows=[(selected-.247,0.,18.451),(selected+.052,.108,19.56),
          (selected+.115,.198,20.053),(selected+.097,.231,23.676),
          (selected+.064,.203,24.17),(selected-.072,.115,24.382),
          (selected-.193,.028,24.513),(selected-.364,0.,24.602),
          (selected-.727,0.,24.683),(selected-1.058,0.,24.701)]
    part.loft(loc,[(flutes(r,depth,20 if j!=0 else 16),z,cap)for r,depth,z in rows])
    # Recessed-looking pointer on each face. Direction is artistic, not a setting.
    start=.27
    end=selected-.352
    pointer=lambda x,y,z:loc(x,y+(start+end)*.5,z)
    part.loft(pointer,[(rect(w,end-start,r,5),z,ivory)for w,r,z in [
        (.561,.204,24.433),(.562,.196,24.714),(.465,.166,24.745)]])

def stub(part,loc,side,materials):
    lacquer,gasket,mount,steel,edge,black,red,ivory=materials
    # Dark short stems in D3/F. No claim about detents or switch type.
    part.turned(loc,[(5.11,15.84,gasket),(5.11,16.387,gasket),(4.993,16.49,mount),
                     (4.781,16.552,mount),(4.488,16.564,steel),(4.223,16.543,steel),
                     (4.114,16.481,steel),(3.721,16.481,gasket)])
    part.loft(loc,[(disc(r,6,.226),z,mat)for r,z,mat in [
        (4.364,16.427,mount),(4.383,17.297,mount),(4.284,17.415,steel),
        (4.114,17.481,steel),(3.863,17.486,mount)]])
    part.turned(loc,[(3.501,17.431,gasket),(3.503,17.743,lacquer),
                     (3.347,17.937,lacquer),(2.413,18.266,gasket),
                     (2.242,18.549,black),(2.382,18.713,black),(2.316,19.174,black),
                     (1.871,19.494,gasket),(1.389,19.711,gasket)])
    # A satin shoulder and a dark, rounded crown instead of a raw cylinder.
    def aim(x,y,z):
        return loc(x,y+side*(z-19)*.163,z)
    part.turned(aim,[(1.096,18.834,steel),(.993,21.423,steel),
                     (1.464,21.575,black),(1.641,21.841,black),
                     (1.672,22.297,black),(1.881,24.48,black),
                     (1.865,24.759,black),(1.631,25.092,black),
                     (1.129,25.324,black),(.691,25.443,black)])

def telltale(part,loc,materials):
    lacquer,gasket,mount,steel,edge,black,red,ivory=materials
    part.turned(loc,[(6.13,15.79,gasket),(6.17,16.195,gasket),(6.007,16.4,mount),
                     (5.673,16.595,mount),(5.521,18.57,mount),
                     (5.443,18.802,steel),(5.276,18.955,edge),
                     (5.162,19.016,steel),(4.892,19.016,steel),
                     (4.733,18.893,steel),(4.579,18.745,mount),
                     (4.519,18.384,gasket),(3.529,18.383,gasket)])
    f=Finish('Test lens  /  dark amber')
    # A pressed grid below the face changes the reflected and emitted patterns.
    uv=f.node('ShaderNodeUVMap')
    uv.uv_map=uv_name
    xy=f.split(uv.outputs[0])[:2]
    fine=[f.math('SINE',f.mul(a,2*pi*17)) for a in xy]
    grid=f.mul(f.ramp(fine[0],.55,1.),f.ramp(fine[1],.55,1.))
    c=f.lerp(grid,(.014,.0061,.002),(.177,.073,.024))
    f.set(f.bsdf.inputs['Emission Color'],(1.,.291,.039))
    f.set(f.bsdf.inputs['Emission Strength'],f.mul(f.ramp(grid,.533,1.726),dial(f,'Lamp test')))
    lens=f.finish(c,.264,.127,f.relief(grid,.212,.000043),.589,**{
        'Coat Weight':.486,'Coat Roughness':.168,'Coat Tint':(1.,.803,.642)})
    part.loft(loc,[(disc(r,68),z,lens)for r,z in [
        (4.36,18.157),(4.407,18.684),(4.362,18.985),(4.207,19.173),
        (3.851,19.429),(3.38,19.593),(2.62,19.764),(1.763,19.87),(.651,19.937)]],
        lambda x,y:(.5+x/9,.5+y/9))

def build():
    backing()
    materials=(
        plain('Black cover',(.008,.011,.013),.471,.115,.229,4890,.363),
        plain('Strip gasket',(.005,.006,.007),.591,spec=.311),
        turned_metal('Bushing',(.041,.049,.053),(.079,.069,.054),.443,.647),
        turned_metal('Warm mounting ring',(.199,.184,.164),(.121,.097,.069)),
        turned_metal('Bright edge',(.354,.343,.331),(.233,.182,.128),.28),
        grip('Black flutes',(.016,.018,.021),(.03,.03,.028)),
        grip('Vermilion index',(.275,.024,.015),(.398,.048,.019)),
        index_paint())
    band=Part(section,'Short controls and bushings')
    for j,x in enumerate(plate_x[:2]):
        stub(band,local(key,x,-74.,radians(4.-5*j)),1 if j else -1,materials)
    band.finish()
    knobs=Part(section,'Three indexed dials')
    for j,(x,angle) in enumerate(zip(plate_x[2:5],(6.,-121.,-35.))):
        dial_body(knobs,local(key,x,-74.,radians(angle)),j,materials)
    knobs.finish()
    lamp=Part(section,'Reeded test lens')
    telltale(lamp,local(key,plate_x[5],-74.,radians(38)),materials)
    lamp.finish()
