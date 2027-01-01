# Tejas Mk1 · V94

**[Open the complete V94 aircraft](production/art/Tejas-Mk1/Tejas-Mk1-V94.blend)** · [Windows start](WINDOWS_START.md) · [V94 review](production/evidence/wing-94/README.md) · [Mac Studio](production/flight/studio/TOUR.md)

**LA-5097** is a fictional Indian Air Force Tejas Mk1. **V94 is the complete Blender aircraft.** Three painted slats on each wing now move over a recessed metal strip. The V93 cockpit, seat, canopy, 118 packed images and all previous actions are retained.

The [playable DCS build](production/flight/windows/phase7/README.md) remains **V80 Phase 7 R3**. Keep that installation for comparison. The [Windows guide](production/flight/visual/wing-94/WINDOWS.md) covers a smaller checkout, artwork extraction and the next checks. V94 still needs conversion and verification in the game.

[![V94 at frame 397 with the leading edges lowered](production/evidence/wing-94/frames/whole-397.jpg)](production/evidence/wing-94/frames/whole-397.jpg)

[**Watch the slats**](production/evidence/wing-94/wing-motion.mp4) · [Compare V93 and V94 locally](production/evidence/wing-94/review.html) · [Pilot view](production/evidence/wing-94/frames/eye-1.jpg) · [Windows source checks](production/flight/visual/wing-94/WINDOWS.md#verify-the-copy)

**Cockpit detail inherited from V92** · These views predate the final two rubber ends. [Open the six portraits](production/evidence/cockpit-29/portraits/README.md), use the [local photo viewer](production/evidence/cockpit-29/portraits/index.html#quarter), [inspect 39 views](production/evidence/cockpit-29/inspection.html#lap/day/after) or [move the throttle](production/evidence/cockpit-29/travel.html#4/keys) through nine positions. The HTML pages open locally with the [optional images](production/flight/visual/cockpit-31/WINDOWS.md#optional-review-images).

[![V92 in low sunlight seen from the open canopy](production/evidence/cockpit-29/portraits/quarter.webp)](production/evidence/cockpit-29/portraits/quarter.webp)

| What you want to see | Start here |
| --- | --- |
| DCS screenshots | [Browse 5 cockpit views and 15 exterior views](production/evidence/dcs-v80-phase7-r3/README.md) from the runway, flight and touchdown at Kutaisi. |
| Fly in DCS | Start with the [Windows checks](WINDOWS_START.md) and [R3 installation guide](production/flight/windows/phase7/README.md). [Verify the local R3 copy](production/flight/windows/LOG_CHECK.md#verify-the-two-r3-folders), use the [player test card](production/flight/windows/VALIDATION.md), then [compare saved logs](production/flight/windows/LOG_CHECK.md#compare-two-attempts). See the [flight research index](WINDOWS_START.md#flight-research-and-tests) for handling questions. |
| Latest aircraft and authored animation | Open [Tejas-Mk1-V94.blend](production/art/Tejas-Mk1/Tejas-Mk1-V94.blend). [Compare the V92 pilot eye with R3](production/evidence/cockpit-29/review.html#lap/day/game). The camera match is approximate. |
| Earlier sources | [V81](production/art/Tejas-Mk1/Tejas-Mk1-V81.blend) carries the [Phase 7 finish](production/evidence/cockpit-07/ASSEMBLY.md#make-the-copy) selected at `6f1636a3`. The preserved [root model](Tejas-Mk1.blend) is V80 with the H01 cockpit. |
| Interactive walkthrough on V93 | Double-click [Open Tejas Cockpit.command](production/flight/studio/Open%20Tejas%20Cockpit.command) on Mac. Follow the [Studio walkthrough](production/flight/studio/TOUR.md) or open the [V82 stick travel study](production/evidence/cockpit-09/travel.html) locally. |

[![LA-5097 parked with canopy shut and tanks hidden in the earlier V83 exterior view](production/evidence/cockpit-10/frames/parked.day.after.webp)](production/evidence/cockpit-10/frames/parked.day.after.webp)

**V92 detail** · [Left keys](production/evidence/cockpit-29/frames/clearL.day.after.webp) · [Right switches](production/evidence/cockpit-29/frames/tips.day.after.webp) · [Left track](production/evidence/cockpit-29/frames/trackL.day.after.webp) · [Night view](production/evidence/cockpit-29/frames/lap.night.after.webp)

**From V81** · [Throttle](production/evidence/cockpit-08/frames/grip.day.after.webp) · [Right console](production/evidence/cockpit-08/frames/bank.day.after.webp) · [Footwells](production/evidence/cockpit-08/frames/feet.day.after.webp) · [Night legends](production/evidence/cockpit-08/frames/bank.night.after.webp) · [Front panel research](production/evidence/cockpit-07/RESEARCH.md)

**Exterior revision** · 25 December 2026 · [Compare V79 and V80](production/evidence/mk1-exterior/review.html#V80/low37/pair) · [Evidence and limits](production/evidence/mk1-exterior/log/V80.md) · [Full-size still](production/evidence/mk1-exterior/frames/V80/low37.webp)

<!-- Summary --> The V80 exterior retains the longer lower edges and softer turn into the rear split of the parachute cover. The lower tab still appears farther forward in the port view. The [Windows R3 results](production/flight/windows/phase7/README.md#r3-handling-checks) cover scripted inputs and a landing. A pilot-flown takeoff and circuit still need verification.

## Open the aircraft

1. Open [V94](production/art/Tejas-Mk1/Tejas-Mk1-V94.blend) in Blender. The checked file used **5.1.1**, 118 packed images and no linked libraries. Frame 1 is parked with the canopy closed and paired tanks hidden.
2. The saved Layout opens in **Material Preview** at the seated camera, `Review • Eye`. If you are outside the camera, press **Numpad 0** or use **View → Cameras → Active Camera**. Press **F12** at frame 1 to compare with the [pilot view](production/evidence/wing-94/frames/eye-1.jpg). Orbit out of the camera for the exterior. The text blocks **MAC • Seated review**, **MAC • Motion review** and **MAC • Flight displays** describe the inherited r45 presentation. The [H01 material controls](production/flight/visual/hardware-h01/README.md#study-controls) cover the six lighting channels, surface wear and test chart. **START HERE • Tejas Mk1** describes the earlier P5 exterior.
3. For the optional pair, expand **01 • Tejas Mk1** and tick **10 | Tank pair** in the Outliner. Both appearances use the same aircraft.
4. For the new movement, select **V94 • Left wing**, **V94 • Right wing** or **V94 • Wings** in the scene camera field. Scrub frames **349–445**. At **397** the slats are lowered with the rear elevons neutral. Return to **Review • Eye** to sit in the cockpit.
5. The complete presentation runs **1–673 at 24 fps**. The display values, slat travel and timings are illustrative.

| Frames | What to look for |
| --- | --- |
| 1, 25, 73, 97, 145 | Parked, canopy lift, full opening and return |
| 145–240 | Wheel roll, steering, lamp change and stance |
| 241, 289, 337 | Nose gear folds forward, mains fold aft, doors close |
| 349–445 | Leading edges lower and hold through three rear elevon poses, then return. Compare 349, 361, 373, 397, 421, 433 and 445. |
| 469, 517, 565 | Gear returns to the extended position |
| 577, 601, 625, 657, 673 | Rollout, upper air brakes raised, hold, close and final park |

## Review without Blender

Open the HTML viewers **from a local checkout** with their neighbouring files. For GitHub or a phone, use the linked stills and Markdown guides. The original photographic research and source footage stay on the research Mac.

For an art checkout, use the [V94 source list](production/flight/visual/wing-94/WINDOWS.md#choose-the-right-checkout). It includes the V94 review, the V93 parent and the V80 control. [Check the meshes outside the CSV](production/flight/visual/wing-94/WINDOWS.md#conversion-checklist). For a stock game test, follow [Windows start](WINDOWS_START.md).

| Inspect | Evidence |
| --- | --- |
| V94 wings | [Saved cameras](production/evidence/wing-94/README.md) · [Play](production/evidence/wing-94/wing-motion.mp4) · [Matched views](production/evidence/wing-94/review.html) |
| V93 cockpit | [Saved pilot view](production/evidence/cockpit-31/open.png) · [Fixed sill ends](production/evidence/cockpit-31/review.html#fit) · [Mac checks](production/flight/MAC_CLOSEOUT.md) |
| All V92 areas | [Cockpit inspection](production/evidence/cockpit-29/inspection.html#lap/day/after) · [Throttle travel](production/evidence/cockpit-29/travel.html#4) · [View list and limits](production/evidence/cockpit-29/README.md#cockpit-inspection) |
| V92 left key clearance and switch finish | [Review](production/evidence/cockpit-29/README.md) · [Compare with V91](production/evidence/cockpit-29/review.html#mid/day/split) · [Compare with R3](production/evidence/cockpit-29/review.html#instruments/day/game) |
| V91 right seat and pedals | [Intermediate study](production/evidence/cockpit-27/README.md) · [Compare with V90](production/evidence/cockpit-27/review.html#rimCheck/day/split) · [Compare with R3](production/evidence/cockpit-27/review.html#instruments/day/game) |
| V90 canopy lining | [Intermediate study](production/evidence/cockpit-25/README.md) · [Compare with V89](production/evidence/cockpit-25/review.html#angleR/day/split) · [Compare with R3](production/evidence/cockpit-25/review.html#instruments/day/game) |
| V89 footwell joints and right tray | [Intermediate study](production/evidence/cockpit-23/README.md) · [Compare with V88](production/evidence/cockpit-23/review.html#tabR/day/split) · [Compare with R3](production/evidence/cockpit-23/review.html#instruments/day/game) |
| V88 seat webbing and footwells | [Intermediate study](production/evidence/cockpit-21/README.md) · [Compare with V87](production/evidence/cockpit-21/review.html#lapLow/day/split) · [Compare with R3](production/evidence/cockpit-21/review.html#instruments/day/game) |
| V87 side liners and display corners | [Intermediate study](production/evidence/cockpit-19/README.md) · [Compare with V86](production/evidence/cockpit-19/review.html#wallL/day/split) · [Compare with R3](production/evidence/cockpit-19/review.html#instruments/day/game) |
| V86 seat and consoles | [Review](production/evidence/cockpit-17/README.md) · [Compare with V85](production/evidence/cockpit-17/review.html#lap/day/split) · [Compare with R3](production/evidence/cockpit-17/review.html#instruments/day/game) |
| V85 controls and footwells | [Held study](production/evidence/cockpit-14/README.md) · [V84 and V85](production/evidence/cockpit-14/review.html#feet/day/split) · [Pilot-only copy](production/evidence/cockpit-16/README.md) |
| V84 pilot station | [Review notes and stills](production/evidence/cockpit-12/README.md) · [Compare with V83](production/evidence/cockpit-12/review.html#lap/day/split) · [Compare with R3](production/evidence/cockpit-12/review.html#instruments/day/game) |
| V83 seat and ledges | [Review notes](production/evidence/cockpit-10/README.md) · [Harness](production/evidence/cockpit-10/review.html#seat/day/two) · [Through the canopy](production/evidence/cockpit-10/review.html#capR/day/split) |
| V82 cockpit | [Review notes and stills](production/evidence/cockpit-09/README.md) · [Matched slider](production/evidence/cockpit-09/review.html#lap/day/split) · [Two views of stick motion](production/evidence/cockpit-09/travel.html) |
| V81 cockpit | [Review notes and stills](production/evidence/cockpit-08/README.md) · [Matched before and after](production/evidence/cockpit-08/review.html#lap/day/split) · [Five Windows comparisons](production/evidence/cockpit-08/review.html#pilot/day/game) |
| Phase 7 assembly | [Six matched views](production/evidence/cockpit-07/ASSEMBLY.md#six-aircraft-views) · [Local slider](production/evidence/cockpit-07/aircraft/index.html#sill/source/split/detail) · [Cockpit close-ups](production/evidence/cockpit-07/README.md) |
| Size and movement | [Seven pose pairs](production/evidence/cockpit-07/landmarks/README.md#matched-camera-views) · [Local slider](production/evidence/cockpit-07/landmarks/index.html#travel/second/split) · [Full presentation check](production/evidence/cockpit-07/ASSEMBLY.md#what-survived-the-save) · [193-sample Lua sweep](production/evidence/mac-live-04/recheck/motion.mp4) · [Compare both passes](production/evidence/mac-live-04/review.html#motion/077) |
| Exterior details | [V1c to V80](production/evidence/mk1-exterior/comparisons/V80/README.md) · [V80 log](production/evidence/mk1-exterior/README.md) · [Earlier V78 walkaround](production/evidence/mk1-exterior/walkaround/V78/README.md) |
| Preparing a future export | [Face assignments and packed images](production/evidence/cockpit-07/mapping/README.md) · [Visibility through the canopy](production/evidence/mac-distance-07/README.md) · [Unassigned animation arguments](production/flight/windows/MOTION.md) |

The films below show the earlier H01 build.

[![Two Tejas Mk1 aircraft flying above a cloud layer](production/evidence/tejas-film/formation.jpg)](https://raw.githubusercontent.com/gaurav-yadav/tejas-astra/main/production/evidence/tejas-film/Tejas-Mk1-First-Light-Extended.mp4)

[**Watch First Light · 90 seconds**](https://raw.githubusercontent.com/gaurav-yadav/tejas-astra/main/production/evidence/tejas-film/Tejas-Mk1-First-Light-Extended.mp4) · [Original · 70 seconds](https://raw.githubusercontent.com/gaurav-yadav/tejas-astra/main/production/evidence/tejas-film/Tejas-Mk1-First-Light.mp4) · [Local player](production/evidence/tejas-film/review.html) · [Shot times and downloads](production/evidence/tejas-film/README.md)

Both films open with 15 seconds in the cockpit. The camera follows LA-5097 through takeoff, gear retraction, a bank and the landing roll. The extended edit adds a [20-second formation sequence](production/evidence/tejas-film/review.html#formation) with the fictional LA-5086. The [camera and music notes](production/flight/visual/tejas-film/README.md) describe how the films were made.

The [motion guide](production/flight/MAC_MOTION.md) identifies the aircraft used for each clip. The [H01 viewer](production/evidence/hardware-h01/review.html#pilot/used/original), [r45 sightline check](production/evidence/mac-visual-r45/sight.html#low), [r44 wing comparison](production/evidence/mac-visual-r44/review.html#highR/pair) and [T01 paint study](production/evidence/texture-t01/README.md) remain available for historical review.

## Continue from the current aircraft

For a new agent session, read [project rules](AGENTS.md) and choose the [task and skill guide](production/MASTER_PLAN.md#local-guidance-by-task). The [assignment format](production/MASTER_PLAN.md#assignment-and-return) keeps the aircraft version, allowed changes and evidence together.

Start any new art on a separate copy of the [verified V94 aircraft](production/art/Tejas-Mk1/Tejas-Mk1-V94.blend). Keep the original V80 and all source revisions. Preserve the hidden cockpit cutter, the rig under `TJ • Root`, the paired tank instances and the matching fin and cover numbers. Prepare a separate export copy. The studio, horizon and review cameras serve the art presentation. Earlier builders expect particular parents and can discard later work.

- **Visual work** · [Current state](production/PROGRESS.md) · [Production plan](production/MASTER_PLAN.md) · [Mac results](production/flight/MAC_CLOSEOUT.md) · [Earlier art checklist](production/flight/MAC_TODO.md) · [Cockpit research](production/flight/cockpit/RESEARCH.md) · [Instrument lab](production/flight/cockpit/instruments/index.html)
- **References** · [Visual specification](Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) · [Accessories and movement](Tejas-Mk1-accessories-and-animation.md) · [Numbered photos on the research Mac](Tejas-Mk1-photo-guide.html) · [Gear](References/Gear-17/README.md) · [Intakes](References/Intakes-20/README.md)
- **DCS** · [First-flight plan](production/flight/ROADMAP.md) · [Display connections](production/flight/cockpit/CONNECTIONS.md) · [Reuse and sources](production/flight/README.md) · [Windows tests](production/flight/FIRST_FLIGHT.md)
- **Review history** · [P5 exterior](production/evidence/P5-r04/review.html) · [Production lessons](PROCESS.md) · [Decisions](production/DECISIONS.md) · [QA](production/QA_REPORT.md) · [Gates](production/QUALITY_GATES.md)

The [registry](production/COMPONENT_REGISTRY.json) records P5-r04 as the last exterior pass. P6 still needs viewer, simulator, reload and LOD evidence. Run `.venv/bin/python -B production/check.py --gate 5` on the research Mac or `py -3 -B production/check.py --gate 5` on Windows to check those records. Verify the working file separately.

## File identity and recovery

**Source notes by revision**

[Phase 7](production/evidence/cockpit-07/ASSEMBLY.md) · [C08](production/flight/visual/cockpit-08/README.md) · [C09](production/flight/visual/cockpit-09/README.md) · [C10–11](production/flight/visual/cockpit-11/README.md) · [C12–13](production/flight/visual/cockpit-12/README.md) · [C14–16](production/flight/visual/cockpit-14/README.md) · [C17–18](production/flight/visual/cockpit-17/README.md) · [C19–20](production/flight/visual/cockpit-19/README.md) · [C21–22](production/flight/visual/cockpit-21/README.md) · [C23–24](production/flight/visual/cockpit-23/README.md) · [C25–26](production/flight/visual/cockpit-25/README.md) · [C27–28](production/flight/visual/cockpit-27/README.md) · [C29–30](production/flight/visual/cockpit-29/README.md) · [C31](production/flight/visual/cockpit-31/README.md) · [V94 wings](production/flight/visual/wing-94/README.md).

Check the [V94 manifest](production/evidence/wing-94/manifest.json) against the file on disk. On macOS use `shasum -a 256 production/art/Tejas-Mk1/Tejas-Mk1-V94.blend`. On Windows use [these PowerShell steps](production/flight/visual/wing-94/WINDOWS.md#verify-the-copy).

```text
faf13d6bf7a7de24cdeecc5b33e1c77426d61d7ed859ba099365bc95900dfa30
```

The [exterior log](production/evidence/mk1-exterior/README.md) tracks **V80** and earlier versions. Check the protected root file separately with `shasum -a 256 Tejas-Mk1.blend` or `(Get-FileHash -Algorithm SHA256 .\Tejas-Mk1.blend).Hash` in PowerShell. The [reviewed H01](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend) is the original cockpit and film baseline.

```text
09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd
```

The [previous r45 master](https://github.com/gaurav-yadav/tejas-astra/blob/7c5f028fcdb93625bd0c1e638cced18bea993146/Tejas-Mk1.blend) and [H01 and T01 source files](https://github.com/gaurav-yadav/tejas-astra/tree/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/production/evidence) are preserved in Git. The [frozen checkpoint tree](https://github.com/gaurav-yadav/tejas-astra/tree/54b56d28126e970ca5aa0c3308176cb81ed074c1) preserves the previous P5-r04 root, four cockpit files and 43 visual files, including the [original r45](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r45/Tejas-Mk1-visual-r45.blend). Earlier Blender links lead to that snapshot. The historical study records describe the filenames and parents used at the time. See [recovery and provenance](production/history/index.html#mac) for earlier builds.
