"""Check the Studio seat on a reopened disposable copy without an exterior or GUI."""
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import base, bpy, expected, out, protect, sha
import seat_adapter
import tile_checks

flight=base/'production/flight'
sys.path[:0]=[str(flight/'studio'),str(flight/'live3d')]
import viewport

def pixels(image):
    w,h=image.size
    buf=np.empty(w*h*4,dtype=np.float32)
    image.pixels.foreach_get(buf)
    return buf.reshape(h,w,4)

def matrices(seat):
    bpy.context.view_layer.update()
    return {k:np.array(o.matrix_world) for k,(o,_) in seat.grips.items()}

def motion(seat):
    neutral=matrices(seat)
    poses={}
    for axis in ('pitch','roll','throttle'):
        active={'PowerGrip'} if axis=='throttle' else set(neutral)-{'PowerGrip'}
        endpoints=[]
        for n in ((.5,1.) if axis=='throttle' else (-1.,1.)):
            seat.rig.state[axis]=n
            assert seat.animate() and not seat.animate()
            current=matrices(seat)
            assert {k for k,m in current.items() if not np.allclose(m,neutral[k],atol=1e-6)}==active
            endpoints.append(current)
        assert all(not np.allclose(endpoints[0][k],endpoints[1][k]) for k in active)
        seat.rig.state[axis]=0.
        assert seat.animate()
        assert all(np.allclose(m,neutral[k],atol=1e-6) for k,m in matrices(seat).items())
        poses[axis]=sorted(active)
    return poses

def lamps(seat):
    lights=seat.indicators
    for i,key in enumerate(lights.keys):
        tmp=seat.folder/'power.tmp'
        tmp.write_text(json.dumps({key:1}))
        tmp.replace(lights.path)
        assert lights.tick(True)
        assert tuple(lights.lamps)==tuple(int(j==i) for j in range(5))
        for j,m in enumerate(lights.materials):
            assert np.allclose(m.diffuse_color[:3],lights.colors[j] if i==j else (.014,.022,.025))
    assert lights.tick(False) and not any(lights.lamps)
    return list(lights.keys)

def displays(seat):
    pictures=seat.faces+[seat.glass.image]
    assert len(pictures)==7
    assert all(obj.active_material.node_tree.nodes.active.image==pic
               for obj,pic in zip(seat.panes,seat.faces))
    path=seat.folder/'displays.rgba'
    tmp=seat.folder/'next.tmp'
    # Each replacement receives a fresh inode, including the truncated input.
    def deliver(raw):
        tmp.write_bytes(raw)
        tmp.replace(path)
        return seat.update_faces()
    assert not deliver(b'short')
    for pattern in (tile_checks.atlas(),tile_checks.atlas(1,only='status'),tile_checks.atlas(1)):
        assert deliver(pattern.tobytes()) and not seat.update_faces()
        tile_checks.validate(pattern,[pixels(p) for p in seat.faces],pixels(seat.glass.image))
        assert seat.glass.visible==int(np.count_nonzero(pattern[1024:,:,3]))
        assert not deliver(b'short')
        tile_checks.validate(pattern,[pixels(p) for p in seat.faces],pixels(seat.glass.image))
    seat.reader.active=False
    assert seat.update_faces() and not seat.glass.visible
    assert all(not np.any(pixels(p)[:,:,:3]) for p in pictures)
    return [list(pic.size) for pic in pictures]

def run():
    tag,=sys.argv[sys.argv.index('--')+1:]
    import re
    assert re.fullmatch('[A-Za-z0-9-]+',tag)
    study=out/(tag+'.blend')
    meta=json.loads((out/(tag+'.json')).read_text())
    assert study.resolve()==study and meta['source']==expected and sha(study)==meta['study']
    bpy.ops.wm.open_mainfile(filepath=str(study),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    assert Path(bpy.data.filepath).samefile(study) and sorted(scene.objects.keys())==meta['members']
    anchors=seat_adapter.check(scene)
    scene.frame_set(241)
    with tempfile.TemporaryDirectory(dir=out) as root:
        rig=SimpleNamespace(path=Path(root)/'state.json',scene=scene,state=dict(pitch=0.,roll=0.,throttle=0.))
        reader=SimpleNamespace(active=True)
        # The exterior needs fuselage geometry. Solid-mode keycaps replace the
        # saved pigments. Exclude both for this focused, background-only check.
        with patch.object(viewport,'Exterior',return_value=None),patch.object(viewport,'keycaps'):
            seat=viewport.Studio(rig,reader,[])
        data=dict(source=expected,study=meta['study'],blender=bpy.app.version_string,
                  frame=scene.frame_current,anchors=anchors,gripChanges=motion(seat),
                  lamps=lamps(seat),textures=displays(seat))
    protect()
    assert sha(study)==meta['study']
    (out/(tag+'-seat.json')).write_text(json.dumps(data,indent=2)+'\n')
    print('Seat passed',tag,anchors)


if __name__ == "__main__":
    run()
