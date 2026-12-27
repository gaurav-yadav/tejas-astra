// Studio uses a fixed raster size and a closed list of camera names.
// Only the session driving the mechanical pose can update either.
import {join} from "node:path";
import {readFileSync,renameSync,writeFileSync,unlinkSync} from "node:fs";
import {views} from "../testbench/web/studio.mjs";

export function bridge(dir,owns) {
  const panel=join(dir,"displays.rgba"), camera=join(dir,"camera.json");
  const power=join(dir,"power.json");
  const receipt=join(dir,"receipt.json");
  let check=0, expected=0;
  let last,serial=0,hasPower=false;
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
    publishPower(snapshot) {
      if (snapshot.checkState===2) {
        if (!expected) expected=++check;
      } else expected=0;
      replace(power,JSON.stringify({...snapshot,request:expected}));
      if (expected) {
        // Only a new Blender readback can satisfy this request. Never accept
        // a result from a previous check or expose arbitrary file contents.
        try {
          const reply=JSON.parse(readFileSync(receipt,"utf8"));
          if (reply.request===expected) {
            const ok=reply.faces===3 && reply.grips===6 && reply.lamps===5;
            snapshot.link=ok ? 1 : -1;
          }
        } catch (error) {
          if (error.code!=="ENOENT" && !(error instanceof SyntaxError)) throw error;
        }
      }
      hasPower=true;
    },
    reset() {
      if (hasPower) unlinkSync(power);
      expected=0;
      hasPower=false;
      if (last) unlinkSync(panel);
      last=undefined;
      choose("Pilot");
    }
  };
}
