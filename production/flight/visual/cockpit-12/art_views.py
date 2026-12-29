"""Paired V83–V84 captures. Use a separate background session for neutral material."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import controls
import study
import reverse

# Each side of a pair uses the same camera, samples and device.
GROUPS = {
    'pilot': (3440,40,('lap.day','pilot.day','left.day','right.day','instruments.day')),
    'seated': (2072,40,('portIdle.day','portFull.day','starboardBank.day','stick.day','limitDown.day')),
    'feet': (1856,40,('feet.day','toeL.day','toeR.day','trays.day','feet.rake')),
    'bank': (1744,40,('closeR.day','raised.day','frontBank.day','edgeBank.day','rightTop.day')),
    'left': (1744,40,('closeL.day','trim.day','skirtL.day','skirtR.day','railLeft.day','railRight.day')),
    'throttle': (1656,36,('grip.day','head.day','idle.day','slot.day','grip.rake')),
    'centre': (1744,36,('centre.day','boot.day','clearance.day','pull.day','push.day','rollL.day','rollR.day')),
    'light': (1904,40,('lap.night','bank.day','bank.night','bank.rake','grip.night','seatGuide.day')),
    'reverse': (1512,32,reverse.JOBS),
    'neutral': (1432,32,('return.day','below.day','corner.day','profile.day')),
}
JOBS = tuple(job for _,_,batch in GROUPS.values() for job in batch)
DETAIL = {
    'toeL': ((3.258,.078,2.252),(3.434,.138,2.192),.186,1.28),
    'toeR': ((3.258,-.078,2.252),(3.434,-.138,2.192),.186,1.28),
    'trays': ((3.152,-.017,2.384),(3.366,0.,2.165),.435,1.64),
    'closeR': ((3.108,-.093,2.490),(3.309,-.222,2.269),.334,1.261),
    'raised': ((3.173,-.140,2.419),(3.338,-.225,2.292),.137,1.45),
    'frontBank': ((3.297,-.251,2.384),(3.198,-.231,2.266),.134,1.34),
    'edgeBank': ((3.229,-.083,2.345),(3.199,-.225,2.268),.204,1.37),
    'rightTop': ((3.219,-.17,2.668),(3.21,-.242,2.257),.305,.718),
    'closeL': ((3.132,.1,2.544),(3.303,.223,2.278),.317,1.21),
    'trim': ((3.193,.12,2.437),(3.336,.231,2.274),.178,1.44),
    'railRight': ((3.165,-.208,2.535),(3.207,-.332,2.349),.238,1.64),
    'railLeft': ((3.041,.143,2.545),(3.089,.33,2.336),.238,1.64),
    'head': ((3.079,.17,2.492),(3.219,.232,2.367),.119,1.4),
    'return': reverse.DETAIL['reverse'],
    'below': ((3.351,.019,2.282),(3.245,.002,2.321),.113,1.38),
    'corner': ((3.331,-.085,2.295),(3.240,-.002,2.323),.122,1.38),
    'profile': ((3.248,-.130,2.315),(3.232,0,2.320),.135,1.38),
}
# Approximate DDR portrait fit using visible display corners. Unknown optics.
PORTRAIT = ((2.7083,.0298,2.9017),-5.3287,46.5573,8.1789,47.7254)


def neutral(render):
    """Show the actual cap and stem with the same flat-colour material."""
    import bpy
    look = render.look
    def fill(at,direction):
        if tuple(direction)==(.06,-.04,-.41):
            return look((3.327,.163,2.459),(-.091,-.164,-.128))
        if tuple(direction)==(.2,0,-.113):
            if at[1]<0:
                return look((3.331,-.071,2.248),(-.092,.07,.075))
            return look((3.324,.099,2.318),(-.081,-.082,.016))
        return look(at,direction)
    render.look = fill
    clay = bpy.data.materials.new('Neutral • unsaved inspection')
    if clay.node_tree is None:
        clay.use_nodes = True
    core = clay.node_tree.nodes['Principled BSDF']
    core.inputs['Base Color'].default_value = (.24,.24,.24,1.)
    core.inputs['Roughness'].default_value = .59
    for name in controls.geometry.MOVING:
        bpy.context.scene.objects[name].active_material = clay


def shoot():
    import bpy
    import render

    args = sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args = args[:-2]
    jobs = args[3:]
    if not (bpy.app.background and jobs and set(jobs)<=set(JOBS)):
        raise ValueError('Supply one camera group in a background copy')
    if set(jobs)<=set(reverse.JOBS):
        return reverse.shoot()
    if set(jobs)&set(reverse.JOBS):
        raise ValueError('Keep the C09 reverse rig separate')
    study.setup(render)
    render.DETAIL.update(DETAIL)
    render.PILOT['seatGuide'] = PORTRAIT
    render.JOBS = study.JOBS = JOBS
    if set(jobs)&set(GROUPS['neutral'][2]):
        if not set(jobs)<=set(GROUPS['neutral'][2]):
            raise ValueError('Run neutral material checks in their own Blender session')
        neutral(render)
    camera = render.camera
    def frame(view):
        if view=='seatGuide':
            bpy.context.scene.frame_set(73)
            pose,lens,_ = camera(view)
            return pose,lens,853/1280
        return camera(view)
    render.camera = frame
    study.capture(render)
    for job in jobs:
        dest = Path(args[0])/(job+'.json')
        record = json.loads(dest.read_text(encoding='utf8'))
        record.update(views=render.sha(Path(__file__)),neutral=job in GROUPS['neutral'][2])
        dest.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
