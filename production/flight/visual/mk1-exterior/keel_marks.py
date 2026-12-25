"""V22 fixed belly finish. Original artwork in unrotated root X,Y.

Aviation Wall, frames with the 21 marking, detail/f20532, f20533 and f20535 (14:16 roll).
The four spots and the single short stroke persist across the roll.
f17478 (12:08.98) supports the paired side accents and quiet forward
field. Sizes, sheen, small returns and wear are estimates on the game skin.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFilter
from surface_art import BASE, Sheet


FILE = 'V22-keel.png'
BOUNDS = (-.50, -.96, 2.56, 1.92)
SIZE = (3072, 2304)


def field(sheet):
    """Feather inside the centre web, shoulders and fixed chin boundaries."""
    mask = Image.new('L', SIZE, 0)
    draw = ImageDraw.Draw(mask)

    def pixel(x, y):
        u, v = sheet.pt(x, y)
        return round(u / sheet.scale), round(v / sheet.scale)

    # f20532–33. Keep only the narrow band between the V13 chin,
    # bottom of each cheek and the start of the earlier slot group.
    edge = [(-.307,.205),(-.154,.232),(-.137,.436),(.044,.573),
            (.552,.557),(.788,.529),(1.158,.528),(1.265,.364),
            (1.448,.358),(1.689,.287)]
    outline = edge + [(x, -y) for x, y in reversed(edge)]
    draw.polygon([pixel(x, y) for x, y in outline], fill=255)
    return mask.filter(ImageFilter.GaussianBlur(9))


def brush(sheet):
    # Uneven, overlapping patches of satin. Leave the inherited pair of
    # hatch outlines, circular rims and their printed bars in the base.
    sheet.poly([(-.32, -.223), (.076, -.227), (.076, .022),
                (-.064, .054), (-.322, .025)], (164, 136, 128))
    sheet.poly([(.085, -.239), (.933, -.226), (.941, -.064),
                (.575, -.053), (.274, -.094), (.083, -.071)], (171, 120, 128))
    sheet.poly([(.117, .066), (.567, .053), (.959, .101),
                (.941, .256), (.111, .269)], (166, 134, 128))
    sheet.box(1.299, .109, .66, .262, (171, 123, 128), .041)
    sheet.box(1.189, -.121, .435, .122, (165, 138, 128), .036)
    sheet.img = sheet.img.filter(ImageFilter.GaussianBlur(sheet.p * .017))
    sheet.ink = ImageDraw.Draw(sheet.img)

    # A few changes of brush direction in the longer patches. The two
    # strong triangular shadows in the roll are deliberately omitted.
    for x, y, length, radius, weight, drift in (
        (.074, -.134, -.309, .041, 7, .009),
        (.192, .029, -.316, .035, 9, -.012),
        (.449, -.177, -.221, .018, 8, .004),
        (.478, .154, -.251, .034, 6, -.006),
        (.936, .041, -.382, .022, 9, -.013),
        (1.404, -.094, -.255, .034, 5, .004),
        (1.661, .196, -.443, .014, 8, -.003),
    ):
        sheet.streak(x, y, length, radius, weight, drift)
        for _ in range(5):
            sheet.streak(x + sheet.r.uniform(-.042, .009),
                         y + radius * sheet.r.uniform(-.93, .86),
                         length * sheet.r.uniform(.32, 1.07),
                         sheet.r.uniform(.0015, .0058),
                         sheet.r.uniform(-5, 6), drift * .55)


def borders(sheet):
    # Existing paint.py supplies transverse joins at .083, .946 and
    # 1.777. Let broken rub marks pick up the first two. V13 already
    # supplies the last division and its adjacent row of dots.
    sheet.line([(-.289, .243), (.054, .249), (.083, .249)],
               .0031, (133, 143, 108))
    sheet.line([(-.313, -.246), (-.111, -.245), (.078, -.241)],
               .0022, (143, 136, 111))
    sheet.line([(.089, -.211), (.089, -.138), (.089, -.101)],
               .0024, (179, 110, 135))
    sheet.line([(.147, .251), (.538, .246), (.912, .238),
                (1.288, .228), (1.664, .221)], .0036, (134, 147, 105))
    sheet.line([(.628, .242), (.933, .235), (1.283, .225)],
               .0016, (181, 114, 137))
    sheet.line([(.127, -.241), (.567, -.237), (.912, -.231)],
               .0022, (145, 139, 113))
    sheet.line([(1.122, -.226), (1.673, -.217)], .0019, (148, 137, 116))
    # The kink, thin stripe and worn ring are visible behind the four
    # dark spots. They do not coincide with the two old circular hatches.
    sheet.line([(.432, -.009), (.51, .027), (.535, .029), (.589, -.006)],
               .0068, (87, 149, 87))
    sheet.line([(.432, -.014), (.51, .022), (.536, .024), (.585, -.011)],
               .0038, (206, 84, 154))
    for y in (-.136,.11):
        sheet.box(.517,y,.021,.073,(126,153,119),.006)
        sheet.box(.513,y-.008,.005,.052,(106,145,109),.002)
        sheet.streak(.513,y,-.067,.014,11)
    sheet.line([(.324,-.356),(.328,-.172),(.329,-.109)],.0037,(153,136,114))
    sheet.line([(.335,.125),(.341,.228),(.343,.45)],.0038,(135,143,116))
    for x,y in ((.327,.012),(.795,-.001)):
        s=.93 if x>.5 else 1.
        for r,t,g,h in ((.041,181,99,137),(.038,136,155,111),
                        (.034,151,110,132),(.022,157,112,131)):
            sheet.ellipse(x,y,r*s,r*s,(t,g,h))
    sheet.ellipse(.327,.012,.029,.03,(188,91,134))
    sheet.dot(.329,.011,.017,95,'head',.71)
    sheet.line([(.303,-.007),(.312,-.013),(.32,-.015)],.003,(221,68,155))
    # Isolated rubbed paint just aft of the dark plate.
    sheet.line([(1.338,-.198),(1.333,-.063),(1.332,.112),(1.336,.166)],
               .0047,(197,97,132))
    sheet.line([(1.339,.018),(1.341,.067),(1.366,.079)],
               .006,(218,78,143))
    sheet.line([(1.569,-.145),(1.57,-.065)],.0065,(107,137,110))


def flecks(sheet):
    # In the nose-right belly view +Y runs down the image. A loose
    # diamond follows the aft ring. Keep the isolated lower dot separate.
    for x, y, r, tone in (
        (.881,.011,.0089,35),(.902,-.011,.0089,31),
        (.924,.012,.0088,32),(.902,.034,.0084,35),
        (.816,.125,.0075,77),(.31,-.086,.0086,65),
        (.33,.102,.009,58),(.691,.537,.009,35),(.103,.48,.008,53),
    ):
        sheet.ellipse(x, y, r * 1.29, r * 1.18, (151, 135, 120))
        sheet.ellipse(x, y, r, r * .95, (tone, 152, 84))
        sheet.ellipse(x + .001, y, r * .55, r * .54, (tone - 12, 142, 79))

    # The upper edge catches more light in f20532/33. Keep the dabs
    # irregular and subdued as the glints weaken in the oblique view.
    for x, y, r, value in (
        (-.177, -.083, .005, 197), (-.064, -.052, .006, 186),
        (.097, -.187, .009, 212), (.123, -.174, .004, 192),
        (.344, -.218, .006, 197), (.553, -.216, .007, 204),
        (.724, -.217, .0065, 211), (.909, -.221, .004, 182),
        (.926, -.123, .005, 196), (1.351, -.216, .004, 182),
        (1.624, -.121, .006, 195), (.117, .211, .004, 187),
        (.626, .229, .004, 183), (.869, .221, .005, 186),
        (1.648, .202, .0055, 194),
    ):
        sheet.ellipse(x, y, r * 1.18, r, (value, 110, 135))
        sheet.line([(x - r, y - r * .4), (x + r * .39, y + r * .2)],
                   r * .55, (value + 10, 105, 136))


def edge_rows(s):
    # The higher-contrast edge is the one visible at the top of the
    # f20533 crop. Short drags and rubbed lips interrupt the line.
    for sign in (-1,1):
        for x in (.077,.347,.644,1.34):
            side=sign*(.542 if x<.77 else .23)
            t0=sign*.188
            if x in (.077,.644):
                s.line([(x,t0),(x+.002,side)],.0031,(119,139,106))
                s.line([(x+.003,t0),(x+.004,side)],.0016,(195,112,132))
            for i in range(7 if x<.77 else 2):
                y=t0+(side-t0)*i/6
                u=x+s.r.uniform(-.004,.004)-.008
                s.dot(u,y,s.r.uniform(.0032,.0064),85,'flush',s.r.uniform(-.7,1.5))
                if s.r.random()>.43:
                    s.ellipse(u-.002,y-.003,.003,.002,(215,88,142))
                s.streak(u,y,-s.r.uniform(.026,.123),.0038,s.r.uniform(2,13),.003)
        for i in range(22):
            x=.08+i*.074
            y=sign*(.219+.016*(1-x))
            if i in (6,9,12,17):continue
            s.dot(x,y,s.r.uniform(.0033,.006),88,'small')
            if i%3==0:
                s.line([(x-.03,y+.001),(x-.007,y)],.0024,(197,91,139))
        # Paired dark points with a taper. A glancing reflection can
        # change their look. There is no strong evidence for their height.
        x=1.064
        y=sign*.163
        s.poly([(x-.006,y-.019),(x+.073,y-.012),(x+.109,y-.002),
                (x+.078,y+.01),(x+.002,y+.021)],(148,113,166))
        for j in range(18):
            u=j/18.
            span=1-u
            s.line([(x+.091*u,y-.017*span),(x+.092*u,y+.016*span)],
                   .0061,(174+int(23*span),105,137+int(76*span)))
        s.poly([(x+.009,y-.014),(x+.078,y-.005),(x+.100,y-.002),
                (x+.018,y+.002)],(209,79,214))
        s.line([(x+.009,y+.015),(x+.055,y+.012),(x+.084,y+.004)],
               .005,(112,128,113))
        s.line([(x+.009,y-.015),(x+.031,y-.011),(x+.065,y-.007)],
               .0031,(220,75,193))
        s.ellipse(x,y,.012,.016,(123,131,104))
        s.ellipse(x-.001,y,.009,.014,(23,175,48))
        s.ellipse(x-.004,y-.002,.006,.008,(13,181,32))
        s.streak(x+.012,y,-.122,.013,8,.003)
    for x,y in ((.071,-.513),(.618,-.219),(.653,-.183),(.224,-.365),
                (.352,-.043),(1.225,-.177),(1.353,.075),(1.042,-.204)):
        s.box(x,y,.014,.008,(232,58,165),.002)
        s.line([(x-.006,y-.002),(x+.002,y+.016)],.005,(247,67,154))
    # Small zones on either side of the centre patch, with unequal
    # head sizes and unequal reflections. Keep the sharpest point dark.
    for x,y,sign in ((.187,-.409,-1),(.238,.469,1)):
        s.line([(x-.062,y+.062),(x-.062,y-.057),(x+.077,y-.057),
                (x+.077,y+.061),(x-.062,y+.062)],.003,(128,129,104))
        s.dot(x,y,.025,25,'cup',-.48)
        s.ellipse(x,y,.013,.015,(15,172,61))
        for j in (-1,1):
            for i in (-1,0,1):s.dot(x+j*.056,y+i*.044,.005,95,'head',j*.9)
        s.line([(x-.021,y+.025),(x+.008,y+.031),(x+.021,y+.031)],
               .007,(205,87,149))
        s.streak(x-.012,y,-.151,.025,18,.008)
    s.box(.193,-.371,.072,.020,(132,85,151),.005)
    s.box(.191,-.367,.067,.012,(244,49,191),.004)
    s.ellipse(.226,-.358,.006,.006,(252,42,197))
    # Pale scratches collected in small runs. A handful of distinctly
    # darker heads, close to the point of the chevron, soften the motif.
    for u,v in ((.461,-.047),(.527,-.016),(.58,-.042),(.389,-.062),
                (.421,.005),(.521,.062),(.561,.033),(.313,-.052),
                (.703,-.211),(.639,-.22),(.106,-.474),(.26,-.373)):
        s.dot(u,v,.007,63,'head',s.r.random()*1.25)
        s.ellipse(u-.002,v-.004,.004,.003,(218,90,147))
    for a,b in ((.074,-.458),(.219,-.313),(.348,.133),(.623,-.199),
                (1.33,.019),(1.358,-.186),(1.421,.192),(.537,-.14)):
        for i in range(8):
            xx=a+s.r.uniform(-.009,.006)
            yy=b+s.r.uniform(-.061,.062)
            s.line([(xx,yy),(xx-.003,yy+s.r.uniform(.002,.015))],
                   s.r.uniform(.0013,.0047),(s.r.randint(175,221),81,141))


def main(art):
    target = Path(art) / FILE
    sheet = Sheet(BOUNDS, SIZE, 210533)
    brush(sheet)
    borders(sheet)
    flecks(sheet)
    edge_rows(sheet)
    # Sheet.save resolves the queued streaks and grain over the whole sheet.
    # Apply the footprint last so even the roughness is neutral at the edges.
    sheet.save(target, noise=(2.44, 1.56, .67), rough=1.31)
    with Image.open(target) as paint:
        extent = field(sheet)
        finish = Image.composite(paint, Image.new('RGB', SIZE, BASE), extent)
    # Clear the repeated printed rectangles and rings only between
    # the photographed joins. Use a feather to retain the side art.
    finish.putalpha(extent)
    finish.save(target, compress_level=6)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.research/mk1-exterior/art')
