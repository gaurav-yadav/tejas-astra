// Comparison artwork for the original synthetic compass. The eye and grip stay fixed.
function compass(ctx,d){
  header(ctx,'HEADING / GEAR')
  const alt=globalThis.layoutChoice==='column'
  const a=d.headingDeg
  if(!valid(a)){
    lost(ctx,alt?240:384,276,'HDG')
    label(ctx,'NO DATA',alt?240:384,350,34,amber)
  }else{
    ctx.save()
    ctx.translate(alt?240:384,alt?337:277)
    const scale=alt ? .993 : .826
    ctx.scale(scale,scale)
    ring(ctx,0,0,211,rule,3)
    for(let v=0;v<360;v+=5){
      const theta=(v-a)*rad
      const major=v%30===0, dir=v%90===0
      const dx=Math.sin(theta),dy=-Math.cos(theta)
      const r=major?189:v%10===0?198:204
      line(ctx,r*dx,r*dy,211*dx,211*dy,major?paper:muted,major?5:3)
      if(major){
        const labelValue=dir?['N','E','S','W'][v/90]:String(v/10).padStart(2,'0')
        label(ctx,labelValue,157*dx,157*dy,dir?46:36,dir?green:blue)
      }
    }
    path(ctx,[[-18,-226],[18,-226],[0,-204]],amber,3,true)
    label(ctx,hdg(a),0,6,92,paper,'center',236)
    label(ctx,'HDG',0,78,27,muted)
    ctx.restore()
  }
  if(alt)line(ctx,475,103,475,572,rule,3)
  else line(ctx,24,467,744,467,rule,3)
  const states=d.gear||{}
  for(const [i,key] of ['left','nose','right'].entries()){
    const name=key.toUpperCase()
    const state=states[key]
    const c=state==='down'?green:state==='up'?blue:amber
    const x=alt?613:136+248*i
    const y=alt?141+i*168:505
    const b=x-64
    if(alt&&i>0)line(ctx,504,y-54,722,y-54,rule,2)
    label(ctx,name,x+28,y,36,muted)
    if(state==='down'||state==='up'){
      const dy=state==='up'?-1:1
      path(ctx,[[b-17,y-dy*7],[b,y+dy*9],[b+17,y-dy*7]],c,7)
    }else if(state==='transit'){
      path(ctx,[[b-17,y],[b,y-14],[b+17,y],[b,y+14],[b-17,y]],c,5)
    }else{
      line(ctx,b-14,y-14,b+14,y+14,c,5)
      line(ctx,b+14,y-14,b-14,y+14,c,5)
    }
    const names={transit:'TRANSIT',up:'UP',down:'DOWN'}
    label(ctx,Object.hasOwn(names,state)?names[state]:'—',x,y+(alt?62:51),52,c,'center',218)
  }
}
