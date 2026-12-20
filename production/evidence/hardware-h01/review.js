'use strict'
;(() => {
  const $=id=>document.getElementById(id)
  const {model,views:inventory,sources:hashes,partial}=window.H01
  const {refs,groups,views,points}=window.guides
  const available=groups.map(([k,t,items])=>[k,t,items.filter(x=>inventory[x])]).filter(g=>g[2].length)
  const photos=new Map()
  const labels={
    original:['r45 original','#8f979e','Original saved aircraft in the same daylight rig.'],
    clay:['Clay','#e3e6e7','A single neutral material shows the underlying geometry.'],
    clean:['Clean','#d9d8c2','Same geometry and lighting, with the study wear control at zero.'],
    used:['In use','#bba687','Daylight with local polish, residue and edge wear.'],
    off:['Unlit','#444e57','Daylight with the study lighting controls at zero.'],
    lit:['Bright','#a9ffe1','Boosted legends and LCD in the daylight rig.'],
    dark:['Night','#70cca6','Low ambient light with separately lit legends, panel printing and displays.'],
    low:['Dim','#408875','Same night rig at lower emission. This RGB preview cannot show goggle response.'],
    check:['Lamp test','#ffb45d','Same night rig and levels with only the amber indicator added.'],
    keys:['Keys only','#7dd7a2','Only the key inserts emit. The printed plate, indicator and screens remain dark.'],
    print:['Plate only','#a9c7c0','Only the printed marks and dial indexes emit.'],
    black:['All dark','#303942','Night rig with the six study lighting controls at zero.'],
    wide:['Full film','#85b9d4','Original full-frame test artwork with H01 cover glass and brightness.'],
    Aclean:['A · shallow','#bfd5be','Lower early profile, before the lighting pass.'],
    Bclean:['B · raised','#bfb8d5','Taller early profile, before the lighting pass.'],
    Aclay:['A · clay','#c6d4dc','Neutral geometry view of the lower crown.'],
    Bclay:['B · clay','#e6dcdc','Neutral geometry view of the higher crown.']
  }
  const sections=[
    ['Shape and finish',['original','clay','clean','used']],
    ['Lighting',['off','lit','dark','low','check','black','keys','print']],
    ['Display artwork',['wide']],
    ['Early profile trials',['Aclean','Bclean','Aclay','Bclay']]
  ]
  const file=(v,m)=>'frames/'+v+'.'+m+'.webp'
  const thumb=v=>['used','Aclean','original'].find(m=>inventory[v].looks.includes(m))||inventory[v].looks[0]
  const groupFor=v=>available.find(g=>g[2].includes(v))
  const pad=n=>('0'+n).slice(-2)
  let current,mode,left,group,compare=false,enlarged=false,ref,showMarks=true,activePoint=-1
  let sourceSerial=0,previewSerial=0
  let sourcePath='',lightPath=''
  const text=(id,str)=>$(id).textContent=str
  const element=(tag,str,cl)=>{
    const el=document.createElement(tag)
    if(str)el.textContent=str
    if(cl)el.className=cl
    return el
  }
  const press=(el,flag)=>{
    el.setAttribute('aria-pressed',String(flag))
    el.classList.toggle('on',flag)
  }
  function button(str,fn,active){
    const el=element('button',str)
    el.type='button'
    el.addEventListener('click',fn)
    if(active!==undefined)press(el,active)
    return el
  }
  function fit(host,inner,w,h){
    const a=Math.min(host.clientWidth/w,host.clientHeight/h)
    inner.style.width=Math.round(w*a)+'px'
    inner.style.height=Math.round(h*a)+'px'
  }
  function redraw(){
    if(!current)return
    fit($('stage'),$('fit'),...inventory[current].shape)
    if($('sources').open){
      fit($('renderHolder'),$('renderField'),...inventory[current].shape)
      const [x,y,r,b]=refs[ref].area
      fit($('photoHolder'),$('photoField'),r-x,b-y)
    }
  }
  const resize=new ResizeObserver(redraw)
  for(const id of ['stage','photoHolder','renderHolder'])resize.observe($(id))
  function reveal(el){
    const rail=el.parentElement
    const box=el.getBoundingClientRect(),outer=rail.getBoundingClientRect()
    if(box.left<outer.left)rail.scrollLeft+=box.left-outer.left-3
    if(box.right>outer.right)rail.scrollLeft+=box.right-outer.right+3
  }
  function suggest(){
    const candidates=inventory[current].looks
    const matching={
      original:'used',clean:'used',used:'original',clay:'used',off:'used',lit:'off',
      dark:candidates.includes('low')?'low':'black',low:'dark',check:'dark',keys:'black',print:'black',black:'dark',wide:'used',
      Aclean:'Bclean',Bclean:'Aclean',Aclay:'Bclay',Bclay:'Aclay'
    }[mode]
    if(candidates.includes(matching))return matching
    const night=['dark','low','check','black','keys','print']
    // Prefer a second shot from the same ambient rig when available.
    return candidates.find(m=>m!==mode&&night.includes(m)===night.includes(mode))||candidates.find(m=>m!==mode)
  }
  function hash(){
    const path='#'+current+'/'+mode+(compare?'/'+left:'')+($('sources').open?'/source-'+ref:'')
    if($('sources').open)sourcePath=path
    if(location.hash!==path)history.replaceState(null,'',path)
  }
  function restore(){
    const [v,m,l,sub]=location.hash.slice(1).split('/')
    const link=[l,sub].find(t=>t?.startsWith('source-'))?.slice(7)
    const id=Object.hasOwn(inventory,v)?v:(inventory.panel?'panel':available[0][2][0])
    if(m==='light-test'){
      if($('sources').open)$('sources').close()
      compare=false
      choose('panel',thumb('panel'))
      openLights(l,sub)
      return
    }
    if($('lights').open)$('lights').close()
    compare=Boolean(l && inventory[id].looks.includes(l) && l!==m)
    choose(id,m,l)
    if(link && views[id].links.includes(link))evidence(link)
    else if($('sources').open)$('sources').close()
  }
  function changeCompare(flag){
    compare=flag && inventory[current].looks.length>1
    if(compare){
      if(left===mode||!inventory[current].looks.includes(left))left=suggest()
      const list=$('baseline')
      list.replaceChildren()
      for(const l of inventory[current].looks){
        if(l===mode)continue
        const opt=element('option',labels[l][0])
        opt.value=l
        list.append(opt)
      }
      list.value=left
      $('back').src=file(current,left)
      $('back').alt=views[current].title+', '+labels[left][0]
      text('leftTag',labels[left][0])
    }
    for(const id of ['compareRow','leftTag','split'])$(id).hidden=!compare
    press($('compare'),compare)
    const record=inventory[current].origins
    const source=m=>record?.[m]||'selected'
    const names={r45:'r45',first:'H01',selected:'H01 · chart revision',A:'Trial A',B:'Trial B'}
    const stamp=m=>names[source(m)]+' / '+hashes[source(m)].slice(0,10)
    const pair=compare && source(left)!==source(mode)
    text('version',(pair?stamp(left)+'  →  ':'')+stamp(mode)+'   ·   '+(partial?'Render set in progress':'RGB preview'))
    $('version').title=pair?'Left and right Blender sources':'Blender source'
    hash()
  }
  function setMode(m,base){
    mode=m
    left=base && base!==m && inventory[current].looks.includes(base)?base:suggest()
    const src=file(current,m)
    $('trouble').hidden=true
    $('front').alt=views[current].title+', '+labels[m][0]
    $('front').src=src
    $('full').href=src
    text('rightTag',labels[m][0])
    text('lightNote',labels[m][2])
    for(const el of $('finishes').querySelectorAll('button'))press(el,m===el.dataset.look)
    changeCompare(compare)
    document.title=views[current].title+' · '+labels[m][0]+' · Tejas H01'
  }
  function chooser(v){
    const shelf=$('finishes')
    shelf.replaceChildren()
    for(const [section,members] of sections){
      const options=members.filter(m=>inventory[v].looks.includes(m))
      if(!options.length)continue
      const block=element('section',null,'block')
      const row=element('div',null,'options'+(options.length<3?' short':''))
      for(const m of options){
        const [name,chip,desc]=labels[m]
        const btn=button(name,()=>setMode(m))
        const dot=element('span',null,'chip')
        dot.style.setProperty('--chip',chip)
        btn.prepend(dot)
        btn.dataset.look=m
        btn.title=desc
        row.append(btn)
      }
      block.append(element('h2',section),row)
      shelf.append(block)
    }
  }
  function groupTab(nextGroup){
    const previous=group
    group=nextGroup
    if(previous===group)return
    for(const tab of $('groups').children){
      press(tab,tab.dataset.key===group[0])
      if(tab.classList.contains('on'))reveal(tab)
    }
    const row=$('thumbnails')
    row.replaceChildren()
    for(const v of group[2]){
      const el=button(null,()=>choose(v,mode))
      el.dataset.view=v
      el.title=views[v].title
      const img=element('img')
      img.src=file(v,thumb(v))
      img.alt=''
      el.append(img,element('span',views[v].thumb))
      row.append(el)
    }
  }
  function choose(v,m,base){
    current=v
    const info=views[v]
    groupTab(groupFor(v))
    for(const card of $('thumbnails').children){
      press(card,card.dataset.view===v)
      if(card.classList.contains('on'))reveal(card)
    }
    text('number',group[1]+'   /   '+pad(group[2].indexOf(v)+1)+' of '+pad(group[2].length))
    text('title',info.title)
    text('note',info.note)
    text('size',inventory[v].shape.join(' × '))
    $('compare').disabled=inventory[v].looks.length<2
    $('cut').value=48
    positionDivider()
    chooser(v)
    setMode(inventory[v].looks.includes(m)?m:thumb(v),base)
    preview(info.links[0])
    redraw()
  }
  function next(d){
    const views=group[2]
    choose(views[(views.indexOf(current)+d+views.length)%views.length],mode)
  }
  function positionDivider(){
    $('fit').style.setProperty('--pos',$('cut').value+'%')
    $('cut').setAttribute('aria-valuetext',$('cut').value+' percent of left image')
  }
  function large(value){
    enlarged=value
    document.body.classList.toggle('big',value)
    press($('enlarge'),value)
    $('enlarge').title=value?'Return to controls (Esc)':'Larger view (F)'
    redraw()
  }
  function loadReference(k){
    const url=refs[k].src
    if(!photos.has(url)){
      const pending=new Promise(resolve=>{
        const img=new Image()
        img.onload=()=>resolve(img)
        img.onerror=()=>resolve(null)
        img.src=url
      })
      photos.set(url,pending)
    }
    return photos.get(url)
  }
  function crop(k,picture,small=false){
    const canvas=element('canvas')
    const [x,y,r,b]=refs[k].area
    const w=r-x,h=b-y
    const scale=Math.min(1,(small?224:1696)/Math.max(w,h))
    canvas.width=Math.round(w*scale)
    canvas.height=Math.round(h*scale)
    canvas.setAttribute('aria-label',refs[k].name+' · cropped view')
    const ctx=canvas.getContext('2d')
    ctx.imageSmoothingQuality='high'
    ctx.drawImage(picture,x,y,w,h,0,0,canvas.width,canvas.height)
    return canvas
  }
  async function preview(k){
    const epoch=++previewSerial
    const subject=refs[k]
    $('sourceText').replaceChildren(document.createTextNode(subject.name),element('small',subject.kind))
    text('caveat',subject.limit)
    text('sourcePreview','↗')
    const img=await loadReference(k)
    if(img && epoch===previewSerial)$('sourcePreview').replaceChildren(crop(k,img,true))
  }
  function lines(){
    if(mode==='original'||mode==='clay'||!points[current+'.'+ref])return []
    return points[current+'.'+ref]
  }
  function selectPoint(idx){
    activePoint=idx
    const badges=document.querySelectorAll('#points button, .mark')
    for(const el of badges)press(el,+el.dataset.row===activePoint)
  }
  function togglePoints(){
    press($('marks'),showMarks)
    $('sources').classList.toggle('clear',!showMarks)
    $('points').hidden=!showMarks
  }
  function drawMarkers(ok){
    const links=ok?lines():[]
    $('marks').hidden=!links.length
    $('points').replaceChildren()
    for(const [i,[name,x,y,a,b]] of links.entries()){
      const activate=()=>selectPoint(i===activePoint?-1:i)
      const tag=button((i+1)+'  '+name,activate,false)
      tag.dataset.row=i
      $('points').append(tag)
      for(const [host,u,v] of [['photoField',x,y],['renderField',a,b]]){
        const pin=button(String(i+1),activate,false)
        pin.title=name
        pin.setAttribute('aria-label',name)
        pin.dataset.row=i
        pin.classList.add('mark')
        pin.style.left=(u*100)+'%'
        pin.style.top=(v*100)+'%'
        // The leader touches the feature. Its badge sits clear of the detail.
        const stalk=element('span',null,'pointer')
        const side=(current==='glass' && i===2)?-1:(u>.55?-1:1)
        const rise=v>.61?-1:1
        const dx=side*(v<.18?29:24),dy=rise*(v<.18?11:23)
        pin.style.setProperty('--mx',dx+'px')
        pin.style.setProperty('--my',dy+'px')
        stalk.style.left=pin.style.left
        stalk.style.top=pin.style.top
        stalk.style.setProperty('--dir',Math.atan2(dy,dx)+'rad')
        $(host).append(stalk,pin)
      }
    }
    togglePoints()
  }
  async function displaySource(k){
    const epoch=++sourceSerial
    ref=k
    hash()
    activePoint=-1
    const source=refs[k]
    for(const tab of $('sourceTabs').children)press(tab,tab.dataset.src===k)
    text('evidenceURL',source.name+' · '+source.kind+' ↗')
    $('evidenceURL').href=source.url
    text('description',source.limit)
    text('renderCaption',(mode==='original'?'r45':current.startsWith('study')?'Early trial':'H01')+' · '+labels[mode][0])
    const img=element('img')
    img.src=file(current,mode)
    img.alt=$('front').alt
    $('photoField').replaceChildren()
    $('renderField').replaceChildren(img)
    $('photoHolder').querySelector('.sourceFallback')?.remove()
    drawMarkers(false)
    redraw()
    const original=await loadReference(k)
    if(epoch!==sourceSerial)return
    if(original){
      $('photoField').replaceChildren(crop(k,original))
    }else{
      const note=element('div','Photo absent from this copy. The reference library stays local. ','sourceFallback')
      const link=element('a','Open the public source ↗')
      link.href=source.url
      link.target='_blank'
      link.rel='noreferrer'
      note.append(link)
      $('photoHolder').append(note)
    }
    drawMarkers(!!original)
    redraw()
  }
  function evidence(which){
    text('sourceTitle',views[current].title)
    const menu=$('sourceTabs')
    menu.replaceChildren()
    for(const k of views[current].links){
      const el=button(refs[k].name,()=>displaySource(k))
      el.dataset.src=k
      menu.append(el)
    }
    if(!$('sources').open)$('sources').showModal()
    displaySource(typeof which==='string'?which:views[current].links[0])
  }
  // Coordinates on the same 1552 × 1436 panel shot, repeated at each exposure.
  // A crop changes the presentation only. No brightness or hue adjustment.
  const regions={
    whole:['Whole panel',null,'Compare the legends, the fixed printing and the screen. Select an image to open the full panel.'],
    caps:['Three key shapes',[166,665,451,950],'The round VAL, square 0 and triangular arrow have separate dark sleeves. The fine line around 0 belongs to the faceplate.'],
    text:['Letters and numerals',[164,258,584,530],'ABC and DEF are fixed panel marks. The digits and lower symbols are on the keycaps. Look for the different lighting across that gap.'],
    arrows:['Directional keys',[163,805,591,1084],'The triangle is the cap itself. The narrower arrow is a light-transmitting insert in this interpretation.'],
    rim:['LCD edge',[1010,257,1384,677],'The dark return around the recessed glass separates it from the square plus key and the round minus key. The screen uses synthetic test data.'],
    dials:['Dial pointers',[557,1076,937,1333],'The narrow index strokes share the fixed lettering’s light. The red dial keeps its own colour under ambient illumination.'],
    lamp:['Amber lens',[962,1079,1329,1340],'The ridged lens only lights in the Indicator view. The caption and the dial index stay on the same lighting control in this visual study.']
  }
  for(const [id,[label]] of Object.entries(regions)){
    const opt=element('option',label)
    opt.value=id
    $('lightDetail').append(opt)
  }
  const tests=['surface','levels','zones']
  let currentTest='levels'
  function showLights(test,detail=$('lightDetail').value){
    if(!tests.includes(test))test='levels'
    currentTest=test
    if(!Object.hasOwn(regions,detail))detail='whole'
    $('lightDetail').value=detail
    const [name,area,note]=regions[detail]
    const surf=test==='surface'
    text('lightTitle',surf?'How the hardware changed':'What lights up?')
    $('lightEvidence').hidden=surf
    $('surfaceEvidence').hidden=!surf
    const geometry={
      whole:'Look for less prominent borders, clearer cap shapes, a recessed LCD and a lower bank of distinct controls.',
      caps:'Compare the rolled shoulder on VAL with the old straight bevel. The thin frame printing is independent of the key shape.',
      text:'The alphabet groups sit between keys. The smaller numerals leave more of the rounded face visible.',
      arrows:'The arrow outline belongs to the triangular key. Its raised edges turn gently into the flat face.',
      rim:'The shallow return surrounds the glass. Compare the square plus key and round minus key beside it.',
      dials:'Look at the width of each metal ferrule and the contact wear at the edge of each knob.',
      lamp:'The amber cap sits inside its own dark rim. A fine grid appears below the curved lens.'
    }
    text('inspectNote',surf?geometry[detail]:note)
    const exposures=$('exposures')
    exposures.replaceChildren()
    const passive=['off','Unlit','Daylight reveals the body colour and print.']
    const ambient=['black','Ambient only','The night rig with all six sources at zero.']
    const keys=['keys','Key legends','Only the inserts within the caps emit.']
    const plate=['print','Printed plate','Fixed lettering, outlines and dial marks emit.']
    const all=['dark','Combined','Normal night levels with the indicator off.']
    const dim=['low','Dim','Lower emission in the same night lighting.']
    const lamp=['check','Indicator','Only the amber lens changes from Combined.']
    const zones={
      whole:[keys,plate,all,lamp],
      rim:[ambient,keys,dim,all],
      dials:[passive,ambient,dim,all],
      lamp:[passive,ambient,all,lamp]
    }
    const chosen=surf?[
      ['original','r45 original','The original aircraft under the same lights.'],
      ['clay','Clay','Neutral material reveals the geometry.'],
      ['clean','Clean','H01 with handling and wear at zero.'],
      ['used','In use','The same shapes with local wear enabled.']
    ]:test==='zones'?(zones[detail]||[ambient,keys,plate,all]):[
      passive,
      ['lit','Bright','The same daylight with the lighting turned up.'],
      ['dark','Night','Low ambient light with the legends lit.'],
      dim
    ]
    for(const id of tests)press($(id),id===test)
    for(const [key,label,note] of chosen){
      const item=button(null,()=>{
        $('lights').close()
        compare=false
        large(false)
        choose('panel',key)
      })
      item.className='exposure'
      const preview=element('img')
      const ready=inventory.panel.looks.includes(key)
      preview.alt=ready?label+' · panel render':''
      if(ready){
        if(area){
          const [x,y,r,b]=area
          const field=element('canvas')
          field.width=r-x
          field.height=b-y
          field.setAttribute('role','img')
          field.setAttribute('aria-label',name+' · '+label)
          preview.onload=()=>{
            field.getContext('2d').drawImage(preview,x,y,r-x,b-y,0,0,r-x,b-y)
            preview.replaceWith(field)
          }
        }
        preview.src=file('panel',key)
      }else item.disabled=true
      item.append(preview,element('strong',label),element('span',ready?note:'Rendering'))
      exposures.append(item)
    }
    lightPath='#panel/light-test/'+test+(detail==='whole'?'':'/'+detail)
    if(location.hash!==lightPath)history.replaceState(null,'',lightPath)
  }
  function openLights(test,detail='whole'){
    if(!$('lights').open)$('lights').showModal()
    showLights(test,detail)
  }
  $('lightDetail').onchange=()=>showLights(currentTest)
  $('lightsButton').onclick=()=>openLights('levels')
  $('closeLights').onclick=()=>$('lights').close()
  for(const id of tests)$(id).onclick=()=>showLights(id)
  // A dialog close event can arrive after navigation to a different comparison.
  // Restore the base path only if the address still belongs to that dialog.
  function returnToView(path){
    if(!$('lights').open&&!$('sources').open&&location.hash===path)hash()
  }
  $('lights').onclose=()=>returnToView(lightPath)
  for(const [code,name,items] of available){
    const el=button(name,()=>choose(items[0],thumb(items[0])))
    el.dataset.key=code
    $('groups').append(el)
  }
  $('front').onerror=$('back').onerror=()=>{
    $('trouble').hidden=false
    text('trouble','Render unavailable. Keep the frames folder beside review.html.')
  }
  $('cut').oninput=positionDivider
  $('baseline').onchange=()=>{left=$('baseline').value;changeCompare(true)}
  $('compare').onclick=()=>changeCompare(!compare)
  $('enlarge').onclick=()=>large(!enlarged)
  $('prev').onclick=()=>next(-1)
  $('next').onclick=()=>next(1)
  $('marks').onclick=()=>{showMarks=!showMarks;togglePoints()}
  $('evidence').onclick=evidence
  $('sources').onclose=()=>returnToView(sourcePath)
  $('closeSource').onclick=()=>$('sources').close()
  $('sources').onclick=e=>{if(e.target===$('sources')){
    const box=e.currentTarget.getBoundingClientRect()
    if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)$('sources').close()
  }}
  document.addEventListener('keydown',e=>{
    if(e.altKey||e.metaKey||e.ctrlKey||$('sources').open||$('lights').open||e.target.tagName==='SELECT')return
    if(e.key==='Escape'&&enlarged){large(false);return}
    if(e.key.toLowerCase()==='c'){changeCompare(!compare);return}
    if(e.key.toLowerCase()==='f'){large(!enlarged);return}
    if(e.key.toLowerCase()==='r'){evidence();return}
    if(e.target.tagName==='INPUT')return
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
      e.preventDefault()
      next(e.key==='ArrowRight'?1:-1)
    }
  })
  window.addEventListener('hashchange',restore)
  restore()
})()
