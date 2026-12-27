import {power} from "./power.mjs";

// One ordered channel for commands and animation time. A suspended tab cannot
// skip over a whole startup or drain the fuel bar on its first frame back.
export async function powerLink({post,connected,locked,freeze,publish,fail}) {
  let result=0, started=0;
  let last=performance.now(), busy=false, state, queue=Promise.resolve();
  const ui=power({send});
  function refresh() {ui.render(state,locked());}
  function request(action,value) {
    const pending=queue.then(async()=>{
      if (action==="tick" && value>0 && (freeze() || document.hidden)) return state;
      const data=await post({op:"power",action,value});
      if (!connected()) return data;
      if (data.checkState===2) {
        if (state?.checkState!==2) started=performance.now();
        result=data.link || (performance.now()-started>=5000 ? -2 : 0);
      } else if (data.checkState!==3) result=0;
      state={...data,link:result};
      refresh();
      publish(state);
      return data;
    });
    queue=pending.catch(()=>{});
    return pending;
  }
  async function send(action,value=1) {
    if (locked()) return;
    const result=await request(action,value);
    if (!result.accepted) throw Error("Unavailable in this state.");
  }
  await request("tick",0);
  const interval=setInterval(async()=>{
    if (!connected()) { clearInterval(interval); return; }
    const now=performance.now(), dt=Math.min(.25,(now-last)/1000);
    last=now;
    if (busy || document.hidden || freeze() || !(state.running || (state.starter && !state.review) || state.selfTest || state.phase===5)) return;
    busy=true;
    try {await request("tick",dt);}
    catch(error) {clearInterval(interval); if(connected()) fail(error);}
    finally {busy=false;}
  },125);
  return {refresh,reset:()=>request("running",1).catch(fail)};
}
