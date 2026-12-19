"""Left cluster. Camera, sky and temporary lights in render job only.
All earlier eye positions and photo pairings stay available in see.py."""
from pathlib import Path
p=Path('production/flight/visual/r26/review/see.py')
source=p.read_text().replace("['panel:373']","['wheel:145']")
# Add a side inspection, low-sun and low-fill checks to the existing eyes.
views={
    'rim':((2.974,.114,2.596),(3.421,.143,2.47),20.,'day'),
    'shade':((2.974,.114,2.596),(3.421,.143,2.47),20.,'dark'),
    'sun':((2.974,.114,2.596),(3.421,.143,2.47),20.,'sweepR'),
    'turn':((3.082,.041,2.562),(3.423,.148,2.465),33.,'day'),
    'inboard':((3.015,.173,2.59),(3.421,.104,2.46),19.,'day'),
    'outboard':((2.96,.094,2.566),(3.424,.186,2.465),22.,'day'),
    'context':((2.978,.09,2.67),(3.431,.129,2.439),35.,'day')}
at="    elif k in ('start','retract','landing','rest','face','dim','upper'):"
assert source.count(at)==1
source=source.replace(at,"""    elif k in views:
        eye,centre,hfov,cue=views[k]
        illumination=light(cue)
        cam.location=eye
        cam.rotation_euler=(Vector(centre)-cam.location).to_track_quat('-Z','Y').to_euler()
        d.lens=18/math.tan(math.radians(hfov*.5))
"""+at).replace("base=sha(c.__file__)","shared=sha(p),base=sha(c.__file__)")
exec(compile(source,str(p),'exec'))
