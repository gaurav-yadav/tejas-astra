// Synthetic instrument test. The background is an unmoving crop of the r44
// runway study. All marks are drawn in the glass' own 768-pixel square.
import { digit, heading } from "./instruments.mjs";
const valid=Number.isFinite;
const wrap=angle=>((angle%360)+360)%360;
const round=value=>Math.round(value);
const signed=v=>valid(v)?(round(v)>0?"+":"")+digit(v):"—";
export function hudModel(d) {
  const tape=[];
  if (valid(d.headingDeg)) {
    const centre=wrap(d.headingDeg);
    for(let n=Math.ceil((centre-18)/5)*5;n<=centre+18;n+=5)
      tape.push({x:384+(n-centre)*13,major:n%10===0,label:heading(wrap(n)).slice(0,3)});
  }
  const pitch=valid(d.pitchDeg) && valid(d.bankDeg);
  const steps=[];
  if (pitch) {
    for(let n=-40;n<=40;n+=5) {
      const y=14*(d.pitchDeg-n);
      if (Math.abs(y)<=218) steps.push({y,n});
    }
  }
  return {tape,steps,rotation:pitch?-d.bankDeg*Math.PI/180:0,
    hdg:heading(d.headingDeg),ias:digit(d.iasKt),alt:digit(d.altFt),
    vsi:signed(d.verticalSpeedFpm),pitch:signed(d.pitchDeg),bank:signed(d.bankDeg)};
}
export function drawHud(canvas,data,{transparent=false}={}) {
  const c=canvas.getContext("2d");
  const m=hudModel(data);
  const green="#a7ffab", amber="#ffcf78", shade="#051912";
  c.clearRect(0,0,canvas.width,canvas.height);
  c.save();
  if (transparent) {
    // The studio provides the background behind the combiner.
    c.scale(canvas.width/768,canvas.height/768);
  } else {
    c.fillStyle="#001d16a6";
    c.fillRect(0,0,768,768);
  }
  c.strokeStyle=green;
  c.fillStyle=green;
  c.lineJoin="round";
  c.lineCap="round";
  c.textBaseline="middle";
  c.textAlign="center";
  function line(points,w=4,color=green) {
    c.lineWidth=w;
    c.strokeStyle=color;
    c.beginPath();
    for(const [x,y] of points) c.lineTo(x,y);
    c.stroke();
  }
  function word(text,x,y,size,color=green,w=720) {
    c.font="bold "+size+"px Menlo,monospace";
    c.lineWidth=3;
    c.strokeStyle=shade;
    c.strokeText(text,x,y,w);
    c.fillStyle=text==="—"?amber:color;
    c.fillText(text,x,y,w);
  }
  function box(x,y,w,h) {
    c.fillStyle="#041e19b0";
    c.fillRect(x,y,w,h);
    c.lineWidth=4;
    c.strokeStyle=green;
    c.strokeRect(x,y,w,h);
  }
  for (const {x,major,label} of m.tape) {
    line([[x,77],[x,major?53:65]],3);
    if (major) word(label,x,32,31);
  }
  line([[373,95],[384,79],[395,95]],4);
  word(m.hdg,384,126,44);
  c.save();
  c.beginPath();
  c.rect(186,167,396,416);
  c.clip();
  c.translate(384,375);
  c.rotate(m.rotation);
  for(const {y,n} of m.steps) {
    if (n===0) {
      line([[-270,y],[-46,y]],5);
      line([[46,y],[270,y]],5);
      continue;
    }
    const span=n%10===0?113:78;
    for (const s of [-1,1]) {
      if (n<0) c.setLineDash([12,10]);
      line([[s*42,y],[s*span,y]],3);
      c.setLineDash([]);
      line([[s*span,y],[s*span,y+Math.sign(n)*11]],3);
      // Suppress clipped numbers at the edges as the ladder rolls.
      const x=s*153, cos=Math.cos(m.rotation), sin=Math.sin(m.rotation);
      if (n%10===0 && Math.abs(x*cos-y*sin)<165 && Math.abs(x*sin+y*cos)<179)
        word(signed(n),x,y,29);
    }
  }
  c.restore();
  if (m.steps.length) {
    const wings=[[287,375],[349,375],[367,395],[384,375],[401,395],[419,375],[481,375]];
    line(wings,13,shade);
    line(wings,6,"#e2ffcd");
  } else word("ATT  —",384,375,51,amber);
  word("KT",98,306,32);
  word("FT",670,306,32);
  box(22,336,152,78);
  box(594,336,152,78);
  word(m.ias,98,379,52,green,137);
  word(m.alt,670,379,52,green,139);
  for (const [k,v,x] of [["PITCH",m.pitch,139],["FT/MIN",m.vsi,384],["BANK",m.bank,629]]) {
    word(k,x,614,29);
    word(v,x,664,45);
  }
  word("SIM",384,728,28,"#d1ffc6");
  c.restore();
  canvas.setAttribute("aria-label","Simulated HUD · heading "+m.hdg+", speed "+m.ias+
    " knots, altitude "+m.alt+" feet, pitch "+m.pitch+", bank "+m.bank+", vertical speed "+m.vsi);
}
