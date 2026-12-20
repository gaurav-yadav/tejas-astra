"""Photo matches for still-image critique only. Known art landmarks are projected
into each photo. No real-world dimension, attitude or camera metadata is inferred.
The two telephoto crops use weak perspective. The low rear angle needs a
perspective study. Controls outside the fit are a check on local resemblance.
"""
import os,json,numpy as np
from pathlib import Path
from math import cos,sin
p=Path.cwd()/'.research/mac-visual-r07'
vertices=json.loads((p/'picks.json').read_text())
definitions={
 'gold':dict(source='IAF-sunset.jpg',size=[1280,774],crop=[35,192,947,504],side=-1,
  picks=dict(point=[859,403],radome=[843,405],fin=[326,321],canopy=[684,350],tip=[760,324],elbow=[735,334],finBarR=[384,396],
    flagR=[358,427],barR=[688,455],roundR=[652,427],mainR=[431,609],mainL=[589,600],wheels=[690,572],landing=[687,523],
    tipAR=[97,534],tipFR=[124,524],aft=[301,482],upper=[622,370]),
  anchors='point radome fin canopy tip flagR mainR tipAR',guess=[.85,-.106,.139,70,457,463,0.]),
 'blue':dict(source='IndiaSentinels-LA5025.jpg',size=[1024,683],crop=[0,116,994,567],side=1,
  picks=dict(point=[23,558],radome=[35,555],rim=[877,450],aft=[849,375],collar=[771,444],fin=[765,164],finBarL=[622,312],
    flagL=[686,327],glintL=[565,405],aftBarL=[691,453],noseL=[143,638],mainL=[303,625],mainR=[460,630],
    lampL=[205,392],tankL=[94,566],tipFL=[158,459],tipAL=[223,380],tipFR=[800,567]),
  anchors='point rim aft fin finBarL flagL noseL mainL lampL',guess=[-.6,-.126,-.043,66,400,507,.045]),
 'ramp25':dict(source='IAF-LA5025-night.jpg',size=[1200,675],crop=[65,178,1078,421],side=-1,
  picks=dict(point=[1086,435],radome=[1065,433],rim=[122,425],fin=[174,226],aft=[130,383],finBarR=[281,311],
    glintR=[325,374],flagR=[237,330],barR=[866,449],aftBarR=[218,430],roundR=[815,417],
    mainR=[487,529],noseR=[794,526],tip=[1015,358],elbow=[971,359],canopy=[789,345],upper=[739,351],
    lampR=[334,455],tankR=[711,492],tankEndR=[345,497],breakR=[941,426],collar=[175,428]),
  anchors='point radome rim aft fin canopy upper tip flagR mainR noseR lampR',guess=[-.116,.083,0,72,595,421,0.])}
# U, V, N are the three camera row vectors, V points up on the image.
origin=np.array([0.,0.,2.02])
def axes(v,side):
    a,e,r=v[:3]
    n=np.array([sin(a)*cos(e),side*cos(a)*cos(e),sin(e)])
    u=np.array([-side*cos(a),sin(a),0.])
    w=np.cross(n,u)
    return np.array([u*cos(r)+w*sin(r),w*cos(r)-u*sin(r),n])
def project(pts,v,side):
    q=(pts-origin)@axes(v,side).T
    return v[4:6]+q[:,:2]*[v[3],-v[3]]/(1-v[6]*q[:,2:])
def solve(key,d):
    v=np.array(d['guess'],float)
    side=d['side']
    perspective=v[-1]!=0
    fit=d['anchors'].split()
    pts=np.array([vertices[k] for k in fit])
    dest=np.array([d['picks'][k]for k in fit])
    def error(x):return (project(pts,x,side)-dest).ravel()
    for _ in range(37):
        r=error(v)
        weights=np.repeat(np.clip(14./np.maximum(np.linalg.norm(r.reshape((-1,2)),axis=1),.001),.26,1),2)
        jac=np.column_stack([(error(v+row)-r)*1.e5 for row in np.eye(7)*.00001])
        n=7 if perspective else 6
        dx=np.linalg.lstsq(jac[:,:n]*weights[:,None],r*weights,rcond=None)[0]
        v[:n]-=.79*dx
        if perspective:v[-1]=max(.005,min(.083,v[-1]))
    a,e,roll,scale,x,y,inv_d=v
    rot=axes(v,side)
    X,Y,W,H=d['crop']
    distance=1/inv_d if inv_d else 35.
    shift=[(W*.5+X-x)/W,(y-H*.5-Y)/W]
    residual={k:np.round(project(np.array([vertices[k]]),v,side)[0]-pt,2).tolist()for k,pt in d['picks'].items()}
    print(key,'axis',np.round(rot[-1],3),'span',round(W/scale,3),'scale',round(scale,2),'d',round(distance,1),
          'anchored rms(px)',np.round(np.sqrt(np.mean(error(v)**2)*2),1))
    print('residuals',[(k,np.round(t,1).tolist())for k,t in residual.items()if k not in fit])
    return dict(file=d['source'],photo_size=d['size'],crop_xywh=d['crop'],points=d['picks'],fitted=fit,
       errors_render_minus_photo=residual,axis_angle_roll=np.round(v[:3],7).tolist(),scale=scale,
       basis=rot.tolist(),eye=(origin+distance*rot[-1]).tolist(),shift=shift,span=W/scale,
       lens=36.*scale*distance/W if perspective else None)
if __name__=='__main__':
    out={k:solve(k,v)for k,v in definitions.items()}
    (p/'cameras.json').write_text(json.dumps(dict(views=out,coordinates=vertices,notes='Photo positions picked by eye. Full-image pixels, before display crop. Perspective is approximate. Poses, accessories and loading differ. No dimensions estimated.'),indent=2)+'\n')
