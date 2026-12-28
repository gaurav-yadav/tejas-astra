import assert from "node:assert/strict";

// Sent to Chrome as one self-contained expression. All samples stay in the
// offline contexts. Only aggregate measurements cross the test connection.
async function measureSignals() {
  const {synth} = await import("/sound.mjs");
  const start = performance.now();
  const reports = [];
  const cold = {rpm:0,outside:false,moving:false,latch:false,click:false,warning:false};
  const all = {rpm:1,moving:true,latch:true,click:true,warning:true};

  for (const rate of [44100,48000]) {
    const length = Math.round(rate*.8);
    const settle = Math.round(rate*.3);
    const tail = Math.round(rate*.65);
    async function render(frame, level, muted=false) {
      if (performance.now()-start>4600) throw Error("Offline sound test exceeded its time budget");
      const context = new OfflineAudioContext(2,length,rate);
      const engine = synth(context);
      if (level!==undefined) engine.level(level);
      if (muted) engine.mute(true);
      engine.update({...cold,...frame});
      const buffer = await context.startRendering();
      let peak=0, energy=0, late=0, slope=0, tailPeak=0;
      for (let channel=0;channel<buffer.numberOfChannels;channel++) {
        const data = buffer.getChannelData(channel);
        for (let i=0;i<data.length;i++) {
          const x = data[i];
          if (!Number.isFinite(x)) throw Error("Non-finite sound sample at "+rate+" Hz");
          peak = Math.max(peak,Math.abs(x));
          energy += x*x;
          if (i>=settle) {
            late += x*x;
            slope += (x-data[i-1])**2;
          }
          if (i>=tail) tailPeak = Math.max(tailPeak,Math.abs(x));
        }
      }
      return {
        peak, tailPeak,
        rms:Math.sqrt(energy/(length*buffer.numberOfChannels)),
        steady:Math.sqrt(late/((length-settle)*buffer.numberOfChannels)),
        texture:late ? Math.sqrt(slope/late) : 0
      };
    }
    // Sequential contexts avoid sharing envelopes, draining live output or
    // creating a large batch of rendering threads on a busy preview machine.
    const cases = {
      cold:await render({}),
      muted:await render({...all,outside:true},1,true),
      zero:await render({rpm:.7},0),
      seat:await render({rpm:.7}),
      outside:await render({rpm:.7,outside:true}),
      full:await render({rpm:.7},1),
      moving:await render({moving:true}),
      latch:await render({latch:true}),
      click:await render({click:true}),
      warning:await render({warning:true}),
      seatMix:await render(all,1),
      outsideMix:await render({...all,outside:true},1)
    };
    reports.push({rate,cases});
  }
  return {reports,ms:Math.round(performance.now()-start)};
}

export async function testSignal(js) {
  const {reports,ms} = await js("("+measureSignals.toString()+")()");
  assert.deepEqual(reports.map(item=>item.rate),[44100,48000]);
  const results = [];
  for (const {rate,cases:c} of reports) {
    const check = (ok,message)=>assert.ok(ok,rate+" Hz · "+message);
    const peak = Math.max(...Object.values(c).map(row=>row.peak));
    check(peak<1,"Clipped or invalid output, peak "+peak);
    for (const name of ["cold","muted"])
      check(c[name].peak<=1e-7,name+" must be silent, peak "+c[name].peak);
    // Allow a de-click ramp when the level is first set to zero.
    check(c.zero.tailPeak<1e-6,"Level zero did not settle to silence");
    for (const name of ["seat","outside","moving","seatMix","outsideMix"])
      check(c[name].steady>1e-5,name+" lacks sustained output");
    for (const name of ["latch","click","warning"]) {
      check(c[name].rms>1e-5,name+" cue missing");
      check(c[name].tailPeak<c[name].peak*.05,name+" did not decay");
    }
    const gain = c.full.steady/c.seat.steady;
    check(Math.abs(gain-4)<.1,"Expected 4× the default RMS at full level, got "+gain);
    // A different listening position may change level, timbre, or both.
    const different = field=>Math.abs(c.seat[field]-c.outside[field]) >
      .05*Math.max(c.seat[field],c.outside[field]);
    check(different("steady") || different("texture"),"No clear perspective change");
    results.push({rate,peak,seat:c.seat.steady,outside:c.outside.steady,gain,
      moving:c.moving.steady,click:c.click.peak,latch:c.latch.peak,warning:c.warning.peak});
  }
  console.error("PASS offline preview sound · silence, level, perspective, motion, transients and headroom",
    ms+" ms",JSON.stringify(results,(_,value)=>typeof value==="number"?Number(value.toPrecision(4)):value));
}
