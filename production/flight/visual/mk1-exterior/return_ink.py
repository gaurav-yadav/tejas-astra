"""V60 · re-draw the four short returns at the fronts of the main cover forms.

V12 already has a curved hairline near each tip. Replace that paint only
in the four private corners of the artwork. The grey middle and its
V38 satin layer stay exactly where they were. Run with the art directory.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from keel_detail import FILE,BOUNDS


def draw(art):
    from belly_paint import artwork
    artwork(foot_marks=False).save(art/'V60-feet.png')
    with Image.open(art/FILE) as source:
        assert source.size==(2640,1128) and source.mode=='RGB'
        base=np.asarray(source).copy()
    for outer in (False,True):
        offset=-.81 if outer else 0.
        anchor=(-.756 if outer else -.731)+offset
        r=.0262 if outer else .0373
        for sg in (-1,1):
            x0=anchor-.087
            left=round((x0-BOUNDS[0])*1200.)
            # The fixed web uses none of these four bands above |v|=.35.
            top=0 if sg<0 else 1128-144
            crop=(slice(top,top+144),slice(left,left+280))
            box=(BOUNDS[0]+left/1200.,BOUNDS[1]+top/1200.,280/1200.,.12)
            p=base[crop]
            # Fill the retired curve with contiguous clean paint from
            # just behind it. Preserve the running streaks either side.
            x=box[0]+(np.arange(280)[None,:]+.5)/1200.
            y=box[1]+(np.arange(144)[:,None]+.5)/1200.
            old=(-.693 if outer else -.701)+offset
            band=np.clip((.041-abs(x-old))/.011,0.,1.)
            span=np.clip(((.035 if outer else .051)-abs(y-sg*.401))/.004,0.,1.)
            weight=(band*span)[:,:,None]
            replacement=np.roll(p,112,axis=1)
            clean=np.rint(p*(1.-weight)+replacement*weight).astype(np.uint8)
            # Fine worn arc. Soft ends and a quiet counter-curve keep
            # the interruption legible at coat scale without painting
            # hard black clips or bright heads into a blurred reference.
            u=(x-anchor)/r
            v=(sg*y-.402)/r
            cx=.365-.413*v*v-.149*v**4+.016*v*sg
            edge=np.exp(-((u-cx)/(.092+.015*np.cos(4.5*v)))**2)
            value=np.clip((1.043-abs(v))/.379,0.,1.)
            primary=edge*value
            secondary=np.exp(-((u+.227-.18*v*v)/.105)**2-(v/.665)**4)
            lip=np.exp(-((u-cx-.132)/.053)**2)*value
            film=np.exp(-((u-cx)/.206)**2-(v/.825)**6)
            ink=clean.astype(float)
            ink[:,:,0]+=(-88.*primary-43.*secondary-23.*film+16.*lip)
            ink[:,:,1]+=(16.*primary+11.*secondary-19.*lip)
            ink[:,:,2]+=(-65.*primary-34.*secondary+14.*lip)
            brushed=np.uint8(np.clip(np.rint(ink),0,255))
            # Keep every atlas texel outside these ends byte-identical.
            active=(np.abs(y)>.352)&(np.abs(y)<.455)&(x>anchor-.028)&(x<old+.041)
            p[active]=brushed[active]
    Image.fromarray(base).save(art/'V60-tips.png',compress_level=7)


if __name__=='__main__':draw(Path(sys.argv[1]))
