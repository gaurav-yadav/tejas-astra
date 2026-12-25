"""V72 inner face. Broken edge light, grey pockets and rubs on the
back of the two existing perforated panels. Use the saved slot outlines
in V10-plate-source.json. Each face gets its own variation.
"""
import argparse
import json
from pathlib import Path
from math import hypot
from surface_art import Sheet
from plate_paint import position, rims, WIDTH, HEIGHT, SIZE


def side_paint(s,panel,side):
    # 0180 and 0242. Long changes in sheen beside the two raised folds.
    # The very small marks are illustrative. Do not paint extra holes.
    origin=.32 if side=='L' else .92
    for x0,x1 in ((.131,.092),(-.164,-.188)):
        for delta in (-.028,.028):
            a=(.381,origin+x0+delta)
            b=(.884,origin+x1+delta)
            s.line([a,b],.011,(130,155,109))
            s.line([a,b],.003,(97,163,92))
            for j in range(9):
                t=s.r.uniform(.065,.971)
                x=a[0]+t*(b[0]-a[0])
                z=a[1]+t*(b[1]-a[1])
                s.streak(x,z+.006,s.r.uniform(.023,.108),s.r.uniform(.004,.020),s.r.uniform(-21.,18.),-.004)
    for i,path in enumerate(rims(panel,side)):
        x=sum(p[0] for p in path)/len(path)
        y=sum(p[1] for p in path)/len(path)
        def collar(d):
            return [(a+d*(a-x)/hypot(a-x,b-y),b+d*(b-y)/hypot(a-x,b-y)) for a,b in path]
        edge=collar(.0018)
        s.line(edge+[edge[0]],.0074,(106,148,89))
        s.line(edge+[edge[0]],.0035,(163,82,148))
        # Only some opposing faces catch the light at any one time.
        for j in (s.r.randint(2,8),s.r.randint(12,17)):
            arc=(edge*2)[j:j+s.r.randint(3,7)]
            s.line(arc,.0041,(209,58,177))
            s.line(arc[1:],.0021,(231,71,157))
        s.streak(x-.007,y-.004,s.r.uniform(.055,.115),.028,13.+s.r.random()*15,.0)
    for y in (-.235,-.199,.025,.141):
        s.streak(.768,origin+y,-s.r.uniform(.192,.307),.045,14.,-.009)
        s.streak(.846,origin+y+.008,-.104,.013,-18.,.008)
    # Short scuffs where the shallow ribs and edge return catch light.
    for i in range(19):
        y=s.r.uniform(-.222,.128)
        x=s.r.uniform(.86,.892)
        s.line([(x,origin+y),(x+.003,origin+y+s.r.uniform(.004,.016))],
               s.r.uniform(.0012,.0029),(s.r.randint(161,229),76,143))


def main(directory):
    source=json.loads((directory/'V10-plate-source.json').read_text())
    s=Sheet((0,0,WIDTH,HEIGHT),SIZE,72114,scale=2)
    for side in 'LR':
        side_paint(s,source['SM_TJ_AirBrake_'+side],side)
    s.save(directory/'V72-inside.png',noise=(5.9,4.7,1.16),rough=2.1)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('art',type=Path)
    main(p.parse_args().art)
