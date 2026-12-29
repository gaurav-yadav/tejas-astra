"""Compare a verified V85 whole aircraft and its pilot copy from the same eye."""
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-09'),str(HERE.parent/'cockpit-08')]
import selection as spec
from selection import require,digest
import study

DAY=('pilot','snap','lap','left','right','instruments','limitDown',
     'portIdle','portFull','starboardBank','lookOverL','lookOverR','openPort','openRight')
JOBS=tuple(name+'.day' for name in DAY)+('lap.night','starboardBank.night')
RAISED={'openPort':'portIdle','openRight':'starboardBank'}


def backdrop(scene):
    """C08 hides its sweep for all interior shots. Supply empty placeholders
    for its retained references in the pilot process, with no geometry or light."""
    import bpy
    path=bpy.data.collections['01  •  Tejas Mk1']
    require('10  |  Tank pair' not in bpy.data.collections and 'Studio • matte sweep'
            not in scene.objects,'untrimmed pilot')
    path.children.link(bpy.data.collections.new('10  |  Tank pair'))
    sweep=bpy.data.objects.new('Studio • matte sweep',None)
    scene.collection.objects.link(sweep)
    bpy.context.view_layer.update()


def main():
    import bpy
    import render
    args=sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args=args[:-2]
    jobs=args[3:]
    require(bpy.app.background and jobs and set(jobs)<=set(JOBS),'specify seated views')
    scene=bpy.context.scene
    source=Path(bpy.data.filepath)
    aircraft=digest(source)
    require(source.is_relative_to(spec.ROOT/'.research'),'use a local copy')
    if aircraft==spec.V85:
        require(len(scene.objects)==775,'full aircraft')
    else:
        pilot=spec.record(source.parent/'isolation.json')
        require(aircraft==pilot['study'] and pilot['source']==spec.V85 and
                sorted(scene.objects.keys())==spec.roster(),'isolated source')
        backdrop(scene)
    study.setup(render)
    camera=render.camera
    def frame(view):
        if view in RAISED:
            scene.frame_set(73)
        return camera(RAISED.get(view,view))
    render.camera=frame
    render.JOBS=study.JOBS=JOBS
    study.capture(render)
    for job in jobs:
        path=Path(args[0])/(job+'.json')
        rec=spec.record(path)
        rec.update(pilot_views=digest(Path(__file__).resolve()))
        path.write_text(json.dumps(rec,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
