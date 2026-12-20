"""Apply only a local image-plane translation. The aircraft, scale, focal
length and direction stay fixed. Publish the unshifted versions beside these.
"""
import hashlib
from pathlib import Path
path=Path(__file__).with_name('sky.py')
assert hashlib.sha256(path.read_bytes()).hexdigest()=='174b89253b0923deeed558001330062c9a8ef805bf8b81f817f3cdcad2bbdf4b'
# Approximate native crop picks on the original, full-airframe projections.
# Bow top, lower bow, back at sill, rear arc, and dorsal tab where separable.
pick={
    'M':{'photo':[(287,136),(381,409),(667,368),(723,236),(765,162)],
         'study':[(124,136),(203,402),(505,366),(537,230),(580,170)],'translation':(170,6)},
    'R':{'photo':[(588,201),(517,337),(197,302),(226,188),(162,168)],
         'study':[(666,228),(633,364),(290,333),(322,225),(244,224)],'translation':(-91,-31)},
    # The existing open viewpoint is high. Register to the raised front
    # rim itself for its surface detail, with weaker fit to the fixed bow.
    'B':{'photo':[(101,265),(94,202),(309,73),(456,94)],
         'study':[(133,191),(121,156),(340,4),(465,40)],'translation':(-28,62)}}
marker='        r.resolution_x=c.width'
change="""        opt=pick[k]
        dx,dy=opt['translation']
        d.shift_x-=dx/w
        d.shift_y+=dy/w
"""
code=path.read_text().replace(marker,change+marker).replace('m=dict(lens=k,','m=dict(anchors=opt,lens=k,')
exec(compile(code,str(path),'exec'))
