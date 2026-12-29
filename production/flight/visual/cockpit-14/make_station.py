"""Install the pilot station in a disposable V84 copy. Never save in place."""
from pathlib import Path
import json
import sys
import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import station
import revise
from revise import forms,digest,require,scratch,C09

TITLE='V85 • Cockpit controls and fabric'
TILES08='fabc2353e91d3b1baa164eac1f7f89e9cfc80522f92305a9ef4b7998683882bc'
TILES={'C08':TILES08,'C09':revise.TILES09}
AREAS={'C08':('toe:L','toe:R','heel:L','heel:R','filters',
              'crossPlate','dialLower','dialUpper','enamel','pair','sleeve'),
       'C09':('pan','bolster:L','bolster:R')}


def layouts(folder,parent):
    raw=json.loads(scratch(folder/'layout.json').read_text(encoding='utf-8'))
    require(sorted(raw)==['C08','C09'],'Expected both updated sheets')
    for group,data in raw.items():
        require(data['size']==2048 and data['pad']==(9 if group=='C08' else 10) and
                tuple(data['changed'])==AREAS[group] and data['mix']==1. and
                data['original']==parent['maps'][group] and
                data['original'].keys()==data['files'].keys(),group+' source maps')
        require(data['added']==(list(AREAS['C08'][5:]) if group=='C08' else []),'New swatches')
        revise.tiles(data['tiles'],TILES[group])
    require(raw['C08']['files']['tj_c08_light']==raw['C08']['original']['tj_c08_light'],'Light map')
    return raw


def parent_record():
    data=json.loads((station.PARENT/'manifest.json').read_text(encoding='utf-8'))
    require(digest(station.SOURCE)==station.V84==data['aircraft_sha256'],'Check V84')
    return data


def main():
    source=scratch(bpy.data.filepath)
    folder,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and source.stat().st_nlink==1 and
            digest(source)==station.V84 and source!=station.SOURCE,'Isolated V84 input only')
    require(out.parent.is_dir() and out.suffix=='.blend' and not out.exists(),'Fresh output only')
    scene=bpy.context.scene
    require(scene.get('C13 revision')=='V84' and TITLE not in bpy.data.texts,'Unexpected source')
    maps=layouts(folder,parent_record())
    kit,lower=station.build()
    for group,parts in (('C08',kit),('C09',lower)):
        data=maps[group]
        table=revise.tiles(data['tiles'],TILES[group])
        require(parts.tiles()<=table.keys(),'Unmapped swatches')
        revise.pack(folder,data)
        for key,shape in parts.parts.items():
            control=group=='C08'
            obj=scene.objects[forms.PREFIX+key if control else key]
            mesh_name=obj.data.name
            mat=obj.active_material
            require(mat.name==(revise.build.MATERIAL if control else C09.name),key)
            if control:
                revise.build.install(obj,shape,mat,table,data['size'])
                obj.data.polygons.foreach_set('use_smooth',shape.smooth)
                obj.data.update()
            else:
                revise.integrate.fit(obj,shape,mat,table,C09.size)
            obj.data.name=mesh_name
    for label in ('C14','C15'):
        scene[label+' revision']='V85'
        scene[label+' parent']=station.V84
    bpy.data.texts.new(TITLE).write(
        'TEJAS MK1    /    V85    /    COCKPIT ART\n\n'
        'The full V84 aircraft carries a revised pilot station. Start at frame 1.\n'
        'The pedal faces, side panels and small details are fixed artwork.\n'
        'The Mac preview moves the existing grip groups. No new simulator bindings.\n'
        'Control shapes, counts, spacing, indices, colours and wear are visual estimates.\n'
        'See production/evidence/cockpit-14/README.md for the matched comparisons.\n')
    bpy.context.view_layer.update()
    revise.seat_adapter.check(scene)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(out),copy=True,compress=True,
            relative_remap=False)=={'FINISHED'},'Save failed')
    require(digest(source)==station.V84 and digest(station.SOURCE)==station.V84,'Source changed')
    print('V85 saved',out.name,out.stat().st_size,digest(out))


if __name__=='__main__':
    main()
