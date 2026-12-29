"""V85 pilot station, built from the complete V84 aircraft."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
C12=HERE.parent/'cockpit-12'
C15=HERE.parent/'cockpit-15'
sys.path[:0]=[str(HERE),str(C15),str(C12)]
import controls
from controls import forms,geometry
import wells,rails,guide_l,paired_l,palm
import folded_pan,cheek_r,dense_r,supple

SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V84.blend'
PARENT=ROOT/'production/evidence/cockpit-12'
V84='a0d5949aa5aff7252a52488bd77d334b5650c3111ba70c32f3152f3e6ca0d814'
LOWER=(folded_pan.NAME,supple.NAME)
NAMES=tuple(forms.PREFIX+k for k in forms.NAMES)+LOWER
POWER=forms.PREFIX+'PowerGrip'


def build():
    kit=forms.Kit()
    for part in (wells,rails,guide_l,paired_l,palm,dense_r):
        part.build(kit)
    # Keep the original lower MFD mounting screw in view from the fitted eye.
    cheek_r.build(kit,drop=15.)
    lower=geometry.Kit({})
    lower.parts[folded_pan.NAME]=folded_pan.pad()
    lower.parts[supple.NAME]=supple.boot()
    if set(forms.NAMES)!=kit.parts.keys() or set(LOWER)!=lower.parts.keys():
        raise ValueError('Unexpected cockpit work area')
    return kit,lower
