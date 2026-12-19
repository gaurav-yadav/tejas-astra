/* Three original game-study displays. Pixel space is 768 square.
   All inputs are synthetic display values, never physical sensor readings. */
(function(root) {
  'use strict'
  const paper='#edfff1', ink='#061414', green='#93f9a7', muted='#72bea2',
        rule='#356d5e', blue='#86eaff', amber='#ffc677', warn='#ffb167'
  const size=768, rad=Math.PI/180
  const valid=Number.isFinite
  const wrap=x=>(x%360+360)%360
  const sign=x=>Math.round(x)>0?'+'+Math.round(x):String(Math.round(x)).replace('-','−')
  const hdg=x=>String(wrap(Math.round(x))).padStart(3,'0')+'°'
  const formatted=(x,fn=Math.round)=>valid(x)?String(fn(x)):'—'
  const colour=(x,c=paper)=>valid(x)?c:warn

  function label(ctx,text,x,y,px,tone=paper,align='center',limit=740,weight=700){
    ctx.fillStyle=tone
    ctx.font=weight+' '+px+'px Menlo, Consolas, "Liberation Mono", monospace'
    ctx.textAlign=align
    ctx.textBaseline='middle'
    ctx.fillText(String(text),x,y,limit)
  }
  function line(ctx,x,y,a,b,c,width=4){
    ctx.strokeStyle=c
    ctx.lineWidth=width
    ctx.beginPath()
    ctx.moveTo(x,y)
    ctx.lineTo(a,b)
    ctx.stroke()
  }
  function path(ctx,xy,c,width=4,fill=false){
    ctx.beginPath()
    xy.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y))
    if(fill){
      ctx.closePath()
      ctx.fillStyle=c
      ctx.fill()
    }else{
      ctx.lineWidth=width
      ctx.strokeStyle=c
      ctx.stroke()
    }
  }
  function ring(ctx,x,y,r,c,width=4,start=0,end=360){
    ctx.beginPath()
    ctx.arc(x,y,r,start*rad,end*rad)
    ctx.strokeStyle=c
    ctx.lineWidth=width
    ctx.stroke()
  }
  function header(ctx,title){
    ctx.fillStyle=ink
    ctx.fillRect(0,0,size,size)
    label(ctx,title,28,39,37,green,'left',426)
    label(ctx,'TEST DATA',741,39,30,amber,'right')
    line(ctx,24,72,744,72,rule,3)
  }
  function lost(ctx,x,y,field,width=300){
    ctx.fillStyle='#251d11'
    ctx.fillRect(x-width/2,y-39,width,78)
    label(ctx,field+' —',x,y+1,43,warn,'center',width-20)
  }

  function attitude(ctx,d){
    const {pitchDeg:pitch,bankDeg:bank}=d
    ctx.save()
    ctx.translate(384,334)
    const r=191
    if(!valid(pitch) || !valid(bank)){
      ring(ctx,0,0,r,rule,4)
      lost(ctx,0,-24,'ATT')
      label(ctx,'NO DATA',0,55,34,amber)
    }else{
      // Nose up moves the horizon down. A positive bank tilts it
      // counterclockwise around the fixed aircraft mark on screen.
      ctx.save()
      ctx.beginPath()
      ctx.arc(0,0,r,0,Math.PI*2)
      ctx.clip()
      ctx.rotate(-bank*rad)
      ctx.translate(0,Math.max(-90,Math.min(90,pitch))*7)
      ctx.fillStyle='#287aa0'
      ctx.fillRect(-220,-920,440,920)
      ctx.fillStyle='#81512d'
      ctx.fillRect(-220,0,440,920)
      line(ctx,-216,0,216,0,paper,5)
      for(let t=-90;t<=90;t+=5){
        if(t===0 || Math.abs(pitch-t)>31)continue
        const y=-t*7
        const main=t%10===0
        const a=main?71:41
        if(t<0)ctx.setLineDash([10,6])
        for(const dx of [-1,1]){
          line(ctx,dx*14,y,dx*a,y,paper,main?4:3)
          if(main)line(ctx,a*dx,y,a*dx,y+Math.sign(t)*10,paper,3)
        }
        ctx.setLineDash([])
        if(main && Math.abs(pitch-t)<19){
          for(const dx of [-1,1])label(ctx,Math.abs(t),dx*101,y,27,paper)
        }
      }
      ctx.restore()
      ring(ctx,0,0,r,muted,4)
      for(const a of [-60,-45,-30,-20,-10,0,10,20,30,45,60]){
        ctx.save()
        ctx.rotate(a*rad)
        line(ctx,0,-200,0,a%30===0?-226:-213,a%30===0?paper:muted,5)
        ctx.restore()
      }
      ctx.save()
      ctx.rotate(-bank*rad)
      path(ctx,[[-13,-181],[0,-203],[13,-181]],amber,3,true)
      ctx.restore()
      for(const dx of [-1,1]){
        const w=[[dx*148,0],[dx*53,0],[dx*53,22]]
        path(ctx,w,'#152223',15)
        path(ctx,w,'#ffdc79',7)
      }
      ring(ctx,0,0,10,ink,9)
      ring(ctx,0,0,10,'#ffdc79',5)
    }
    ctx.restore()
    const att=[['PITCH',pitch,99],['BANK',bank,669]]
    for(const [word,x,at] of att){
      label(ctx,word,at,301,31,muted)
      label(ctx,formatted(x,n=>sign(n)+'°'),at,355,51,colour(x), 'center',153)
    }
  }

  function flight(ctx,d){
    header(ctx,'FLIGHT')
    attitude(ctx,d)
    line(ctx,24,558,744,558,rule,3)
    line(ctx,384,579,384,744,rule,3)
    for(const [field,x,title,width] of [
      [d.iasKt,198,'IAS  KT',310],[d.altFt,570,'BARO  FT',318]
    ]){
      label(ctx,title,x,603,36,green)
      label(ctx,formatted(field),x,692,106,colour(field),'center',width)
    }
  }

  function compass(ctx,d){
    header(ctx,'HEADING / GEAR')
    const a=d.headingDeg
    if(!valid(a)){
      lost(ctx,384,276,'HDG')
      label(ctx,'NO DATA',384,350,34,amber)
    }else{
      ctx.save()
      ctx.translate(384,299)
      ctx.scale(.914,.914)
      ring(ctx,0,0,211,rule,3)
      for(let v=0;v<360;v+=5){
        const theta=(v-a)*rad
        const major=v%30===0
        const dir=v%90===0
        const dx=Math.sin(theta),dy=-Math.cos(theta)
        const r=major?189:v%10===0?198:204
        line(ctx,r*dx,r*dy,211*dx,211*dy,major?paper:muted,major?5:3)
        if(major){
          const labelValue=dir?['N','E','S','W'][v/90]:String(v/10).padStart(2,'0')
          label(ctx,labelValue,160*dx,160*dy,dir?44:33,dir?green:blue)
        }
      }
      path(ctx,[[-18,-226],[18,-226],[0,-204]],amber,3,true)
      label(ctx,hdg(a),0,7,85,paper,'center',234)
      label(ctx,'HDG',0,78,26,muted)
      ctx.restore()
    }
    line(ctx,24,516,744,516,rule,3)
    // The lower edge of the real screen plane is behind the study grip.
    ctx.save()
    ctx.translate(0,-51)
    const gear=d.gear||{}
    for(const [key,name,x] of [['left','LEFT',136],['nose','NOSE',384],['right','RIGHT',632]]){
      const state=gear[key]
      const c=state==='down'?green:state==='up'?blue:amber
      label(ctx,name,x,600,34,muted)
      if(state==='down'||state==='up'){
        const dy=state==='up'?-1:1
        path(ctx,[[x-22,652-dy*10],[x,652+dy*8],[x+22,652-dy*10]],c,7)
      }else if(state==='transit'){
        path(ctx,[[x-23,651],[x,636],[x+23,651],[x,666],[x-23,651]],c,5)
      }else{
        line(ctx,x-16,637,x+16,665,c,5)
        line(ctx,x+16,637,x-16,665,c,5)
      }
      const names={transit:'TRANSIT',up:'UP',down:'DOWN'}
      label(ctx,Object.hasOwn(names,state)?names[state]:'—',x,714,49,c,'center',215)
    }
    ctx.restore()
  }

  function vertical(ctx,d){
    header(ctx,'VERTICAL / ENG')
    const v=d.verticalSpeedFpm
    // Semicircle. The scale stops at ±2,000 in this study. The
    // separate signed number remains uncapped outside that drawing.
    ctx.save()
    ctx.translate(164,316)
    const radius=205
    ring(ctx,0,0,radius,muted,4,-70,70)
    for(let i=-8;i<=8;i++){
      const angle=-i*8.75*rad
      const x=Math.cos(angle),y=Math.sin(angle)
      const r=i%4===0?178:i%2===0?187:195
      line(ctx,r*x,r*y,(radius+2)*x,(radius+2)*y,i%4===0?paper:muted,i%4===0?5:3)
      if(i%4===0)label(ctx,sign(i*250),x*224,y*217,31,green,'left')
    }
    if(valid(v)){
      ctx.save()
      ctx.rotate(-Math.max(-1,Math.min(1,v/2000))*70*rad)
      path(ctx,[[-28,-6],[160,-6],[185,0],[160,6],[-28,6]],paper,2,true)
      ctx.restore()
      ring(ctx,0,0,14,ink,10)
      ring(ctx,0,0,12,green,6)
    }else{
      label(ctx,'V/S',0,-17,42,amber)
      label(ctx,'—',0,29,58,amber)
    }
    ctx.restore()
    label(ctx,'V/S',603,219,38,green)
    label(ctx,formatted(v,sign),603,308,88,colour(v),'center',272)
    label(ctx,'FT/MIN',603,389,35,green)
    if(valid(v)&&Math.abs(v)>2000)label(ctx,'OFF SCALE',603,460,30,amber)
    line(ctx,24,558,744,558,rule,3)
    line(ctx,384,579,384,744,rule,3)
    label(ctx,'RPM  %',199,603,36,green)
    label(ctx,'FUEL  KG',566,603,36,green)
    label(ctx,formatted(d.rpmPct),198,676,83,colour(d.rpmPct),'center',295)
    label(ctx,formatted(d.fuelKg),565,694,99,colour(d.fuelKg),'center',313)
    line(ctx,59,734,337,734,rule,12)
    if(valid(d.rpmPct)&&d.rpmPct>0){
      line(ctx,59,734,59+278*Math.min(1,d.rpmPct/100),734,blue,12)
    }
  }

  const pages={left:flight, centre:compass, right:vertical}
  function draw(canvas,side,data,page='flight',brightness=1){
    if(!Object.hasOwn(pages,side))throw RangeError('Unknown display')
    const ctx=canvas.getContext('2d',{alpha:false})
    ctx.save()
    ctx.setTransform(canvas.width/size,0,0,canvas.height/size,0,0)
    if(page==='flight'){
      pages[side](ctx,data)
    }else{
      header(ctx,side.toUpperCase())
      label(ctx,'PAGE',384,326,77,amber)
      label(ctx,'UNAVAILABLE',384,423,79,amber,'center',670)
    }
    if(brightness<1){
      ctx.fillStyle='rgba(0,0,0,'+(1-Math.max(0,brightness))+')'
      ctx.fillRect(0,0,size,size)
    }
    ctx.restore()
  }
  root.TejasFaces=Object.freeze({draw,hdg})
})(globalThis)
