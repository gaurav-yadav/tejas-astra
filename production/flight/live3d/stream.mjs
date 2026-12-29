// One preview pose for many independent bench tabs. A successful state claims
// an idle relay. Closing that tab never promotes a cached pose from another one.
import {bridge} from "../studio/bridge.mjs";
import { start } from "../testbench/serve.mjs";
import { createRelay } from "./relay.mjs";

const neutral = Object.freeze({
  pitch:0, roll:0, yaw:0, steer:0, throttle:0, brake:0, trim:0,
  gearTravel:0, canopyTravel:0, airbrakeTravel:0, light:0
});

export async function startPreview(directory, startServer=start, enableStudio=false, revision) {
  const relay = createRelay(directory);
  const retired = new Set();
  let server, owner = null, stopped = false;

  const studio = enableStudio ? bridge(directory,id=>!stopped && id!=null && id===owner,revision) : undefined;
  function onState(id, state, opening=false) {
    // A studio tab without the camera and texture UI stays independent.
    // Only a new connection can acquire all three live channels together.
    if (studio && owner===null && !opening) return;
    if (stopped || id == null || retired.has(id) || (owner !== null && owner !== id)) return;
    relay.publish(state);
    owner = id;
  }

  function onClose(id) {
    if (stopped || id == null) return;
    // A late read from a retired session must not reclaim the preview.
    retired.add(id);
    if (owner !== id) return;
    owner = null;
    relay.publish(neutral);
    studio?.reset();
  }

  function stop() {
    if (stopped) return;
    // The server can call onClose for every tab while tearing down.
    stopped = true;
    try {
      return server?.stop();
    } finally {
      relay.close();
    }
  }

  try {
    server = await startServer(undefined,{onState,onClose,leaseMs:6000,...(studio?{studio}:{})});
    return {base:server.base,stop};
  } catch (error) {
    try { stop(); } catch { /* Keep the server startup failure. */ }
    throw error;
  }
}
