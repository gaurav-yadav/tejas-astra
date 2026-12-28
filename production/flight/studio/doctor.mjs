// Offline prerequisites. No browser, Blender, add-on, server or DCS launch.
import {accessSync,constants,readFileSync} from "node:fs";
import {spawnSync} from "node:child_process";
import {join} from "node:path";
import {root} from "../testbench/channel.mjs";
import {preflight} from "../testbench/preflight.mjs";
import {hash} from "../live3d/prepare.mjs";

function executable(path) {
  try {accessSync(path,constants.X_OK);return true;}
  catch {return false;}
}
function version(command,...args) {
  const test=spawnSync(command,args,{encoding:"utf8",timeout:8000,cwd:root});
  if (test.status!==0) return null;
  return (test.stdout || test.stderr).trim().split(/\r?\n/)[0];
}
const python=process.env.TEJAS_PYTHON || join(root,".venv","bin","python");
const tools={
  node:process.version,
  lua:version("lua","-v"),
  luajit:version("luajit","-v"),
  blenderExecutable:executable(process.env.TEJAS_BLENDER || "/Applications/Blender.app/Contents/MacOS/Blender"),
  chromeExecutable:executable(process.env.TEJAS_CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
  luacheck:version("luacheck","--version"),
  zstd:version("zstd","--version"),
  python:version(python,"--version"),
  pillow:version(python,"-B","-c","import PIL; print(PIL.__version__)"),
  numpy:version(python,"-B","-c","import numpy; print(numpy.__version__)")
};
const expected=JSON.parse(readFileSync(join(root,"production/evidence/mk1-exterior/log/V80.json"))).saved;
const master=join(root,"Tejas-Mk1.blend");
let digest=null;
try {digest=hash(master);} catch { /* missing or unreadable */ }
const candidate=preflight();
const common={
  v80:digest===expected, luaRuntime:Boolean(tools.lua || tools.luajit),
  candidate:candidate.passed,
  cockpitBackground:present("hardware-h01/frames/pilot.off.webp"),
  forwardBackground:present("mac-visual-r45/views/44-forward.webp"),
  archive:["scrub-clean","wing-check","link-check"].every(id=>present("mac-visual-r45/"+id+".json"))
};
function present(name) {
  try {accessSync(join(root,"production/evidence",name),constants.R_OK);return true;}
  catch {return false;}
}
const studio={...common,blenderExecutable:tools.blenderExecutable};
const browser={...studio,chromeExecutable:tools.chromeExecutable};
const missing=checks=>Object.keys(checks).filter(key=>!checks[key]);
const needs={
  studio:missing(studio),
  automatedBrowser:missing(browser),
  viewportComparisons:missing({...browser,pillow:tools.pillow,numpy:tools.numpy}),
  offlineBench:missing({v80:common.v80,candidate:common.candidate,luaRuntime:common.luaRuntime,
    archive:common.archive,canopy:present("mac-visual-r45/canopy-check.json"),luacheck:tools.luacheck,zstd:tools.zstd}),
  twoLuaRuntimes:missing({lua:tools.lua,luajit:tools.luajit})
};
console.log(JSON.stringify({platform:process.platform,tools,masterSHA256:digest,matchesV80:common.v80,
  candidate:{passed:candidate.passed,files:candidate.files.length,references:candidate.references.length,
    installation:candidate.installation,simulator:candidate.simulator},
  missing:needs,scope:"Prerequisites only. Empty lists do not establish runtime compatibility."},null,2));
process.exitCode=Number(needs.studio.length>0);
