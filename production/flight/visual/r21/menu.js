/* Stand-alone drawing for the one static visual test surface. This is
   original review artwork, with no menu logic or simulator state. */
function menuTestCard(){
  const canvas=document.createElement('canvas')
  canvas.width=canvas.height=536
  const c=canvas.getContext('2d')
  c.scale(2,2)
  c.fillStyle='#031114'
  c.fillRect(0,0,268,268)
  c.translate(4,4)
  const light='#abd6c4',main='#91c8b8',muted='#77ad9f'
  function text(s,x,y,n,tone=main,align='left',weight=600) {
    c.font=weight+' '+n+'px Menlo, "DejaVu Sans Mono", monospace'
    c.fillStyle=tone
    c.textBaseline='middle'
    c.textAlign=align
    if (c.measureText(s).width>208) throw new Error('Text overflow')
    c.fillText(s,x,y)
  }
  function line(y){c.fillStyle='#43675f';c.fillRect(15,y,230,1.3)}
  text('DISPLAY TEST',16,28,20,light)
  text('1/1',244,28,17,muted,'right')
  line(46)
  const labels=['FLIGHT','HEADING','ENGINE','STANDBY']
  for (let j=0;j<labels.length;j++) {
    const y=71+37*j
    text(String(1+j),16,y,19,muted)
    text(labels[j],43,y,21)
    text('ON',244,y,19,main,'right')
  }
  line(204)
  text('TEST DATA',16,226,18,light)
  c.fillStyle=muted
  c.fillRect(225,231,18,2)
  const out=document.createElement('canvas')
  out.width=out.height=268
  const context=out.getContext('2d')
  context.imageSmoothingQuality='high'
  context.drawImage(canvas,0,0,268,268)
  return out.toDataURL('image/png')
}
