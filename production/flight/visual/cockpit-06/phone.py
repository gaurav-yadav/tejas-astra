"""Build the phone proof from reviewed Cycles JPEGs with ReportLab and Pillow."""
from pathlib import Path
from io import BytesIO
from PIL import Image
from reportlab import rl_config
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from pypdf import PdfReader

rl_config.useA85=False
gallery=Path('production/evidence/cockpit-06')
out=gallery/'Daylight.pdf'
W,H=390,708
pdf=Canvas(str(out),pagesize=(W,H),pageCompression=1,invariant=True)
pdf.setTitle('Tejas Mk1 | Daylight cockpit review')
pdf.setAuthor('Tejas Astra')
ink='#f3f6f5'
muted='#b0bec6'
cyan='#94ddc6'
line='#37444e'
accent='#eeba71'
pages=[]

def text(x,y,s,size=12,colour=ink,font='Helvetica',right=False):
    pdf.setFillColor(HexColor(colour))
    pdf.setFont(font,size)
    width=pdf.stringWidth(s,font,size)
    assert width<=W-2*18,(s,width)
    pdf.drawString(x-width if right else x,H-y,s)

def rule(y):
    pdf.setStrokeColor(HexColor(line))
    pdf.setLineWidth(.5)
    pdf.line(19,H-y,W-19,H-y)

def begin(title,section):
    pages.append(title)
    pdf.setFillColor(HexColor('#10161c'))
    pdf.rect(0,0,W,H,fill=1,stroke=0)
    text(19,26,'TEJAS   /   MK1',10,cyan,'Helvetica-Bold')
    text(371,26,section.upper(),10,muted,'Courier-Bold',True)
    rule(39)
    text(18,78,title,27,ink,'Helvetica-Bold')
    pdf.bookmarkPage(str(len(pages)))
    pdf.addOutlineEntry(title,str(len(pages)))

def finish():
    rule(665)
    text(19,688,'COCKPIT STUDY    /    06',10,muted,'Courier')
    text(371,688,f'{len(pages):02}   /   07',10,cyan,'Courier-Bold',True)
    pdf.showPage()

def photo(source,x,y,w,h,centre=(.5,.5)):
    # Frame the render for a phone page. Preserve aspect and colour.
    path=gallery/(source+'.jpg')
    with Image.open(path) as img:
        scale=max(w/img.width,h/img.height)
        dw,dh=img.width*scale,img.height*scale
        img.thumbnail((round(dw*4),round(dh*4)),Image.Resampling.LANCZOS)
        buf=BytesIO()
        img.save(buf,'JPEG',quality=92,subsampling=0,optimize=True)
        buf.seek(0)
    pdf.saveState()
    clip=pdf.beginPath()
    clip.rect(x,H-y-h,w,h)
    pdf.clipPath(clip,stroke=0)
    pdf.drawImage(ImageReader(buf),x+(w-dw)*centre[0],H-y-h+(h-dh)*(1-centre[1]),dw,dh)
    pdf.restoreState()

def single(title,section,source,label,lines):
    begin(title,section)
    photo(source,0,101,W,W)
    text(19,526,label.upper(),11,cyan,'Courier-Bold')
    for i,s in enumerate(lines):text(19,558+i*22,s,15)
    finish()

def pair(title,section,items,note):
    begin(title,section)
    for n,(label,source,centre) in enumerate(items):
        y=105+n*265
        text(19,y,label,12,accent if n==0 else cyan,'Helvetica-Bold')
        photo(source,19,y+11,352,225,centre)
    for i,s in enumerate(note):text(19,631+16*i,s,12.5,muted)
    finish()

single('Daylight keypad','01  /  Centre panel','satin/closeup.noon','Graphite plum  /  blue  /  green',[
    'The number keys have a darker satin finish.',
    'Fine scuffs break up the moulded surface.',
    'All 38 keys retain their shape and spacing.'])
pair('Number keys','02  /  Same lighting',[
    ('Earlier finish', 'phone/pad.sun',(.5,.51)),
    ('With handling marks', 'satin/pad.sun',(.5,.51))],[
    'Compare the 4, 5 and 6 keys under the same warm light.',
    'Look for short scratches and polished contact areas.'])
single('Left display','03  /  MFD','satin/screen.noon','Grey inserts  /  satin edges',[
    'Square buttons show wear at the edges.',
    'The dark wells and individual round controls',
    'remain visible beside the glass. The display',
    'shows a fictional test page.'])
pair('Warning border','04  /  Selected paint',[
    ('Yellow and black  /  in shade', 'selected/warning.shade',(.5,.49)),
    ('Beside the right display', 'selected/plinth.warm',(.5,.25))],[
    'The diagonal border frames the divided red lens.',
    'The insert stays dark in daylight.'])
pair('Left panel accents','05  /  Reflected light',[
    ('Split windows  /  amber and muted green','markings/caution.sun',(.5,.91)),
    ('Lower detail  /  red centre and yellow ring','markings/guard.rim',(.5,.61))],[
    'The accent colours come from the surfaces themselves.',
    'They do not indicate an active warning.'])
pair('Night check','06  /  Existing lighting',[
    ('Keypad','daylight/panel.night',(.5,.48)),
    ('Multifunction display','daylight/glass.night',(.5,.47))],[
    'The day tint switches off for this lighting preset.',
    'The original illumination controls remain in place.'])
pair('In the cockpit','07  /  Full assembly',[
    ('Upper instruments','selected/row.noon',(.5,.51)),
    ('Oblique view','selected/sweep.warm',(.5,.48))],[
    'Blender Cycles renders from a separate V80 copy.',
    'Colours are estimates. DCS appearance is unverified.'])
pdf.save()
check=PdfReader(out)
assert len(check.pages)==len(pages)==7
for title,page in zip(pages,check.pages):
    assert title in page.extract_text()
print(len(pages),'pages',out.stat().st_size,'bytes')
