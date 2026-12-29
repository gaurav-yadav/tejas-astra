"""Reopen a complete V82 scratch build and compare against the released V81.
Launch on a fresh scratch V80 copy, as required by the inherited safety checks.
"""
from pathlib import Path
from unittest.mock import patch
import json
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import geometry
from integrate import C09, TITLE, digest, require, scratch
import seat_contact as contact
import verify as c08
from verify import assemble, appearance_guard


def inventory(scene,names=geometry.NAMES,extra_prefixes=('tj_c09_',)):
    # Snapshot only ignores changed objects. Keep the existing controls and
    # surfaces covered, including the complete set of inherited image bytes.
    with patch.object(c08,'NAMES',set(names)):
        baseline,graphs = c08.snapshot(scene)
        triangles = c08.triangles(scene)
    inherited = {k:v for k,v in c08.packed().items() if not k.startswith(extra_prefixes)}
    require(all(v[1] for v in inherited.values()),'Missing inherited packed texture')
    baseline.update(images=len(inherited),packed=c08.md(inherited))
    return baseline,graphs,triangles


def surfaces(layout,finish=C09):
    mat = bpy.data.materials[finish.name]
    nodes = mat.node_tree.nodes
    files = {k+'.png':['sRGB' if k==finish.colour else 'Non-Color',[v]] for k,v in layout['files'].items()}
    require(set(layout['files'])=={finish.colour,finish.surface} and layout['size']==finish.size and
            {k:v for k,v in c08.packed().items() if k.startswith('tj_'+finish.label.lower()+'_')}==files,finish.label+' textures')
    images = [n.image for n in nodes if n.type=='TEX_IMAGE']
    require({img.name for img in images}==set(files) and len(images)==2 and
            nodes.active.image.name==finish.colour+'.png' and nodes['Seat atlas'].uv_map==finish.uv,'Texture binding')
    for img in images:
        require(tuple(img.size)==(finish.size,finish.size) and img.packed_file and
                img.filepath=='//Textures/'+img.name,'Packed path '+img.name)
    for source,channel,sink,target in [
            ('Seat atlas','UV','Yarn, moulding and metal','Vector'),
            ('Seat atlas','UV','Height / roughness / metal','Vector'),
            ('Yarn, moulding and metal','Color','Principled BSDF','Base Color'),
            ('Height / roughness / metal','Color','Finish channels','Color'),
            ('Finish channels','Green','Principled BSDF','Roughness'),
            ('Finish channels','Blue','Principled BSDF','Metallic'),
            ('Finish channels','Red','Grain and woven threads','Height'),
            ('Grain and woven threads','Normal','Principled BSDF','Normal')]:
        links = nodes[sink].inputs[target].links
        require(len(links)==1 and links[0].from_socket==nodes[source].outputs[channel],(source,target))
    return mat


def check_parts(scene,kit,layout,finish=C09):
    mat = surfaces(layout,finish)
    tiles = {(kind,mark):(x,y,w,h) for kind,mark,x,y,w,h in layout['tiles']}
    require(set(tiles)==kit.tiles() and len(tiles)==len(layout['tiles']),'Swatches differ')
    report = {}
    root = scene.objects['TJ • Root']
    for name,shape in kit.parts.items():
        obj = scene.objects[name]
        mesh = obj.data
        require(obj.parent==root and not obj.modifiers and not obj.animation_data and
                obj.active_material==mat and len(obj.material_slots)==1 and
                obj.material_slots[0].link=='DATA' and not any(f.material_index for f in mesh.polygons),
                'Binding mismatch '+name)
        require(len(mesh.uv_layers)==1 and mesh.uv_layers.active.name==finish.uv and
                mesh.uv_layers[finish.uv].active_render,'Missing UV '+name)
        xyz = np.array([root.matrix_world.inverted() @ obj.matrix_world @ v.co for v in mesh.vertices])*1000
        require(np.max(np.abs(xyz-np.array(shape.vertices)))<.001,'Positions '+name)
        require([tuple(f.vertices) for f in mesh.polygons]==shape.faces and
                [f.use_smooth for f in mesh.polygons]==shape.smooth,'Topology or smoothing '+name)
        expected = []
        for patch,loops in zip(shape.patches,shape.uvs,strict=True):
            x,y,w,h = tiles[patch]
            for u,v in loops:
                expected.append([(x+.5+u*(w-1))/finish.size,1-(y+.5+(1-v)*(h-1))/finish.size])
        uv = np.empty(2*len(mesh.loops),dtype='f')
        mesh.uv_layers.active.data.foreach_get('uv',uv)
        uv = uv.reshape(-1,2).astype('d')
        require(np.max(np.abs(uv-np.asarray(expected)))<1e-7 and 0<uv.min() and uv.max()<1,
                'Swatch lookup '+name)
        tris = list(mesh.loop_triangles)
        require(len(tris)==shape.triangles() and min(t.area for t in tris)>1e-14,'Degenerate triangle '+name)
        a,b,c = uv[np.array([tuple(t.loops) for t in tris])].transpose(1,0,2)
        signed = (b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0]
        require(np.min(np.abs(signed))>1e-14,'Collapsed UV '+name)
        conflicts = contact.self_crossings(obj,shape)
        require(not conflicts,(name,'Self intersections',conflicts[:2]))
        report[name] = dict(vertices=len(xyz),faces=len(mesh.polygons),triangles=len(tris),
                            solids=len(shape.solids),loops=len(uv),disjoint_triangle_crossings_within_shell=0,
                            motion='centre' if name in finish.moving else 'fixed')
    return report


