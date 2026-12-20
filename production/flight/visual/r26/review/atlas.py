"""Build the frame table for the offline comparison of packed images.
Run with project Python from the repository root after sheets.py on 25 and 26.
The exact sample values are reread from the original local JS fixture.
"""
from pathlib import Path
import json,hashlib,subprocess
from PIL import Image
from bisect import bisect_right
base=Path('production/evidence')
out=base/'mac-visual-r26'
cards=out/'cards'
script=Path(__file__).resolve()
samples=Path('production/flight/cockpit/instruments/samples.js')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
scope=[base/'mac-visual-r15',out,base/'mac-visual-r13']
paths=[cards/'prior.png',script.parent.parent/'right.png',cards/'main.png']
packed=[read(cards/f'packed-{n}.json')for n in [25,26]]
assert packed[0]['images']['main']==packed[1]['images']['main']
for n,record in zip([25,26],packed):
    parent=base/f'mac-visual-r{n}'
    assert record['model']==read(parent/'study.json')['sha256']==sha(parent/f'Tejas-Mk1-visual-r{n}.blend')
    assert record['script']==sha(script.with_name('sheets.py'))
inputs=[read(p/'inputs.json')for p in scope]
assert inputs[0]['samples']==inputs[1]['samples']==inputs[2]['source']['samples.js']==sha(samples)
source=read(scope[2]/'manifest.json')
assert sha(scope[2]/'inputs.json')==source['inputs']
assert inputs[2]['source']['faces.js']==sha(samples.with_name('faces.js'))
sheets=[read(p/'manifest.json')['maps']['right']for p in scope[:2]]+[source['displays']['right']]
frames=[it['f']for it in inputs[0]['keys']]
assert frames==sorted(set(frames)) and frames[0]==1 and frames[-1]==673 and len(frames)==235
assert all([q['f']for q in u['keys']]==frames for u in inputs)
code="""require('./production/flight/cockpit/instruments/samples.js')
const frames=JSON.parse(process.argv[1])
console.log(JSON.stringify(frames.map(f=>{const p=TejasSamples.frame(f)
return [Math.round(p.rpmPct),Math.round(p.fuelKg)]})))"""
values=json.loads(subprocess.check_output(['node','-e',code,json.dumps(frames)]))
assert values==[q['values']for q in inputs[1]['keys']]
layout=[];hashes=[]
for j,(path,metadata)in enumerate(zip(paths,sheets)):
    is_main=j==2
    desc=packed[min(1,j)]['images']['main' if is_main else 'upper']
    digest=sha(path)
    assert digest==metadata['sha256'if is_main else 'image']==desc['digest']
    cols=metadata['grid'][0]if is_main else metadata['columns']
    side=metadata['tile'];gap=metadata['margin'];step=side+2*gap
    with Image.open(path)as im:
        assert tuple(desc['shape'])==im.size
        assert im.width==cols*step
        for k in range(len(metadata['drawings'])):
            x,y=k%cols*step+gap,k//cols*step+gap
            assert x+side+gap<=im.width and y+side+gap<=im.height
    layout.append([cols,step,gap,side]);hashes.append(digest)
rows=[]
for i,f in enumerate(frames):
    indices=[m['drawings'].index(e['keys'][i]['tiles']['right'])for m,e in zip(sheets,inputs)]
    assert indices[0]==indices[1]
    rows.append([f,*indices,*values[i]])
for j in range(3):
    assert len({r[j+1] for r in rows})==len(sheets[j]['drawings'])
    def one_value_per_drawing(slot):
        return set(tuple(r[4:])for r in rows if r[j+1]==slot)
    assert all(len(one_value_per_drawing(n))==1 for n in range(len(sheets[j]['drawings'])))
check=read(out/'display-check.json')
assert check['checked']==673 and not check['mismatches']
for f,items in check['selections'].items():
    row=rows[bisect_right(frames,int(f))-1]
    assert row[2]==items['upper_right'] and row[3]==items['main_right']
table=dict(layout=layout,rows=rows)
data=cards/'sequence.js'
data.write_text('const seq='+json.dumps(table,separators=(',',':'))+';\n')
record=dict(sources=[r['model']for r in packed],script=sha(__file__),timeline=sha(samples),table=sha(data),
    sheets=hashes,order=['upper 25','upper 26','main 25 and 26'],drawing_counts=[len(m['drawings']) for m in sheets],
    checked_from_blender=sha(out/'display-check.json'),inputs=[sha(p/'inputs.json')for p in scope],
    times=len(rows),pose_reads=len(check['selections']),schedule_matches=True,
    scope='The local synthetic samples determine the displayed values and tile indices. This checks image selection and the source values, without automatic text recognition or a live cockpit connection.')
(out/'atlas-check.json').write_text(json.dumps(record,indent=1)+'\n')
print('Frames',len(rows),record['drawing_counts'],layout)
