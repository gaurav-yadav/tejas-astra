import {drawHud} from "./hud.mjs";

// Fixed RGBA layout shared with Studio. Only the six instrument renders and
// the HUD artwork are mirrored, never the page or the runway photograph.
const tiles=[
  ["left",0,0,256], ["centre",0,256,256], ["right",0,512,256],
  ["standby",0,768,128], ["status",128,768,128], ["engine",0,896,128]
];

function equal(a,b) {
  if (!b || a.length!==b.length) return false;
  for (let i=0;i<a.length;i++) if (a[i]!==b[i]) return false;
  return true;
}

export function mirror(id,connected) {
  const canvas=document.createElement("canvas");
  canvas.width=256;
  canvas.height=1280;
  const ctx=canvas.getContext("2d",{alpha:true,willReadFrequently:true});
  ctx.imageSmoothingQuality="high";
  const hud=document.createElement("canvas");
  hud.width=hud.height=256;

  function paint({faces,sample,level,hudLevel,night}) {
    ctx.fillStyle="#020608";
    ctx.fillRect(0,0,256,1024);
    ctx.clearRect(0,1024,256,256);
    ctx.save();
    try {
      if (night && "filter" in ctx) ctx.filter="brightness(.72) saturate(.82)";
      const dim=night && !("filter" in ctx) ? .72 : 1;
      if (level) {
        ctx.globalAlpha=level*dim;
        for (const [key,x,y,size] of tiles) ctx.drawImage(faces[key],x,y,size,size);
      }
      if (hudLevel) {
        drawHud(hud,sample,{transparent:true});
        // Fade the complete drawing once, including overlapping strokes.
        ctx.globalAlpha=hudLevel*dim;
        ctx.drawImage(hud,0,1024);
      }
    } finally {
      ctx.restore();
    }
    return ctx.getImageData(0,0,canvas.width,canvas.height).data;
  }

  let busy=false,pending,last;
  const status=document.createElement("small");
  status.id="mirrorStatus";
  document.getElementById("studioHelp").append(status);
  const timer=setInterval(async()=>{
    if (!connected()) { clearInterval(timer); return; }
    if (busy || !pending) return;
    const frame=pending;
    pending=undefined;
    busy=true;
    try {
      const body=paint(frame);
      const pixels=new Uint32Array(body.buffer,body.byteOffset,body.byteLength/4);
      if (equal(pixels,last)) return;
      const response=await fetch("/displays",{
        method:"POST", headers:{"Content-Type":"application/octet-stream","X-Session":id},
        body,signal:AbortSignal.timeout(3000)
      });
      if (!response.ok) throw Error();
      last=pixels;
      status.textContent="";
    } catch {
      status.textContent=" · Screen link unavailable";
      // A lost reply leaves the remote frame uncertain. Retry the latest
      // sample even if it matches the last confirmed frame.
      last=undefined;
      pending??=frame;
    } finally {busy=false;}
  },125);
  return frame=>{pending=frame;};
}
