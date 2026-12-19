"""A separate hand-read of the apparent height budget, in the original crops.
No retargeting or changes to any camera. Root of the existing checkout only.
"""
from profile_delta import *
from math import hypot
from PIL import Image
from html import escape
from pathlib import Path
import json
dst=variant('09')
source=read(dst/'pictures.json')
cases={}
labels=['Crown','Rear foot','Rim','Main hub','Tyre contact','Solid nose']
def measure(pos):
    a,b,c,d,e,n=pos
    x,y=n[0]-c[0],n[1]-c[1];w=hypot(x,y)
    def offset(u,v):return round(((u[0]-v[0])*y-(u[1]-v[1])*x)*(1 if x>0 else -1)/w,2)
    return dict(vertical=[round(v[1]-u[1],2)for u,v in zip(pos,pos[1:5])]+[round(e[1]-a[1],2)],
       perpendicular=[offset(u,v)for u,v in zip(pos,pos[1:5])]+[offset(a,e)],solid_chord=round(w,2))
for key,nearX,nearY in [('runR',509,452),('runL',747,362)]:
    q=profiles.d['views'][key]; side=key[-1]
    offset=q['crop_xywh'][:2]; div=q['display_divisor']
    def loc(p):return [float(round(x,3))for x in (np.array(p)-offset)/div]
    fields=['fin','foot','rim','main'+side,'radome']
    a=[loc(q['points'][f])for f in fields]
    b=[loc(profiles.projection(q,new[f]))for f in fields]
    a.insert(4,[nearX,nearY])
    # Near-side contact proxy from the same model hub, using the measured contact height.
    z=list(new['main'+side]);z[2]=new['fin'][2]-data['changes']['fin']['contact_to_crown']
    b.insert(4,loc(profiles.projection(q,z)))
    cases[key]=dict(title='R21 · Starboard' if side=='R' else 'L21 · Port',serial='LA-5021',
      photo='../../../References/Finish-19f/'+q['file'],study='v09/'+key+'@1-day.png',crop=q['crop_xywh'],
      grid=[int(x/div)for x in q['crop_xywh'][2:]],ref=a,art=b,allowance=3)
cases['hal']=dict(title='H · Factory apron',serial='LA-5018',photo='../../../References/Finish-19/HAL-LA5018.jpg',
    study='v09/hal-day.png',crop=[0,400,2304,840],grid=[1152,420],
    ref=[[982,57],[1013,192],[1044,244],[735,353],[735,378],[88,255]],
    art=[[996,61],[1015,177],[1054,233],[730,355],[730,381],[95,256]],allowance=4)
for k,e in cases.items():
    e['readings']={s:measure(e[s])for s in ['ref','art']}
    e['sha256']={s:digest(dst/e[s])for s in ('photo','study')}
    assert e['sha256']['photo']==source['references'][e['photo']]
    assert e['sha256']['study']==source['art'][e['study']]['sha256']
    print(k,[(s,r['vertical'],r['perpendicular'])for s,r in e['readings'].items()])
info=dict(sha256=data['sha256'],script=digest(Path(__file__)),labels=labels,cases=cases,
     note='Hand-read positions on the original crops. R21 and L21 use the original 08 camera and projected 09 landmarks. Their tyre contact proxy is the hub projected at contact Z. H is picked directly by eye. All values are pixels. Perpendicular to solid nose to rim is a sensitivity view only. Neither represents a true vertical or a physical height.')
