"""Reprint the project's own fin graphics on the existing two UV islands.
Use the project's Python from the root. No camera pixels or outside fonts are packed.
"""
from pathlib import Path
import hashlib, json, sys
from PIL import Image
here=Path(__file__).resolve().parent
source=here.parent/'r04/press.py'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='0385578f627a30cb00eb0034cd17c4092dd12cdb7737df331b62c26f06dcbb40'
sys.path.insert(0,str(source.parent))
text=source.read_text().split('def matte(')[0]
text=text[:text.index('    for piece in')]+"""    return scope
"""
scope={'__file__':str(source),'__name__':'fin_layout'}
exec(compile(text,str(source),'exec'),scope)
dest=Path('.research/mac-visual-r20/ink')
dest.mkdir(exist_ok=True,parents=True)
drawing=scope['base_plates'](dest,True)
Plate=drawing['Plate']
id_mark=drawing['id_mark']
local=drawing['local']
def print_plate():
    p=Plate('Tail',2048,-6.6,-2.6,2.465,1024)
    ink=drawing['color']
    for side in (-1,1):
        p.set(side)
        p.seam([(-6.31,4.144),(-5.637,4.119),(-5.173,4.117)])
        p.seam([(-5.839,4.182),(-5.268,3.111),(-5.212,2.807)])
        p.seam([(-5.378,4.169),(-4.604,3.602),(-3.517,2.775)])
        p.seam([(-5.418,2.871),(-4.011,2.867),(-3.416,2.847)])
        p.bolts((-5.786,4.138),(-5.16,4.134),11,.0035)
        p.bolts((-5.346,2.883),(-3.71,2.88),23,.0033)
        p.bolts((-5.953,3.981),(-5.363,2.902),14,.0034)
        # Leave the variable dark quadrilateral under the lip to the light.
        p.poly([(-6.392,4.231),(-6.44,4.29),(-5.75,4.403),(-5.495,4.257),(-5.268,4.201),
                (-5.277,4.167),(-6.402,4.168)],ink('364957',121))
        p.label(-5.009,3.502,.700,.115,drawing['serial'],'101922','cond')
        p.poly(local(-4.376,3.473,-37.45,[(-.160,-.024),(-.150,-.038),(.150,-.038),(.160,-.024),
               (.160,.024),(.150,.038),(-.150,.038),(-.160,.024)]),'26303a')
        for dx in [-.149,.149]:
            p.dot(*local(-4.376,3.473,-37.45,[(dx,0)])[0],.0044,'c9cec5')
        id_mark(p,-5.478,3.603,1.016)
        id_mark(p,-4.595,3.471,1.016)
        x,y=-4.968,3.157
        p.rect(x,y,.462,.265,drawing['white'])
        p.rect(x-.154,y,.155,.265,drawing['saffron'])
        p.rect(x+.154,y,.155,.265,drawing['green'])
        p.micro(-4.125,2.949,4,.146,112)
        p.rect(-5.608,3.482,.024,.012,drawing['metal'])
        p.dot(-5.494,3.29,.01,drawing['light'])
        p.hatch(-3.977,2.873,.15,.088,.012,True)
    p.save()
if __name__=='__main__':
    print_plate()
    pic=dest/'Tail.png'
    with Image.open(pic) as im:
        assert im.mode=='RGBA' and im.size==(2048,2048)
    print(hashlib.sha256(pic.read_bytes()).hexdigest())
