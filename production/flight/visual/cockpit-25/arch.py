"""V90 trims for the existing moving canopy. All dimensions are artwork estimates."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-26'),str(HERE.parent/'cockpit-23')]
import recesses as previous
import forms
import elbow

V89='2b7787012c1f43647706aa0b4715611d4cb3e0d0ef25033a08896ee60fb90473'
PARENT=ROOT/'production/evidence/cockpit-23'
SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V89.blend'
PART='SM_TJ_In_ArchFixings'
LINER='SM_TJ_CanopyArchLiner'
CANOPY='CTRL_TJ_Canopy'
FINISHES=('C06 • V03_Graphite','M_TJ_V32_InnerFixing','C06 • V03_Ash')
SLOT={'graphite':0,'metal':1,'ash':2}


def require(ok,message):
    if not ok:
        raise ValueError(f'V90: {message}')


def source():
    parent=json.loads((PARENT/'manifest.json').read_text(encoding='utf8'))
    require(parent['aircraft_sha256']==V89 and parent['v88']==previous.V88,'V89')
    require(parent['approval']==previous.APPROVED,'front panel approval')
    return parent


def surface(liner):
    # Index positions follow the existing two edge loops. The inward
    # face of the solidified liner is approximately 14.4 mm behind these
    # vertices in the centre strip. Edge rolls depart from that estimate.
    require(len(liner)==82 and abs(liner[20][2]-2815.2)<.1,'V89 crown expected')
    def upper(x,y,height):
        q=23.18+x/34.
        i=int(q)
        require(23<=q<28 and abs(y)<11.,'outside upper strip')
        t=q-i
        k=.50+y/30.
        _,b,c=tuple(((1.-k)*((1.-t)*a+t*d)+k*((1.-t)*e+t*f))
                    for a,d,e,f in zip(liner[41+i],liner[42+i],liner[i],liner[i+1]))
        return (3472.60+7*k-height,b,c)
    return upper


def addition(liner,*,lower_only=False):
    shape=forms.Shape(PART)
    elbow.apply(forms.Part(shape,elbow.local))
    split=len(shape.solids)
    if not lower_only:
        import upper_channel,inner_edge
        top=forms.Part(shape,surface(liner))
        upper_channel.apply(top)
        inner_edge.apply(top)
    require(all(name in SLOT and pattern is None for name,pattern in shape.patches),'finish')
    return shape,split

def resolve(records,rim):
    """The dressed arch belongs to the canopy, outside the C08–11 atlases."""
    controls,feet,cabin=previous.resolve(records[:-1],rim)
    prior,now=records[-2:]
    require(now['v89']==prior['aircraft_sha256']==V89,'wrong V89 parent')
    for key in ('phase7','approval','v80','v81','v82','v83','v84','v85','v86','v87','v88',
                'curves','controls_uv','maps','packed_images'):
        require(now[key]==prior[key],key)
    require(set(now['parts'])=={PART},'V90 additions')
    part=now['parts'][PART]
    require(part['motion']=='canopy' and part['parent']==CANOPY and
            tuple(part['finishes'])==FINISHES,'canopy attachment')
    before,after=(now['triangles'][k] for k in ('before','after'))
    arch=PART.removeprefix('SM_TJ_In_')
    require(before['parts']=={arch:before['stations']} and after['parts']=={arch:after['stations']},
            'per-mesh evaluated count')
    # V89 uses the original 624-vertex, 390-face arch.
    require(part['triangles']==part['loops']-2*part['faces']
            ==1092+part['new_triangles_before_bevel'] and part['new_triangles_before_bevel']>0,
            'raw arch count')
    require(before['scene_mesh_sum']==prior['triangles']['after']['scene_mesh_sum'] and
            after['scene_mesh_sum']-before['scene_mesh_sum']==part['new_triangles_after_bevel']
            ==after['stations']-before['stations']>0,'evaluated arch count')
    frame=now['canopy']
    require(frame['retained_shells']==39 and
            part['shells']==frame['retained_shells']+part['lower_additions']+part['upper_additions']
            and (part['lower_additions'],part['upper_additions'])==(12,6),'arch islands')
    require(frame['travel']['samples']==241 and frame['travel']['overlaps']==0 and
            PART in frame['canopy'] and LINER in frame['canopy'],'recorded travel')
    return controls,feet,cabin
