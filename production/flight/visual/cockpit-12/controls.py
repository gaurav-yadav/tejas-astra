"""C12 and C13 change ten visual meshes in a complete V83 aircraft."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
C09 = HERE.parent/'cockpit-09'
C13 = HERE.parent/'cockpit-13'
sys.path[:0] = [str(HERE),str(C09),str(C13)]
import geometry
import forms
import hood
import pads
import nose_pad
import bank
import folds
import return_l

SOURCE = ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V83.blend'
V83 = '8e5bc74389cab8ff5dce7edcaed2b9d28ecde004bc029c252285a43133f112e2'
C12 = ('ToePad_L','ToePad_R','Footwell_L','Footwell_R')
PANELS = ('SidePanel_L','AftBank_R','SidePanel_R')
LOWER = (hood.NAME,nose_pad.NAME,folds.NAME)
NAMES = tuple(forms.PREFIX+k for k in (*C12,*PANELS))+LOWER


def revise():
    control = bank.station()
    pads.build(control)
    return_l.build(control)
    seat = geometry.Kit({})
    seat.parts = {hood.NAME:hood.cap(),nose_pad.NAME:nose_pad.pad(),folds.NAME:folds.boot()}
    if set((*C12,*PANELS))!=control.parts.keys() or set(LOWER)!=seat.parts.keys():
        raise ValueError('Incorrect object set')
    return control,seat


def parts(control,seat):
    return {**{forms.PREFIX+k:s for k,s in control.parts.items()},**seat.parts}
