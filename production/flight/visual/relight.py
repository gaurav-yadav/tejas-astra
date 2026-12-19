"""Additional material checks for visual 05 onward. Same arguments as photograph.
The rake light here is a separate paired low sun for local texture inspection.
Warm and dusk sets live in the later lighting study. Never saved into the .blend.
"""
import bpy
from pathlib import Path
assert bpy.app.background
base=Path(__file__).with_name('photograph.py')
close=base.with_name('closeup.py')
# Reuse the fixed lens tables and save both parent script digests.
lens=close.read_text()
exec(compile(lens[:lens.index('# Keep the original capture')],str(close),'exec'))
def depth_lenses(inside,outside,open_views):
    additional_lenses(inside,outside,open_views)
    inside.update({
        'seatFront':((3.31,-.062,2.678),(2.895,.019,2.446),65,1744,1456),
        'seatHigh':((3.28,.053,2.928),(2.932,.014,2.38),53,1656,1456),
        'lapClose':((3.204,-.009,2.572),(3.049,.01,2.262),67,1656,1168),
        'clasp':((3.21,.171,2.433),(3.068,.025,2.272),63,1536,1032),
        'upperWeb':((3.097,-.053,2.655),(2.86,.094,2.569),43,1456,1192),
        'lowerWeb':((3.115,.072,2.625),(2.918,-.045,2.468),56,1588,1136),
        'heel':((3.074,.108,2.372),(3.269,.002,2.223),41,1496,978),
        'headPad':((3.018,.224,2.775),(2.736,.031,2.681),43,1472,1160),
        'straps':((3.181,.075,2.592),(2.880,.003,2.444),65,1704,1120),
        'consoleEdge':((2.912,.062,2.505),(3.006,.269,2.276),60,1544,916),
        'gripHeel':((3.083,-.083,2.384),(3.294,0,2.22),42,1512,1000)})
    open_views.update(['seatHigh','seatFront','headPad','straps','lapClose','upperWeb','lowerWeb','clasp'])
    for side,sg in [('L',1),('R',-1)]:
        outside.update({
          'tile'+side:((.22,sg,.089),(3.503,sg*.535,1.993),1.529,1480,979),
          'join'+side:((.38,sg,.225),(1.152,sg*1.07,1.95),2.801,1644,1040),
          'delta'+side:((-.286,sg*.628,.84),(-2.859,sg*2.368,2.037),4.729,1680,1044),
          'hatch'+side:((-.18,sg*.181,.989),(-2.383,sg*2.42,2.079),2.227,1640,940),
          'root'+side:((-.52,sg,1.05),(-.193,sg*.917,2.187),3.832,1696,984),
          'rimLight'+side:((.473,sg,.025),(-1.55,sg*1.281,.444),.957,1420,1120),
          'tread'+side:((.968,sg*.47,.15),(-1.512,sg*1.314,.443),.958,1484,1176),
          'cover'+side:((.89,sg*.24,-.45),(-1.032,sg*.748,1.075),1.533,1432,1260),
          'rudder'+side:((.035,sg,.026),(-5.116,sg*.096,3.373),2.174,1544,984),
          'engine'+side:((-.554,sg,.211),(-5.569,sg*.427,2.112),3.256,1632,972),
          'gearBack'+side:((-.66,sg*.916,-.362),(-1.236,sg*.907,1.118),2.756,1600,996),
          'toe'+side:((.586,sg,.175),(2.717,sg*.12,.434),.974,1448,1036),
          'insideBay'+side:((-.343,sg*.159,-.97),(-1.555,sg*.531,1.452),2.851,1560,1064)})
    outside.update({
        'deck':((-.362,.069,.932),(-.979,.029,2.429),5.353,1712,1016),
        'dorsal':((-.603,-.135,.797),(-2.973,.01,2.309),5.908,1708,1008),
        'cabinRim':((.716,.663,.32),(2.791,.175,2.675),1.087,1616,952)})
    open_views.add('cabinRim')

def paired_sun(key,interior):
    assert not interior
    direction=-1 if light=='reverse' else 1
    sg=-1 if key.endswith('R') else 1
    if key.startswith(('cover','plate','noseCover','insideBay')):
        incident=(.282,direction*.943,-.272)
    elif key.startswith(('rimLight','main','toe','noseL','nose','engine')):
        incident=(direction,.273*sg,.087)
    elif key.startswith(('tread','tyres')):
        incident=(.323,direction,.18)
    elif key.startswith(('hatch','delta','top','deck','root','dorsal','spine','edge')):
        incident=(direction,.324*sg,.246)
    elif key.startswith(('keel','belly')):
        incident=(direction,.419*sg,-.293)
    else:
        incident=(direction,.334*sg,.14)
    sun.rotation_euler=(-Vector(incident)).to_track_quat('-Z','Y').to_euler()
    sun_data.energy=4.6
    sun_data.color=(1.,.961,.887)
    sun_data.angle=radians(5)
    for name,(power,color) in lights.items():
        o=s.objects[name].data
        o.energy=power*.105;o.color=color
    studio.node_tree.nodes['Background'].inputs[1].default_value=.377
    grad=studio.node_tree.nodes["Studio falloff"].color_ramp
    grad.elements[0].color,grad.elements[1].color=((.39,.51,.69,1),(.128,.196,.267,1))

recipe=base.read_text()
def fix(old,new):
    global recipe
    assert recipe.count(old)==1,old
    recipe=recipe.replace(old,new)
fix("light in {'day', 'shade', 'rake'}","light in {'day', 'shade', 'rake','reverse'}")
fix("for item in jobs:split_job(item)","depth_lenses(inside,outside,open_views)\npaired.update(tankAftL='aftTankL',tankAftR='aftTankR')\nfor item in jobs:split_job(item)")
fix("'rake':.225","'rake':.225,'reverse':.225")
fix("    if quality == 'preview':","""    if light in {'rake','reverse'}:
        sweep.hide_render=True
        paired_sun(key,interior)
    if key.startswith(('insideBay','cover','gearBack','keel')):sweep.hide_render=True
    if key in ('heel','gripHeel'):
        window.location=(3.124,.012,2.443)
        window.rotation_euler=(Vector((3.291,.004,2.223))-window.location).to_track_quat('-Z','Y').to_euler()
        sky_data.size,sky_data.size_y=.121,.081
        sky_data.energy=.412 if light=='day' else .123
    elif interior:
        window.location=(3.062,.274,2.736)
        window.rotation_euler=(Vector((3.291,-.024,2.31))-window.location).to_track_quat('-Z','Y').to_euler()
        sky_data.size,sky_data.size_y=.485,.115
    if quality == 'preview':""")
fix('return dict(frame=frame, light=light,','return dict(frame=frame, light=light, light_position=list(window.location) if interior else None,window_size=[sky_data.size,sky_data.size_y] if interior else None,')
fix('script=sha(Path(__file__)),quality=quality','script=sha(Path(__file__)),base_recipe=sha(base),more_lenses=sha(close),quality=quality')
exec(compile(recipe,str(base),'exec'))
