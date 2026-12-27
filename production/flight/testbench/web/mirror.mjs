// Draw the same three MFD faces in the isolated Blender scene. No arbitrary
// screenshots, user media, filenames or external hosts are accepted.
export function mirror(id,connected) {
  const canvas=document.createElement("canvas");
  canvas.width=256;
  canvas.height=3*256;
  const ctx=canvas.getContext("2d",{alpha:false,willReadFrequently:true});
  const screens=["left","centre","right"].map(key=>document.getElementById("pit-"+key));
  let busy=false,dirty=true;
  const status=document.createElement("small");
  status.id="mirrorStatus";
  document.getElementById("studioHelp").append(status);
  const timer=setInterval(async()=>{
    if (!connected()) { clearInterval(timer); return; }
    if (busy || !dirty) return;
    dirty=false;
    busy=true;
    try {
      ctx.fillStyle="#020608";
      ctx.fillRect(0,0,canvas.width,canvas.height);
      screens.forEach((screen,i)=>{
        if (screen.hidden) return;
        ctx.globalAlpha=Number(screen.style.opacity)*(screen.style.filter==="none"?1:.72);
        ctx.drawImage(screen,0,i*256,256,256);
        ctx.globalAlpha=1;
      });
      const response=await fetch("/displays",{
        method:"POST", headers:{"Content-Type":"application/octet-stream","X-Session":id},
        body:ctx.getImageData(0,0,canvas.width,canvas.height).data,signal:AbortSignal.timeout(3000)
      });
      if (!response.ok) throw Error();
      status.textContent="";
    } catch {
      status.textContent=" · Screen link unavailable";
      dirty=true;
    } finally {busy=false;}
  },125);
  return ()=>{dirty=true;};
}
