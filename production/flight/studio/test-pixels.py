"""Check the actual Blender framebuffer independently of packet digests."""
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import sys

folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path(".research/phase5")

def load(name):
    im = Image.open(folder/(name+".png")).convert("RGB")
    assert im.width>600 and im.height>300, name+" capture invalid"
    return im

on, off, restart = (load(name) for name in ("Panel","Cold","Restart"))
assert on.size==off.size==restart.size
w,h=on.size
delta=ImageChops.difference(on,off)
restore=ImageChops.difference(on,restart)
for name,x,y in (("left",.25,.53),("centre",.5,.74),("right",.75,.53)):
    # 16:9 camera gate extends over the viewport. Sample its inner window.
    box = (int(w*(x-.08)),int(h*y-.05*w),int(w*(x+.08)),int(h*y+.05*w))
    change=ImageStat.Stat(delta.crop(box)).mean[1]
    error=ImageStat.Stat(restore.crop(box)).mean[1]
    print(name, "green channel mean change",round(change,2),"return error",round(error,2))
    assert change>5 and error<change*.45, name+" framebuffer did not go dark and return"
print("PASS Blender panel screen pixels on, dark and restored")
