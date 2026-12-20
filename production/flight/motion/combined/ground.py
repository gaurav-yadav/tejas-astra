"""Pair 15 close floor checks with the corresponding five film frames.
Only compressed lossless review stills and their registrations are retained.
"""
from pathlib import Path
from PIL import Image
import json,hashlib
base=Path('production/evidence')
out=base/'mac-combined-21'
raw=Path('.research/mac-visual-r21/shots')
here=Path(__file__).parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_text())
frames=[577,589,601,657,673]
dest=out/'ground'
dest.mkdir(exist_ok=True)
source=sha(base/'mac-visual-r21/Tejas-Mk1-visual-r21.blend')
assert source==read(base/'mac-visual-r21/study.json')['sha256']
checks={'ground':sha(here/'contact.py'),'master':sha(here/'shoot.py'),'package':sha(Path(__file__)),
        'capture':sha(here.parent/'capture.py'),'stage':sha(here.parents[1]/'visual/r14/review/track.py')}
data={'source':source,'checks':checks,'frames':frames,'views':{}}
worst=[0.,0.]
for f in frames:
    saved=raw/'whole'/f'settle-{f:04}.png'
    wide=read(saved.with_suffix('.json'))
    assert wide['wrapper']==checks['master'] and wide['floor']==0 and wide['lens']=='settle'
    for view in 'WLXR':
        path=saved if view=='W'else raw/'feet'/f'{view}-{f:04}.png'
        d=read(path.with_suffix('.json'))
        assert d['source']==source and d['frame']==f and d['image']==sha(path)
        assert d['capture']==checks['capture'] and d['stage']==checks['stage']
        assert not d['tanks'] and d['light']==wide['light']=='day'
        assert (d['travel'],d['root_height'])==(wide['travel'],wide['root_height'])
        if view!='W':
            assert d['master']==wide['image'] and d['check']==checks['ground'] and d['lens']==view
            for marker in d['feet'].values():
                worst[0]=max(worst[0],abs(marker['low']))
                worst[1]=max(worst[1],abs(marker['floor'][1]-marker['tread'][1]))
        target=dest/f'{view}-{f}.webp'
        with Image.open(path) as im:
            assert im.size==tuple(d['size']) and im.mode=='RGB'
            im.save(target,lossless=True,method=4)
            with Image.open(target) as image:
                assert image.convert('RGB').tobytes()==im.tobytes()
        d.update(webp=sha(target))
        data['views'][target.stem]=d
data['max_floor_separation_model_units'],data['max_projected_difference_px']=worst
assert len(data['views'])==20 and worst[0]<.0006 and worst[1]<.3
text=json.dumps(data,ensure_ascii=False,separators=(',',':'))
(out/'ground.js').write_text('const checks='+text+'\n')
print(len(data['views']),'stills, maximum sampled separation',worst)
