// Only the explicit cockpit revisions in this list get a local Studio route.
import {readFileSync} from "node:fs";

export const releases=Object.freeze(JSON.parse(readFileSync(new URL("./aircraft.json",import.meta.url),"utf8")));
for (const [name,folder] of Object.entries(releases)) {
  if (!/^V[0-9]{2,3}$/.test(name) || !/^cockpit-[0-9]{2}$/.test(folder))
    throw Error("Invalid Studio release");
}
