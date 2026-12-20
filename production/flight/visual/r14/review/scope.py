"""Inherit the studio from motion/capture, keeping lens positions identical on both files.
A front lamp control shot accompanies each set. No changes are saved in Blender."""
from pathlib import Path
import sys,json
import bpy
start=sys.argv.index('--')+4
queue=sys.argv[start:]
sys.argv[start:]=['wheel:145']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c

c.r.use_persistent_data=False
c.lenses['frontWell']=((.093,-.548,-1),(3.15,0,1.159),3.60)
c.lenses['stance']=((1,-.08,.121),(.251,.014,.945),4.91)
c.lenses['low']=((.20,-1,-.103),(.87,0,1.095),7.84)
c.lenses['fleet']=((-.51,-1,-.15),(.1,0,1.57),14.085)
c.lenses['depart']=((-.69,-1,-.061),(-.04,0,1.65),14.305)
c.lenses['king']=((.364,-1,-.193),(.65,0,1.12),7.46)
c.lenses['spin']=((.438,-1,.142),(-1.484,-1.389,.561),2.03)
for side,sgn in [('L',1),('R',-1)]:
    c.lenses['down'+side]=((.378,sgn,-.543),(.734,0,1.11),7.83)
    c.lenses['well'+side]=((.769,sgn*.517,-.703),(-1.333,sgn*.777,1.248),3.192)
    c.lenses['roller'+side]=((.512,sgn,.052),(2.71,sgn*.123,.586),2.136)
    c.lenses['main'+side]=((.4,sgn,-.071),(-1.45,sgn*1.165,.845),3.28)
    c.lenses['under'+side]=((.194,sgn,-.253),(.8,0,1.05),7.555)

for job in queue:
    k,span=job.split(':')
    for entry in span.split(','):
        nums=list(map(int,entry.split('-')))
        for n in range(nums[0],nums[-1]+1):
            assert 1<=n<=c.s.frame_end
            c.capture(k,n)
            filename=c.out/(k.replace('+','Pair').replace('!','Rake')+f'-{n:04d}.json')
            meta=json.loads(filename.read_text())
            assert meta['source']==c.info['sha256'] and meta['size'][0]==c.width
            if 'wrapper' in meta:assert meta['wrapper']==c.sha(__file__)
            else:
                meta.update(wrapper=c.sha(__file__),persistence=False)
                filename.write_text(json.dumps(meta,indent=1)+'\n')
assert c.sha(c.source)==c.info['sha256']
