import {c08Views,c09Views,c10Views} from "./studio.mjs";
import {soundControls} from "./sound-controls.mjs";

// Original, illustrative noise and motor sounds. All continuous voices are
// created once per enabled session. Retriggering reuses the same envelopes.
export function synth(context) {
  const master=context.createGain();
  master.gain.value=.25;
  master.connect(context.destination);
  const noise=context.createBuffer(1,context.sampleRate*3,context.sampleRate);
  const samples=noise.getChannelData(0);
  let seed=293;
  for (let i=0;i<samples.length;i++) {
    seed=(Math.imul(1664525,seed)+1013904223)>>>0;
    samples[i]=seed/2147483648-1;
  }
  const source=context.createBufferSource();
  source.buffer=noise;
  source.loop=true;
  source.start();
  function layer(type,hz,q=0.7) {
    const gain=context.createGain();
    gain.gain.value=0;
    let voice;
    if (type==="sine") {
      voice=context.createOscillator();
      voice.start();
    } else {
      voice=context.createBiquadFilter();
      voice.type=type;
      voice.Q.value=q;
      source.connect(voice);
    }
    voice.frequency.value=hz;
    voice.connect(gain).connect(master);
    return {pitch:voice.frequency,amount:gain.gain};
  }
  const rumble=layer("lowpass",220);
  const rush=layer("bandpass",800);
  const shaft=layer("sine",90);
  const motor=layer("bandpass",410,3);
  const catchSound=layer("lowpass",540);
  const switchSound=layer("bandpass",3100);
  const alert=layer("sine",790);
  let level=.25, muted=false, started=false;
  const last=new Map();
  function ease(param,target,seconds=.035) {
    if (last.get(param)===target) return;
    last.set(param,target);
    param.setTargetAtTime(target,context.currentTime,seconds);
  }
  function pulse(voice,peak,length) {
    const t=context.currentTime, p=voice.amount;
    p.cancelScheduledValues(t);
    p.setValueAtTime(0,t);
    p.linearRampToValueAtTime(peak,t+.004);
    p.exponentialRampToValueAtTime(.00001,t+length);
    p.setValueAtTime(0,t+length+.001);
  }
  return {
    update({rpm,outside,moving,latch,click,warning}) {
      started=true;
      ease(rumble.pitch,120+320*rpm);
      ease(rumble.amount,rpm*(outside ? .63 : .33));
      ease(rush.pitch,430+1600*rpm);
      ease(rush.amount,rpm*(outside ? .17 : .044));
      ease(shaft.pitch,75+450*rpm*rpm);
      ease(shaft.amount,.029*rpm);
      ease(motor.amount,moving ? .38 : 0,.012);
      if (!muted) {
        if (latch) pulse(catchSound,.62,.23);
        if (click) pulse(switchSound,.24,.07);
        if (warning) pulse(alert,.085,.55);
      }
    },
    level(value) {
      level=Math.max(0,Math.min(1,value));
      if (!started) master.gain.value=muted?0:level;
      else ease(master.gain,muted?0:level,.008);
    },
    mute(value) {
      muted=value;
      if (value) {
        for (const {amount} of [catchSound,switchSound,alert]) {
          amount.cancelScheduledValues(context.currentTime);
          amount.setValueAtTime(0,context.currentTime);
        }
        master.gain.cancelScheduledValues(context.currentTime);
        master.gain.setValueAtTime(0,context.currentTime);
        last.set(master.gain,0);
      } else ease(master.gain,level,.008);
    }
  };
}

const seat=new Set(["Pilot","Panel","Upper panel","HUD",...c08Views,...c09Views,...c10Views]);
const travel=["gearTravel","canopyTravel","airbrakeTravel"];
const inTransit=value=>value>0 && value<1;
export function cues(device,power,camera,position,previous) {
  const moving=travel.some(k=>inTransit(device[k]));
  const latch=travel.some(k=>inTransit(previous?.device[k]) &&
    (device[k]===0 || device[k]===1));
  const changed=previous && (["gear","canopy","airbrake","light"].some(k=>device[k]!==previous.device[k]) ||
    ["battery","lampTest","starter"].some(k=>power[k]!==previous.power[k]));
  return {rpm:power.rpmPct/100, outside:position==="outside" || (position==="auto" && !seat.has(camera)),
    moving,latch,click:Boolean(changed),warning:Boolean(power.lowFuel && previous && !previous.power.lowFuel)};
}

export function sound() {
  let device,power,camera="Pilot",position="auto",volume=.25;
  let context,engine,previous,muted=true;
  function sync() {
    if (!engine || !device || !power) return;
    engine.update(cues(device,power,camera,position,previous));
    previous={device,power};
  }
  async function close() {
    const current=context;
    engine?.mute(true);
    engine=context=previous=undefined;
    if (current && current.state!=="closed") await current.close();
  }
  const ui=soundControls({
    async enable(value) {
      if (!value) {await close();return false;}
      try {
        context=new AudioContext();
        await context.resume();
        if (context?.state!=="running") throw Error("Audio unavailable");
        engine=synth(context);
        engine.level(volume);
        engine.mute(muted);
        sync();
        return true;
      } catch (err) {
        await close();
        throw err;
      }
    },
    volume(n) {volume=n; engine?.level(n);},
    perspective(choice) {position=choice; sync();}
  });
  window.addEventListener("pagehide",close);
  return {
    render(state,panel,view,online,hold) {
      if (!online && context) close().catch(()=>{});
      const quiet=!online || hold;
      if (quiet!==muted) {
        muted=quiet;
        engine?.mute(muted);
        previous=undefined;
      }
      ui.render(online,hold);
      if (state===device && panel===power && view===camera && previous) return;
      device=state;
      power=panel;
      camera=view;
      sync();
    }
  };
}
