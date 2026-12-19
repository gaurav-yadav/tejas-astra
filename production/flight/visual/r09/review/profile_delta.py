"""Read the unchanged 08 cameras. Distances here are offsets on two photo crops.
Run from the project root with the existing visual review environment.
"""
from pathlib import Path
import sys, json
from importlib.util import spec_from_file_location, module_from_spec
root=Path.cwd()
lib=root/'production/flight/visual/r08/supplement'
spec=spec_from_file_location('runway_profile',lib/'profile.py')
profiles=module_from_spec(spec)
spec.loader.exec_module(profiles)
from atlas import read,variant,digest
import numpy as np
old=profiles.d['coordinates']
data=read(variant('09')/'study.json')
new=dict(old,fin=data['changes']['fin']['crown'])
for side in 'RL':new['bar'+side]=data['changes']['strip']['ForwardStrip_'+side]['centre']
def errors(q,k,locations):
    end=k[-1]
    div=q['display_divisor']
    used=['fin','foot','bar'+end,'round'+end,'main'+end,'canopy']
    e={n:(profiles.projection(q,locations[n])-q['points'][n])/div for n in used}
    if locations is old:
        assert all(np.max(np.abs(e[n]*div-q['errors_render_minus_photo'][n]))<.002 for n in used)
    return dict(xy={n:list(np.round(e[n],3)) for n in used},
        short_by=round(float(e['fin'][1]-e['foot'][1]),3),
        high_by=round(float(e['round'+end][1]-e['bar'+end][1]),3))
def measure():
    dest=variant('09')
    records={'before':profiles.d['sha256'],'after':data['sha256'],'registration':digest(profiles.near/'registration.json'),
        'script':digest(Path(__file__)),'coordinates_before':{k:old[k] for k in ('fin','barL','barR')},
        'coordinates_after':{k:new[k] for k in ('fin','barL','barR')},
        'note':'Model minus photograph in display grid pixels. Right and down are positive. Positive short_by means crown too low relative to foot. Positive high_by means strip too high relative to roundel. Alternative lenses are sensitivity calculations only. No camera is fitted to the result.'}
    for fit in ['views','alternative']:
        records[fit]={}
        for key,q in profiles.d[fit].items():
            d=dict(grid=[i/q['display_divisor']for i in q['crop_xywh'][2:]],r06=errors(q,key,old),r09=errors(q,key,new))
            print(fit,key,[(label,v['short_by'],v['high_by'],v['xy']['fin']) for label,v in list(d.items())[1:]])
            records[fit][key]=d
    p=dest/'profiles.json'
    p.write_text(json.dumps(records,indent=1)+'\n')
if __name__=='__main__':measure()
