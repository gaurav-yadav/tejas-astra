"""Offline flight display study. Change only the three existing screen shaders."""
from pathlib import Path
import hashlib
import json

import bpy

PARENT='ea18cd5216c0223290aadcfdec86e518d6ca5792ff090bfdc14dcaae5aac88fb'
SCOPE=('Three packed synthetic display sequences on the original surfaces. '
       'No drivers, live inputs or cockpit geometry edits.')
ROOT=Path.cwd()
ART=ROOT/'.research/mac-visual-r13/art'
IDS=('left','centre','right')
CLIP='Study 02 • Film'
WINDOW='Study 02 • Offset'
SCALE='Study 02 • Frame size'
UV='Study 02 • Screen UV'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def keyframes(tree,side,spec):
    nodes=tree.nodes
    link=tree.links.new
    old=nodes['Test preset']
    assert old.image.packed_file and not tree.animation_data
    em=nodes['Emission']
    assert em.inputs[0].links[0].from_node==old
    assert not old.inputs['Vector'].is_linked
    pic=ART/spec['file']
    assert digest(pic)==spec['sha256']
    image=bpy.data.images.load(str(pic),check_existing=False)
    image.name='TEST FLIGHT • '+side
    image.pack()
    image.filepath='//test-flight-'+side+'.png'
    assert image.colorspace_settings.name=='sRGB'
    assert list(image.size)==spec['extent']
    assert hashlib.sha256(image.packed_file.data).hexdigest()==spec['sha256']
    uv=nodes.new('ShaderNodeUVMap')
    uv.name=UV
    uv.uv_map='Face'
    uv.location=(-1320,340)
    small=nodes.new('ShaderNodeVectorMath')
    small.name=SCALE
    small.location=(-1110,350)
    small.operation='MULTIPLY'
    w,h=spec['extent']
    n=spec['tile']
    small.inputs[1].default_value=(n/w,n/h,1)
    offset=nodes.new('ShaderNodeVectorMath')
    offset.name=WINDOW
    offset.location=(-873,350)
    offset.operation='ADD'
    shift=offset.inputs[1]
    shift.default_value=(0,0,0)
    clip=nodes.new('ShaderNodeTexImage')
    clip.name=CLIP
    clip.label='TEST DATA • '+side.upper()
    clip.location=(-620,370)
    clip.image=image
    clip.interpolation='Linear'
    clip.extension='EXTEND'
    old.label='First study · level'
    old.location=(-638,-62)
    link(uv.outputs[0],small.inputs[0])
    link(small.outputs[0],offset.inputs[0])
    link(offset.outputs[0],clip.inputs['Vector'])
    link(clip.outputs['Color'],em.inputs[0])
    nodes.active=clip
    cols,rows=spec['grid']
    m=spec['margin']
    stride=n+2*m
    for f,index in spec['frames']:
        x,y=index%cols,index//cols
        assert 0<=x<cols and 0<=y<rows
        # The PNG's upper row corresponds to high V.
        shift.default_value=((x*stride+m)/w,((rows-1-y)*stride+m)/h,0)
        for i in (0,1):
            assert shift.keyframe_insert(data_path='default_value',frame=f,index=i)
    action=tree.animation_data.action
    action.name='AN_TJ_Study02_'+side
    bag=action.layers[0].strips[0].channelbag(tree.animation_data.action_slot)
    assert len(bag.fcurves)==2
    for curve in bag.fcurves:
        curve.extrapolation='CONSTANT'
        for point in curve.keyframe_points:
            point.interpolation='CONSTANT'
        curve.update()
    return dict(action=action.name,channel=shift.path_from_id('default_value'),image=image.name,
                original=old.image.name,keys=len(spec['frames']),resolution=[w,h],
                tiles=spec['count'],screen_pixels=n)


def apply():
    scene=bpy.context.scene
    info=json.loads((ART/'manifest.json').read_text())
    assert info['generator']==digest(ROOT/'production/flight/visual/r13/review/pack.py')
    assert info['renderer']==digest(ROOT/'production/flight/visual/r13/review/print.mjs')
    for file,sha in info['source'].items():
        assert digest(ROOT/'production/flight/cockpit/instruments'/file)==sha
    assert scene.frame_end==673 and len(info['samples'])==235
    results={}
    for side in IDS:
        screen=scene.objects['SM_TJ_In_Display_'+side]
        assert screen.data.uv_layers.active.name=='Face'
        mat=screen.material_slots[0].material
        assert mat.name=='M_TJ_Study_Display_'+side and mat.users==1
        results[side]=keyframes(mat.node_tree,side,info['displays'][side])
        screen['intent']='Packed illustrative readings on fixed glass. See MAC • Flight displays.'
    scene.camera['purpose']='Review eye. Scrub the timeline for synthetic readings. See MAC • Flight displays.'
    note=bpy.data.texts['MAC • Seated review']
    note.from_string(note.as_string().replace('F12 renders the parked eye test with static TEST DATA.',
       'F12 renders the current eye test with frame-specific TEST DATA. See MAC • Flight displays.'))
    guide=bpy.data.texts.new('MAC • Flight displays')
    guide.write("""SYNTHETIC FLIGHT DISPLAYS    /    SCREEN TEST 02
Use the seated camera and Material Preview or Rendered view. Move the timeline.
All graphics are fictional. There is no simulator input. The backdrop stays fixed.

1 parked · 217 climb · 251 mains begin travel · 265 nose begins travel
289 all in transit · 316 legs up · 373 bank · 397–403 cross north
421 descending · 491 nose leaving stow · 493 mains moving · 517 all in transit
542 nose down · 556 mains down · 589 rollout · 657 parked

Leg art follows the original support poses. It does not indicate locks or door status.
Other values are illustrative, with artwork sampled every three scene frames and
at additional pose boundaries. The simulation is separate from this Blender test.
File > External Data is unnecessary. Three original packed image sheets are
sampled by ordinary step keys on the display material nodes. No drivers or handlers.
The original fixed preset is retained as a disconnected node on each display.
For full-size smooth readings, failures and recovery see
production/flight/cockpit/instruments/index.html
For the exact original card artwork open the visual 12 file.
""")
    scene.frame_set(1)
    return dict(manifest=digest(ART/'manifest.json'),displays=results,
                method='Sampled test cards, with discrete leg boundary frames and constant offsets.')


def validate(old,new):
    result={}
    for k,v in old.items():
        if k in ('actions','packed'):
            assert v.keys()<=new[k].keys() and all(v[n]==new[k][n] for n in v)
            add=sorted(new[k].keys()-v.keys())
            stem='AN_TJ_Study02_' if k=='actions' else 'TEST FLIGHT • '
            assert add==sorted(stem+side for side in IDS)
            result[k]=dict(new=add,changed=[])
        else:
            assert v==new[k],k
            result[k]=dict(new=[],changed=[])
    return result
