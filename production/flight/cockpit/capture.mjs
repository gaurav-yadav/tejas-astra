// Local browser test and canvas extraction for the Blender stills. Launch from the project root.
// Runs a separate headless process. No network dependency, profile reuse, page edits or server.
import {spawn} from 'node:child_process'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const temp=resolve('.research/mac-cockpit'),faces=join(temp,'faces'),out=join(temp,'tests')
const code=resolve('production/flight/cockpit')
for(const p of [faces,out,join(temp,'tmp')]) mkdirSync(p,{recursive:true})
const worker=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',[
  '--headless','--remote-debugging-pipe','--disable-gpu','--no-first-run','--disable-sync',
  '--no-default-browser-check','--disable-background-networking','--disable-component-update',
  '--user-data-dir='+join(temp,'test-chrome'),'about:blank'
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
    if(await js('location.href === '+JSON.stringify(url)+' && document.readyState==="complete"'))return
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
const timeout=setTimeout(()=>{worker.kill();process.exit(1)},50000)
try{
  const {targetId}=await call('Target.createTarget',{url:'about:blank'},false)
  sessionId=(await call('Target.attachToTarget',{targetId,flatten:true},false)).sessionId
  for(const api of ['Runtime','Network','Page'])await call(api+'.enable')
  await call('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:-1,uploadThroughput:-1})
  const result={browser:(await call('Browser.getVersion',{},false)).product,network:'offline, local file URLs',referenceViews:[],screens:{},presets:{},checks:[]}
  await open(join(code,'references.html'))
  for(let i=0;i<8;i++){
    await js('document.querySelectorAll("#tabs button")['+i+'].click()')
    await js('document.querySelector("#photo").decode().then(()=>true)')
    const val=await js('[document.querySelector("#title").textContent,document.querySelector("#photo").naturalWidth,document.querySelectorAll("#overlay g").length,document.querySelectorAll("#points button").length]')
    assert(val[1]>0&&val[2]>2&&val[2]===val[3])
    result.referenceViews.push(val)
    if(i===0 || i===2)await shot('reference-'+i,1360,i===0?1230:1100)
    assert(await js('document.querySelector(".item").click();document.querySelectorAll("#overlay .active").length===1'))
    assert(await js('document.querySelector("#toggle").click();document.querySelector("#overlay").classList.contains("off")'))
    await js('document.querySelector("#toggle").click()')
  }
  await size(390,844)
  await open(join(code,'displays/index.html'))
  await shot('browser',1440,960)
  await shot('mobile',390,844)
  await size(1280,800)
  const snapshot=async()=>js('["left","right","centre"].map(n=>tejasDemo.face(n).toDataURL().split(",")[1])')
  const fingerprints=async()=> (await snapshot()).map(x=>hash(Buffer.from(x,'base64')))
  const click=sel=>js('document.querySelector('+JSON.stringify(sel)+').click()')
  const key=async k=>{
    await call('Input.dispatchKeyEvent',{type:'keyDown',key:k})
    await call('Input.dispatchKeyEvent',{type:'keyUp',key:k})
  }
  const state=async()=>js('Array.from(document.querySelectorAll("canvas"),c=>c.getAttribute("aria-label"))')
  const ids=['level','climb','descent','zero','lost','restored']
  result.presets=await js('tejasDemo.presets')
  assert.deepEqual(Object.keys(result.presets),ids)
  for(const id of ids){
    await click('[data-preset="'+id+'"]')
    const all=await snapshot(),labels=await state(),hashes=[]
    for(const [i,side] of ['left','right','centre'].entries()){
      let b=Buffer.from(all[i],'base64')
      assert(b.readUInt32BE(16)>=768 && b.readUInt32BE(16)===b.readUInt32BE(20))
      hashes.push(hash(b))
      if(i!==2||id==='level')writeFileSync(join(faces,id+'-'+side+'.png'),b)
    }
    assert(labels.every(x=>/test data/i.test(x)) && /unavailable/i.test(labels[2]))
    let {iasKt,verticalSpeedFpm}=result.presets[id]
    if(id==='lost')assert(labels.every(x=>/unavailable/i.test(x))&&iasKt===null&&verticalSpeedFpm===null)
    else assert(labels[0].includes(iasKt+' KT')&&labels[1].replace('−','-').includes(verticalSpeedFpm+' FT/MIN'))
    result.screens[id]={hashes,labels}
    assert(hashes[2]===result.screens.level.hashes[2])
  }
  for(const id of ['level','climb','descent','level','zero','lost','restored']){
    await key(String(1+ids.indexOf(id)))
    assert.deepEqual(await fingerprints(),result.screens[id].hashes)
  }
  result.checks.push('All six button and key outputs agree pixel for pixel. Level repeated after descent. Zero, lost and restored are distinct.')
  for(const id of ['lost','restored','level']){
    await js('tejasDemo.select('+JSON.stringify(id)+')')
    await click('.left [data-page]')
    let unsupported=await fingerprints()
    assert((await state()).every(s=>/unavailable/i.test(s)))
    await key('p');assert.deepEqual(await fingerprints(),result.screens[id].hashes)
    await key('p');assert.deepEqual(await fingerprints(),unsupported)
    await click('.right [data-page]');assert.deepEqual(await fingerprints(),result.screens[id].hashes)
    const labels=await state()
    await key('-');assert.notDeepEqual(await fingerprints(),result.screens[id].hashes)
    assert.deepEqual(await state(),labels)
    await click('#brighten');assert.deepEqual(await fingerprints(),result.screens[id].hashes)
  }
  result.checks.push('Bezel and P give the same unavailable page. Both return to identical current pixels, including while lost. Dimming retains readings and is reversible.')
  await js('tejasDemo.select("climb")'); await shot('browser-climb',1360,890)
  await js('tejasDemo.select("lost")'); await shot('browser-lost',1360,890)
  result.sources=Object.fromEntries(['index.html','style.css','displays.js'].map(f=>[f,hash(readFileSync(join(code,'displays',f)))]))
  assert.deepEqual(errors,[])
  save(join(faces,'presets.json'),result.presets)
  save(join(out,'browser.json'),result)
  console.log(result.browser,result.checks,errors)
}finally{
  clearTimeout(timeout)
  await call('Browser.close',{},false).catch(()=>{})
}
