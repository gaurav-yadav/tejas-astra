// One request per line, one reply in order. A timeout invalidates the session.
import { spawn } from "node:child_process";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";

export const root = fileURLToPath(new URL("../../../", import.meta.url));
export const driver = "production/flight/testbench/driver.lua";

export function openChannel(lua = "lua", script = driver) {
  const child = spawn(lua, [...(lua === "luajit" ? ["-joff"] : []), script], {
    cwd: root, stdio: ["pipe", "pipe", "pipe"]
  });
  let pending, closed, errors = "";
  function close(reason = new Error("Lua session closed")) {
    if (closed) return;
    closed = reason;
    child.stdin.destroy();
    if (child.exitCode === null) child.kill();
    if (pending) {
      clearTimeout(pending.timer);
      pending.reject(reason);
      pending = null;
    }
  }
  child.stderr.setEncoding("utf8").on("data", text => { errors = (errors + text).slice(-2000); });
  child.on("error", close);
  child.stdin.on("error", close);
  child.on("exit", code => close(new Error("Lua exited " + code + " " + errors)));
  createInterface({ input: child.stdout }).on("line", line => {
    if (!pending) return close(new Error("Unsolicited Lua output"));
    const { resolve, reject, timer } = pending;
    pending = null;
    clearTimeout(timer);
    if (line.startsWith("error ")) reject(new Error(line));
    else resolve(line);
  });
  function request(line) {
    return new Promise((resolve, reject) => {
      if (closed) return reject(closed);
      if (pending || /[\r\n]/.test(line)) return reject(new Error("Invalid or overlapping request"));
      const timer = setTimeout(() => close(new Error("Lua response timeout")), 5000);
      pending = { resolve, reject, timer };
      child.stdin.write(line + "\n");
    });
  }
  async function catalog(panel = false) {
    return (await request(panel ? "panel" : "catalog")).split("\t").map(row => {
      const [id, name, label, key, mode, ...zones] = row.split("|");
      const entry = { id: Number(id), name, label, key, mode };
      if (panel) entry.areas=zones.map(area=>{
        const [target,...box]=area.split(",");
        const [x,y,w,h]=box.map(Number);
        if (!/^[A-Za-z0-9-]+$/.test(target) || box.length!==4 ||
            ![x,y,w,h].every(Number.isInteger) || x<0 || y<0 || w<1 || h<1 || x+w>1552 || y+h>873)
          throw Error("Invalid panel area");
        return {target,x,y,w,h};
      });
      return entry;
    });
  }
  async function read(line) {
    const result = await request(line);
    return Object.fromEntries(result.split(" ").map(item => {
      const [key, value] = item.split("=");
      if (["up", "down", "transit"].includes(value)) return [key, value];
      if (!value || !Number.isFinite(Number(value))) throw new Error("Invalid Lua reply");
      return [key, Number(value)];
    }));
  }
  return { close, request, catalog, read };
}
