import { createTape, limits } from "./tape.mjs";

const el = id => document.getElementById(id);
const duration = ms => Math.floor(ms / 60000) + ":" +
  String(Math.floor(ms / 1000) % 60).padStart(2,"0") + "." + Math.floor(ms / 100) % 10;

// The browser clock is only for pacing. Every Lua tick comes from a packet.
// The host serializes all device requests, including the reset that arms a run.
export function recorder(commands, initial, {reset, refresh, finish}) {
  const api = createTape(commands, initial);
  let phase = "idle", rec, clip, saved = "", start, index = 0, loading = false;
  const box = el("recorder"), meter = el("tapeProgress"), readout = el("tapeReadout");
  const active = () => phase !== "idle";
  const locked = () => active() && phase !== "recording";
  const playing = () => phase === "playing" || phase === "rewinding";

  function status(message, result = "") {
    box.dataset.phase = phase;
    box.dataset.result = result;
    el("tapeMessage").textContent = message;
  }
  function stats(ms, count, end) {
    readout.textContent = duration(ms) + " · " + count + (end ? " / " + end : "") +
      (count === 1 && !end ? " packet" : " packets");
    meter.hidden = !active();
    meter.max = end || limits.durationMs;
    meter.value = end ? count : ms;
  }
  function showClip() {
    stats(clip?.durationMs ?? 0, clip?.frames.length ?? 0);
  }
  function mode(online, cycle) {
    const unavailable = !online || cycle || active() || loading;
    el("record").disabled = el("loadTape").disabled = unavailable;
    el("playTape").disabled = unavailable || !clip;
    el("saveTape").disabled = active() || loading || !clip;
    el("stopTape").disabled = !active() || phase === "draining";
    const live = el("tapeLive");
    live.hidden = !active() && el("cockpit").hidden;
    const label = playing() ? "Playback" : active() ? "Recording" : "Sessions ↓";
    if (live.textContent !== label) live.textContent = label;
  }
  function arm(play) {
    phase = play ? "rewinding" : "arming";
    status("Resetting the Lua device…");
    stats(0,0);
    reset();
  }
  function accept(text) {
    const parsed = api.parse(text);
    clip = parsed;
    saved = text;
  }
  function end(message, result = "", offline = false) {
    if (rec?.count) accept(rec.json());
    rec = null;
    phase = "idle";
    status(message, result);
    showClip();
    if (!offline) finish();
    refresh();
  }
  function cancel() {
    if (playing()) end("Replay stopped. Inputs released.");
    else if (phase === "arming") end("Recording cancelled.");
    else if (phase === "recording") {
      phase = "draining";
      status("Finishing pending inputs…");
      refresh();
    }
  }
  el("record").onclick = () => arm(false);
  el("playTape").onclick = () => arm(true);
  el("stopTape").onclick = cancel;
  el("tapeLive").onclick = () => {
    document.querySelector('[data-tab="cockpit"]').click();
    box.scrollIntoView({block:"center"});
    el(active() ? "stopTape" : "record").focus({preventScroll:true});
  };
  el("saveTape").onclick = () => {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([saved], {type:"application/json"}));
    link.download = "tejas-session.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
  };
  const file = el("tapeFile");
  el("loadTape").onclick = () => file.click();
  file.onchange = async () => {
    const input = file.files[0];
    file.value = "";
    if (!input || loading || active()) return;
    loading = true;
    refresh();
    try {
      if (input.size > limits.bytes) throw Error("File exceeds 8 MiB");
      accept(await input.text());
      showClip();
      status("Loaded locally. Replay to check the device outputs.");
    } catch (error) {
      status("Load failed · " + error.message, "error");
    } finally {
      loading = false;
      refresh();
    }
  };

  function tick(now) {
    if (phase !== "recording") return;
    if (now - start >= limits.durationMs) {
      end("Ten-minute limit reached. Kept completed packets.");
    } else if (Math.floor((now-start)/100) !== Math.floor(meter.value/100)) {
      stats(now-start, rec.count);
    }
  }
  function due(now) {
    const frame = clip.frames[index];
    return frame.at <= now-start ? frame : null;
  }
  function received(packet, state, sent, frame, final) {
    if (!active()) return;
    try {
      if (packet.op === "reset") {
        api.verifyReset(state);
        start = performance.now();
        index = 0;
        if (phase === "arming") {
          rec = api.record();
          phase = "recording";
          status("Recording Lua inputs and readbacks · 10 min limit");
        } else {
          phase = "playing";
          status("Replaying and checking every output…");
          stats(0,0,clip.frames.length);
        }
      } else if (frame) {
        api.verify(frame, state);
        index++;
        stats(frame.at,index,clip.frames.length);
        if (index === clip.frames.length) end("All " + index + " packets matched.", "passed");
      } else if (rec) {
        rec.add(sent-start,packet,state);
        stats(sent-start,rec.count);
        if (final) end("Recording ready. Replay to verify or save a copy.");
      }
    } catch (error) {
      const reason = frame ? "Replay failed at packet " + (index+1) : "Session stopped";
      end(reason + " · " + error.message, "error");
    }
  }
  function disconnect() {
    if (active()) end("Disconnected. Kept completed packets.", "error", true);
  }
  return {mode, active, locked, playing, cancel, tick, due, received, disconnect,
    capturing: () => phase === "recording",
    draining: () => phase === "draining", replaying: () => phase === "playing"};
}
