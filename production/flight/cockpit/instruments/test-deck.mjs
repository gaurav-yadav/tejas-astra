// Local browser test and canvas extraction for the Blender stills. Launch from the project root.
// Runs a separate headless process. No network dependency, profile reuse, page edits or server.
import {spawn} from 'node:child_process'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const temp=resolve('.research/mac-movement/instruments'),faces=join(temp,'faces'),out=join(temp,'qa')
const code=resolve('production/flight/cockpit/instruments')
for(const p of [faces,out,join(temp,'tmp')]) mkdirSync(p,{recursive:true})
const worker=spawn(process.env.TEJAS_CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',[
  '--headless','--remote-debugging-pipe','--disable-gpu','--disable-extensions','--disable-crash-reporter','--no-pings','--disable-default-apps','--disable-domain-reliability','--host-resolver-rules=MAP * ~NOTFOUND','--no-first-run','--disable-sync',
  '--no-default-browser-check','--disable-background-networking','--disable-component-update',
  '--user-data-dir='+join(temp,'test-chrome-deck'),'about:blank'
],{stdio:['ignore','ignore','ignore','pipe','pipe'],env:{...process.env,TMPDIR:join(temp,'tmp')}})
const waiters=new Map(),errors=[]
let serial=0,buf='',sessionId
worker.stdio[4].setEncoding('utf8')
worker.stdio[4].on('data',msg=>{
  buf+=msg
  const parts=buf.split('\0')
  buf=parts.pop()
  for(const chunk of parts){
    const data=JSON.parse(chunk)
    if(data.id && waiters.has(data.id)){
      const [done,fail]=waiters.get(data.id);waiters.delete(data.id)
      data.error?fail(Error(data.error.message)):done(data.result)
    }
    if(data.method==='Runtime.exceptionThrown')errors.push(data.params.exceptionDetails.text)
    if(data.method==='Network.requestWillBeSent' && /^https?:/.test(data.params.request.url))errors.push('Unexpected network request')
  }
})
function call(method,params={},tab=true){
  return new Promise((ok,no)=>{
    let id=++serial
    waiters.set(id,[ok,no])
    worker.stdio[3].write(JSON.stringify({id,method,params,sessionId:tab?sessionId:undefined})+'\0')
  })
}
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
async function js(expression){
  const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true})
  if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails).slice(0,700))
  return r.result.value
}
async function open(f){
  const url=pathToFileURL(f).href
  await call('Page.navigate',{url})
  for(let n=0;n<160;n++){
    if(await js('location.href.split("#")[0] === '+JSON.stringify(url)+' && document.readyState==="complete"'))return
    await sleep(60)
  }
  throw Error('Could not load '+f)
}
async function size(width,height){
  await call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false})
  await js('new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))')
  const w=await js('document.documentElement.scrollWidth')
  assert.ok(w<=width+1,'Horizontal overflow at '+width+' → '+w)
}
async function shot(n,w=1440,h=940){
  await size(w,h)
  const {data}=await call('Page.captureScreenshot',{format:'png'})
  writeFileSync(join(out,n+'.png'),Buffer.from(data,'base64'))
}
const hash=bytes=>createHash('sha256').update(bytes).digest('hex')
const save=(p,x)=>writeFileSync(p,JSON.stringify(x,null,2)+'\n')
const timeout=setTimeout(()=>{worker.kill();process.exit(1)},480000)
try{
  const {targetId}=await call('Target.createTarget',{url:'about:blank'},false)
  sessionId=(await call('Target.attachToTarget',{targetId,flatten:true},false)).sessionId
  for(const api of ['Runtime','Network','Page'])await call(api+'.enable')
  await call('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:-1,uploadThroughput:-1})


  await open(join(code,'index.html'))
  const view=k=>js("TejasReview.chooseView('"+k+"')")
  const preset=k=>js("TejasReview.preset('"+k+"')")
  const state=()=>js("TejasReview.read()")
  const click=k=>js("document.getElementById('"+k+"').click()")
  const seek=f=>js("TejasReview.seek("+f+")")
  const sides=['left','centre','right']
  const cases=['level','climb','descent','zero','lost','restored','partial','approach']
  const record={version:2,inputs:{},presets:{},projections:[],sampled:[],controls:[]}
  for (const file of ['samples.js','faces.js','index.html','deck.css','deck.js','register.js','close.webp','forward.webp']){
    record.inputs[file]=hash(readFileSync(join(code,file)))
  }
  async function canvases(){
    const urls=await js("['left','centre','right'].map(n=>document.getElementById(n).toDataURL())")
    return urls.map(d=>Buffer.from(d.split(',')[1],'base64'))
  }
  for(const key of cases){
    await preset(key)
    const shots=await canvases()
    const meta=await state()
    assert.equal(meta.selected,key)
    record.presets[key]=shots.map(hash)
    for(const [i,img] of shots.entries())writeFileSync(join(faces,key+'-'+sides[i]+'.png'),img)
  }
  for(let i=0;i<3;i++){
    const named=cases.slice(0,6).map(n=>record.presets[n][i])
    assert.equal(new Set(named).size,named.length,'Identical fixtures on '+sides[i])
  }
  await preset('climb')
  for (const [width,height] of [[1440,960],[1024,768],[768,1024],[390,844],[320,640]]){
    for(const k of ['faces','close','forward']){
      await view(k)
      if (k!=='faces')await js("document.getElementById('plate').decode().then(()=>true)")
      await size(width,height)
      const check=await js(`(()=>{
        const parent=document.querySelector('.screens').getBoundingClientRect()
        const boxes=['left','centre','right'].map(k=>document.getElementById(k).getBoundingClientRect())
        if('${k}'==='faces')return {visible:boxes.filter(b=>b.width>1).length,err:0}
        const expected=Object.keys(TejasSeat.${k}.corners).map(k=>TejasSeat.${k}.corners[k])
        return {visible:boxes.filter(b=>b.width>1).length,err:Math.max(...boxes.map((b,i)=>{
          const xs=expected[i].map(p=>p[0]*parent.width+parent.x)
          const ys=expected[i].map(p=>p[1]*parent.height+parent.y)
          return Math.max(Math.abs(Math.min(...xs)-b.x),Math.abs(Math.max(...xs)-b.right),
             Math.abs(Math.min(...ys)-b.y),Math.abs(Math.max(...ys)-b.bottom))
        }))}
      })()`)
      assert.ok(check.err<.06,JSON.stringify(check))
      assert.equal(check.visible,width<=760&&k==='faces'?1:3)
      record.projections.push({width,height,view:k,...check})
      if(width===1440||width===390)await shot(k+'-'+width,width,height)
    }
  }
  await view('forward')
  await js("document.querySelector('[data-focus=right]').click()")
  assert.equal((await state()).view,'faces')
  assert.equal((await state()).focus,'right')
  for (const k of sides){
    await js(`document.querySelector('[data-focus="${k}"]').click()`)
    assert.equal((await state()).focus,k)
  }
  await size(1400,920)
  await js("document.querySelector('#manual summary').click()")
  await sleep(50)
  for(const field of ['iasKt','verticalSpeedFpm','pitchDeg','bankDeg','altFt','headingDeg','rpmPct','fuelKg']){
    await preset('climb')
    const original=(await state()).data
    const toggle=()=>js(`document.getElementById('${field}').parentElement.querySelector('[type=checkbox]').click()`)
    await toggle()
    assert.deepEqual((await state()).data,{...original,[field]:null})
    await toggle()
    assert.deepEqual((await state()).data,original)
    assert.deepEqual((await canvases()).map(hash),record.presets.climb)
    record.controls.push(field)
  }
  const setValue=(id,value)=>js(`(()=>{
    const x=document.getElementById('${id}')
    x.value='${value}'
    x.dispatchEvent(new Event('input'))
  })()`)
  for(const [pitch,bank] of [[10,30],[-10,-30],[0,0],[0,90],[-45,-90]]){
    await setValue('pitchDeg',pitch)
    await setValue('bankDeg',bank)
    assert.equal((await state()).data.pitchDeg,pitch)
    assert.equal((await state()).data.bankDeg,bank)
  }
  await setValue('verticalSpeedFpm',-2800)
  await setValue('rpmPct',0)
  await setValue('fuelKg',0)
  await shot('extreme')
  await js("document.querySelector('#manual summary').click()")
  await preset('level')
  const level=(await state()).data
  await click('page')
  assert.equal((await state()).page,'unassigned')
  const blocked=(await canvases()).map(hash)
  for (let i=0;i<3;i++)assert.notEqual(blocked[i],record.presets.level[i])
  await click('page')
  assert.deepEqual((await canvases()).map(hash),record.presets.level)
  await setValue('brightness',40)
  assert.deepEqual((await state()).data,level)
  for (const [i,img] of (await canvases()).entries())assert.notEqual(hash(img),record.presets.level[i])
  await setValue('brightness',100)
  assert.deepEqual((await canvases()).map(hash),record.presets.level)
  await setValue('frame',289)
  assert.equal((await state()).data.gear.nose,'transit')
  await click('play')
  await sleep(350)
  await click('play')
  assert.ok((await state()).frame>289&&!(await state()).playing)
  await seek(671)
  await click('play')
  await sleep(500)
  assert.equal((await state()).frame,673)
  assert.equal((await state()).playing,false)
  await click('reset')
  assert.equal((await state()).frame,1)
  for(const frame of [1,73,145,193,217,241,250,251,264,265,289,313,314,315,316,337,373,397,403,421,469,490,491,492,493,517,541,542,555,556,565,577,589,601,625,657,673]){
    await seek(frame)
    const actual=(await state()).data
    assert.deepEqual(actual,await js('TejasSamples.frame('+frame+')'))
    record.sampled.push({frame,leg:actual.gear,heading:actual.headingDeg})
  }
  record.playback='Play, pause, reset, end stop, scrubbing, page loss and restoration, independent dimming'
  record.network='Headless browser, local file, network disabled'
  assert.deepEqual(errors,[])
  save(join(out,'deck-check.json'),record)
  console.log('Checked',cases.length,'presets,',record.projections.length,'layouts,',record.controls.length,
    'independent losses and',record.sampled.length,'timeline states')
}finally{
  clearTimeout(timeout)
  await call('Browser.close',{},false).catch(()=>{})
  worker.kill()
}
