"""Two new opposite sides of LA-5021. Estimate a flat photo fit without using
the tail, roof, markings or insert in the primary fit. Model-to-image study.
Run on the project Python, not in Blender. No changes to the source photos.
"""
from pathlib import Path
import numpy as np,json,math
import hashlib
from PIL import Image
p=Path.cwd()
evidence=p/'production/evidence'
out=evidence/'mac-visual-r08/near'
src=p/'References/Finish-19f'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
base=json.loads((evidence/'mac-visual-r07/registration.json').read_text())
checks=json.loads((evidence/'mac-visual-r08/checks.json').read_text())
Z=checks['poses']['1']['root_z']
xyz=dict(base['coordinates'])
xyz.update(foot=[-6.12,0,2.832],grilleR=[1.039,-.78,2.354],grilleL=[1.039,.78,2.354])
# The projected points are in the unscaled full source file. Right-hand
# observations used a 1:3 proof, with detail checked in the original file.
cases={
 'runR':dict(file='AFP-LA5021.jpg',size=[4095,2730],side=-1,crop=[0,1020,4095,1620],div=3,
   src={k:[x*3,y*3+1020]for k,(x,y) in dict(radome=(1268,323),rim=(115,299),point=(1295,325),
     fin=(184,48),foot=(156,222),flagR=(257,183),finBarR=(308,154),canopy=(915,202),
     upper=(841,208),tip=(1171,221),elbow=(1112,222),roundR=(927,295),barR=(990,335),
     aftBarR=(217,299),grilleR=(733,255),mainR=(509,425),mainL=(579,419),noseR=(916,434),
     noseL=(926,433),collar=(170,293),aft=(134,241)).items()}),
 'runL':dict(file='LA5021-port.jpg',size=[1200,675],side=1,crop=[0,120,1200,414],div=1,
   src={k:[x,y+120]for k,(x,y) in dict(radome=(87,258),rim=(1080,234),point=(57,261),
     fin=(1015,22),foot=(1044,172),flagL=(956,136),finBarL=(912,112),canopy=(403,153),
     upper=(460,158),tip=(147,169),elbow=(200,170),roundL=(390,231),barL=(334,265),
     aftBarL=(994,231),grilleL=(557,196),mainR=(690,336),mainL=(747,337),noseR=(393,351),
     noseL=(402,351),collar=(1032,235),aft=(1066,185)).items()})}
# An orthographic display approximation. The camera centre is expressed in the
# same aircraft frame as the mesh picks. Include the parked offset when rendering.
def basis(v,side):
    a,e,r=v[:3]
    n=np.array([math.sin(a)*math.cos(e),side*math.cos(a)*math.cos(e),math.sin(e)])
    u=np.array([-side*math.cos(a),math.sin(a),0])
    t=np.cross(n,u)
    return np.array([u*math.cos(r)+t*math.sin(r),t*math.cos(r)-u*math.sin(r),n])
o=np.array([0.,0.,2.02])
def project(q,v,side):
    return v[4:]+((np.asarray(q)-o)@basis(v,side).T)[:2]*[v[3],-v[3]]
def optimize(d,method,marks):
    side=d['side']
    end='L' if side>0 else 'R'
    pts={k:np.asarray(pt,float) for k,pt in marks.items()}
    c=(pts['radome']+pts['rim'])/2
    v=np.array([.25,0.,0.,np.linalg.norm(pts['radome']-pts['rim'])/12.7,*c])
    controls=['radome','rim','mainR','mainL','nose'+end,'canopy','point']
    def err(v):
        f={k:project(xyz[k],v,side)-pts[k] for k in controls}
        if method=='ends':return np.concatenate((f['radome'],f['rim'],f['mainR']-f['mainL']))
        return np.concatenate([f[k] for k in controls])
    for i in range(24):
        r=err(v)
        J=np.stack([(err(v+t)-r)*1.e5 for t in np.eye(6)*1.e-5],axis=1)
        v-=np.linalg.lstsq(J,r,rcond=None)[0]
        if np.linalg.norm(r)<1.e-6:break
    assert abs(v[0])<.6 and abs(v[1])<.24 and abs(v[2])<.12 and v[3]>0
    res={k:np.round(project(xyz[k],v,side)-t,3).tolist()for k,t in pts.items()}
    x,y,w,h=d['crop']
    rx=basis(v,side)
    center=o+[0,0,Z]
    return dict(file=d['file'],photo_size=d['size'],crop_xywh=d['crop'],display_divisor=d['div'],points=marks,
       fitted=['radome','rim','mainR minus mainL']if method=='ends'else controls,
       errors_render_minus_photo=res,axis_angle_roll=v[:3].tolist(),scale=v[3],translation=v[4:].tolist(),
       basis=rx.tolist(),eye=(center+35*rx[2]).tolist(),shift=[(.5*w+x-v[4])/w,(v[5]-.5*h-y)/w],
       span=w/v[3],lens=None,photo_sha256=sha(src/d['file']))
def build():
    a={};b={}
    for key,d in cases.items():
        assert list(Image.open(src/d['file']).size)==d['size']
        a[key]=optimize(d,'ends',d['src'])
        b[key]=optimize(d,'many',d['src'])
    return dict(sha256=checks['sha256'],source='mac-visual-r06',script=sha(Path(__file__)),root_z=Z,
      coordinates=xyz,views=a,alternative=b,
      note='Image-space estimates. Primary camera on the solid nose, centre of the metal rim and difference between the two main hubs. Six scalar constraints solve six unknowns. No independent error estimate is possible from those controls. Alternative uses both hub positions, nosewheel, fine tip and canopy as well as the nose and rim. Both hold out the crown, foot, roundels and strips. No physical measurements.')
if __name__=='__main__':
    data=build()
    for method in ['views','alternative']:
        for k,q in data[method].items():
            print(k,method,'angles',np.round(q['axis_angle_roll'],3),'scale',round(q['scale'],1),'grid Δ',[(n,*np.round(np.array(e)/q['display_divisor'],1)) for n,e in q['errors_render_minus_photo'].items()if n in ['mainR','mainL','canopy','fin','foot','barL','barR','roundL','roundR']])
    out.mkdir(exist_ok=True)
    with (out/'registration.json').open('x')as f:json.dump(data,f,indent=1)
