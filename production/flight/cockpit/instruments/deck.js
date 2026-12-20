/* Offline presentation. The camera, foreground and occlusion come from
   the Blender study. The changing faces are projected behind that plate. */
(function() {
  'use strict'
  const $=id=>document.getElementById(id)
  const all=selector=>Array.from(document.querySelectorAll(selector))
  const order=['left','centre','right']
  const cases=['level','climb','descent','zero','lost','restored','partial','approach']
  const chapters=[[1,'Parked'],[73,'Canopy'],[169,'Taxi'],[217,'Climb'],[289,'Gear up'],
    [373,'Bank'],[403,'North'],[517,'Gear down'],[589,'Rollout'],[657,'Stop']]
  const states=[[1,'Parked'],[25,'Canopy opening'],[73,'Canopy open'],[97,'Canopy closing'],
    [145,'Ground roll'],[193,'Unloading'],[217,'Climb'],[241,'Gear retracting'],[337,'Stowed'],
    [349,'Bank through north'],[445,'Descending'],[469,'Gear extending'],[565,'Approach'],
    [577,'Air brakes opening'],[601,'Raised on rollout'],[625,'Air brakes closing'],[657,'Parked']]
  const fields=[
    ['iasKt','IAS','KT',0,600],['altFt','Barometric altitude','FT',-500,35000],
    ['pitchDeg','Pitch','°',-45,45],['bankDeg','Bank','°',-90,90],
    ['headingDeg','Heading','°',0,359],['verticalSpeedFpm','Vertical speed','FT/MIN',-3000,3000],
    ['rpmPct','Engine','%',0,100],['fuelKg','Fuel','KG',0,3000]
  ]
  const title=s=>s.charAt(0).toUpperCase()+s.slice(1)
  const clamp=(f,lo=1,hi=673)=>Math.max(lo,Math.min(hi,f))
  const label=(node,value)=>node.setAttribute('aria-pressed',String(value))
  const at=(list,f)=>list.reduce((prev,k)=>k[0]<=f?k:prev,list[0])
  const fixed=Object.create(null), legs=Object.create(null)
  let frame=1, data, selected, view, focus, playing=false, anchor, baseFrame
  let page='flight', tick=0, custom=false
  function button(group,text,fn){
    const b=document.createElement('button')
    b.innerHTML=text
    b.addEventListener('click',fn)
    $(group).append(b)
    return b
  }
  for(const [n,name] of chapters){
    const b=button('jump','<span>'+String(n).padStart(3,'0')+'</span>'+name,()=>seek(n))
    b.dataset.frame=n
  }
  cases.forEach((k,i)=>{
    const b=button('cases','<span>'+(i+1)+'</span>'+title(k),()=>preset(k))
    b.dataset.case=k
  })

  // Project a square to the four *measured* camera-space corners in
  // register.js. Perspective changes with the real plane and the gaze.
  function project(points,width,height){
    const [[a,b],[c,d],[e,f],[g,h]]=points.map(([x,y])=>[x*width,y*height])
    const x1=c-e,x2=g-e,dx=a-c+e-g
    const y1=d-f,y2=h-f,dy=b-d+f-h
    const det=x1*y2-x2*y1
    const u=(dx*y2-x2*dy)/det, v=(x1*dy-dx*y1)/det
    const n=768
    const m=[(c-a+u*c)/n,(d-b+u*d)/n,0,u/n,
             (g-a+v*g)/n,(h-b+v*h)/n,0,v/n,0,0,1,0,a,b,0,1]
    return 'matrix3d('+m.join(',')+')'
  }
  const screens=document.querySelector('.screens')
  function position(){
    if(view==='faces'){
      for(const k of order)$(k).style.removeProperty('transform')
      return
    }
    const {width,height}=screens.getBoundingClientRect()
    for(const k of order){
      $(k).style.transform=project(TejasSeat[view].corners[k],width,height)
    }
  }
  new ResizeObserver(position).observe(screens)

  function chooseView(key){
    if(!['faces','close','forward'].includes(key))key='faces'
    view=key
    $('deck').dataset.view=key
    for(const b of all('[data-view] button[data-focus]'))label(b,b.dataset.focus===focus)
    for(const b of all('button[data-view]'))label(b,b.dataset.view===key)
    $('plate').hidden=key==='faces'
    $('seat-note').hidden=key==='faces'
    if(key!=='faces')$('plate').src=key+'.webp'
    position()
  }
  function focusOn(key){
    if(!order.includes(key))return
    focus=key
    for(const k of order)$(k).classList.toggle('active',k===focus)
    for(const b of all('[data-focus]'))label(b,b.dataset.focus===focus)
  }
  for(const b of all('button[data-view]'))b.onclick=()=>chooseView(b.dataset.view)
  for(const b of all('[data-focus]'))b.onclick=()=>{focusOn(b.dataset.focus);chooseView('faces')}
  for(const k of order)$(k).onclick=()=>{if(view!=='faces'){focusOn(k);chooseView('faces')}}

  function reading(k,unit){
    const x=data[k]
    return Number.isFinite(x)?Math.round(x)+' '+unit:'unavailable'
  }
  function describe(){
    const r=reading
    const perLeg=['left','nose','right'].map(k=>k+' '+(data.gear[k]||'unknown')).join(', ')
    const desc={
      left:'Indicated speed '+r('iasKt','knots')+', altitude '+r('altFt','feet')+
           ', pitch '+r('pitchDeg','degrees')+', bank '+r('bankDeg','degrees'),
      centre:'Heading '+r('headingDeg','degrees')+', gear '+perLeg,
      right:'Vertical speed '+r('verticalSpeedFpm','feet per minute')+
            ', engine '+r('rpmPct','percent')+', fuel '+r('fuelKg','kilograms')
    }
    for(const k of order)$(k).setAttribute('aria-label','Test data. '+(page==='flight'?desc[k]:'Page unavailable.'))
  }
  function draw(){
    const b=Number($('brightness').value)
    $('intensity').value=b+'%'
    for(const k of order)TejasFaces.draw($(k),k,data,page,b/100)
    const key=selected?title(selected):custom?'Custom inputs':at(states,frame)[1]
    $('state').textContent=key+(page==='flight'?'':' · Page off')
    $('frame').value=String(frame)
    $('frameNo').textContent=selected?'Preset '+(cases.indexOf(selected)+1)+' / 8':
      custom?'Manual':'F '+String(frame).padStart(3,'0')+' / 673 · '+((frame-1)/24).toFixed(1)+' s'
    $('frame').setAttribute('aria-valuetext','Frame '+frame+', '+at(states,frame)[1])
    for(const b of all('[data-case]'))label(b,b.dataset.case===selected)
    for(const b of all('[data-frame]')){
      label(b,!selected&&!custom&&+b.dataset.frame===at(chapters,frame)[0])
    }
    label($('page'),page!=='flight')
    describe()
    if($('manual').open)showInputs()
  }
  function stop(){
    playing=false
    cancelAnimationFrame(tick)
    $('play').innerHTML='<span aria-hidden="true">▶</span> Play'
    $('play').setAttribute('aria-label','Play sequence')
  }
  function move(f){
    selected=null
    custom=false
    frame=clamp(Math.round(f))
    data=TejasSamples.frame(frame)
    draw()
  }
  function seek(f){
    stop()
    page='flight'
    move(f)
  }
  function play(){
    if(playing){stop();return}
    if(selected||custom||frame===673)seek(1)
    playing=true
    anchor=performance.now()
    baseFrame=frame
    $('play').innerHTML='<span aria-hidden="true">Ⅱ</span> Pause'
    $('play').setAttribute('aria-label','Pause sequence')
    function animate(now){
      if(!playing)return
      const next=clamp(baseFrame+Math.floor((now-anchor)*.024*Number($('rate').value)))
      if(frame!==next)move(next)
      if(next>=673)stop()
      else tick=requestAnimationFrame(animate)
    }
    tick=requestAnimationFrame(animate)
  }
  function preset(key){
    const sample=TejasSamples.preset(key)
    stop()
    frame=1
    selected=key
    custom=false
    data=sample
    page='flight'
    draw()
  }
  function changePage(){
    page=page==='flight'?'unassigned':'flight'
    draw()
  }
  function changeInputs(){
    stop()
    selected=null
    custom=true
    page='flight'
    const next={gear:{}}
    for(const [k] of fields)next[k]=fixed[k].on.checked?Number(fixed[k].slider.value):null
    for(const k in legs)next.gear[k]=legs[k].value||null
    data=next
    draw()
  }
  function showInputs(){
    for(const [k,,unit] of fields){
      const {slider,on,value}=fixed[k]
      on.checked=Number.isFinite(data[k])
      slider.disabled=!on.checked
      if(on.checked)slider.value=data[k]
      value.value=reading(k,unit)
    }
    for(const k in legs)legs[k].value=data.gear[k]||''
  }
  for(const [key,name,unit,min,max] of fields){
    const box=document.createElement('div')
    box.innerHTML='<label><input type="checkbox" aria-label="Use '+name+'">'+name+
      '<output for="'+key+'"></output></label><input id="'+key+'" type="range" min="'+min+
      '" max="'+max+'" step="1" aria-label="'+name+' in '+unit+'">'
    $('inputs').appendChild(box)
    const on=box.querySelector('[type=checkbox]'),slider=$(key),value=box.querySelector('output')
    slider.oninput=changeInputs
    on.onchange=changeInputs
    fixed[key]={on,slider,value}
  }
  for(const k of ['left','nose','right']){
    const label=document.createElement('label')
    label.innerHTML=title(k)+' gear <select><option value="down">Down</option>'+
      '<option value="transit">Transit</option><option value="up">Up</option>'+
      '<option value="">Unknown</option></select>'
    legs[k]=label.querySelector('select')
    legs[k].onchange=changeInputs
    $('gear').appendChild(label)
  }
  $('manual').ontoggle=()=>{if($('manual').open)showInputs()}
  $('brightness').oninput=draw
  $('play').onclick=play
  $('frame').oninput=()=>seek(+$('frame').value)
  $('reset').onclick=()=>seek(1)
  $('rate').onchange=()=>{baseFrame=frame;anchor=performance.now()}
  $('page').onclick=changePage
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
  document.addEventListener('keydown',e=>{
    if(e.altKey||e.metaKey||e.ctrlKey||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return
    if(e.code==='Space' && /BUTTON|SUMMARY/.test(e.target.tagName))return
    if(e.code==='Space')play()
    else if(e.key==='ArrowLeft'||e.key==='ArrowRight')seek(frame+(e.key==='ArrowRight'?1:-1))
    else if(/^[1-8]$/.test(e.key))preset(cases[Number(e.key)-1])
    else if(e.key.toLowerCase()==='p')changePage()
    else if(['+','=','-','_'].includes(e.key)){
      $('brightness').value=Number($('brightness').value)+('+-'.indexOf(e.key)===1||e.key==='_'?-5:5)
      draw()
    }else return
    e.preventDefault()
  })
  const [v,k]=location.hash.slice(1).split('/')
  focusOn('left')
  chooseView(v)
  if(/^\d+$/.test(k))seek(+k)
  else preset(cases.includes(k)?k:'climb')
  // Read-only snapshot and deterministic controls for automated visual tests.
  window.TejasReview=Object.freeze({seek,preset,chooseView,
    read:()=>JSON.parse(JSON.stringify({frame,selected,data,view,page,playing,custom,focus}))})
})()
