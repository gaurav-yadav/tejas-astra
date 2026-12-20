"""A fictional highland landscape. Terrain, water and thin broken cloud layers
are in world space so the changing camera gives real parallax.
"""
from math import pi
import bpy
import numpy as np
from airfield import Paint, Set, node, feed

def smooth(a,b,v):
    t=np.clip((v-a)/(b-a),0,1)
    return t*t*(3.-2.*t)

def relief(x,y):
    rng=np.random.default_rng(5097)
    def noise(n):
        t=rng.uniform(-1.,1.,(n+2,n+2))
        xx,yy=x*n,y*n
        i,j=np.int32(xx),np.int32(yy)
        u,v=smooth(0.,1.,xx-i),smooth(0.,1.,yy-j)
        return ((1-u)*t[j,i]+u*t[j,i+1])*(1-v)+((1-u)*t[j+1,i]+u*t[j+1,i+1])*v
    n1=noise(5)
    n2=noise(12)
    n3=noise(18)
    n4=noise(43)
    n5=noise(105)
    valley=np.abs((x-.48)*18500.-((y-.53)*5900.+n2*730.+n3*180.+n4*104.+n5*41.))
    ridges=(1.-np.abs(.81*n1+.83*n2+.367*n3+.149*n4+.082*n5)).clip(0,1)
    base=.175+.825*smooth(460.,2100.,valley)
    height=base*(ridges**2*326+122*n3+54*n4+21*n5+9*noise(166)+5.64*noise(278))
    return height*smooth(99.,531.,valley)+np.minimum(121.,valley-112.)*.31

def mist(p):
    nt=p.nt
    dist=node(nt,'LightPath').outputs['Ray Length']
    horizon=p.fit(dist,1030.,7320.,.087,1.)
    grey=p.tint((.211,.339,.484,1.),(.790,.904,1.036,1.),p.fit(dist,1750.,7050.))
    haze=p.op('Emission',{0:grey,1:1.})
    result=p.op('MixShader',{0:horizon,1:p.body.outputs[0],2:haze})
    feed(nt,nt.nodes['Material Output'].inputs[0],result)
    p.mat.cycles.emission_sampling='NONE'
    return p.mat

def shore():
    a=Paint('Distance • slopes',rough=.87)
    v=a.pos
    band=a.noise(a.vector(v,(1,.39,1)),.0022,6,.634)
    grain=a.noise(v,.157,3,.67)
    crown=a.noise(v,.0113,4,.655)
    farm=a.op('TexVoronoi',{'Vector':a.vector(v,(.0081,.0131,.0021)),'Scale':1.,'Randomness':.699},index=1)
    crops=a.tint((.062,.069,.033,1),(.252,.183,.092,1.),farm)
    woods=a.tint((.018,.03,.027,1.),(.093,.103,.052,1.),a.fit(grain,.27,.73))
    cross=a.tint(woods,crops,a.fit(a.add(band,a.mul(.237,crown)),.458,.714))
    a.put('Base Color',a.tint(cross,(.104,.18,.122,1.),a.fit(crown,.358,.795,.58,0.),'MULTIPLY'))
    a.put('Normal',a.op('Bump',{'Height':crown,'Distance':5.85,'Strength':.41}))
    return mist(a)

def water():
    a=Paint('Distance • water',(.036,.124,.145),.247)
    n=a.noise(a.vector(a.pos,(.3,1,1)),.216,3)
    a.put('Normal',a.op('Bump',{'Height':n,'Distance':.239,'Strength':.34}))
    return mist(a)

def vapour(i):
    a=Paint('Shreds of mist %d'%i)
    v=a.pos
    warp=a.op('TexNoise',{'Vector':v,'Scale':.00275,'Roughness':.682,'Detail':5.42},1)
    u=a.op('VectorMath',{0:v,1:a.vector(warp,(236.,279.,89.))},operation='ADD')
    delta=a.op('VectorMath',{0:u,1:(39.,21.,15.)},operation='ADD')
    def cloud(pt):
        return a.noise(a.vector(pt,(1.,1.23,1.)),.00168,7,.627)
    n=cloud(u)
    alt=cloud(delta)
    sunward=a.fit(a.math('SUBTRACT',n,alt),-.061,.048)
    tone=a.tint((.321,.432,.597,1.),(1.646,1.526,1.414,1.),sunward)
    dist=node(a.nt,'LightPath').outputs['Ray Length']
    fade=a.fit(dist,1663.,5360.,1.,0.)
    density=a.fit(n,[.501,.532,.576][i],[.617,.627,.677][i],0.,[.963,.837,.81][i])
    # Transparent edges and illuminated bodies, no volumetric fog around the airframe.
    fog=a.op('Emission',{0:tone,1:1.})
    air=a.op('BsdfTransparent')
    result=a.op('MixShader',{0:a.mul(density,fade),1:air,2:fog})
    feed(a.nt,a.nt.nodes['Material Output'].inputs[0],result)
    a.mat.cycles.emission_sampling='NONE'
    return a.mat

def country():
    env=Set('First light • valleys')
    n=435
    axis=np.linspace(0.,1.,n)
    x,y=np.meshgrid(axis,axis)
    z=relief(x,y)
    v=np.stack([18800.*(x-.5),18800.*(y-.5),z],axis=-1).reshape(-1,3)
    start=np.arange(n*n,dtype=np.int32).reshape(n,n)[:-1,:-1].ravel()
    faces=np.stack([start,start+1,start+n+1,start+n],axis=1)
    env.poly(shore(),v.tolist(),faces.tolist())
    env.plane(water(),0.,0.,0.,21000.,21000.)
    for i,h in enumerate([565.,727.,876.]):
        env.plane(vapour(i),0.,0.,h,17200.,17200.)
    coll=env.build()
    for o in coll.objects:
        if o.name.startswith('Distance • slopes'):
            o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),dtype=bool))
        if o.name.startswith('Shreds'):
            o.visible_shadow=False
            o.visible_diffuse=False
    return coll
