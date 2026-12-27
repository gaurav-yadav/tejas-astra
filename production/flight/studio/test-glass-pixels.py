"""Compare the actual screenshots from --viewport-test --browser --glass-test."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image

root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(".research/phase5")


def image(name):
    with Image.open(root/(name+'.png')) as im:
        return np.asarray(im.convert('RGB'),dtype=np.int16)


def crop(frame, x, y, width, height):
    h,w = frame.shape[:2]
    x0 = round(x*w - width*w/2)
    y0 = round(h*(y-.5)+h/2-height*w/2)
    return frame[y0:y0+round(height*w),x0:x0+round(width*w)]


dark, on, night = map(image, ("SixDark","SixRestored","SixNight"))
regions = [("left",.24,.52,.135),("centre",.50,.688,.132),("right",.76,.52,.135),
           ("standby",.23,.225,.068),("status",.532,.368,.092),("engine",.773,.225,.068)]
meters = {}
for name,x,y,span in regions:
    result = []
    for frame in (dark,on,night):
        rgb = crop(frame,x,y,span,.78*span)
        result.append(round(float(rgb[:,:,1].mean()),2))
    meters[name]=result
    assert result[1] > result[0]+3 and result[1]>result[2]>result[0], (name,result)


def window(name):
    return crop(image(name),.5,.485,.395,.338)


clear, outside, zero, lost, left, right = map(window, ("ClearHUD","Outside","ZeroHUD","LossHUD","GlassLeft","GlassRight"))
difference = np.abs(clear-outside).max(axis=2)
preserved = float((difference<=4).mean())
green = int(((clear[:,:,1]-clear[:,:,0]>25) & (difference>20)).sum())
amber = lambda frame: int(((frame[:,:,0]-frame[:,:,1]>18)&(frame[:,:,1]-frame[:,:,2]>28)).sum())
bank = int((np.abs(left-right).max(axis=2)>35).sum())
assert .7<preserved<.99 and green>500
assert amber(lost)>amber(zero)+150 and bank>400
print(json.dumps(dict(panelGreenMeanOffDayNight=meters,localHUDPixels=difference.size,
                      unchangedWithinFourLevels=round(preserved,5),greenOverBackground=green,
                      amberZero=amber(zero),amberLost=amber(lost),leftRightChanged=bank,
                      limitation="One Mac viewport crop. No measurement of optical transparency or pilot readability."),
                 indent=2))
