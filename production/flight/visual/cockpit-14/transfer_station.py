"""Extract the ten source PNGs and 50-object inventory without opening the artist's scene."""
from pathlib import Path
import sys

import bpy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-11')]
import transfer_cabin as cabin
from lineage import inventories,require,station

SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V85.blend'


def main():
    require(bpy.app.background and {'--factory-startup','--disable-autoexec'}<=set(sys.argv)
            and not {'-y','--enable-autoexec'}.intersection(sys.argv)
            and not bpy.data.filepath,'Start in an empty background process')
    base,forms,geometry,rim=cabin.modules()
    require(station.forms is forms and station.geometry is geometry,'module paths')
    base.require=require
    base.OUTPUT=ROOT/'build/Tejas-Mk1-V85'
    records=[base.receipt(f'cockpit-{i:02d}') for i in (8,9,10,12,14)]
    for record in records:
        cabin.check_counts(record,forms.PREFIX)
    control,lower,interior=inventories(records,rim)
    now=records[-1]
    require(base.digest(ROOT/'Tejas-Mk1.blend')==now['v80'],'V80')
    require(base.digest(SOURCE)==now['aircraft_sha256'],SOURCE)
    result=bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
    require(result=={'FINISHED'} and Path(bpy.data.filepath)==SOURCE and not bpy.data.libraries,SOURCE)
    scene=bpy.context.scene
    for version,labels in enumerate((('C08',),('C09',),('C10','C11'),('C12','C13'),
                                     ('C14','C15')),start=81):
        parent=now['phase7'] if version==81 else now[f'v{version-1}']
        for label in labels:
            require(scene.get(label+' revision')==f'V{version}' and
                    scene.get(label+' parent')==parent,label)
    table=cabin.inventory(base,scene,forms,geometry,rim,control,lower,interior)
    files=cabin.extract(base,control,lower,interior)
    require(base.digest(SOURCE)==now['aircraft_sha256'],SOURCE)
    base.publish(table,files)


if __name__=='__main__':
    main()
