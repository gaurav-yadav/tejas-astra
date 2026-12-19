"""Replay earlier cameras on the reopened study. Anchor to the fuselage or leave
the studio floor fixed. No new optical fit. Writes only to project scratch.
Blender -- tag 1920 10 runR runL hal nw pf v02 event p21 groundH groundR
"""
from pathlib import Path
import json, sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector
i=sys.argv.index('--')+4
jobs=sys.argv[i:]
sys.argv[i:]=['sideR:1']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import r,s,root,cam,sha
r.use_persistent_data=False
ev=Path('production/evidence')
base=ev/'mac-visual-r10/v10'
old=ev/'mac-visual-r09/height.json'
prior=json.loads(old.read_text())['cases']
ref={k:(v['photo'].split('/References/')[1],v['crop'],v['grid']) for k,v in prior.items()}
reg=json.loads((ev/'P5-r04/registration.json').read_text())['views']
for k,f in [('nw','NW_0384'),('pf','PF_0417')]:
    ref[k]=('Gear-17/'+f+'.jpg',reg[k]['source_crop'],reg[k]['crop'][2:])
for a in json.JSONDecoder().raw_decode((ev/'P5-r04/review.html').read_text().split('const data=')[1])[0]['photo']:
    if a['key'] in ['event','v02']:
        ref[a['key']]=(a['ref'].split('/References/')[1],
            [b*a['original'][0]/a['image'][2]for b in a['box']],a['box'][2:])
ref['p21']=('Finish-19e/MoD-LA5020.jpg',[1050,100,2200,2100],[1100,1050])
poses=json.loads((ev/'mac-visual-r08/near/registration.json').read_text())['coordinates']
reference_digests=json.loads((ev/'mac-visual-r09/pictures.json').read_text())['references']
def snap(key):
    k={'groundR':'runR','groundL':'runL','groundH':'hal'}.get(key,key)
    file=base/('day-runR@1.json' if k.startswith('run')else 'day-bank.json')
    shot=next(name for name in json.loads(file.read_text())['photos']if name.startswith(k+'@')or name==k+'-day.png')
    src=json.loads(file.read_text())['photos'][shot]
    assert sha(base/shot)==src['sha256']
    setup=src['recipe']
    f=setup['frame']
    s.frame_set(f);bpy.context.view_layer.update()
    c.light(False,False)
    s.camera=cam
    cam.data.type=setup['type']
    if cam.data.type=='ORTHO':cam.data.ortho_scale=setup['span']
    else:cam.data.lens=setup['lens_mm']
    cam.data.shift_x,cam.data.shift_y=setup['shift']
    cam.data.clip_start=setup['clip_start']
    cam.data.sensor_width=36
    old_z=-.086 if f==1 else -.03
    follow=not key.startswith('ground')
    z_shift=root.location.z-old_z if follow else 0.
    cam.matrix_world=Matrix.Translation((0,0,z_shift))@Matrix(setup['transform'])
    bpy.context.view_layer.update()
    photo,area,grid=ref[k]
    assert sha(Path('References')/photo)==reference_digests['../../../References/'+photo]
    r.resolution_x,r.resolution_y=setup['resolution']
    def project(p):
        p=world_to_camera_view(s,cam,root.matrix_world@Vector(p))
        return [round(p.x*grid[0],3),round((1-p.y)*grid[1],3)]
    relative=lambda ob:root.matrix_world.inverted()@s.objects[ob].matrix_world
    fin=s.objects['SM_TJ_Fin']
    pts=[relative(fin.name)@v.co for v in fin.data.vertices]
    crown_pts=[v for v in pts if v.z>=max(p.z for p in pts)-1e-4]
    crown=sum(crown_pts,Vector())/len(crown_pts)
    side='R' if k in ['runR','p21']else 'L'
    wheel=relative('CTRL_TJ_MainWheel_'+side).translation
    nose=relative('CTRL_TJ_FrontWheel_'+side).translation
    anchors=dict(crown=crown,foot=poses['foot'],rim=poses['rim'],main=wheel,
        contact=(wheel.x,wheel.y,-root.location.z),solid=poses['radome'],nose=nose,
        canopy=poses['canopy'],roundel=poses['round'+side])
    if f>300:
        for name in ['main','contact','nose']:anchors.pop(name)
    pixels={name:project(p)for name,p in anchors.items()}
    dest=c.out/f'{key}-{f:04}.png'
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    record=dict(lens=key,frame=f,source=c.info['sha256'],image=sha(dest),
        samples=s.cycles.samples,transform=[list(v)for v in cam.matrix_world],anchor='body' if follow else 'floor',
        root_z=root.location.z,z_shift=z_shift,type=setup['type'],span=setup['span'],lens_mm=setup['lens_mm'],
        shift=setup['shift'],size=[r.resolution_x,r.resolution_y],capture=sha(__file__),base=sha(c.__file__),
        origin=str(file),registration=sha(file),prior_view=shot,photo=photo,
        photo_digest=sha(Path('References')/photo),crop=area,grid=grid,points=pixels,
        landmarks={k:list(p)for k,p in anchors.items()})
    dest.with_suffix('.json').write_text(json.dumps(record,indent=1)+'\n')
    print('PHOTO',key,grid,record['points'])
for key in jobs:snap(key)
assert sha(c.source)==c.info['sha256']
