/* New synthetic upper-right instrument for the original visual study.
 * Use exactly the same rounded RPM and fuel values and sequence as 15.
 * Local coordinates are a 264-unit square painted at twice scale.
 */
function upperArtwork(d,face){
  if(face!=='right')throw new Error('Only the upper right test face is drawn here')
  const image=document.createElement('canvas')
  image.width=image.height=528
  const g=image.getContext('2d')
  g.scale(2,2)
  const ink='#020909',quiet='#446e59',fine='#547e60',green='#73b785',
        marker='#9ecd92',value='#cae6b8',flag='#c89a5a'
  g.fillStyle=ink;g.fillRect(0,0,264,264)
  const rpm=Math.round(d.rpmPct),kg=Math.round(d.fuelKg)
  function line(x1,y1,x2,y2,color,width=1.8){
    g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2)
    g.strokeStyle=color;g.lineWidth=width;g.stroke()
  }
  function label(text,x,y,size,color=green,bold=500){
    g.fillStyle=color;g.font=bold+' '+size+'px "Menlo", "DejaVu Sans Mono", monospace'
    g.textAlign='center';g.textBaseline='middle';g.fillText(text,x,y)
  }
  function tape(x,fraction,name,count){
    const low=211,high=48
    const y=low-(low-high)*fraction
    label(name,x-1,25,15)
    line(x,high,x,low,fine,2)
    for(let i=0;i<=count;i++){
      const py=low-i*(low-high)/count
      line(x-1,py,x-(i%4===0?15:8),py,i%4===0?green:fine,1.8)
    }
    line(x+7,low,x+7,high,quiet,1.6)
    line(x+7,low,x+7,y,green,3)
    g.beginPath();g.moveTo(x+2,y);g.lineTo(x+19,y-6);g.lineTo(x+19,y+6)
    g.closePath();g.fillStyle=marker;g.fill()
    line(x-5,y,x+10,y,value,2)
  }
  tape(36,rpm/100,'RPM',20)
  tape(90,kg/2000,'FUEL',16)
  line(120,15,120,222,quiet,1.4)
  function readout(y,title,content){
    label(title,188,y,16)
    g.beginPath();g.roundRect(134,y+16,108,44,3)
    g.strokeStyle=fine;g.lineWidth=1.6;g.stroke()
    label(content,188,y+39,27,value,600)
  }
  readout(30,'RPM %',String(rpm))
  readout(126,'FUEL KG',String(kg))
  line(19,236,96,236,quiet)
  line(168,236,244,236,quiet)
  label('TEST',132,236,14,flag)
  return image.toDataURL('image/png')
}
