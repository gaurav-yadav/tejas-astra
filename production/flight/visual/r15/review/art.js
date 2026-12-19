/* Original upper display proof for the visual game study.
 * Pure drawing functions. d uses the same synthetic test values as 13.
 * No model identifiers, blueprints, telemetry or operator procedures.
 */
function upperArtwork(d,face){
  const image=document.createElement('canvas')
  image.width=image.height=528
  const c=image.getContext('2d')
  c.scale(2,2)
  const white='#d5eed2',green='#99dd80',aqua='#75d8b5',line='#679077',
        muted='#73aa9d',amber='#efba65',ink='#030f13',lime='#c2e679'
  const number=x=>String(Math.round(x))
  const val=(str,x,y,n,colour=white,align='center',weight=500)=>{
    c.fillStyle=colour;c.font=weight+' '+n+'px "Menlo", "DejaVu Sans Mono", monospace'
    c.textAlign=align;c.textBaseline='middle';c.fillText(str,x,y)
  }
  function segment(a,b,x,y,colour=line,w=1.6){
    c.beginPath();c.moveTo(a,b);c.lineTo(x,y);c.strokeStyle=colour;c.lineWidth=w;c.stroke()
  }
  function rect(x,y,w,h,col=ink){c.fillStyle=col;c.fillRect(x,y,w,h)}
  function frame(x,y,w,h,col=line,r=2,w0=1.5){
    c.strokeStyle=col;c.lineWidth=w0;c.beginPath();c.roundRect(x,y,w,h,r);c.stroke()
  }
  function ring(x,y,r,start,end,col,w){
    c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.arc(x,y,r,start,end);c.stroke()
  }
  rect(0,0,264,264)
  if(face==='left'){
    c.save();c.translate(132,134)
    const bank=Math.round(d.bankDeg)*Math.PI/180
    const pitch=Math.round(d.pitchDeg)
    c.save()
    c.beginPath();c.arc(0,0,87,0,Math.PI*2);c.clip()
    c.rotate(-bank);c.translate(0,3.35*pitch)
    const sky=c.createLinearGradient(0,-110,0,0),soil=c.createLinearGradient(0,0,0,110)
    sky.addColorStop(0,'#0e567f');sky.addColorStop(1,'#36b0cd')
    soil.addColorStop(0,'#bd6b41');soil.addColorStop(1,'#76392f')
    rect(-160,-180,320,180,sky);rect(-160,0,320,180,soil)
    segment(-100,0,100,0,white,2.1)
    for(let a=-30;a<=40;a+=5){
      if(a===0)continue
      const w=a%10===0?26:12,y=-a*3.35
      segment(-w,y,w,y,white,1.9)
      if(a%10===0)for(const t of [-1,1])val(String(Math.abs(a)),t*39,y,11.5,white)
    }
    c.restore()
    ring(0,0,87,0,Math.PI*2,'#94af9d',1.3)
    for(const i of [-60,-45,-30,-20,-10,0,10,20,30,45,60]){
      c.save();c.rotate(Math.PI*i/180)
      segment(0,-89,0,i%30===0?-100:-94,white,2);c.restore()
    }
    c.save();c.rotate(-bank)
    c.fillStyle=amber;c.beginPath();c.moveTo(-6,-81);c.lineTo(0,-91);c.lineTo(6,-81);c.fill()
    c.restore()
    for(const i of [-1,1]){
      for(const [w,col] of [[8,ink],[3.4,'#ffce64']]){
        segment(i*56,0,i*22,0,col,w);segment(i*22,-1,i*22,11,col,w)
      }
    }
    ring(0,0,4.5,0,2*Math.PI,'#f3d374',2)
    c.restore()
    for(const [t,label,n] of [[23,'KT',d.iasKt],[241,'FT',d.altFt]]){
      val(label,t,29,14,green)
      for(let i=0;i<15;i++){
        const y=57+i*11
        segment(t-4,y,t-4+(i%3===0?15:8),y,green,2)
      }
      rect(t-19,118,38,27);frame(t-19,118,38,27,green,1,1.9)
      val(number(n),t,132,17,white,'center',650)
    }
    val(String(Math.round(d.headingDeg)%360).padStart(3,'0')+'°',132,18,18,green,'center',650)
    val('TEST',132,245,13,amber)
    segment(49,244,99,244,muted);segment(165,244,215,244,muted)
  }else if(face==='right'){
    const rpm=Math.round(d.rpmPct),kg=Math.round(d.fuelKg),fill=kg/2000
    const tape=(x,total,a,b,ticks)=>{
      segment(x,43,x,205,line,2)
      for(let j=0;j<=ticks;j++){
        const y=205-162*j/ticks
        segment(x-1,y,x-(j%5===0?12:6),y,green,2)
      }
      rect(x+4,44,10,161,'#122c21');rect(x+4,205-161*total,10,161*total,a)
      segment(x,205-161*total,x+18,205-161*total,b,2.5)
    }
    val('RPM',38,23,15,aqua);val('FUEL',103,23,14,aqua)
    tape(32,rpm/100,green,white,20)
    tape(92,fill,aqua,white,16)
    val(number(rpm),38,225,20,lime,'center',600);val(number(kg),94,225,17,white)
    segment(129,16,129,238,line)
    val('ENGINE',192,24,15,green)
    frame(145,41,97,38,green,10,2)
    val(number(rpm)+' %',194,61,23,lime,'center',600)
    val('FUEL KG',192,99,15,green)
    frame(145,114,97,35,green,3,2)
    val(number(kg),194,133,22,white,'center',600)
    segment(145,166,241,166,line)
    for(let j=0;j<10;j++)rect(148+j*9,180,6,21,j/10<fill?green:'#254334')
    val('TOTAL',191,220,13,muted)
    val('TEST',191,244,13,amber)
  }else if(face==='key'){
    const col='#7caca3',lo='#5f9287'
    val('DISPLAY TEST',21,29,17,col,'left')
    val('1/1',244,29,16,col,'right');segment(16,45,247,45,lo,1.1)
    for(const [i,txt] of ['FLIGHT','HEADING','ENGINE','STANDBY'].entries()){
      const y=67+i*32;val((i+1)+'  '+txt,22,y,16,col,'left')
      val('ON',237,y,16,col,'right')
    }
    segment(16,193,247,193,lo,1.1);val('TEST DATA',22,217,15,col,'left')
    rect(222,224,15,2,lo)
  }else if(face==='strip'){
    const wash=c.createLinearGradient(0,0,254,250)
    wash.addColorStop(0,'#a5b9a5');wash.addColorStop(.5,'#799b85');wash.addColorStop(1,'#6f8e7d')
    rect(0,0,264,264,wash)
    for(const y of [47,134,221]){
      segment(16,y,63,y,'#455d52',5)
      segment(201,y,248,y,'#455d52',5)
    }
    for(const y of [92,176])segment(22,y,242,y,'#648574',1.6)
    frame(8,4,248,256,'#557562',6,3)
  }else throw Error('unknown face')
  return image.toDataURL('image/png')
}
