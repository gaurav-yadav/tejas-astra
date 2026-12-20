"""Late light, matched LA-5025 studies and gear poses. Disposable capture only.

Usage mirrors photograph.py. Retains its daylight and shade for comparison.
No materials on aircraft, visibility channels or pose keys are edited here.
"""
from pathlib import Path
import bpy, json
assert bpy.app.background
lensfile=Path(__file__).with_name('relight.py')
txt=lensfile.read_text()
exec(compile(txt[:txt.index('exec(compile(recipe,')],str(lensfile),'exec'))
main_lenses=depth_lenses
proof=Path.cwd()/'production/evidence/mac-visual-r07/registration.json'
if not proof.exists():proof=Path.cwd()/'.research/mac-visual-r07/cameras.json'
matches=json.loads(proof.read_text())['views']

def depth_lenses(inside,outside,open_views):
    main_lenses(inside,outside,open_views)
    for side,sg in [('L',1),('R',-1)]:
        outside.update({
            'sil'+side:((.165,sg,-.132),(-.125,0,1.979),14.96,1888,836),
            'through'+side:((.62,sg,-.37),(-.278,sg*.59,1.756),14.36,1920,950),
            'running'+side:((-.842,sg*.852,.207),(-.534,sg*.352,2.12),13.623,2100,1120),
            'tipLight'+side:((-.18,sg,.123),(-3.723,sg*3.962,1.862),3.572,1616,815),
            'fullWing'+side:((.504,sg*.763,.62),(-.44,sg*.063,1.817),14.67,2048,1280),
            'arch'+side:((.31,sg,.129),(2.867,0,2.923),4.479,1768,1080),
            'edgeWell'+side:((.12,sg*.294,-.94),(-1.493,sg*.97,1.197),2.567,1600,1140)})
    for key,dat in matches.items():
        outside[key]=(dat['basis'][2],(0,0,2.02),dat['span'],*dat['crop_xywh'][2:])

# Fixed for every camera within a set. Colour and exposure are visual trials,
# derived from the local plates S–U. No lamp intensities are inferred from them.
presets={
 'sunset':dict(ray=(-.94,.37,.122),sun=5.3,tint=(1.,.482,.166),angle=1.6,
    soft=.126,surface=.192,bounce=(1.,.914,.823),window=.64,ground=.27,
    sky=[(.611,.242,.101),(2.837,1.121,.343),(.904,.447,.369),(.201,.251,.487)],
    sweep=[(.073,.038,.038),(.366,.122,.055),(2.19,.732,.208),(3.41,1.962,.744)]),
 'dusk':dict(ray=(.82,-.43,.166),sun=.48,tint=(1.,.618,.401),angle=7.4,
    soft=.091,surface=.189,bounce=(.663,.658,1.),window=.21,ground=.076,
    sky=[(.057,.057,.105),(1.04,.622,.458),(.35,.265,.574),(.036,.059,.194)],
    sweep=[(.031,.023,.029),(.85,.572,.461),(.319,.232,.487),(.058,.076,.262)]),
 'night':dict(ray=(-.68,-.982,.263),sun=.09,tint=(.629,.742,1.),angle=8.1,
    soft=.041,surface=.062,bounce=(.614,.724,1.),window=.058,ground=.012,
    sky=[(.005,.009,.016),(.049,.046,.051),(.007,.011,.031),(.0009,.002,.009)],
    sweep=[(.003,.0031,.0039),(.014,.012,.015),(.006,.009,.014),(.001,.002,.007)])}
def tint_wall():
    # A coloured backdrop behind the parked aircraft. Keep it out of the light
    # transport. The low sun still casts a shape on the horizontal studio floor.
    nt=sweep.data.materials[0].node_tree
    wall=nt.nodes.new('ShaderNodeNewGeometry')
    z=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(wall.outputs['Position'],z.inputs[0])
    height=nt.nodes.new('ShaderNodeMapRange')
    nt.links.new(z.outputs['Z'],height.inputs['Value'])
    height.inputs['From Max'].default_value=5.2
    grad=nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(height.outputs['Result'],grad.inputs[0])
    palette={
      'sunset':[(.0,(0,0,0)),(.035,(.153,.057,.029)),(.24,(.627,.249,.125)),(.77,(.935,.582,.458)),(1.,(.583,.377,.381))],
      'dusk':[(.0,(0,0,0)),(.026,(.14,.082,.093)),(.19,(.451,.286,.284)),(.74,(.138,.134,.263)),(1.,(.057,.078,.177))],
      'night':[(.0,(0,0,0)),(.025,(.004,.004,.006)),(.23,(.008,.011,.019)),(.68,(.005,.007,.012)),(1.,(.001,.002,.007))]}
    ramp=grad.color_ramp
    ramp.elements.remove(ramp.elements[1])
    for stop,col in palette[light]:
        e=ramp.elements.new(stop) if stop else ramp.elements[0]
        e.color=(*col,1.)
    paths=nt.nodes.new('ShaderNodeLightPath')
    shader=nt.nodes['Principled BSDF']
    nt.links.new(grad.outputs[0],shader.inputs['Emission Color'])
    nt.links.new(paths.outputs['Is Camera Ray'],shader.inputs['Emission Strength'])

