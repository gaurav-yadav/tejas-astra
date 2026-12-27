// Studio uses a fixed raster size and a closed list of camera names.
// Only the session driving the mechanical pose can update either.
import {join} from "node:path";
import {renameSync,writeFileSync,unlinkSync} from "node:fs";
import {views} from "../testbench/web/studio.mjs";

export function bridge(dir,owns) {
  const panel=join(dir,"displays.rgba"), camera=join(dir,"camera.json");
  let last,serial=0;
  function replace(target,bytes) {
    writeFileSync(target+".tmp",bytes,{mode:0o600,flag:"wx"});
    renameSync(target+".tmp",target);
  }
  function choose(view) {
    replace(camera,JSON.stringify({view,serial:++serial}));
  }
  return {
    owns,bytes:3*256*256*4,
    select(id,view) {
      if (!owns(id) || !views.includes(view)) return false;
      choose(view);
      return true;
    },
    display(id,bytes) {
      if (!owns(id) || bytes.length!==this.bytes) return false;
      if (!last?.equals(bytes)) {
        replace(panel,bytes);
        last=bytes;
      }
      return true;
    },
    reset() {
      if (last) unlinkSync(panel);
      last=undefined;
      choose("Pilot");
    }
  };
}
