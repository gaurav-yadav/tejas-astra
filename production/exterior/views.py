"""Extra cameras and paired captures. Never save this temporary review scene.
Run as a Blender script with -- quality outputFolder shot:frames ... .
The old source may write only new comparisons in a new review or trial folder.
"""
from pathlib import Path
import sys,runpy,json,hashlib
project=Path.cwd()
args_ext=sys.argv[sys.argv.index('--')+1:]
grade,relative,*sequence=args_ext
dest_ext=(project/relative).resolve()
assert dest_ext.is_relative_to(project) and (dest_ext.is_relative_to(project/'.research/exterior-17/trial') or dest_ext.is_relative_to(project/'production/evidence'))
assert dest_ext.name not in ('P5-r01','P5-r02','P4-r10')
# Reuse the exact P5 studio, pose setup, lens, fixed fit and colour transforms.
sys.argv=sys.argv[:sys.argv.index('--')+1]+[grade]
exec(compile((project/'production/assembly/views.py').read_text(),'assembly/views.py','exec'),globals())
out=dest_ext
assert out.is_dir()
reg=runpy.run_path(str(project/'production/exterior/registration.py'))
oldcompose=compose;oldrelight=relight
offsets={}
for i in reg['picks']:offsets[i]=reg['fit'](i)
preset={
    'sideX':((.004,-1,.024),(.188,0,2.18),14.88,2016,742),
    'portX':((.004,1,.024),(.188,0,2.18),14.88,2016,742),
    'chase':((-1,-.24,.219),(-1.202,0,1.974),10.89,1904,978),
    'straight':((-1,-.024,.030),(-5.856,0,2.12),2.412,1296,882),
    'taxi':((1,-.365,.10),(.20,0,1.771),10.42,1880,958),
    'qR':((.646,-1,.286),(-.066,0,1.867),14.887,2000,1046),
    'qL':((.646,1,.286),(-.066,0,1.867),14.887,2000,1046),
    'bottomQ':((.57,-.45,-.78),(-.27,0,1.724),15.66,1920,1240),
    'bankQ':((-.138,-.525,.885),(.058,0,1.742),15.447,1920,1190),
    'lipRight':((1,-.295,-.062),(1.84,-.75,1.83),2.02,1248,846),
    'lipLeft':((1,.295,-.062),(1.84,.75,1.83),2.02,1248,846),
    'noseEnd':((.395,-1,.084),(5.413,-.122,2.173),3.67,1424,876),
    'finEnd':((-.726,-1,.134),(-5.603,0,3.873),2.381,1248,827),
    'aftLow':((-.59,-1,.016),(-4.737,0,2.126),4.7,1448,900),
    'highSeat':((-.027,.474,1),(2.97,.048,2.414),2.71,1256,934),
    'deck':((.61,-.72,.824),(2.968,.022,2.394),2.813,1320,954),
    'canopyAft':((-.5,.9,.43),(3.14,-.15,2.619),4.1,1424,822),
    'tankClose':((.543,-1,-.296),(-.79,-1.79,1.342),6.74,1656,772),
    'tread':((-.931,.629,.039),(-1.484,1.005,.884),2.754,1186,844),
    'treadR':((-.931,-.629,.039),(-1.484,-1.005,.884),2.754,1186,844),
    'smallQ':((.746,-1,.359),(-.10,0,1.91),14.81,720,366),
    'contactX':((.12,-1,.054),(.52,0,1.477),7.816,1680,686),
    'rimCheck':((-1,.759,.188),(-5.562,.14,2.295),3.82,1536,912),
    'halfR':((.554,-1,.181),(1.775,-.68,2.188),3.677,1436,882),
    'halfL':((.554,1,.181),(1.775,.68,2.188),3.677,1436,882),
    'highCross':((-.703,-1,.284),(-.07,0,1.912),14.548,1920,1000),
    'edgeX':((-.407,-1,.144),(-3.109,-2.85,2.065),4.932,1200,762)
}
def strip(k):
    while k.startswith(('old_','opt_','new_','flat_','line_','day_','lit_')):k=k.split('_',1)[1]
    return k
def compose(k):
    name=strip(k)
    cd.type='ORTHO'
    if name in ('parked','parkedL','contactX','qR','qL','taxi') and sc.frame_current<=240:
        floor.hide_render=False
    if name in offsets:
        info=offsets[name]
        x0,y0,x1,y1=info['crop']
        aim(info['right'],info['up'],info['target'],info['span'])
        return (x1-x0)*2,(y1-y0)*2
    if name in preset:
        vec,target,width,w,h=preset[name]
        look(vec,target,width)
        return w,h
    return oldcompose(name)
def relight(k):
    keyname=strip(k)
    oldrelight(keyname if keyname not in ('qR','qL','taxi','contactX','highCross')else 'parked')
    # This also prevents the optional component from changing a base camera fit.
    if '10  |  Tank pair' in bpy.data.collections:
        lc=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
        lc.exclude=('opt_' not in k)
        bpy.context.view_layer.update()
    if keyname in offsets or keyname in ('chase','straight','highCross','bankQ','bottomQ','smallQ','rimCheck','edgeX','aftLow','noseEnd','finEnd','lipLeft','lipRight','tankClose'):
        oldrelight('skyGlass')
        grad.elements[0].color=(.417,.612,.83,1)
        grad.elements[1].color=(.094,.185,.294,1)
        bg.inputs[1].default_value=.64
        sc.objects['Key'].data.energy=980
        sc.objects['Fill'].data.energy=569
        sc.objects['Review • rim'].data.energy=311
    if keyname in ('chase','straight','aftLow','rimCheck','v09','v10','event','highCross') or k.startswith('lit_'):
        # A high rear card permits reading inside the exit. The saved aircraft
        # carries no added glow, light object or modified studio.
        a=sc.objects['Edge']
        pt=V((-5.25,0,2.17))
        a.location=(-10.81,3.879,5.67)
        a.rotation_euler=(pt-a.location).to_track_quat('-Z','Y').to_euler()
        a.data.energy=984
    if 'flat_' in k:
        for o in sc.objects:
            if o.type in ('MESH','CURVE')and o.name.startswith('SM_TJ_') and not o.hide_render:
                for idx,m in enumerate(o.data.materials):
                    if m and m.name not in ('M_TJ_Optical','M_TJ_Depth','M_TJ_Opening','M_TJ_EndShadow'):o.data.materials[idx]=bpy.data.materials['M_TJ_Satin']
# Same neutral background, light transforms, root matrix and projection for every pair.
lightposes={o.name:o.matrix_world.copy()for o in sc.objects if o.type=='LIGHT'}
for spec in sequence:
    key,frames=spec.split(':')
    assert not (revision=='P5-r02' and not key.startswith('old_'))
    for f in [int(v)for v in frames.split(',')]:
        for n,m in lightposes.items():sc.objects[n].matrix_world=m
        shoot(f,key)
assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
