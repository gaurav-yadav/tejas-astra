"""Two tool profiles for the same nine positions. Shapes and hues remain provisional."""
from hardware import key, cut, model, prefix, local, Part, round_outline, disc, rect
from surface import Finish, plain

group='01  /  Nine keys'
palette={
    'Damson':(.11,.054,.081),
    'Ink blue':(.039,.059,.105),
    'Neutral':(.085,.079,.077),
    'Pine':(.046,.072,.058),
}
shapes=['square']*3+['circle','square','circle','circle','arrow','circle']
hues=['Damson']*3+['Ink blue','Neutral','Ink blue','Pine','Ink blue','Pine']

def cap(name):
    colour=palette[name]
    f=Finish('Key  /  '+name)
    legend,oil,marks=f.map('caps.png')
    contact=f.mul(f.wear,oil)
    scuff=f.mul(f.wear,marks)
    grain=f.noise(8550,1.43,label='Satin mould texture')
    patina=f.noise(1610,3.42,label='Wear under the thumb')
    rub=f.mul(contact,f.ramp(patina,.51,1.35))
    ink=f.lerp(f.mul(f.wear,oil,.75),(.628,.783,.688),(.526,.672,.581))
    # The mark is below the satin surface. Light loss is uneven on used keys.
    ink=f.lerp(f.mul(f.wear,f.ramp(grain,-.48,.67,clamp=True)),ink,(.307,.359,.318))
    base=f.lerp(rub,colour,[v*.803 for v in colour])
    bloom=f.node('ShaderNodeAttribute','Frosted rolled edge')
    bloom.attribute_name='Opal'
    milky=f.lerp(.49,colour,(.409,.453,.445))
    base=f.lerp(bloom.outputs['Fac'],base,milky)
    base=f.lerp(legend,base,ink,label='Translucent legend in daylight')
    base=f.lerp(f.mul(scuff,.56),base,(.397,.38,.365))
    rough=f.add(f.ramp(grain,.373,.554),f.mul(rub,-.19),f.mul(scuff,.16),
                f.mul(legend,-.038))
    n=f.relief(grain,f.ramp(contact,.269,.064),.000031)
    n=f.relief(f.add(f.mul(scuff,-1.),f.mul(legend,-.25)),.307,.000029,n)
    return f.finish(base,rough,0.,n,.456,**{'IOR':1.486,'Coat Weight':.067,'Coat Roughness':.338})

def path(kind,thick,alt):
    if kind=='circle':
        return disc(6.182+thick)
    if kind=='arrow':
        # A convex perimeter with one radius at all three corners.
        r=1.86 if alt else 1.52
        w,y=6.04-r,6.02-r
        return round_outline([(-w,-y),(w,-y),(0,y+.23)],r+thick,15,4)
    w=12.05+thick*2
    return rect(w,w+.08,(2.09 if alt else 1.56)+thick,12,4)

def fascia():
    slot=model('In_KeypadHousing').material_slots[2]
    paint=slot.material.copy()
    paint.name=prefix+'Printed fascia'
    slot.material=paint
    f=Finish(existing=paint)
    mix=f.tree.nodes['Mix (Legacy)']
    ink=mix.inputs[0].links[0].from_socket
    n=f.noise(5110,2.68,label='Fine tooth')
    cloud=f.noise(149,3.93,label='Handling')
    p=f.mul(f.wear,f.ramp(cloud,-.54,1.43,clamp=True))
    shade=f.lerp(n,(.008,.01,.012),(.023,.027,.033))
    f.set(mix.inputs[0],f.ramp(ink,-.147,1.,clamp=True))
    f.set(mix.inputs[1],f.lerp(f.mul(p,.48),shade,(.033,.030,.029)))
    f.set(mix.inputs[2],f.lerp(p,(.48,.53,.49),(.313,.347,.316)))
    normal=f.relief(n,.308,.000037)
    normal=f.relief(ink,.48,.000019,normal)
    f.finish(mix.outputs[0],f.add(f.ramp(n,.426,.609),f.mul(p,-.117)),.124,normal,.423)

def build(alt=False):
    fascia()
    selected=[(352,400),(432,512),(544,620)]
    cut('In_KeypadButtons',800,selected)
    cut('In_KeyCollars',856,selected)
    cut('In_KeyMarks',120,[(0,24)])
    tops={name:cap(name) for name in palette}
    def packet():
        for i,(kind,name) in enumerate(zip(shapes,hues)):
            row,col=divmod(i,3)
            place=local(key,-64+16*col,2.5-16*row)
            def uv(x,y):
                return ((col+.5+x/16)/3,1-(row+.5-y/16)/3)
            yield kind,name,place,uv
    press(packet(),tops,alt,'Crowned keys '+('B' if alt else 'A'),'Recesses and retainers')

def press(packet,tops,alt,keyname,wellname):
    socket=plain('Light trap',(.0054,.0062,.0075),.66,spec=.251)
    gasket=plain('Captive elastomer',(.014,.016,.021),.563,spec=.318)
    lip=plain('Ferrule  /  black',(.031,.035,.042),.412,.19)
    keys=Part(group,keyname)
    surround=Part(group,wellname)
    frost=[]
    for kind,name,place,uv in packet:
        def plan(t):
            return path(kind,t,alt)
        # Bottom of the simulated well is proud of the original uncut fascia.
        surround.loft(place,[(plan(t),z,m)for t,z,m in [
            (.626,22.122,gasket),(.63,22.264,gasket),(.591,22.356,lip),(.522,22.403,lip),
            (.471,22.407,lip),(.411,22.353,gasket),(.38,22.247,socket),(-.37,22.247,socket)]])
        face=tops[name]
        if alt:
            stack=[(-.235,22.205,socket),(-.191,22.642,gasket),(-.048,22.799,gasket),
                (.038,23.146,face),(.053,23.556,face),(.018,24.083,face),
                (-.067,24.509,face),(-.163,24.73,face),
                (-.32,24.926,face),(-.48,25.07,face),(-.669,25.199,face),
                (-.909,25.279,face),(-1.172,25.326,face),(-1.502,25.342,face)]
        else:
            stack=[(-.179,22.198,socket),(-.147,22.61,gasket),(-.015,22.718,face),
                (.031,22.843,face),(.031,23.502,face),(.018,23.761,face),
                (-.034,23.951,face),(-.148,24.127,face),
                (-.309,24.253,face),(-.477,24.323,face),
                (-.677,24.38,face),(-.945,24.403,face),(-1.177,24.411,face)]
        # Maintain the same footprint as r45. A long convex crown catches
        # a softbox without turning the key into a sphere.
        edge=[0,0,.0,.0,.015,.08,.44,.917,.595,.193,.043,.014,.0,.0] if alt else [
            0.,0.,0.,.0,.01,.081,.733,.787,.202,.032,.006,.0,.0]
        xy=plan(stack[-1][0])
        inc=.181 if alt else .101
        levels=[(plan(t),z,m) for t,z,m in stack]
        for s in (.859,.69,.5,.30,.105):
            levels.append(([(x*s,y*s) for x,y in xy],stack[-1][1]+inc*(1-s*s),face))
            edge.append(.0)
        keys.loft(place,levels,uv)
        for v in edge:
            frost.extend([v]*len(xy))
    obj=keys.finish()
    attr=obj.data.attributes.new(name='Opal',type='FLOAT',domain='POINT')
    assert len(frost)==len(obj.data.vertices)
    attr.data.foreach_set('value',frost)
    surround.finish()
