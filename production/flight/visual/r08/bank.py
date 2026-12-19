"""Estimate the starboard photo angle for P21 with the 07 projection model.
The two strips, wing root and crown are held out. Original photo pixels are untouched.
"""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'r07'))
import register
r=Path.cwd()
p=r/'production/evidence/mac-visual-r07'
points=json.loads((p/'registration.json').read_text())['coordinates']
points.update(grille=[1.039,-.78,2.354],blade=[-1.077,0,2.91],wingR=[-3.947,-3.322,1.933])
register.vertices=points
picks=dict(point=(1051,75),radome=(1031,96),canopy=(731,254),upper=(694,310),tip=(960,54),elbow=(922,101),
  barR=(902,304),roundR=(841,313),grille=(684,431),blade=(510,528),fin=(152,711),flagR=(295,756),finBarR=(309,688),
  rim=(272,972),glintR=(397,720),aftBarR=(389,878),aft=(250,908),
  wingR=(673,738),tipAL=(73,896),tipAR=(670,815),tipFR=(748,731),fin_lead=(402,677))
defn=dict(source='MoD-LA5020.jpg',size=[3837,2558],crop=[1050,100,2200,2100],side=-1,
   anchors='point radome tip upper blade flagR aft rim wingR tipAL tipAR',
   picks={k:[x*2+1050,y*2+100]for k,(x,y) in picks.items()},guess=[-.55,.51,-.59,197,2146,1180,0.])
if __name__=='__main__':
    v=register.solve('p21',defn)
    out=dict(views=dict(p21=v),coordinates=points,projection='Telephoto approximation from model to photo. No prototype dimensions. Hand-picked points in full-resolution source pixels. The rim and near tip are partly obscured. The grille, fin crown, both body strips, roundel and fin leading edge were deliberately withheld. Wing roundel, grille and blade points are art proxies.')
    dest=r/'.research/mac-visual-r08/p21.json'
    dest.write_text(json.dumps(out,indent=2)+'\n')
    print('fit', {k:e for k,e in v['errors_render_minus_photo'].items()if k in v['fitted']})
