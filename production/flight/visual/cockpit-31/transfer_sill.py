"""Validate the V93 sill ends and extract its shared V92 UV sheets offline."""
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'cockpit-29')]
from sill_ends import NAME, SEAL, V92, check, verify

V93 = '1e1bc0a5880d66cd48444bf840cfe3c07412469267b93189e86c2033f2792f47'


def approved(base, record, prior):
    check(record['aircraft_sha256'] == V93 and
          record['v92'] == prior['aircraft_sha256'] == V92, 'revision')
    check(record['approval'] == prior['approval'] and record['v80'] == prior['v80'], 'lineage')
    check(record['packed_images'] == prior['packed_images'] == 118, 'image count')
    folder = base.ROOT/'production/evidence/cockpit-31'
    for label in ('sweep', 'motion'):
        path = folder/(label+'.json')
        check(base.digest(path) == record[label], label)
        obj = json.loads(path.read_text(encoding='utf8'))
        if label == 'sweep':
            check(obj['original'] == V92 and obj['study'] == V93 and
                  obj['sweep']['poses'] == 248 and obj['sweep']['overlaps'] == 0, label)
        else:
            check(obj['aircraft_sha256'] == V93 and obj['addedObjects'] == [NAME]
                  and obj['frames'] == 673, label)
    return V93


def check_trim(scene, record):
    verify(scene)
    obj = scene.objects[NAME]
    mesh = obj.data
    check(len(scene.objects) == record['objects'] == 776, 'V93 objects')
    check(obj.active_material.name == SEAL and len(mesh.uv_layers) == 0, 'fixed trim material')
    check(record['part'] == dict(name=obj.name, parent=obj.parent.name, vertices=len(mesh.vertices),
          faces=len(mesh.polygons), triangles=len(mesh.loop_triangles),
          material=obj.active_material.name, uv_layers=0), 'fixed trim inventory')
    print('Verified outside the UV inventory:', NAME, SEAL, '172 triangles, fixed, no UV layer')


if __name__ == '__main__':
    import transfer_deck
    transfer_deck.main(with_sills=True)
