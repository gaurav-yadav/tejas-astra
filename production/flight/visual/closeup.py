"""More review lenses for the Mac visual passes. Uses the frozen capture setup.
Same arguments as photograph.py. Only affects this temporary background process.
"""
from pathlib import Path
import bpy
assert bpy.app.background
base=Path(__file__).with_name('photograph.py')
def additional_lenses(inside,outside,open_views):
    inside.update({
      'keypad':((3.004,0,2.510),(3.340,0,2.466),30,1560,1248),
      'keysHigh':((2.987,.196,2.573),(3.332,0,2.458),33,1592,1120),
      'bezelL':((3.02,.128,2.47),(3.396,.161,2.371),34,1504,1228),
      'bezelR':((3.02,-.128,2.47),(3.396,-.161,2.371),34,1504,1228),
      'bezelC':((3.085,.062,2.42),(3.37,0,2.296),39,1488,1264),
      'instrument':((2.885,.058,2.543),(3.395,0,2.377),67,1984,1184),
      'shelfL':((3.088,.115,2.55),(3.31,.21,2.26),33,1592,1120),
      'shelfR':((3.088,-.115,2.55),(3.31,-.21,2.26),33,1592,1120),
      'feet':((3.008,.019,2.428),(3.392,0,2.213),70,1752,1024),
      'beltLow':((3.395,-.03,2.662),(3.018,-.013,2.333),63,1584,1088),
      'boot':((3.005,.125,2.551),(3.249,.001,2.259),49,1536,1180),
      'trimNearL':((2.967,.155,2.664),(3.207,.293,2.345),63,1584,1088),
      'trimNearR':((2.967,-.155,2.664),(3.207,-.293,2.345),63,1584,1088)})
    for side,sg in [('R',-1),('L',1)]:
        outside.update({
          'noseMarks'+side:((.098,sg,.031),(3.27,sg*.495,2.002),2.064,1760,955),
          'intake'+side:((.101,sg,.078),(1.242,sg*1.13,1.802),1.813,1680,914),
          'fin'+side:((-.08,sg,.05),(-4.871,.008*sg,3.52),3.77,1736,1064),
          'flash'+side:((.13,sg,.043),(-4.922,.008*sg,3.464),1.947,1560,940),
          'edge'+side:((-.41,sg*.135,1),(-4.674,sg*2.54,1.988),3.87,1808,922),
          'tipView'+side:((-.159,sg*.756,.89),(-4.42,sg*2.791,1.902),4.803,1640,904),
          'plateClose'+side:((1,sg*.11,.04),(-1.0,sg*.75,1.03),1.434,1512,1238),
          'spine'+side:((-.295,sg*.82,.673),(-3.75,sg*.433,2.46),5.813,1600,930),
          'keel'+side:((-.627,sg*.913,-.356),(-4.40,sg*.385,1.865),5.287,1640,940),
          'flank'+side:((.048,sg*1,.187),(-.1,sg*.17,2.112),14.31,2268,912),
          'aftTank'+side:((-.41,sg*.74,-.442),(-.471,sg*2.099,1.361),6.87,1680,926)})
    outside.update({
      'fromAft':((-.432,.001,1),(-3.07,0,2.01),9.387,2112,1128),
      'tyres':((.874,-.44,.127),(2.76,0,.358),.889,1420,1064),
      'noseCover':((.429,-.607,-.748),(3.24,0,1.131),3.799,1640,1090),
      'back':((-1,.001,.127),(-3.983,0,2.043),9.19,2176,1224),
      'ramp':((.916,-.52,.118),(-.291,0,1.828),10.233,2136,1134),
      'glassHigh':((.718,-.618,.672),(2.835,0,2.489),2.819,1840,1264)})
    open_views.add('glassHigh')

# Keep the original capture recipe and historical script hashes verifiable.
recipe=base.read_text()
hook='for item in jobs:split_job(item)'
assert recipe.count(hook)==1
recipe=recipe.replace(hook,"additional_lenses(inside,outside,open_views)\npaired.update(tankAftL='aftTankL',tankAftR='aftTankR')\n"+hook)
recipe=recipe.replace('script=sha(Path(__file__)),quality=quality','script=sha(Path(__file__)),base_recipe=sha(base),quality=quality')
exec(compile(recipe,str(base),'exec'))
