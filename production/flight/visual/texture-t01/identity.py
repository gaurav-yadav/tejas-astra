"""Draw independent fin and door registrations from the existing Tejas lettering.
Optional Mac authoring step, with the project Python and the original system
typefaces. The checked-in texture sources are sufficient on other platforms.
"""
from pathlib import Path
import sys,json,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'r20'))
import print_fin as old

def draw(folder, dest):
    spec=json.loads((folder/'livery.json').read_text())
    code=spec['registration']
    assert re.fullmatch('LA-[0-9]{4}',code) and spec['door_digits']==code[-2:]
    temp=dest/'Liveries'/folder.name
    common=dest/'Textures'/spec['trim']
    temp.mkdir(exist_ok=True,parents=True)
    common.mkdir(exist_ok=True,parents=True)
    art=old.drawing
    art.update(out=common,serial=code.replace('-',' - '),digits=code[-2:])
    base=art['Plate']
    # Intercept only the variable letters. Keep existing registration points and
    # both UV islands exactly as in the original drawing. No source pixels read.
    class Plate(base):
        def __init__(self,*args,**kw):
            super().__init__(*args,**kw)
            self.identity=base(*args,**kw)
        def label(self,x,y,w,h,t,*args,**kw):
            if t in (art['digits'],art['serial']):
                self.identity.set(self.side)
                self.identity.label(x,y,w,h,t,*args,**kw)
            else: super().label(x,y,w,h,t,*args,**kw)
        def save(self):
            art['out']=temp
            self.identity.save()
            art['out']=common
            super().save()
    old.Plate=art['Plate']=Plate
    art['rng'].seed(17)
    old.print_plate()
    art['covers']()
    old.Plate=art['Plate']=base

if __name__=='__main__':
    src=Path('production/art/Tejas-Mk1')
    out=Path('.research/texture-t01/drawing')
    for folder in sorted((src/'Liveries').iterdir()):
        if (folder/'livery.json').exists():
            draw(folder,out)
