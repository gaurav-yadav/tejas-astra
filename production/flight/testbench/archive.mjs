// Serve only the recorded fields used by the pose inspector. Frames are sparse by design.
import { readFileSync } from "node:fs";
import { motionMap } from "./motion-map.mjs";
import assert from "node:assert/strict";

export function archive() {
  const study = name => JSON.parse(readFileSync(new URL(
    "../../evidence/mac-visual-r45/" + name + ".json", import.meta.url), "utf8"));
  const scrub = study("scrub-clean"), wing = study("wing-check"), gear = study("link-check");
  assert.equal(scrub.sha256, wing.sha256);
  assert.equal(scrub.sha256, gear.sha256);
  assert.deepEqual(scrub.labels, ["Main wheel","Front wheel","Carrier","Canopy","Brake L","Brake R"]);
  assert.deepEqual(wing.parts, ["InnerEdge_L","InnerEdge_R","OuterEdge_L","OuterEdge_R","FinRear"]);
  const actions = motionMap.map(item => {
    const record = scrub.actions[item.action];
    assert.ok(record?.owner, "Missing archived action " + item.action);
    return { ...item, owner:record.owner, shared: scrub.shared_actions[item.action] };
  });
  const frames = Object.keys(scrub.visual_angles_degrees).map(Number).sort((a,b) => a-b);
  const samples = frames.map(frame => {
    const [main, nose, carrier, canopy, brakeL, brakeR] = scrub.visual_angles_degrees[frame];
    const recorded = {
      Canopy:canopy, NoseTurn:carrier, AirBrake_L:brakeL, AirBrake_R:brakeR,
      // The archive records representative main and nose wheels, not separate traces for each side.
      Settle:scrub.root_height[frame]
    };
    const edges = wing.selected[frame + ".0"]?.visual_angles;
    if (edges) wing.parts.forEach((part, i) => {
      recorded["SurfaceReview_" + (part === "FinRear" ? "Fin" : part)] = edges[i];
    });
    const legs = gear.legs_vs_indications.filter(([at]) => at <= frame).at(-1)[1];
    return { frame, main, nose, recorded, legs };
  });
  return { actions, samples, digest:scrub.sha256 };
}
