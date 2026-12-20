"""Approximate camera fits for the user-supplied landing short.
Run from the project root using the project Python. Only the camera can move.
No view uses brake points for a fit. Clicks are image estimates in the original pixels.
"""
from pathlib import Path
from math import radians, degrees
import json,sys,hashlib
import numpy as np
from PIL import Image
root=Path.cwd()
ev=root/'production/evidence'
base=ev/'mac-visual-r08/near/registration.json'
before=ev/'mac-visual-r09/study.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.loads(base.read_text())
source=json.loads(before.read_text())
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'r08/supplement'))
import fit as camera
assert r['coordinates']==camera.xyz
xyz=dict(r['coordinates'],fin=source['changes']['fin']['crown'])
media=root/'References/Airbrakes-19'
# Clicks referred to a 1080 wide crop starting at row 915, native scale.
# The last frame loses the wheels behind a bank. Use the two apparent
# trailing corners of the wing for a rough cross-track cue in that frame only.
clicks={
 'pass18':('18.800',[111,102,672,252],
    dict(radome=(726,186),rim=(182,261),mainR=(392,296),mainL=(403,294),
        canopy=(555,159),noseR=(573,270),aft=(186,236),roundR=(570,199),fin=(213,152))),
 'pass19':('19.400',[149,102,646,252],
    dict(radome=(742,186),rim=(207,266),mainR=(428,296),mainL=(412,296),
        canopy=(574,160),noseR=(591,271),aft=(209,240),roundR=(592,201),fin=(223,149))),
 'pass20':('20.000',[191,105,618,252],
    dict(radome=(739,192),rim=(272,270),mainR=(475,295),mainL=(442,295),
        canopy=(601,168),noseR=(608,271),aft=(274,244),roundR=(612,205),fin=(283,156))),
 'pass21':('21.400',[78,57,592,277],
    dict(radome=(610,152),rim=(211,250),mainR=(405,273),mainL=(336,274),
        canopy=(489,129),noseR=(497,244),aft=(211,222),roundR=(509,170),fin=(215,123))),
 'pass22':('22.400',[24,31,531,278],
    dict(radome=(496,125),rim=(171,228),tipAR=(351,213),tipAL=(79,208),
        canopy=(405,101),aft=(172,197),roundR=(420,143),fin=(174,98)))}
def solve(key,extra):
    time,crop,d=clicks[key]
    x,y,w,h=crop;y+=915
    file=media/('Ankit-'+time+'.png')
    assert Image.open(file).size==(1080,1920)
    pts={k:np.asarray([i,j+915],float)for k,(i,j)in d.items()}
    hubs=['mainR','mainL'] if 'mainR' in d else ['tipAR','tipAL']
    controls=['radome','rim',*hubs]
    if extra:controls+=['canopy','aft','roundR']
    def errors(v):
        f={k:camera.project(xyz[k],v,-1)-pts[k] for k in controls}
        if extra:return np.concatenate(list(f.values()))
        return np.concatenate([f['radome'],f['rim'],f[hubs[0]]-f[hubs[1]]])
    c=(pts['rim']+pts['radome'])/2
    v=np.array([-.38,.08,-.18,41.,*c])
    for _ in range(28):
        err=errors(v)
        J=np.stack([(errors(v+t)-err)*1e5 for t in np.eye(6)*1.e-5],axis=1)
        dv=np.linalg.lstsq(J,err,rcond=None)[0]
        v-=dv
        if np.linalg.norm(dv)<1.e-6:break
    a=camera.basis(v,-1)
    assert np.max(np.abs(a@a.T-np.eye(3)))<1.e-6 and 21.<v[3]<59.
    offset={k:np.round(camera.project(xyz[k],v,-1)-p,3).tolist() for k,p in pts.items()}
    ctr=camera.o+[0,0,r['root_z']]
    return dict(file=file.name,photo_sha256=sha(file),crop_xywh=[x,y,w,h],
        points={k:p.tolist() for k,p in pts.items()},errors_render_minus_photo=offset,
        fitted=controls if extra else ['radome','rim',' minus '.join(hubs)],
        basis=a.tolist(),axis_angle_roll=v[:3].tolist(),eye=(ctr+35*a[2]).tolist(),lens=None,
        shift=[(x+w*.5-v[4])/w,(v[5]-y-h*.5)/w],scale=v[3],span=w/v[3],translation=v[4:].tolist())

def build():
    return dict(source=source['sha256'],model='mac-visual-r09',registration=sha(base),
        script=sha(__file__),solver=sha(camera.__file__),coordinates=xyz,
        views={k:solve(k,False)for k in clicks},alternative={k:solve(k,True)for k in clicks},
        note='Art review on a fixed parked pose. Projected distance only. Primary alignment holds out all brake landmarks, fin and canopy. The last cross-track cue is especially uncertain. The second solution tests sensitivity to adding more fuselage landmarks and absolute hub or wing positions. A flat fit cannot recover perspective, weight on wheels or hinge geometry.')
if __name__=='__main__':
    record=build()
    for part in ['views','alternative']:
        for name,q in record[part].items():
            print(name,part,np.round(np.degrees(q['axis_angle_roll']),1),round(q['scale'],1),{k:np.round(v,1).tolist()for k,v in q['errors_render_minus_photo'].items() if k in ['mainR','tipAR','fin','canopy','noseR','aft']})
    if '--write' in sys.argv:
        dest=ev/'mac-visual-r10/brakes'
        dest.mkdir(exist_ok=True)
        with (dest/'registration.json').open('x')as f:json.dump(record,f,indent=1);f.write('\n')
