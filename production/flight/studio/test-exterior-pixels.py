"""Check the actual captured appearance separately from effect flags."""
from pathlib import Path
import json
from hashlib import sha256
from statistics import mean
import sys

from PIL import Image,ImageChops,ImageStat

base = Path(sys.argv[1]) if len(sys.argv)>1 else Path(".research/phase5")


def frame(name):
    with Image.open(base/(name+".png")) as image:
        assert image.width>600 and image.height>300
        return image.convert("RGB")


def region(name, x=.5, y=.5, width=.05, height=.09):
    image = frame(name)
    box = (round((x-width/2)*image.width), round((y-height/2)*image.height),
           round((x+width/2)*image.width), round((y+height/2)*image.height))
    return [round(v,2) for v in ImageStat.Stat(image.crop(box)).mean]


rgb = {name:region(name) for name in ("PortDark","PortLit","StarboardLit","RingStudy","Warm")}
assert rgb["PortLit"][0]>rgb["PortDark"][0]+80
assert rgb["PortLit"][0]>rgb["PortLit"][1]+100
assert rgb["StarboardLit"][1]>rgb["StarboardLit"][0]+100
assert rgb["Warm"][0]>rgb["RingStudy"][0]+60
nose = {}
for x in (.4,.6):
    values = [round(mean(region(name,x,.46,.023,.08)),2) for name in ("NoseDark","Taxi","Landing")]
    nose[str(x)] = values
    assert values[0]+35<values[1] and values[1]+25<values[2], values
light = [round(mean(region(name,.5,.43,.12,.09)),2) for name in ("Sunny","Dusk","Night")]
assert light[0]>light[1]>light[2]
# Workbench can be sampled at different stages of viewport antialiasing.
# Record every result. Require an identical frame in both bursts and bound
# return error by the larger of same-pose jitter and 5% of the change.
rest = ["RingRest","RestRepeat","RestThird"]
after = ["RingReturn","ReturnRepeat","ReturnThird"]
baseline = frame("RingRest")
w,h = baseline.size
box = (int(w*.35),int(h*.28),int(w*.65),int(h*.8))
def error(name):
    d = ImageChops.difference(baseline,frame(name))
    return round(mean(ImageStat.Stat(d.crop(box)).mean),5)

digests = {n:sha256(frame(n).tobytes()).hexdigest() for n in rest+after}
matched = [(a,b) for a in rest for b in after if digests[a]==digests[b]]
effect = error("RingStudy")
residual = {n:error(n) for n in rest+after}
report = dict(sampleRGB=rgb,noseOffTaxiLanding=nose,dayDuskNight=light,
              ringChange=effect,returnAndRepeatDifferences=residual,identicalPairs=matched,
              scope="Original Mac screenshot RGB. Mean absolute crop differences on an 8-bit scale. No real light levels.")
print(json.dumps(report,indent=2))
repeat = max(residual[n] for n in rest)
assert effect > 5 and repeat < .1*effect
assert max(residual[n] for n in after) <= max(repeat,.05*effect)
assert matched, "No exact match between three initial and three return frames"
