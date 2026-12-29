"""Reopen the full V84 and extract its ten packed art maps and 50-object inventory."""
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE),str(HERE.parent/'cockpit-11')]
import transfer_cabin as cabin
import controls


def require(ok,label):
    if not ok:
        raise ValueError(f'V84 transfer mismatch or unsafe path: {label}')


def main():
    require(bpy.app.background and {'--factory-startup','--disable-autoexec'} <= set(sys.argv)
            and not {'-y','--enable-autoexec'}.intersection(sys.argv)
            and not bpy.data.filepath,'Start in an empty background process')
    base,forms,geometry,rim = cabin.modules()
    base.require = require
    base.OUTPUT = ROOT/'build/Tejas-Mk1-V84'
    old,seat,interior,now = [base.receipt(f'cockpit-{i:02d}') for i in (8,9,10,12)]
    for record in (old,seat,interior,now):
        cabin.check_counts(record,forms.PREFIX)
        for key in ('v80','phase7','approval'):
            require(record[key]==now[key],key)
    require(base.digest(ROOT/'Tejas-Mk1.blend')==now['v80'],'V80')
    for number,record,digest in ((81,old,geometry.V81),(82,seat,cabin.V82),(83,interior,controls.V83)):
        require(record['aircraft_sha256']==now[f'v{number}']==digest,number)
    require(now['regions']['original']==old['maps'] and now['maps']['C08']['tj_c08_light']
            ==old['maps']['tj_c08_light'],'C08 source or light')
    require(now['maps']==dict(C08=now['maps']['C08'],**interior['maps']),'Unexpected textures')
    change = now['parts']
    require(set(change)==set(controls.NAMES),'Edited object list')
    stations = dict(old,parts=dict(old['parts']),maps=now['maps']['C08'])
    lower = dict(seat,parts=dict(seat['parts']))
    for key,record in change.items():
        if key in geometry.NAMES:
            require(record['atlas']=='C09' and key not in rim.upper.LAP,key)
            lower['parts'][key] = record
        else:
            name = key.removeprefix(forms.PREFIX)
            require(name in forms.NAMES and record['atlas']=='C08',key)
            stations['parts'][name] = record
    source = ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V84.blend'
    require(base.digest(source)==now['aircraft_sha256'],source)
    result = bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    require(result=={'FINISHED'} and Path(bpy.data.filepath)==source and not bpy.data.libraries,source)
    scene = bpy.context.scene
    for turn,rev,parent in (('C08','V81',now['phase7']),('C09','V82',now['v81']),
                            ('C10','V83',now['v82']),('C11','V83',now['v82']),
                            ('C12','V84',now['v83']),('C13','V84',now['v83'])):
        require(scene.get(turn+' revision')==rev and scene.get(turn+' parent')==parent,turn)
    table = cabin.inventory(base,scene,forms,geometry,rim,stations,lower,interior)
    files = cabin.extract(base,stations,lower,interior)
    require(base.digest(source)==now['aircraft_sha256'],source)
    base.publish(table,files)


if __name__=='__main__':
    main()
