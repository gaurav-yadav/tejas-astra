"""Offline V94 artwork extraction. Wing geometry and motion use a separate review."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = ROOT / 'production/art/Tejas-Mk1/Tejas-Mk1-V94.blend'
PARENT = SOURCE.with_name('Tejas-Mk1-V93.blend')
V94 = 'faf13d6bf7a7de24cdeecc5b33e1c77426d61d7ed859ba099365bc95900dfa30'
sys.path[:0] = [str(HERE.parent / name) for name in ('cockpit-31', 'cockpit-29')]
import transfer_sill as sill
from sill_ends import check


def approved(base, record, prior, wing):
    parent = sill.approved(base, record, prior)
    check(wing['v93'] == parent == base.digest(PARENT), 'V93 parent')
    expected = wing['aircraft_sha256']
    check(expected == V94 == base.digest(SOURCE), 'V94 source')
    return expected


def check_wings(scene):
    check(scene.get('W94 revision') == 'V94' and scene.get('W94 parent') == sill.V93, 'wing revision')
    for side in 'LR':
        ctrl = scene.objects['CTRL_TJ_Slats_'+side]
        check(ctrl.parent.parent == scene.objects['TJ • Root'] and
              ctrl.animation_data.action.name == 'AN_TJ_Slats_'+side, 'slat control')
        panels = {'SM_TJ_Slat'+k+'_'+side for k in ('Inner', 'Middle', 'Outer')}
        check(set(c.name for c in ctrl.children) == panels, 'moving slat set')
        check(all(len(c.data.uv_layers) == 8 and c.active_material.name == 'M_TJ_V1_SkinWingPrint'
                  for c in ctrl.children), 'slat materials')
        wing = scene.objects['SM_TJ_Wing_'+side]
        check(wing.material_slots.get('M_TJ_W94_Rub') is not None, 'fixed cove')
    print('Verified six slats, two controls and both fixed coves. The CSV covers cockpit UVs only.')


def check_trim(scene, record, images):
    # The V93 whole-scene count belongs to the parent only.
    check(sum(bool(image.packed_files) for image in images) == 118, 'packed images')
    sill.verify(scene)
    obj = scene.objects[sill.NAME]
    mesh = obj.data
    check(obj.active_material.name == sill.SEAL and len(mesh.uv_layers) == 0, 'fixed trim material')
    check(record['part'] == dict(name=obj.name, parent=obj.parent.name, vertices=len(mesh.vertices),
          faces=len(mesh.polygons), triangles=len(mesh.loop_triangles),
          material=obj.active_material.name, uv_layers=0), 'fixed trim inventory')


def main():
    # Adapt transfer_deck.main locally because it fixes the source and output to V92/V93.
    import bpy
    from transfer_deck import build, cabin, require, spec

    require(bpy.app.background and {'--factory-startup','--disable-autoexec'}<=set(sys.argv)
            and not {'-y','--enable-autoexec'}.intersection(sys.argv)
            and not bpy.data.filepath,'Start in an empty background process')
    base,forms,geometry,rim=cabin.modules()
    require(spec.prior.seat.station.forms is forms and spec.prior.seat.station.geometry is geometry,'module paths')
    base.require=require
    base.OUTPUT=ROOT/'build'/SOURCE.stem
    records=[base.receipt(f'cockpit-{n:02d}') for n in (8,9,10,12,14,17,19,21,23,25,27,29)]
    for record in records[:-3]+records[-2:]:
        cabin.check_counts(record,forms.PREFIX)
    control,lower,interior=spec.resolve(records,rim)
    now=records[-1]
    require(base.digest(ROOT/'Tejas-Mk1.blend')==now['v80'],'V80')
    record = base.receipt('cockpit-31')
    expected = approved(base, record, now, base.receipt('wing-94'))
    result=bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
    require(result=={'FINISHED'} and Path(bpy.data.filepath)==SOURCE and not bpy.data.libraries,SOURCE)
    scene=bpy.context.scene
    check_wings(scene)
    require(scene.get('C08 appearance')==spec.APPROVED==now['approval'],'front panel approval')
    for version,labels in enumerate((('C08',),('C09',),('C10','C11'),('C12','C13'),
                                     ('C14','C15'),('C17','C18'),('C19','C20'),('C21','C22'),('C23','C24'),
                                     ('C25','C26'),('C27','C28'),('C29','C30')),start=81):
        parent=now['phase7'] if version==81 else now[f'v{version-1}']
        for label in labels:
            require(scene.get(label+' revision')==f'V{version}' and
                    scene.get(label+' parent')==parent,label)
    for key in spec.prior.seat.PIPING:
        data=scene.objects[key].data
        require(len(data.splines)==1 and len(data.splines[0].points)==3 and
                abs(data.splines[0].points[1].radius-spec.prior.seat.TAPER)<1.e-6,key)
    arch=scene.objects[spec.prior.prior.PART]
    build.signature(arch)
    mesh=arch.data
    mesh.calc_loop_triangles()
    part=records[-3]['parts'][spec.prior.prior.PART]
    require((len(mesh.vertices),len(mesh.polygons),len(mesh.loop_triangles),len(mesh.loops))
            ==tuple(part[k] for k in ('vertices','faces','triangles','loops')),'saved arch')
    evaluated=arch.evaluated_get(bpy.context.evaluated_depsgraph_get())
    evaluated.data.calc_loop_triangles()
    require(len(evaluated.data.loop_triangles)==records[-3]['triangles']['after']['stations'],
            'canopy bevel and normals')
    print('Verified separate canopy',spec.prior.prior.PART,spec.prior.prior.CANOPY,flush=True)
    check_trim(scene, record, bpy.data.images)
    table=cabin.inventory(base,scene,forms,geometry,rim,control,lower,interior)
    files=cabin.extract(base,control,lower,interior)
    require(base.digest(SOURCE)==expected,SOURCE)
    base.publish(table,files)


if __name__=='__main__':
    main()
