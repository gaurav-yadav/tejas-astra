"""Repeat the V85 visual input and motion checks on the isolated pilot copy."""
from pathlib import Path
import sys
import json

import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-14')]
import selection as sel
from selection import require,digest
from verify_station import assemble,c08,clearances,audit,scratch,sightlines


def normal(obj):
    return json.loads(json.dumps(obj,allow_nan=False))


def main():
    directory,trace,output=sys.argv[sys.argv.index('--')+1:]
    require(bpy.app.background and digest(scratch(bpy.data.filepath))==assemble.V80,
            'launch with a disposable V80 copy')
    directory=sel.destination(directory)
    trace=scratch(trace)
    output=scratch(output)
    require(output.suffix=='.json' and output.parent.is_dir() and not output.exists()
            and not output.is_symlink(),'fresh report required')
    history=sel.record(sel.EVIDENCE/'cockpit-14/manifest.json')
    pilot=sel.record(directory/'isolation.json')
    path=directory/'Tejas-Pilot-V85.blend'
    require(digest(path)==pilot['study'] and digest(sel.SOURCE)==pilot['source']==sel.V85,
            'isolated aircraft')
    require(digest(trace)==history['studio']['input_sha256'],'local trace')
    scene=c08.open_copy(path)
    require(sorted(scene.objects.keys())==pilot['members']==sel.roster(),'pilot objects')
    checks=dict(aircraft=sel.V85,study=pilot['study'],bindings=c08.seat_adapter.check(scene))
    checks['throttle']=c08.sweep(scene)
    checks['centre']=audit.contact.centre_sweep(scene,15)
    checks['canopy']=clearances.canopy(scene,history['parts'])
    print('Pilot motion samples',*[checks[k]['samples'] for k in ('throttle','centre','canopy')],flush=True)
    checks['sightlines']=sightlines.from_scene(scene)
    checks['studio']=c08.controls(scene,trace,output.parent)
    checks=normal(checks)
    sel.check_replay(history,checks,pilot['members'])
    require(checks['bindings']==pilot['bindings'] and checks['canopy']==history['canopy'],
            'window or canopy mismatch')
    require(checks['sightlines']==dict(rockers=history['sightlines']['after'],
            shelf=history['sightlines']['shelf']['after']),'sightlines')
    checks['same_framing_counts']=checks['studio']['framing']==history['studio']['framing']
    require(digest(sel.SOURCE)==sel.V85 and digest(path)==pilot['study'] and
            digest(assemble.MASTER)==assemble.V80,'saved input changed')
    with output.open('x',encoding='utf8') as stream:
        json.dump(checks,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write('\n')
    print('PASS pilot',checks['studio']['cases'],'poses and',
          len(checks['studio']['buffers']),'buffers, same sampled camera counts',
          checks['same_framing_counts'])


if __name__=='__main__':
    main()
