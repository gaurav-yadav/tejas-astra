"""Local photo readings in displayed pixels, selected by eye.
Use these to compare directions of disagreement, never to infer measurements.
X right and Y down. The same crop widths are used for the photo and the art.
"""
from pathlib import Path
from math import hypot
import json
# nose at opaque tip, nozzle rim, crown, aft fin foot, roundel, front strip,
# nearby lower body contour, rear strip, local visible lower fairing edge
picks={
 'hal':dict(photo='H · LA-5018',grid=(1152,420),uncertainty=4,
    ref=[(88,255),(1044,244),(982,57),(1013,192),(369,235),(312,269),(312,283),(975,245),None],
    art=[(95,256),(1054,233),(991,67),(1015,177),(367,231),(324,254),(324,278),(975,229),(975,238)]),
 'nightPair':dict(photo='U · LA-5025',grid=(1078,421),uncertainty=4,
    ref=[(1000,255),(57,247),(109,48),(83,191),(750,239),(801,271),(801,282),(153,252),(153,262)],
    art=[(997,252),(54,241),(113,69),(89,182),(753,234),(793,255),(793,275),(154,237),(154,243)]),
 'nw':dict(photo='NW · LA-5009',grid=(930,364),uncertainty=3,
    ref=[(164,175),(874,182),(837,30),(855,135),(362,162),(323,186),(323,197),(804,179),None],
    art=[(164,175),(874,182),(834,53),(850,136),(352,163),(322,178),(322,196),(804,175),None]),
 'pf':dict(photo='PF · LA-5019',grid=(940,398),uncertainty=4,
    ref=[(875,103),(94,286),(99,113),(104,235),(653,141),None,None,(168,270),(168,279)],
    art=[(875,103),(94,286),(107,133),(110,229),(665,137),(702,146),(702,157),(169,261),(169,265)]),
 'v02':dict(photo='V02 · LA-5021',grid=(632,250),uncertainty=3,
    ref=[(34,151),(600,166),(575,45),(586,133),(201,145),(168,163),(168,171),(552,165),None],
    art=[(42,152),(613,162),(582,54),(590,122),(197,143),(173,155),(173,171),(558,154),None]),
}
keys=('nose','rim','crown','foot','roundel','forward','body_edge','aft','aft_edge')
def measures(d):
    nose,rim,crown,foot,roundel,bar,low,aft,lower=d
    dx,dy=rim[0]-nose[0],rim[1]-nose[1]
    span=hypot(dx,dy)
    def normal(p,q):
        if p and q:
            return round(((p[0]-q[0])*dy-(p[1]-q[1])*dx)*(1 if dx>0 else -1)/span,1)
    return dict(crown_above_rim=normal(crown,rim),crown_above_foot=normal(crown,foot),
        roundel_above_forward=normal(roundel,bar),forward_clearance=normal(bar,low),
        aft_clearance=normal(aft,lower),nose_to_rim=round(span,1))
def report():
    data={}
    for name,v in picks.items():
        data[name]=dict(grid=v['grid'],photo=v['photo'],reading_allowance_px=v['uncertainty'])
        for side in ('ref','art'):
            data[name][side]=dict(positions=dict(zip(keys,v[side])),apparent_px=measures(v[side]))
    return dict(revision='mac-visual-r06',description='Hand picks on matched crops. Heights perpendicular to the opaque nose to rim line. Only the sense and relative size of the offset matter. Allowance per point is a visual reading estimate. Unknown perspective, stance, partial occlusion, endpoint ambiguity and differing aircraft can dominate it. A missing point is intentionally excluded. H, NW and PF were first picked from the earlier cameras, then checked on the current renders.',cases=data)
if __name__=='__main__':
    out=report()
    for key,e in out['cases'].items():
        src=e['ref']['apparent_px'];art=e['art']['apparent_px']
        print(key,[(n,src[n],art[n])for n in src])
    (Path.cwd()/'.research/mac-visual-r07/proportions.json').write_text(json.dumps(out,indent=2)+'\n')
