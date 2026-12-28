"""Reflective pigment on existing cockpit artwork. No new lamps or functions."""
import bpy
from hardware import prefix
from surface import Finish, tidy
from finishes import incoming
from daylight import mix

def start(name):
    f=Finish(existing=bpy.data.materials[name])
    b=f.bsdf.inputs['Base Color']
    return f,b,incoming(b)

def paint(f,b,old,tint):
    dry=f.noise(3700,2.9,.57,label='Ink tooth')
    variation=f.noise(360,3.5,.61,label='Handling')
    pigment=f.lerp(1.,tint,f.ramp(dry,.86,1.14),'MULTIPLY')
    f.set(b,f.lerp(f.mul(mix(f),f.ramp(variation,.835,1.)),old,pigment))
    tidy(f.tree,f.out)

def coords(f,uv=None):
    sep=f.node('ShaderNodeSeparateXYZ')
    if uv:
        n=f.node('ShaderNodeUVMap')
        n.uv_map=uv
        f.set(sep.inputs[0],n.outputs[0])
    else:
        f.set(sep.inputs[0],f.coords)
    return sep.outputs[:]

def band(f,x,a,b):
    return f.mul(f.math('GREATER_THAN',x,a),f.math('LESS_THAN',x,b))

def right(red):
    # V27 atlas. Keep the reveal, corner radii, dividers and two other tiles.
    f,b,old=start('M_TJ_V27_RightSurround')
    u,v,_=coords(f,'Right detail')
    x=f.mul(u,768.)
    y=f.ramp(v,384.,0.)
    r,g,_=f.split(old)
    first=f.mul(band(f,x,28.,224.),band(f,y,24.,256.))
    fade=f.math('MULTIPLY_ADD',g,3.1,-.043,clamp=True)
    if red:
        base=f.lerp(fade,(.502,.026,.016),(.77,.757,.674))
    else:
        base=f.lerp(fade,(.009,.011,.013),(.99,.594,.038))
    tint=f.lerp(first,old,base)
    # The red insert reads as a dark lens between the existing black dividers.
    lens=f.mul(band(f,x,272.,428.),band(f,y,50.,230.))
    colour=f.lerp(1.,old,(3.56,1.17,1.13),'MULTIPLY')
    tint=f.lerp(f.mul(lens,f.math('MULTIPLY_ADD',r,37.,-.38,clamp=True)),tint,colour)
    paint(f,b,old,tint)

def windows():
    f,b,old=start(prefix+'Opaque split window')
    x,y,z=coords(f)
    # Local groups on the H01 window bank. No light output.
    amber=f.mul(f.add(band(f,y,.156,.172),band(f,y,.123,.139)),
                f.math('LESS_THAN',z,2.437))
    tint=f.lerp(amber,old,(.53,.235,.024))
    tint=f.lerp(band(f,y,.106,.123),tint,(.181,.264,.23))
    paint(f,b,old,tint)

def lower():
    f,b,old=start('C06 • Study_BrickKey')
    paint(f,b,old,(.48,.028,.017))
    f,b,old=start('M_TJ_V34_YellowRim')
    paint(f,b,old,(.91,.606,.021))

def apply(red=False):
    right(red)
    windows()
    lower()