def ambient_shapes():
    nt=studio.node_tree
    tracks=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Window'],tracks.inputs[0])
    grad=nt.nodes.new('ShaderNodeValToRGB')
    ramp=grad.color_ramp
    ramp.interpolation='EASE'
    ramp.elements.new(.225)
    ramp.elements.new(.647)
    nt.links.new(tracks.outputs[1],grad.inputs[0])
    nt.links.new(grad.outputs[0],nt.nodes['Background.001'].inputs[0])
    return ramp

def pose_lighting(key,interior,gaze):
    global horizon
    if key in matches or key.startswith(('through','sil','edgeWell','well','frontWell','down','noseCover','belly','floor')):
        sweep.hide_render=True
    if light not in presets:return
    p=presets[light]
    # The curved studio wall would otherwise shade the object from a low sun.
    sweep.visible_shadow=False
    if horizon is None:
        horizon=ambient_shapes()
        tint_wall()
        for world in (runway,studio):
            ramp=world.node_tree.nodes['Reflection gradient'].color_ramp
            for stop in ramp.elements:
                stop.color=tuple(x*y for x,y in zip(stop.color[:3],p['bounce']))+(1.,)
        for grad,colours in ((runway.node_tree.nodes['Color Ramp'].color_ramp,p['sky']),(horizon,p['sweep'])):
            for e,colour in zip(grad.elements,colours,strict=True):e.color=(*colour,1.)
        for m in bpy.data.materials:
            if m.name.startswith('Review · ') and m.node_tree and m.node_tree.nodes.get('Emission'):
                e=m.node_tree.nodes['Emission']
                e.inputs['Strength'].default_value=p['ground']
                e.inputs['Color'].default_value=tuple(x*y for x,y in zip(e.inputs[0].default_value[:3],p['bounce']))+(1.,)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=p['surface']
    sun.rotation_euler=(-Vector(p['ray'])).to_track_quat('-Z','Y').to_euler()
    sun_data.energy=p['sun']
    sun_data.color=p['tint']
    sun_data.angle=radians(p['angle'])
    for name,(energy,colour) in lights.items():
        ob=s.objects[name].data
        ob.energy=energy*p['soft']
        ob.color=tuple(x*y for x,y in zip(colour,p['bounce']))
        if light=='night' and name in ('Key','Review • rim','Edge','Studio • low card R','Review • low fill'):
            # A pool of cool apron light from starboard. Both sides are tested.
            ob.energy={'Key':228.,'Review • rim':97.,'Edge':59.,'Studio • low card R':64.,'Review • low fill':50.}[name]
            ob.color=(.868,.898,.964) if name=='Key' else (.698,.747,.954)
    sky_data.energy=p['window'] if interior and not gaze else 0.
    sky_data.color=p['bounce']

horizon=None
fix("light in {'day', 'shade', 'rake','reverse'}","light in {'day','shade','rake','reverse',*presets}")
fix("'reverse':.225}[light]","'reverse':.225}.get(light,.225)")
fix('for item in jobs:split_job(item)',"""paired.update(sunPair='gold',bluePair='blue',nightPair='ramp25',passL='throughL',passR='throughR')
for item in jobs:split_job(item)""")
fix("    if quality == 'preview':","""    pose_lighting(key,interior,gaze)
    if key in matches:
        match=matches[key]
        eye.location=Vector(match['eye'])
        eye.rotation_euler=Matrix(match['basis']).transposed().to_euler()
        d.shift_x,d.shift_y=match['shift']
        if match['lens']:
            d.type='PERSP'
            d.lens=match['lens']
        else:
            d.type='ORTHO'
            d.ortho_scale=match['span']
        w,h=(z*2 for z in match['crop_xywh'][2:])
    if quality == 'preview':""")
fix('base_recipe=sha(base),','base_recipe=sha(base),depth_recipe=sha(lensfile),plate_registration=sha(proof),')
fix('return dict(frame=frame, light=light,','return dict(frame=frame, light=light, lamp_colour=list(sun_data.color),')
exec(compile(recipe,str(base),'exec'))