(dst/'height.json').write_text(json.dumps(info,indent=1)+'\n')
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tejas Mk1 · Checking the height</title><style>
*{box-sizing:border-box}body{margin:0 auto;padding:22px clamp(12px,4vw,65px) 32px;background:#0c141b;color:#ebf2f6;max-width:1900px;font:16px/1.5 -apple-system,system-ui,sans-serif}
nav,header,.tools{display:flex;align-items:center;flex-wrap:wrap;gap:14px}header{justify-content:space-between;border-bottom:1px solid #40515f;padding-bottom:15px}header b{font:15px ui-monospace,monospace;letter-spacing:.1em;color:#98e6d7}h1{font-size:clamp(24px,3.25vw,43px);letter-spacing:-.04em;margin:25px 0 3px;line-height:1.1}
p{color:#b8cbd4;max-width:92ch;margin:9px 0 20px}a{color:#a5eede;text-underline-offset:4px}
button{font:inherit;color:inherit;background:#152532;border:1px solid #405c6f;border-radius:6px;padding:6px 11px;cursor:pointer}
button[aria-pressed=true]{background:#99f0db;color:#092929;border-color:#99f0db}
.tools{margin:15px 0 7px;gap:8px}.tools label{margin-left:auto}
main{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:10px 0 14px}figure{margin:0}figcaption{margin:7px 0 5px;color:#b8cad6;font-size:.95rem}
.crop{position:relative;background:#172530;overflow:hidden}.crop img{position:absolute;height:auto}.crop svg{width:100%;height:100%;position:absolute;left:0;top:0}
.hide svg{display:none}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:.96rem}
td,th{padding:8px 15px;text-align:right;border-bottom:1px solid #2e424f;white-space:nowrap}th:first-child,td:first-child{text-align:left;padding-left:0}
th{font-size:.9rem;color:#aec3cf}tr:last-child td{font-weight:650;color:#98e6d7}footer{border-top:1px solid #40515f;padding-top:10px}small{color:#adbdcb}
@media(max-width:850px){main{grid-template-columns:1fr}.tools label{margin-left:0}td,th{padding:6px}body{font-size:15px}}
</style>
<header><b>TEJAS MK1　 /　 09</b><nav><a href="review.html">Comparison viewer</a><a href="review.md">Findings</a><a href="height.json">Readings</a></nav></header>
<h1>Where is the height?</h1><p>Compare the crown with the white tyre marker, then with the gold foot of the fin. The total height looks similar. The model has less fin above the fairing and more space below the metal rim.</p>
<div class="tools" id="buttons"></div><main></main>
<div class="scroll"><table><thead><tr><th>Apparent span</th><th>Photo · px</th><th>09 · px</th><th>Difference</th></tr></thead><tbody></tbody></table></div>
<p id="text"></p><footer><small>01 Crown　 02 Foot　 03 Rim　 04 Near hub　 05 Contact. All points describe these images. A shadow can obscure exact contact. The camera fit, wheel loading and body pitch are uncertain. The angled check uses the normal to the solid nose–rim line. The registered R21 and L21 positions use a proxy beneath the nearer hub. H is read by eye.</small></footer>
<script>
const D=DATA, $=s=>document.querySelector(s),keys=Object.keys(D.cases);
const toggle=document.createElement('label'); toggle.innerHTML='<input id="pins" type="checkbox" checked> Markers　 <input id="norm" type="checkbox"> Angle check';
for(let k of keys){let b=document.createElement('button');b.textContent=D.cases[k].title;b.dataset.k=k;b.onclick=()=>{location.hash=k;show()};$('#buttons').append(b)}
$('#buttons').append(toggle);toggle.onchange=show;
function show(){
 const k=keys.includes(location.hash.slice(1))?location.hash.slice(1):'runR',v=D.cases[k], [w,h]=v.grid, [x,y,a,b]=v.crop;
 document.querySelectorAll('button').forEach(t=>t.setAttribute('aria-pressed',t.dataset.k===k));
 $('main').classList.toggle('hide',!$('#pins').checked); $('main').innerHTML='';
 for(const m of ['ref','art']){
   let isPhoto=m==='ref',box=document.createElement('figure'),title=isPhoto?v.serial+' · photograph':'Visual 09 · LA-5097';
   box.innerHTML='<figcaption>'+title+'</figcaption><div class="crop" style="aspect-ratio:'+w+'/'+h+'"></div>';
   const c=box.lastChild,p=document.createElement('img');p.alt=title;
   p.onload=()=>Object.assign(p.style,{width:(isPhoto?100*p.naturalWidth/a:100)+'%',left:(isPhoto?-100*x/a:0)+'%',top:(isPhoto?-100*y/b:0)+'%'});
   p.onerror=()=>{c.textContent='Open this photo on the research Mac.'};p.src=isPhoto?v.photo:v.study;c.append(p);
   let html='<svg aria-hidden="true" viewBox="0 0 '+w+' '+h+'">';
   v[m].slice(0,5).forEach(([px,py],i)=>{
     let col=['#95ffe0','#ffd06b','#85d3ff','#f6cb9a','#fff'][i],dir=px<w/2?1:-1;
     let xx=px+dir*(i===1?114:i===3?85:58),yy=py+(i===3?-16:i===4?16:i===1?-16:0);
     html+='<path d="M'+px+' '+py+'L'+xx+' '+yy+'" stroke="#11212a" stroke-width="5"/><path d="M'+px+' '+py+'L'+xx+' '+yy+'" stroke="'+col+'" stroke-width="2"/><circle r="5" cx="'+px+'" cy="'+py+'" stroke="#152634" stroke-width="2" fill="'+col+'"/><circle r="16" cx="'+xx+'" cy="'+yy+'" stroke="#10212b" stroke-width="2" fill="'+col+'"/><text x="'+xx+'" y="'+(yy+6)+'" fill="#10212b" font-size="17" font-weight="700" text-anchor="middle">0'+(i+1)+'</text>';
   });
   c.insertAdjacentHTML('beforeend',html+'</svg>');$('main').append(box)
 }
 let axis=$('#norm').checked?'perpendicular':'vertical',P=v.readings.ref[axis],A=v.readings.art[axis];
 $('tbody').innerHTML=['Crown to rear foot','Foot to rim','Rim to hub','Hub to contact','Crown to contact'].map((s,i)=>{
   let d=Math.round(A[i]-P[i]);return '<tr><td>'+s+'</td><td>'+Math.round(P[i])+'</td><td>'+Math.round(A[i])+'</td><td>'+(d>0?'+':'')+d+'</td></tr>'}).join('');
 $('#text').textContent='Reading grid '+w+' × '+h+' px. Allow about '+v.allowance+' px per point, plus perspective and pose uncertainty. The difference is the study minus the photo. Rows round independently. The cameras stay fixed.';
}
window.onhashchange=show; show();
</script></html>"""
(dst/'height.html').write_text(html.replace('const D=DATA','const D='+json.dumps(info,ensure_ascii=False)))
