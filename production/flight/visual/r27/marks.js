/* Original colour sheet for four visible surfaces beside the upper test card.
 * No decals traced, no lettering or indication state. Dark outlines at the
 * four corners are approximate paint details visible in the sunlit frame.
 */
function rightSurround(){
  const c=document.createElement('canvas')
  c.width=768;c.height=384
  const g=c.getContext('2d')
  function box(x,y,w,h,fill,r=0){
    g.fillStyle=fill;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()
  }
  box(0,0,768,384,'#151b20')
  // Rim at 24,20 with a dark reveal. Four oblique repeats across the opening.
  g.save();g.beginPath();g.roundRect(29,25,194,230,18);g.clip()
  box(22,18,208,244,'#111518')
  for(let i=-250;i<270;i+=51){
    g.beginPath()
    g.moveTo(i,264);g.lineTo(i+22,264);g.lineTo(i+213,16);g.lineTo(i+191,16)
    g.closePath();g.fillStyle='#c6a74e';g.fill()
  }
  g.restore()
  // Four dull reflections inside a single dark cap. The hue is provisional.
  box(260,38,180,204,'#1d1c1f')
  box(277,55,146,170,'#161719',13)
  for(let i=0;i<2;i++)for(let j=0;j<2;j++){
    const x=281+71*i,y=59+83*j
    const fill=g.createLinearGradient(x,y,x+12,y+70)
    fill.addColorStop(0,'#573638');fill.addColorStop(.7,'#442c30');fill.addColorStop(1,'#38252a')
    box(x,y,67,79,fill,7)
    box(x+5,y+2,57,2,'#684648',1)
  }
  // Two low-contrast patches stand in for indistinct white marks.
  box(458,38,180,204,'#161c21')
  box(477,55,141,170,'#1e262d',11)
  for(const [x,y,w]of [[519,118,59],[511,147,75]]){
    box(x,y,w,10,'#888f88',2)
    box(x+w*.42,y,5,10,'#343d41')
  }
  // Existing lower strip. Keep it mostly in shadow.
  box(44,263,680,118,'#14191d')
  box(57,272,650,100,'#20272c')
  box(328,276,108,92,'#101517',7)
  box(335,281,94,82,'#262f35',5)
  for(const [x,y,w]of [[360,308,44],[354,328,56]]){
    box(x,y,w,7,'#888c82',1)
    box(x+w*.6,y,3,7,'#33383b')
  }
  for(const x of [305,456]){
    box(x,283,10,78,'#12191c')
    box(x+3,287,3,67,'#495054')
  }
  return c.toDataURL('image/png')
}
