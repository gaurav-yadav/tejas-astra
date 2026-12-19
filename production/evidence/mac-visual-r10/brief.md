# 10 · Raised and closed air brakes, then final inspection

**19 December 2026 · 15:12:32 UTC.** Work from the [saved 09 candidate](../mac-visual-r09/Tejas-Mk1-visual-r09.blend) at SHA-256 `cf01caba75c25fc3f2892f718cc1b1cd06fae0e769b702997231796bf0fff502`. The [09 retest](../mac-visual-r09/review.md#independent-decision) covers the crown, rudder and forward inserts. Keep their shape, the approved cockpit, gear and intake shoulders. Preserve all earlier work.

## Additional user finding

The [landing records](../../../References/Airbrakes-19/README.md) distinguish the fixed rear markings in 09 from a raised panel visible on LA-5021. The user supplied both a closed crop and a sequence from the starboard side. Bernoulli identified the port sequence at Dubai. The coordinator reviewed the originals, the user’s short, the ANI runway footage, both banked Ministry of Defence photographs and the numbered guide.

- **Rear, panels and small details.** A pair of individually poseable, gently curved surfaces on the two rear shoulders. Retain the thin perimeter, two forward tabs and four pairs of openings with the outer rows further apart. Keep the red marking and pale strip fixed. The exposed underside and dark recess need a few readable edge highlights. Depth and hidden details remain estimated. Avoid inventing small hardware.
- **Surface and livery.** Follow the old fuselage rings at closure. Preserve the artwork outside the opening and the existing material character. Check both raking directions, the near-side and rear-quarter silhouettes and the broader aircraft. Stop if a black border overwhelms the closed plate or the parent shell shows through it.
- **Existing motion and final study.** Show the panels closed on opening the file. Check raised and intermediate static poses in disposable sessions. No new timeline, system, simulation or export. Reopen the selected build for the [Mac checklist](../../flight/MAC_TODO.md#10--20-h--deliver-one-reviewed-candidate) and independent review. Keep original photographs and clips local.

## Saved selection

**19 December · 15:37:41 UTC.** The [local r10 study](Tejas-Mk1-visual-r10.blend) reopened with SHA-256 `7501672bf5380e328b9841b29c70cf436235a134391de716b67eba603ddc1852`. The direct parent, code hashes and changed objects appear in [study.json](study.json). Selection preserves this file for inspection. The accepted root stays at P5-r04.

- Both panels are closed at 0° when the file opens. For a static raised inspection, on a disposable copy select the objects `SM_TJ_AirBrake_L` and `SM_TJ_AirBrake_R` inside **05A · Air brakes**. Enter +50° on each object's X rotation channel in its Transform panel. Use +24° for the intermediate illustration and 0° to close. The two angles are art choices. Each side can be inspected on its own. The old timeline has no keys for them.
- [Reopen](reopen.json) · [Airframe and saved poses](checks.json) · [Skin and texture coordinates](shell-check.json) · [Rear edge](edge-check.json) · [101 discrete panel positions](plate-check.json) · [Approximate landing views](brakes/registration.json). The aircraft remains parked for the video matches. The **camera** accounts for the apparent pitch of the nose. No new landing pose was keyed.
- The artist chose shapes, light and provisional reach by eye. Blender Python made the edits. Both faces have eight physical openings, the two forward steps and a recessed body edge. The lining, dark rings and pale diagonal are simplified visual masses. They represent visible contrasts only. The diagonal uses a native unkeyed constraint to stay attached during static inspection.
