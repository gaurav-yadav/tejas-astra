// Only the output key is a live bench signal. Every simulator argument remains unassigned.
const groups = [
  ["gear", "noseTravel", "Forward support and attached nose pair", "GearRetract_FrontSupport"],
  ["gear", "mainTravel", "Supports and numbered leg plates", "GearRetract_MainSupport_L", "GearRetract_MainSupport_R"],
  ["gear", "frontDoor", "Front doors with shared returns", "Doors_FrontDoor_L", "Doors_FrontDoor_R"],
  ["gear", "frontLeaf", "Separate nose leaves", "Doors_FrontLeaf_L", "Doors_FrontLeaf_R"],
  ["gear", "mainLeaf", "Separate main leaves", "Doors_MainLeaf_L", "Doors_MainLeaf_R"],
  ["gear", "noseTravel", "Front brace silhouette · follows support phase", "BraceSilhouette"],
  ["canopy", "canopyTravel", "Rear glazing and rim · windscreen fixed", "Canopy"],
  ["airbrake", "airbrakeTravel", "Upper brake panels · surround fixed", "AirBrake_L", "AirBrake_R"],
  ["light", "light", "Lamp appearance", "Lens"],
  ["steering", "steer", "Nose carrier · wheels are children", "NoseTurn"],
  ["rudder", "yaw", "Fin trailing panel · request only", "SurfaceReview_Fin"],
  ["wing", null, "Review only · no pitch or roll mix inferred", "SurfaceReview_InnerEdge_L",
    "SurfaceReview_InnerEdge_R", "SurfaceReview_OuterEdge_L", "SurfaceReview_OuterEdge_R"],
  ["roll", null, "Tyre spins · no speed provider", "Roll_Front_L", "Roll_Front_R", "Roll_Main_L", "Roll_Main_R"],
  ["stance", null, "Root settle · no contact provider", "Settle"],
  ["display", null, "Synthetic display artwork · exclude from live values", "Study02_left", "Study02_centre",
    "Study02_right", "Study15_left", "Study15_right"]
];

export const motionMap = groups.flatMap(([review, signal, note, ...names]) => names.map(name => ({
  action: "AN_TJ_" + name, review, signal, note, edmArgument: null
})));
for (const action of ["Review • Framing", "Studio • floor follow"]) {
  motionMap.push({action, review: "exclude", signal: null, note: "Presentation only", edmArgument: null});
}
