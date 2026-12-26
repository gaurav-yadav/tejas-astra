import {displaySample} from "./timeline.mjs";

// Four approximate corners on the H01 pilot.off study, clockwise from upper left.
// The transparent lower edge keeps the grip in front of the centre display.
export const plates = {
  left:   [[303,403],[560,403],[573,636],[328,636]],
  centre: [[654,578],[899,578],[892,789],[660,789]],
  right:  [[992,403],[1249,403],[1224,636],[979,636]],
  standby:[[374,192],[505,192],[515,315],[383,315]],
  engine: [[1048,192],[1178,192],[1168,315],[1037,315]],
  status: [[729,265],[899,265],[893,419],[734,419]]
};

// Same unit-square projection as the earlier instrument study. The plate itself
// is fluid, so the matrices use CSS pixels after every resize.
export function project(corners, width) {
  const [[a,b],[c,d],[e,f],[g,h]] = corners.map(pair=>pair.map(x=>x*width/1552));
  const dx=a-c+e-g, dy=b-d+f-h;
  const det=(c-e)*(h-f)-(g-e)*(d-f);
  const u=(dx*(h-f)-(g-e)*dy)/det, v=((c-e)*dy-dx*(d-f))/det;
  return [(c-a+u*c)/768,(d-b+u*d)/768,0,u/768,
          (g-a+v*g)/768,(h-b+v*h)/768,0,v/768,0,0,1,0,a,b,0,1];
}

export const sides = ["left","centre","right"];
export const names = {left:"Flight",centre:"Heading",right:"Engine",status:"Status",route:"Route"};
export function sample(state, cycle, source) {
  const readings = cycle ? TejasSamples.frame(cycle) :
    source === "manual" ? {...state,gear:{}} : TejasSamples.preset(source);
  return displaySample(readings,state);
}
export const digit = value => Number.isFinite(value) ? String(Math.round(value)) : "—";
export const heading = value => Number.isFinite(value) ? String(Math.round(value)%360).padStart(3,"0")+"°" : "—";
export const pct = v => digit(v*100)+"%";
export function clear(canvas, bg="#041311") {
  const ctx = canvas.getContext("2d",{alpha:false});
  ctx.fillStyle = bg;
  ctx.fillRect(0,0,canvas.width,canvas.height);
  return ctx;
}
export function label(ctx, text, x, y, size, color="#b9ffcb", align="left", width=720) {
  ctx.font = "600 "+size+"px Menlo,monospace";
  ctx.textBaseline = "middle";
  ctx.fillStyle = color;
  ctx.textAlign = align;
  ctx.fillText(text,x,y,width);
}
export function list(canvas, title, rows) {
  const ctx=clear(canvas);
  label(ctx,title,42,88,76,"#8beddc");
  ctx.fillStyle="#245944";
  ctx.fillRect(42,154,680,5);
  rows.forEach(([k,v,color],i)=>{
    label(ctx,k,42,243+i*142,60,"#80c8a5");
    label(ctx,v,721,243+i*142,74,color || "#dcffe8","right",365);
  });
}
export function face(canvas,page,data) {
  if (page==="status") {
    const gear=key=>data.gear[key]?.toUpperCase()??"—";
    list(canvas,"TEST  /  GEAR",[["NOSE",gear("nose")],["LEFT",gear("left")],
      ["RIGHT",gear("right")],["HDG",heading(data.headingDeg)]]);
  } else if (page==="engine") {
    list(canvas,"TEST", [["RPM %",digit(data.rpmPct)],["KG",digit(data.fuelKg)],
      ["KT",digit(data.iasKt)],["FT",digit(data.altFt)]]);
  } else {
    TejasFaces.draw(canvas,page==="standby"?"left":page,data,"flight",1);
  }
}

