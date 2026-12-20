// Re-use the offline test harness. Extract actual dynamic faces for the Blender study.
// Runs a separate headless process. No network dependency, profile reuse, page edits or server.
import {spawn} from 'node:child_process'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const variant=process.argv[2]||'strip'
assert.ok(['strip','column'].includes(variant))
const temp=resolve('.research/mac-movement/instruments'),faces=resolve('.research/mac-visual-r40/art-' + variant + '/tiles'),out=resolve('.research/mac-visual-r40/art-' + variant)
const code=resolve('production/flight/cockpit/instruments')
for(const p of [faces,out,join(temp,'tmp')]) mkdirSync(p,{recursive:true})
const worker=spawn(process.env.TEJAS_CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',[
  '--headless','--remote-debugging-pipe','--disable-gpu','--disable-extensions','--disable-crash-reporter','--no-pings','--disable-default-apps','--disable-domain-reliability','--host-resolver-rules=MAP * ~NOTFOUND','--no-first-run','--disable-sync',
  '--no-default-browser-check','--disable-background-networking','--disable-component-update',
  '--user-data-dir='+join(temp,'test-chrome-r40'),'about:blank'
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
const hash=bytes=>createHash('sha256').update(bytes).digest('hex')
const save=(p,x)=>writeFileSync(p,JSON.stringify(x,null,2)+'\n')
const timeout=setTimeout(()=>{worker.kill();process.exit(1)},480000)
try{
  const {targetId}=await call('Target.createTarget',{url:'about:blank'},false)
  sessionId=(await call('Target.attachToTarget',{targetId,flatten:true},false)).sessionId
  for(const api of ['Runtime','Network','Page'])await call(api+'.enable')
  await call('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:-1,uploadThroughput:-1})


  await open(join(code,'index.html'))
  await js('document.fonts.ready.then(()=>true)')
  const fdata=resolve('production/evidence/mac-visual-r13/inputs.json')
  const prior=JSON.parse(readFileSync(fdata,'utf8'))
  for (const [n,h] of Object.entries(prior.source))
    assert.equal(h,hash(readFileSync(join(code,n))))
  const layout=readFileSync('production/flight/visual/r40/review/layout.js','utf8')
  const body=readFileSync(join(code,'faces.js'),'utf8')
  const src=body.slice(0,body.indexOf('  function compass('))+layout+body.slice(body.indexOf('  function vertical('))
  await js(src.replace('root.TejasFaces','root.TryFaces')+'\nglobalThis.layoutChoice="'+variant+'";true')
  const output={variant,art:hash(layout),source:prior.source,baseline:hash(readFileSync(fdata)),keys:[]}
  const tiles=new Map()
  for(const {f,gear,tiles:old} of prior.keys){
    const [d,pic]=await js('(()=>{TejasReview.seek('+f+'); const d=TejasReview.read().data;'+
      'const c=document.createElement("canvas");c.width=c.height=768;TryFaces.draw(c,"centre",d);return [d,c.toDataURL()]})()')
    assert.deepEqual(gear,d.gear)
    const bytes=Buffer.from(pic.split(',')[1],'base64'), id=hash(bytes)
    if(tiles.has(old.centre))assert.equal(id,tiles.get(old.centre))
    else {
      tiles.set(old.centre,id)
      writeFileSync(join(faces,id+'.png'),bytes)
    }
    output.keys.push({f,gear,heading:d.headingDeg,before:old.centre,centre:id})
  }
  assert.equal(tiles.size,41)
  assert.equal(new Set(tiles.values()).size,tiles.size)
  assert.deepEqual(errors,[])
  save(join(out,'inputs.json'),output)
  console.log('Captured',variant,tiles.size,'unique test drawings for',output.keys.length,'samples')
} finally {
  clearTimeout(timeout)
  await call('Browser.close',{},false).catch(()=>{})
  worker.kill()
}
