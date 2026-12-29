// Studio uses a fixed raster size and a closed list of camera names.
// Only the session driving the mechanical pose can update either.
import {join} from "node:path";
import {readFileSync,renameSync,writeFileSync,unlinkSync} from "node:fs";
import {views,c08Views} from "../testbench/web/studio.mjs";

export function bridge(dir,owns,v81=false) {
  const cameras = v81 ? [...views,...c08Views] : views;
  const panel=join(dir,"displays.rgba"), camera=join(dir,"camera.json");
  const power=join(dir,"power.json");
  const receipt=join(dir,"receipt.json");
  const effects=join(dir,"effects.json");
  const defaults={nav:0,taxi:0,beacon:0,rolling:0,glow:0,rim:0,sky:0,freeze:0};
  let visual={...defaults}, hasVisual=false;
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
    owns,v81,bytes:5*256*256*4,
    select(id,view) {
      if (!owns(id) || !cameras.includes(view)) return false;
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
    effect(id,key,value) {
      if (!owns(id) || typeof key!=="string" || !Number.isInteger(value)) return;
      if (key==="reset" && value===1) visual={...defaults};
      else if (Object.hasOwn(defaults,key) && value>=0 && value<=(key==="sky"?2:1))
        visual={...visual,[key]:value};
      else return;
      replace(effects,JSON.stringify(visual));
      hasVisual=true;
      return visual;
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
            const ok=reply.faces===6 && reply.grips===6 && reply.lamps===5;
            snapshot.link=ok ? 1 : -1;
          }
        } catch (error) {
          if (error.code!=="ENOENT" && !(error instanceof SyntaxError)) throw error;
        }
      }
      hasPower=true;
    },
    reset() {
      if (hasVisual) unlinkSync(effects);
      hasVisual=false;
      visual={...defaults};
      if (hasPower) unlinkSync(power);
      expected=0;
      hasPower=false;
      if (last) unlinkSync(panel);
      last=undefined;
      choose("Pilot");
    }
  };
}
