// Browser adapter for the local Lua device. Only the named files below can be served.
import { createServer } from "node:http";
import { randomUUID } from "node:crypto";
import { spawn, spawnSync } from "node:child_process";
import { readFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";
import { openChannel } from "./channel.mjs";
import { archive } from "./archive.mjs";

import {releases} from "../studio/aircraft.mjs";

const plates = new Map(Object.entries(releases).map(([id,folder])=>[
  id,[`/pilot-${id.toLowerCase()}.webp`,`../../evidence/${folder}/studio/pilot.off.webp`]
]));

const files = new Map([
  ["/sound-controls.css", ["web/sound-controls.css", "text/css"]],
  ["/sound-controls.mjs", ["web/sound-controls.mjs", "text/javascript"]],
  ["/sound.mjs", ["web/sound.mjs", "text/javascript"]],
  ["/", ["web/index.html", "text/html; charset=utf-8"]],
  ["/bench.css", ["web/bench.css", "text/css"]],
  ["/effects.css", ["web/effects.css", "text/css"]],
  ["/effects.mjs", ["web/effects.mjs", "text/javascript"]],
  ["/power.css", ["web/power.css", "text/css"]],
  ["/power.mjs", ["web/power.mjs", "text/javascript"]],
  ["/power-link.mjs", ["web/power-link.mjs", "text/javascript"]],
  ["/studio.css", ["web/studio.css", "text/css"]],
  ["/studio.mjs", ["web/studio.mjs", "text/javascript"]],
  ["/mirror.mjs", ["web/mirror.mjs", "text/javascript"]],
  ["/cockpit.css", ["web/cockpit.css", "text/css"]],
  ["/cockpit.mjs", ["web/cockpit.mjs", "text/javascript"]],
  ["/instruments.mjs", ["web/instruments.mjs", "text/javascript"]],
  ["/lamps.mjs", ["web/lamps.mjs", "text/javascript"]],
  ["/hud.mjs", ["web/hud.mjs", "text/javascript"]],
  ["/forward.webp", ["../../evidence/mac-visual-r45/views/44-forward.webp", "image/webp"]],
  ["/pilot.webp", ["../../evidence/hardware-h01/frames/pilot.off.webp", "image/webp"]],
  ["/app.mjs", ["web/app.mjs", "text/javascript"]],
  ["/timeline.mjs", ["web/timeline.mjs", "text/javascript"]],
  ["/recorder.mjs", ["web/recorder.mjs", "text/javascript"]],
  ["/tape.mjs", ["web/tape.mjs", "text/javascript"]],
  ["/controller.mjs", ["web/controller.mjs", "text/javascript"]],
  ["/controller.css", ["web/controller.css", "text/css"]],
  ["/devices.mjs", ["web/devices.mjs", "text/javascript"]],
  ["/inspector.mjs", ["web/inspector.mjs", "text/javascript"]],
  ["/samples.js", ["../cockpit/instruments/samples.js", "text/javascript"]],
  ["/faces.js", ["../cockpit/instruments/faces.js", "text/javascript"]],
  ["/cycle.mp4", ["../../evidence/mac-cycle-30/forward.mp4", "video/mp4"]],
  ["/gear.webp", ["../../evidence/mac-cycle-30/stills/0241.webp", "image/webp"]]
]);
const cache = new Map();

async function asset(req, res, entry) {
  const [file, type] = entry;
  if (!cache.has(file)) cache.set(file, await readFile(new URL(file, import.meta.url)));
  let bytes = cache.get(file);
  res.setHeader("Content-Type", type);
  res.setHeader("Accept-Ranges", "bytes");
  if (req.headers.range) {
    const match = /^bytes=(\d+)-(\d*)$/.exec(req.headers.range);
    const start = Number(match?.[1]);
    const end = match?.[2] ? Math.min(Number(match[2]), bytes.length - 1) : bytes.length - 1;
    if (!match || start > end) {
      res.writeHead(416, { "Content-Range": "bytes */" + bytes.length });
      return res.end();
    }
    res.statusCode = 206;
    res.setHeader("Content-Range", "bytes " + start + "-" + end + "/" + bytes.length);
    bytes = bytes.subarray(start, end + 1);
  }
  res.setHeader("Content-Length", bytes.length);
  res.end(req.method === "HEAD" ? undefined : bytes);
}

function stepLine(data, catalog) {
  const { ticks, events } = data;
  if (!Number.isInteger(ticks) || ticks < 1 || ticks > 192 ||
      !Array.isArray(events) || events.length > 96) return;
  const tokens = ["step", ticks];
  for (const pair of events) {
    if (!Array.isArray(pair) || pair.length !== 2) return;
    const [id, value] = pair;
    const binding = catalog.find(row => row.id === id);
    if (!binding || !Number.isFinite(value) || value < -1 || value > 1 ||
        (binding.mode !== "axis" && value !== 0 && value !== 1)) return;
    tokens.push(id + ":" + value);
  }
  return tokens.join(" ");
}

function selection(data,catalog) {
  const ids=data.ids;
  if (Array.isArray(ids) && ids.length && ids.length<=32 &&
      ids.every(id=>catalog.some(row=>row.id===id && row.mode==="select")))
    return "select "+ids.join(" ");
}

export function runtime() {
  for (const name of ["luajit", "lua"]) {
    const info = spawnSync(name, ["-e", "print(jit and jit.version or _VERSION)"],
      { encoding: "utf8", timeout: 3000 });
    if (info.status === 0) return { name, version: info.stdout.trim() };
  }
  throw new Error("Lua unavailable. Check PATH for lua or luajit.");
}

export async function start(lua = runtime(), {onState, onClose, leaseMs, studio} = {}) {
  const sessions = new Map();
  let base;
  function remove(id) {
    const session = sessions.get(id);
    if (session) session.channel.close();
    session?.power?.close();
    sessions.delete(id);
    if (session) onClose?.(id);
  }
  async function route(req, res) {
    res.setHeader("Cache-Control", "no-store");
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.setHeader("Cross-Origin-Resource-Policy", "same-origin");
    res.setHeader("Referrer-Policy", "no-referrer");
    res.setHeader("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'");
    function send(status, body) {
      res.writeHead(status, { "Content-Type": "application/json" });
      res.end(JSON.stringify(body));
    }
    if ("http://" + req.headers.host !== base) return send(403, "Local requests only");
    if (req.method === "GET" && req.url === "/archive.json") return send(200, archive());
    const plate = plates.get(studio?.revision);
    if (plate && req.url === plate[0] && ["GET", "HEAD"].includes(req.method)) {
      return asset(req, res, [plate[1], "image/webp"]);
    }
    if (["GET", "HEAD"].includes(req.method) && files.has(req.url)) {
      return asset(req, res, files.get(req.url));
    }
    if (studio && req.url === "/displays") {
      const id=req.headers["x-session"];
      if (req.method!=="POST" || req.headers.origin!==base ||
          req.headers["content-type"]!=="application/octet-stream" || !studio.owns(id))
        return send(403,"No preview link");
      if (Number(req.headers["content-length"])!==studio.bytes) return send(400,"Wrong display size");
      const chunks=[];
      let length=0;
      for await (const chunk of req) {
        length+=chunk.length;
        if (length>studio.bytes) return send(413,"Oversize display");
        chunks.push(chunk);
      }
      return studio.display(id,Buffer.concat(chunks)) ? send(200,{}) : send(409,"Preview changed");
    }
    if (req.url !== "/device") return send(404, "Unknown resource");
    if (req.method !== "POST" || req.headers.origin !== base ||
        req.headers["content-type"] !== "application/json") return send(403, "Use the local bench");
    let text = "";
    for await (const chunk of req) {
      if (text.length + chunk.length > 8192) return send(413, "Request too large");
      text += chunk;
    }
    let data;
    try { data = JSON.parse(text); } catch { return send(400, "Invalid JSON"); }
    if (!data || typeof data !== "object") return send(400, "Missing request");
    if (data.op === "open") {
      if (sessions.size >= 8) return send(429, "Close another bench tab first.");
      const id = randomUUID();
      const channel = openChannel(lua.name);
      const session = { channel, last: Date.now(), busy: true };
      sessions.set(id, session);
      try {
        const catalog = await channel.catalog();
        const panel = data.panel === true ? await channel.catalog(true) : [];
        session.catalog = [...catalog, ...panel];
        const state = await channel.read("reset");
        session.throttle=state.throttle;
        onState?.(id, state, true);
        session.busy = false;
        const linked = studio?.owns(id);
        return send(200, { id, catalog, panel, version: lua.version, state, leaseMs, studio:linked,
          ...(linked && plate ? {revision:studio.revision} : {}) });
      } catch (error) {
        remove(id);
        throw error;
      }
    }
    const session = sessions.get(data.id);
    if (!session) return send(410, "Session expired. Reload the page.");
    if (data.op === "close") {
      remove(data.id);
      return send(200, {});
    }
    if (leaseMs && data.op === "pulse") {
      session.last = Date.now();
      return send(200, {});
    }
    if (studio && data.op==="power") {
      if (!studio.owns(data.id)) return send(403,"No studio link");
      const {action,value}=data;
      if (!["tick","battery","starter","shutdown","powerDown","lampTest","cold","running","parked","review","progress","check"].includes(action)
          || !Number.isFinite(value) || value<0 || value>1 || (action==="tick" && value>.25)
          || (action!=="tick" && action!=="progress" && !Number.isInteger(value)))
        return send(400,"Invalid power command");
      if (session.powerBusy) return send(409,"Power command in progress");
      session.powerBusy=true;
      try {
        session.power??=openChannel(lua.name,"production/flight/studio/power-driver.lua");
        const power=await session.power.read([action,value,session.throttle].join(" "));
        if (sessions.get(data.id)!==session || !studio.owns(data.id)) return send(410,"Expired power session");
        studio.publishPower(power);
        return send(200,power);
      } finally {session.powerBusy=false;}
    }
    if (studio && data.op==="effects") {
      if (!studio.owns(data.id)) return send(403,"No studio link");
      const report=studio.effect(data.id,data.key,data.value);
      return report ? send(200,report) : send(400,"Unknown effect");
    }
    if (studio && data.op==="view") {
      return studio.select(data.id,data.view) ? send(200,{}) : send(400,"Invalid preview request");
    }
    if (session.busy) return send(409, "Request in progress");
    const line = data.op === "select" ? selection(data, session.catalog) :
      data.op === "step" ? stepLine(data, session.catalog) :
      ["reset", "release", "reload"].includes(data.op) ? data.op : null;
    if (!line) return send(400, "Invalid device command");
    session.busy = true;
    session.last = Date.now();
    try {
      const state = await session.channel.read(line);
      session.throttle=state.throttle;
      if (sessions.get(data.id) === session) onState?.(data.id, state);
      return send(200, state);
    } catch (error) {
      remove(data.id);
      throw error;
    } finally {
      session.busy = false;
    }
  }
  const server = createServer((req, res) => route(req, res).catch(error => {
    console.error(error.message);
    if (!res.headersSent) res.writeHead(500);
    res.end("Device unavailable");
  }));
  await new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(0, "127.0.0.1", resolve);
  });
  base = "http://127.0.0.1:" + server.address().port;
  const cleanup = setInterval(() => {
    for (const [id, session] of sessions) if (!session.busy && Date.now() - session.last > (leaseMs ?? 30 * 60000)) remove(id);
  }, leaseMs ? 500 : 60000);
  function stop() {
    clearInterval(cleanup);
    for (const id of sessions.keys()) remove(id);
    server.close();
    server.closeAllConnections();
  }
  return { base, stop };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const server = await start();
  console.log("Tejas Mk1 · Open " + server.base + "  (Ctrl+C to stop)");
  for (const signal of ["SIGINT", "SIGTERM", "SIGHUP"]) process.once(signal, server.stop);
  if (process.argv.includes("--open") && process.platform === "darwin") {
    spawn("/usr/bin/open", [server.base + "/#cockpit"], { stdio: "ignore" }).on("error", console.warn);
  }
}
