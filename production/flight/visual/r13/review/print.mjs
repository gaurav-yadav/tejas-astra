// Re-use the offline test harness. Extract actual dynamic faces for the Blender study.
// Runs a separate headless process. No network dependency, profile reuse, page edits or server.
import {spawn} from 'node:child_process'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const temp=resolve('.research/mac-movement/instruments'),faces=resolve('.research/mac-visual-r13/art/tiles'),out=resolve('.research/mac-visual-r13/art')
const code=resolve('production/flight/cockpit/instruments')
for(const p of [faces,out,join(temp,'tmp')]) mkdirSync(p,{recursive:true})
const worker=spawn(process.env.TEJAS_CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',[
  '--headless','--remote-debugging-pipe','--disable-gpu','--disable-extensions','--disable-crash-reporter','--no-pings','--disable-default-apps','--disable-domain-reliability','--host-resolver-rules=MAP * ~NOTFOUND','--no-first-run','--disable-sync',
  '--no-default-browser-check','--disable-background-networking','--disable-component-update',
  '--user-data-dir='+join(temp,'test-chrome-r13'),'about:blank'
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
  const names=['left','centre','right']
  const manifest={source:{},frameRate:24,step:3,keys:[]}
  for(const n of ['samples.js','faces.js','deck.js','index.html'])manifest.source[n]=hash(readFileSync(join(code,n)))
  const stops=new Set([1,73,97,145,169,193,205,217,241,250,251,264,265,289,313,314,315,316,
    337,349,373,397,403,421,445,469,490,491,492,493,517,541,542,555,556,565,577,589,601,625,641,657,673])
  for(let n=1;n<=673;n+=manifest.step)stops.add(n)
  const done=new Set()
  for(const f of [...stops].sort((a,b)=>a-b)){
    const item=await js(`(()=>{
      TejasReview.seek(${f})
      const pics=['left','centre','right'].map(k=>document.getElementById(k).toDataURL('image/png'))
      return [TejasReview.read().data,pics]
    })()`)
    const [data,urls]=item
    const tiles={}
    for(const [i,pic] of urls.entries()){
      const bytes=Buffer.from(pic.split(',')[1],'base64')
      const digest=hash(bytes)
      if(!done.has(digest))writeFileSync(join(faces,digest+'.png'),bytes)
      done.add(digest)
      tiles[names[i]]=digest
    }
    manifest.keys.push({f,tiles,gear:data.gear})
  }
  assert.deepEqual(errors,[])
  console.log('Sampled',manifest.keys.length,'frames,',done.size,'unique 768px display drawings')
  save(join(out,'inputs.json'),manifest)
}finally{
  clearTimeout(timeout)
  await call('Browser.close',{},false).catch(()=>{})
  worker.kill()
}
