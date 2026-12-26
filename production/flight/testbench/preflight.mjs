// Read the candidate as data. Nothing in the module is loaded or executed here.
import { createHash } from "node:crypto";
import { lstatSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const id = "Tejas-Mk1";
const root = fileURLToPath(new URL("../module", import.meta.url));
const scripts = id + "/Cockpit/Scripts/";
const profiles = ["keyboard", "joystick"].map(type => id + "/Input/" + id + "/" + type + "/default.lua");
const entry = id + "/entry.lua";
// Explicit source contract. New module files must be reviewed here first.
const required = [
  entry, ...profiles,
  ...["device_init", "command_defs", "controls", "state", "panel_commands", "panel_state"]
    .map(name => scripts + name + ".lua")
];
const expected = new Map();
for (const name of required) {
  for (let end = name.indexOf("/"); end !== -1; end = name.indexOf("/", end + 1))
    expected.set(name.slice(0, end), "directory");
  expected.set(name, "file");
}

// Fold potentially equivalent names even on volumes which preserve both forms.
const fold = name => name.normalize("NFC").replace(/[. ]+$/u, "").toUpperCase();
const key = path => path.split("/").map(fold).join("/");
const spelling = new Map([...expected.keys()].map(path => [key(path), path]));
const invalid = /[\x00-\x1f<>:"\\|?*]|[. ]$/u;
const reserved = /^(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³]) *(?:\.|$)/iu;

export function inventory() {
  const entries = [];
  function visit(parent) {
    const folder = join(root, parent);
    for (const name of readdirSync(folder).sort()) {
      if (!parent && fold(name) !== fold(id)) continue; // Skip the adjacent guide.
      const path = parent ? parent + "/" + name : name;
      const full = join(folder, name);
      const info = lstatSync(full);
      const kind = info.isDirectory() ? "directory" : info.isFile() ? "file" : "unsupported";
      const item = {path, kind};
      entries.push(item);
      // Never follow a link or read an unexpected payload.
      if (expected.get(path) !== kind) continue;
      if (kind === "file") item.bytes = readFileSync(full);
      else visit(path);
    }
  }
  const info = lstatSync(root);
  if (!info.isDirectory()) throw Error("Expected a regular module folder");
  visit("");
  return entries;
}

// Only the literal path conventions used in this study are supported. Strip
// Lua comments without consuming comment delimiters inside quoted names.
function code(text) {
  const quoted = /--\[(=*)\[[\s\S]*?\]\1\]|--[^\r\n]*|\[(=*)\[[\s\S]*?\]\2\]|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'/g;
  return text.replace(quoted, token => /^['"]/.test(token) ? token : " ");
}

function checkReferences(sources, issues, references) {
  const issue = (path, detail) => issues.push({code:"reference", path, detail});
  const connect = (from, to) => {
    if (!sources.has(to)) issue(from, "Unresolved source " + to);
    else references.push({from, to});
  };
  if (sources.has(entry)) {
    const source = sources.get(entry);
    if (!/\blocal\s+path\s*=\s*assert\s*\(\s*_G\.current_mod_path\s*[,)]/.test(source) ||
        !/\bdirName\s*=\s*path\s*[,}]/.test(source))
      issue(entry, "Expected dirName to use the host module path");
    const declared = source.match(/\blocal\s+id\s*=\s*["']([^"']+)["']/)?.[1];
    if (declared !== id) issue(entry, "Expected module identity " + id);
    if (!/\bInputProfiles\s*=\s*\{\s*\[\s*id\s*\]\s*=\s*path\s*\.\.\s*["']\/Input["']\s*,?\s*\}/.test(source))
      issue(entry, "Expected the module ID to point to /Input");
    else for (const profile of profiles) connect(entry, profile);
    if (!/\bdeclare_plugin\s*\(\s*id\s*,/.test(source) || !/\bplugin_done\s*\(\s*\)/.test(source))
      issue(entry, "Incomplete plugin declaration");
  }
  const device = scripts + "device_init.lua";
  const controls = scripts + "controls.lua";
  for (const [path, source] of sources) {
    if ((path === device || path === controls) &&
        !/\blocal\s+path\s*=\s*assert\s*\(\s*_G\.LockOn_Options\.script_path\s*[,)]/.test(source))
      issue(path, "Expected the host cockpit script path");
    // Fail closed on new import styles so the declared graph can be reviewed.
    const links = new Set();
    const remaining = source.replace(/\bdofile\s*\(\s*path\s*\.\.\s*["']([^"']+)["']\s*\)/g, (_, file) => {
      if (!path.startsWith(scripts) || !/^[\w-]+\.lua$/.test(file)) issue(path, "Invalid script path " + file);
      else {
        links.add(file);
        connect(path, scripts + file);
      }
      return " ";
    });
    if (/\b(?:dofile|loadfile|require)\b/.test(remaining)) issue(path, "Unsupported script reference");
    if (path === device) {
      if (!/["']avLuaDevice["']\s*,\s*path\s*\.\.\s*["']controls\.lua["']\s*[,}]/.test(source))
        issue(path, "Expected avLuaDevice to link controls.lua");
      else connect(path, controls);
    }
    const needed = path === device ? ["command_defs.lua"] : path === controls ?
      ["command_defs.lua", "state.lua", "panel_commands.lua", "panel_state.lua"] : [];
    for (const file of needed) if (!links.has(file)) issue(path, "Missing import " + file);
  }
}

export function preflight(entries = inventory()) {
  const sources = new Map(), found = new Map();
  const files = [], references = [], issues = [];
  for (const {path, kind, bytes} of entries) {
    const name = path.split("/").at(-1);
    const add = (code, detail) => issues.push({code, path, detail});
    if (!name || invalid.test(name) || name.length > 255 || reserved.test(name))
      add("windows-name", "Unsafe Windows filename");
    const folded = key(path);
    if (found.has(folded)) add("collision", "Conflicts with " + found.get(folded));
    found.set(folded, path);
    if (!expected.has(path)) {
      const canonical = spelling.get(folded);
      if (canonical) add("spelling", "Expected exact path " + canonical);
      else add("extra", "Unexpected package entry");
      continue;
    }
    if (expected.get(path) !== kind) {
      add("type", "Expected a regular " + expected.get(path) + " without links");
      continue;
    }
    if (kind !== "file") continue;
    files.push({path, bytes:bytes.length, sha256:createHash("sha256").update(bytes).digest("hex")});
    let source;
    try { source = code(new TextDecoder("utf-8", {fatal:true}).decode(bytes)); }
    catch { add("encoding", "Invalid UTF-8"); continue; }
    if (!source.trim() || bytes.includes(0)) add("content", "Empty or binary source");
    sources.set(path, source);
  }
  for (const path of expected.keys()) if (!found.has(key(path)))
    issues.push({code:"missing", path, detail:"Missing required " + expected.get(path)});
  checkReferences(sources, issues, references);
  return {
    scope:"offline source inspection", module:id, passed:!issues.length, files, references, issues,
    sourceReview:issues.length ? "BLOCKED" : "PASS",
    installation:"BLOCKED · Input study only. Player aircraft and exported model absent.",
    simulator:"UNVERIFIED · DCS loading, control delivery, indications and restart require Windows."
  };
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const json = process.argv.includes("--json");
  let report;
  try {
    if (process.argv.slice(2).some(arg => arg !== "--json"))
      throw Error("Usage: node preflight.mjs [--json]");
    report = preflight();
  } catch (error) {
    report = {passed:false, sourceReview:"BLOCKED", files:[], references:[],
      issues:[{code:"inspection", path:id, detail:error.code ?? error.message}]};
  }
  if (json) console.log(JSON.stringify(report, null, 2));
  else {
    console.log(report.sourceReview, "·", report.files.length, "source files ·", report.references.length, "local references");
    for (const row of report.issues) console.log(row.code, row.path, "·", row.detail);
    if (report.installation) console.log(report.installation + "\n" + report.simulator);
  }
  process.exitCode = Number(!report.passed);
}
