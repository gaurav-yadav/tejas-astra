// One writer per existing preview session directory. Only the visual pose
// crosses this boundary. Keep the full device snapshot in the Lua bench.
import { randomUUID } from "node:crypto";
import { closeSync, openSync, renameSync, unlinkSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

const minima = {
  pitch:-1, roll:-1, yaw:-1, steer:-1, throttle:0, brake:0, trim:-1,
  gearTravel:0, canopyTravel:0, airbrakeTravel:0, light:0
};

function pose(source) {
  if (!source || typeof source !== "object" || Array.isArray(source))
    throw new TypeError("Expected a Lua device snapshot");
  const result = {};
  for (const [key, low] of Object.entries(minima)) {
    const value = Object.hasOwn(source, key) ? source[key] : undefined;
    if (!Number.isFinite(value) || value < low || value > 1)
      throw new RangeError("Invalid preview field " + key + " (expected " + low + " to 1)");
    result[key] = value;
  }
  return result;
}

function replace(target, message) {
  // Keep both names on the same filesystem. Readers that opened the previous
  // file before rename can finish reading that complete version.
  const temporary = target + "." + randomUUID() + ".tmp";
  const fd = openSync(temporary, "wx", 0o600);
  try {
    try {
      writeFileSync(fd, JSON.stringify(message) + "\n");
    } finally {
      closeSync(fd);
    }
    renameSync(temporary, target);
  } catch (error) {
    try { unlinkSync(temporary); } catch { /* Preserve the original write error. */ }
    throw error;
  }
}

export function createRelay(directory) {
  const target = resolve(directory, "pose.json");
  let seq = 0, timer, closed = false;
  let latest = Object.fromEntries(Object.keys(minima).map(key => [key,0]));

  function write(state, active) {
    replace(target, {seq:seq+1, active, state});
    latest = state;
    return ++seq;
  }

  function heartbeat() {
    if (closed) return;
    try {
      write(latest, true);
    } catch (error) {
      // An unavailable directory must not crash the input bench on a timer.
      // Stop refreshing until a new explicit publish succeeds.
      clearInterval(timer);
      timer = undefined;
      process.emitWarning(error);
    }
  }

  return {
    publish(state) {
      if (closed) throw new Error("Preview relay is closed");
      const next = write(pose(state), true);
      timer ??= setInterval(heartbeat, 1000).unref();
      return next;
    },
    close() {
      if (closed) return seq;
      closed = true;
      clearInterval(timer);
      return write(latest, false);
    }
  };
}