def main():
    trial,layout_file,probe,report = map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and digest(scratch(bpy.data.filepath))==assemble.V80,'Use a V80 copy')
    require(not report.exists() and report.suffix=='.json' and report.parent.is_dir(),'Fresh JSON report')
    require(digest(geometry.INPUT)==geometry.V81,'V81 input changed')
    c08_record = json.loads((geometry.ROOT/'production/evidence/cockpit-08/manifest.json').read_text())
    require(c08_record['aircraft_sha256']==geometry.V81 and
            c08_record['studio']['input_sha256']==digest(probe),'Unexpected V81 baseline or Lua data')
    result = dict(aircraft_sha256=digest(trial),v81=geometry.V81,v80=assemble.V80,
                  phase7=c08_record['phase7'],approval=c08_record['approval'],blender=bpy.app.version_string)
    parent = c08.open_copy(geometry.INPUT)
    same,shaders,base = inventory(parent)
    kit = geometry.shapes(geometry.seed(parent))
    print('C09 parent',len(kit.parts),'replacements',flush=True)
    scene = c08.open_copy(trial)
    require(scene.get('C09 parent')==geometry.V81 and scene.get('C09 revision')=='V82' and
            scene.get('C08 revision')=='V81' and scene.get('C08 parent')==result['phase7'] and
            TITLE in bpy.data.texts,'Wrong release chain')
    after,graphs,current = inventory(scene)
    require(same==after, 'Unexpected scene change '+str([k for k in same if same[k]!=after[k]]))
    result['inherited'] = same
    result['shaders'] = appearance_guard.verify(shaders,graphs)
    result['triangles'] = dict(before=base,after=current)
    layout = json.loads(layout_file.read_text(encoding='utf8'))
    result['maps'] = layout['files']
    result['parts'] = check_parts(scene,kit,layout)
    result['connected_solids'] = contact.joins(kit)
    result['throttle'] = c08.sweep(scene)
    centre = result['centre'] = contact.centre_sweep(scene,15)
    require(centre['contacts']=={geometry.INSIDE+'Boot':centre['samples']},
            'Check centre grip contact '+str(centre['contacts']))
    for name,data in centre['contacts_per_part'].items():
        if name in (geometry.INSIDE+'CentreGrip',geometry.INSIDE+'BootBand'):
            hit = centre['boot_interface'][name]
            require(data=={geometry.INSIDE+'Boot':centre['samples']} and hit['boot_rings'][0]>=10
                    and hit['rest_triangle_z_mm'][1]<2245,('Gaiter collar',name,hit))
        else:
            require(not data,('Unexpected grip contact',name,data))
    print('C09 motion',centre['samples'],'centre poses,',result['throttle']['samples'],'throttle poses',flush=True)
    result['studio'] = c08.controls(scene,probe,report.parent)
    require(digest(trial)==result['aircraft_sha256'] and digest(geometry.INPUT)==geometry.V81 and
            digest(assemble.MASTER)==assemble.V80,'Source changed')
    with report.open('x',encoding='utf8') as stream:
        json.dump(result,stream,indent=2,sort_keys=True,allow_nan=False)
        stream.write('\n')
    print('C09 VERIFIED',trial.name,len(kit.parts),'meshes,',result['studio']['cases'],'R3 cases',flush=True)


if __name__=='__main__':
    main()
