"""Use the same offline transport controls as the other motion studies.
The two cameras share one raster and a single timestamp. On a small screen
either view can also fill the available width independently."""
from pathlib import Path
import json,hashlib,argparse
arg=argparse.ArgumentParser()
arg.add_argument('--test',type=int,default=0)
n=arg.parse_args().test
base=Path('production/evidence/mac-visual-r32')
d=Path('.research/mac-visual-r32/motion')/f'test-{n}' if n else base
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
film=read(d/'film.json')
verified=read(d/'decode.json')
assert verified['encode']==sha(d/'film.json')
assert film['source']==read(base/'study.json')['sha256']==verified['source']
for way,spec in film['files'].items():
    assert sha(d/(way+'.mp4'))==spec['sha256']==verified['results'][way]['sha256']
chapters=[
    [25,'Together','Look at the two rims above the HUD. The narrow dark points follow the outer shoulder. The earlier bright points below it are now subdued.'],
    [34,'First separation','The moving bow starts to travel to the right. Keep the forward windscreen edge in sight.'],
    [49,'Halfway through the opening','Follow the two glossy side inserts, the trim below the crown and the trace on the glass.'],
    [65,'Raised rim','Two distinct arcs are visible. Choose the outside view to see how the edges separate above the sill.'],
    [73,'Open pause','The raised glass stays to starboard. Reflections can hide some of the small marks and overlap the seat.'],
    [97,'Returning','The same shoulder travels back with the glass. The dark rear face is the inner liner.'],
    [121,'Closing','Watch the marks near the crown and the far side of the bow as it crosses the fixed frame.'],
    [138,'Near the rim','At the end, the edges overlap in projection. The camera cannot establish a seal or physical fit.'],
    [145,'Closed','The illustrated canopy has returned. This is the end of the 121-frame review.']]
data=dict(key='canopy',revision=32,title='Two views of the moving canopy',kicker='Opening and return',
    about='Two views of one saved aircraft. Choose either view to enlarge it. The eye stays fixed, the exterior camera is orthographic and the sky differs between views. Motion and finish are provisional.',
    frames=film['scene_frames'],rate=film['rate'],layout=film['layout'],cell=film['cell'],holds=[],
    digest=film['source'],chapters=[row for row in chapters if row[0]in film['scene_frames']])
src=Path(__file__).resolve().parents[3]/'motion/player.template'
s=src.read_text()
s=s.replace('@@TITLE@@',data['title']).replace('/*RECORD*/',json.dumps(data,ensure_ascii=False,separators=(',',':')))
s=s.replace("const all=tr==='combined',names={whole:","const all=true,names={seat:'From the seat',outside:'From outside',whole:")
s=s.replace("v.style.top=i>=2?'-100%':'0'","v.style.top='0'")
s=s.replace('#window.focus video{width:200%;height:200%}',"""#window.focus video{width:200%;height:100%}
#window:not(.focus){aspect-ratio:32/9}
#window:not(.focus):fullscreen #clip{width:min(100vw,355.555556vh);height:min(100vh,28.125vw);aspect-ratio:32/9}
#window .quad:after{display:none}
@media(max-width:720px){#window .cap{font-size:10px;padding:2px 5px;left:5px;top:4px}#window .quad .cap:nth-child(2){left:calc(50% + 5px)}}""")
start=s.index("function support(f){")
end=s.index("function refresh(i){")
s=s[:start]+"""function support(f){
 const a=$('support'),n=[25,39,49,61,73,109,121,133,145].reduce((p,q)=>Math.abs(q-f)<Math.abs(p-f)?q:p)
 a.hidden=false;a.href='review.html#hold-'+String(n).padStart(4,'0')+'/change'
 a.textContent=(n===f?'Compare ':'Nearby view ')+n+' · 31 and 32 ↗'
}
"""+s[end:]
start=s.index("  let captions=")
end=s.index("  if(captions.join",start)
s=s[:start]+"""  let captions=(focus==='all'?data.layout:[focus]).map(k=>names[k])
"""+s[end:]
s=s.replace("$('source').href='../mac-visual-r'+data.revision+'/review.md'","$('source').href='review.html#forward-0001/change'")
s=s.replace('>Source study</a>','>Compare stills</a>')
(d/'travel.html').write_text(s)
print(d/'travel.html')
