"""Read-only art extraction from the published V92. No live scene or simulator access."""
from pathlib import Path
import sys

import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import deck_fit as spec
from deck_fit import ROOT,require
import transfer_cabin as cabin
import build_arch as build

SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V92.blend'


def main(*, with_sills=False):
    """Read the same 50 UV surfaces in V92 or its fixed-trim successor."""
    require(bpy.app.background and {'--factory-startup','--disable-autoexec'}<=set(sys.argv)
            and not {'-y','--enable-autoexec'}.intersection(sys.argv)
            and not bpy.data.filepath,'Start in an empty background process')
    base,forms,geometry,rim=cabin.modules()
    require(spec.prior.seat.station.forms is forms and spec.prior.seat.station.geometry is geometry,'module paths')
    base.require=require
    aircraft=SOURCE.with_name('Tejas-Mk1-V93.blend') if with_sills else SOURCE
    base.OUTPUT=ROOT/'build'/aircraft.stem
    records=[base.receipt(f'cockpit-{n:02d}') for n in (8,9,10,12,14,17,19,21,23,25,27,29)]
    for record in records[:-3]+records[-2:]:
        cabin.check_counts(record,forms.PREFIX)
    control,lower,interior=spec.resolve(records,rim)
    now=records[-1]
    require(base.digest(ROOT/'Tejas-Mk1.blend')==now['v80'],'V80')
    expected=now['aircraft_sha256']
    if with_sills:
        from transfer_sill import approved, check_trim
        record=base.receipt('cockpit-31')
        expected=approved(base, record, now)
    require(base.digest(aircraft)==expected,aircraft)
    result=bpy.ops.wm.open_mainfile(filepath=str(aircraft),load_ui=False,use_scripts=False)
    require(result=={'FINISHED'} and Path(bpy.data.filepath)==aircraft and not bpy.data.libraries,aircraft)
    scene=bpy.context.scene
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
    if with_sills:
        check_trim(scene, record)
    table=cabin.inventory(base,scene,forms,geometry,rim,control,lower,interior)
    files=cabin.extract(base,control,lower,interior)
    require(base.digest(aircraft)==expected,aircraft)
    base.publish(table,files)


if __name__=='__main__':
    main()
