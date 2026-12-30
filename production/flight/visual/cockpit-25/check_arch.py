"""Reopen V90 on an isolated process. Compare its saved bow, full interior and travel."""
from pathlib import Path
import json
import sys

import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import build_arch as build
import trim_audit as trim
from build_arch import spec,require,scratch,digest
from check_relief import earlier,c08,audit,assemble,appearance_guard,sightlines,support


def bindings(obj):
    build.signature(obj)
    bevel,normals=obj.modifiers
    return dict(data=obj.data.name,parent=obj.parent.name,
                slots=[(s.name,s.link) for s in obj.material_slots],
                bevel=[bevel.width,bevel.segments,bevel.angle_limit,bevel.harden_normals,
                       bevel.use_clamp_overlap,bevel.limit_method],
                normals=[normals.keep_sharp,normals.mode,normals.weight,normals.thresh])


def check_assembly(scene,parent):
    shape,split=spec.addition(build.points(scene))
    old,added=trim.separate(scene,shape,parent)
    results=trim.neighbors(scene,old,added)
    results['travel']=trim.travel(scene,added)
    mesh=scene.objects[spec.PART].data
    mesh.calc_loop_triangles()
    row=dict(motion='canopy',parent=spec.CANOPY,finishes=list(spec.FINISHES),
             vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),
             loops=len(mesh.loops),faces=len(mesh.polygons),shells=len(old)+len(added),
             lower_additions=split,upper_additions=len(shape.solids)-split,
             new_triangles_before_bevel=shape.triangles(),
             new_triangles_after_bevel=sum(len(tris) for _,tris in added.values()))
    return {spec.PART:row},results


def main():
    trial,trace,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    initial=scratch(bpy.data.filepath)
    require(bpy.app.background and '--disable-autoexec' in sys.argv and
            digest(initial)==assemble.V80 and trial.suffix=='.blend' and
            trial.stat().st_nlink==1 and out.parent.is_dir() and out.suffix=='.json' and
            not out.exists() and not out.is_symlink(),'isolated inputs and new report')
    prior=spec.source()
    require(digest(spec.SOURCE)==spec.V89 and digest(trace)==prior['studio']['input_sha256'],'inputs')
    parent=c08.open_copy(spec.SOURCE)
    inherited,_,before=audit.inventory(parent,(spec.PART,),())
    graphs=appearance_guard.fingerprint(parent,())
    original=trim.retain(parent)
    binding=bindings(parent.objects[spec.PART])
    base=sightlines.from_scene(parent)
    require(base==prior['sightlines']['after'],'V89 sightlines')
    curves=earlier.curves(parent,True)
    seat=support.observed(parent)
    trial_hash=digest(trial)
    scene=c08.open_copy(trial)
    require(build.TITLE in bpy.data.texts,'assembly notes')
    require(scene.get('C08 appearance')==spec.previous.APPROVED==prior['approval'],'front panel approval')
    result=dict(aircraft_sha256=trial_hash,v89=spec.V89,blender=bpy.app.version_string,
                **{key:prior[key] for key in ('v88','v87','v86','v85','v84','v83','v82','v81',
                                                'v80','phase7','approval','maps','curves','controls_uv')})
    for rev,labels in enumerate((('C08',),('C09',),('C10','C11'),('C12','C13'),('C14','C15'),
                                 ('C17','C18'),('C19','C20'),('C21','C22'),('C23','C24'),
                                 ('C25','C26')),start=81):
        ancestor='phase7' if rev==81 else f'v{rev-1}'
        for code in labels:
            require(scene.get(code+' revision')==f'V{rev}' and
                    scene.get(code+' parent')==result[ancestor],code)
    frozen,_,after=audit.inventory(scene,(spec.PART,),())
    require(frozen==inherited,('changed inheritance',[k for k in frozen if frozen[k]!=inherited[k]]))
    require(earlier.curves(scene,True)==curves and support.observed(scene)==seat,'seat change')
    require(len(c08.packed())==prior['packed_images']==inherited['images'],'packed images')
    require(bindings(scene.objects[spec.PART])==binding,'changed finish or modifier')
    result.update(inherited=frozen,shaders=appearance_guard.verify(graphs,appearance_guard.fingerprint(scene,())),
                  triangles=dict(before=before,after=after),packed_images=len(c08.packed()))
    result['parts'],result['canopy']=check_assembly(scene,original)
    delta=result['parts'][spec.PART]['new_triangles_after_bevel']
    require(after['scene_mesh_sum']-before['scene_mesh_sum']==delta and
            after['stations']-before['stations']==delta,'evaluated triangle count')
    current=sightlines.from_scene(scene)
    require(current==base,'changed display clearance')
    result['sightlines']=dict(prior['sightlines'],before=base,after=current)
    result['centre']=audit.contact.centre_sweep(scene,15)
    result['throttle']=c08.sweep(scene)
    result['studio']=c08.controls(scene,trace,out.parent)
    normal=json.loads(json.dumps(result,sort_keys=True,allow_nan=False))
    for key in ('centre','throttle','studio'):
        require(normal[key]==prior[key],('control regression',key))
    require(digest(spec.SOURCE)==spec.V89 and digest(initial)==digest(assemble.MASTER)==assemble.V80
            and digest(trial)==trial_hash,'source change')
    with out.open('x',encoding='utf8') as stream:
        json.dump(normal,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print('PASS V90 saved canopy, old fasteners, rigid travel, V89 artwork and controls')


if __name__=='__main__':
    main()