// A fixed sketch in screen pixels. The selector is shared between screens.
// There are no coordinates, distances, targets or route calculations.
export const points=[
  ["APRON",111,482],["GROVE",238,266],["LAKE",404,346],["RIDGE",531,169],["BAY",651,425]
];
export function advance(index,step) {
  return ((index+step)%points.length+points.length)%points.length;
}
export function route(canvas,selected) {
  const c=clear(canvas);
  label(c,"ROUTE",31,45,42,"#95ffc6");
  label(c,"TEST DATA",737,45,32,"#ffc677","right");
  c.fillStyle="#295c52";
  c.fillRect(29,80,710,3);
  c.fillRect(29,566,710,3);
  c.strokeStyle="#1a3e37";
  c.lineWidth=2;
  c.beginPath();
  for(let x=61;x<741;x+=65) {c.moveTo(x,99);c.lineTo(x,547);}
  for(let y=130;y<547;y+=65) {c.moveTo(29,y);c.lineTo(739,y);}
  c.stroke();
  c.strokeStyle="#78c3c5";
  c.lineWidth=5;
  c.setLineDash([14,10]);
  c.beginPath();
  for(const [,x,y] of points) c.lineTo(x,y);
  c.stroke();
  c.setLineDash([]);
  points.forEach(([name,x,y],i)=>{
    const on=selected===i;
    const ink=on?"#ffc677":"#9bf9dc";
    c.beginPath();
    c.arc(x,y,29,0,Math.PI*2);
    c.fillStyle=on?ink:"#082522";
    c.fill();
    c.strokeStyle=ink;
    c.lineWidth=4;
    c.stroke();
    if (on) {
      c.beginPath();
      c.arc(x,y,40,0,Math.PI*2);
      c.stroke();
    }
    label(c,String(i+1),x,y+2,36,on?"#101511":ink,"center");
    label(c,name,x,y+(i===0 || i===1?-68:68),30,ink,"center");
  });
  label(c,"POINT",38,614,30,"#8dd5bd");
  label(c,(selected+1)+" / "+points.length,38,667,54,"#e3fff6");
  label(c,points[selected][0],730,648,67,"#ffc677","right");
  label(c,"FICTIONAL SCHEMATIC",384,731,25,"#94d9bb","center");
}

// Test pattern for the display-only startup and shutdown demonstration.
export function transition(canvas,key,stage,progress) {
  const ctx=clear(canvas,"#041214"), closing=stage===3;
  const ink=closing?"#ffc378":"#9ff8cb";
  const title={left:"LEFT",centre:"CENTRE",right:"RIGHT",standby:"STBY",status:"PANEL",engine:"AUX"}[key];
  label(ctx,title,42,70,51,ink);
  label(ctx,"TEST",726,70,39,"#fccc75","right");
  ctx.fillStyle="#285856";
  ctx.fillRect(42,127,684,4);
  if (!closing) {
    const bars=["#a8fcbb","#83ddf9","#f4db8c","#df9177","#9d9acc","#edf4f1"];
    for (let i=0;i<bars.length;i++) {
      ctx.fillStyle=bars[i];
      ctx.fillRect(42+i*115,170,109,143);
      const g=38+38*i;
      ctx.fillStyle="rgb("+g+","+g+","+g+")";
      ctx.fillRect(42+i*115,319,109,50);
    }
  } else {
    ctx.strokeStyle=ink;
    ctx.lineWidth=12;
    ctx.beginPath();
    ctx.arc(384,267,95,-1.1,Math.PI*2-2.04);
    ctx.stroke();
    ctx.fillStyle=ink;
    ctx.fillRect(377,145,14,128);
  }
  label(ctx,closing?"SHUTDOWN":"DISPLAY CHECK",384,466,67,ink,"center",660);
  ctx.fillStyle="#163b37";
  ctx.fillRect(42,558,684,28);
  ctx.fillStyle=ink;
  ctx.fillRect(42,558,684*progress,28);
  label(ctx,pct(progress),384,660,67,"#dbfff6","center");
}
