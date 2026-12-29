# Tejas Mk1 · Exterior · V80

**[Start on Windows](WINDOWS_START.md)** · [Blender master](Tejas-Mk1.blend) · [Complete Phase 7 preview](production/evidence/cockpit-07/ASSEMBLY.md) · [Mac Studio](production/flight/studio/TOUR.md) · [Checks and limits](production/flight/MAC_CLOSEOUT.md)

**LA-5097** is a fictional single-seat Indian Air Force Tejas Mk1. The [Phase 7 R3 single-player build](production/flight/windows/phase7/README.md) includes the V80 exterior, pilot cockpit, live instruments and three Caucasus missions. The packed Blender master and offline previews remain available separately.

[![LA-5097 parked with canopy shut and tanks hidden](production/evidence/cockpit-07/aircraft/frames/parked.saved.webp)](production/evidence/cockpit-07/aircraft/frames/parked.saved.webp)

| What you want to see | Start here |
| --- | --- |
| DCS screenshots | [Browse 5 cockpit views and 15 exterior views](production/evidence/dcs-v80-phase7-r3/README.md) from the runway, flight and touchdown at Kutaisi. |
| Fly in DCS | Start with the [Windows checks](WINDOWS_START.md), then follow the [installation and mission guide](production/flight/windows/phase7/README.md). See the [handling results and lessons](production/flight/windows/phase7/README.md#r3-handling-checks) before testing a controller. |
| Aircraft and authored animation | Open [Tejas-Mk1.blend](Tejas-Mk1.blend). V80 is the only master. It includes the H01 cockpit and synthetic displays. |
| Approved cockpit on the whole aircraft | Follow the [assembly instructions](production/evidence/cockpit-07/ASSEMBLY.md#make-the-copy). The builder reproduces the selected finish from `6f1636a3` on a separate V80 copy. The local output stays out of Git. |
| Interactive walkthrough | Follow [six stops in Mac Studio](production/flight/studio/TOUR.md). It connects a browser and Lua to a temporary V80 copy. The screen readings and grip motion belong to this local demonstration. |

[![Selected Phase 7 cockpit from the pilot seat](production/evidence/cockpit-07/installed/pilot.day.jpg)](production/evidence/cockpit-07/installed/pilot.day.jpg)

[Daylight keypad](production/evidence/cockpit-07/firstLight/closeup.noon.jpg) · [Left display](production/evidence/cockpit-07/firstLight/screen.noon.jpg) · [Night lighting](production/evidence/cockpit-07/controls/panel.night.jpg) · [Research and uncertainties](production/evidence/cockpit-07/RESEARCH.md)

**Exterior revision** · 25 December 2026 · [Compare V79 and V80](production/evidence/mk1-exterior/review.html#V80/low37/pair) · [Evidence and limits](production/evidence/mk1-exterior/log/V80.md) · [Full-size still](production/evidence/mk1-exterior/frames/V80/low37.webp)

<!-- Summary --> Both closed cover halves now have a longer lower edge and a softer turn into the rear split. The lower tab still appears farther forward in the port view. The 16 matched pairs include the unmodified open option. The fictional IAF aircraft **LA-5097** retains the H01 cockpit and illustrative motion. The Windows build adds a playable export. Runway takeoff and a complete pilot-flown circuit still need verification.

## Open the aircraft

1. Open the root file in Blender. It was checked in **5.1.1** with 108 packed images and no linked libraries or external file dependencies. Frame 1 is parked, canopy closed and tanks hidden.
2. Press **Numpad 0** for the seated camera, `Review • Eye`. Use Material Preview or Rendered view to see the displays. Orbit out of the camera for the exterior. The text blocks **MAC • Seated review**, **MAC • Motion review** and **MAC • Flight displays** describe the inherited r45 presentation. The [H01 material controls](production/flight/visual/hardware-h01/README.md#study-controls) cover the six lighting channels, surface wear and test chart. **START HERE • Tejas Mk1** describes the earlier P5 exterior.
3. For the optional pair, expand **01 • Tejas Mk1** and tick **10 | Tank pair** in the Outliner. Both appearances use the same aircraft.
4. Scrub frames **1–673 at 24 fps**. These are presentation poses. The display values and motion timings are illustrative.

| Frames | What to look for |
| --- | --- |
| 1, 25, 73, 97, 145 | Parked, canopy lift, full opening and return |
| 145–240 | Wheel roll, steering, lamp change and stance |
| 241, 289, 337 | Nose gear folds forward, mains fold aft, doors close |
| 349–445 | Wing edges and rudder move through opposing poses |
| 469, 517, 565 | Gear returns to the extended position |
| 577, 601, 625, 657, 673 | Rollout, upper air brakes raised, hold, close and final park |

## Review without Blender

Open the HTML viewers **from a local checkout** with their neighbouring files. For GitHub or a phone, use the linked stills and Markdown guides. The original photographic research and source footage stay on the research Mac.

The [smaller Windows selection](production/flight/WINDOWS.md#fresh-checkout) and the local transfer ZIP include the six aircraft views, seven pose pairs and four-camera player below. The V78 walkaround, canopy distance study, earlier galleries and film archive require a full checkout or the relevant folders from main.

| Inspect | Evidence |
| --- | --- |
| Complete aircraft | [Six matched views](production/evidence/cockpit-07/ASSEMBLY.md#six-aircraft-views) · [Local slider](production/evidence/cockpit-07/aircraft/index.html#sill/source/split/detail) · [Cockpit close-ups](production/evidence/cockpit-07/README.md) |
| Size and movement | [Seven pose pairs](production/evidence/cockpit-07/landmarks/README.md#matched-camera-views) · [Local slider](production/evidence/cockpit-07/landmarks/index.html#travel/second/split) · [Full presentation check](production/evidence/cockpit-07/ASSEMBLY.md#what-survived-the-save) · [193-sample Lua sweep](production/evidence/mac-live-04/recheck/motion.mp4) · [Compare both passes](production/evidence/mac-live-04/review.html#motion/077) |
| Exterior details | [V1c to V80](production/evidence/mk1-exterior/comparisons/V80/README.md) · [V80 log](production/evidence/mk1-exterior/README.md) · [Earlier V78 walkaround](production/evidence/mk1-exterior/walkaround/V78/README.md) |
| Preparing a future export | [Face assignments and packed images](production/evidence/cockpit-07/mapping/README.md) · [Visibility through the canopy](production/evidence/mac-distance-07/README.md) · [Unassigned animation arguments](production/flight/windows/MOTION.md) |

The films below show the earlier H01 build.

[![Two Tejas Mk1 aircraft flying above a cloud layer](production/evidence/tejas-film/formation.jpg)](https://raw.githubusercontent.com/gaurav-yadav/tejas-astra/main/production/evidence/tejas-film/Tejas-Mk1-First-Light-Extended.mp4)

[**Watch First Light · 90 seconds**](https://raw.githubusercontent.com/gaurav-yadav/tejas-astra/main/production/evidence/tejas-film/Tejas-Mk1-First-Light-Extended.mp4) · [Original · 70 seconds](https://raw.githubusercontent.com/gaurav-yadav/tejas-astra/main/production/evidence/tejas-film/Tejas-Mk1-First-Light.mp4) · [Local player](production/evidence/tejas-film/review.html) · [Shot times and downloads](production/evidence/tejas-film/README.md)

Both films open with 15 seconds in the cockpit. The camera follows LA-5097 through takeoff, gear retraction, a bank and the landing roll. The extended edit adds a [20-second formation sequence](production/evidence/tejas-film/review.html#formation) with the fictional LA-5086. The [camera and music notes](production/flight/visual/tejas-film/README.md) describe how the films were made.

The [motion guide](production/flight/MAC_MOTION.md) identifies the aircraft used for each clip. The [H01 viewer](production/evidence/hardware-h01/review.html#pilot/used/original), [r45 sightline check](production/evidence/mac-visual-r45/sight.html#low), [r44 wing comparison](production/evidence/mac-visual-r44/review.html#highR/pair) and [T01 paint study](production/evidence/texture-t01/README.md) remain available for historical review.

## Continue from the current aircraft

Use an isolated copy of the **root file** for an exterior change. Preserve the [approved cockpit sources](production/evidence/cockpit-07/ASSEMBLY.md). The dense hardware is authoring geometry. Optimisation belongs on a separate export copy. Keep the selected file intact. Preserve the hidden cockpit cutter, the rig under `TJ • Root`, the paired tank instances and the matching fin and cover numbers. The studio, horizon and review cameras are for presentation. Earlier build scripts expect particular parents and can discard later work if used to regenerate the aircraft.

- **Visual work** · [Current state](production/PROGRESS.md) · [Production plan](production/MASTER_PLAN.md) · [Mac results](production/flight/MAC_CLOSEOUT.md) · [Earlier art checklist](production/flight/MAC_TODO.md) · [Cockpit research](production/flight/cockpit/RESEARCH.md) · [Instrument lab](production/flight/cockpit/instruments/index.html)
- **References** · [Visual specification](Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) · [Accessories and movement](Tejas-Mk1-accessories-and-animation.md) · [Numbered photos on the research Mac](Tejas-Mk1-photo-guide.html) · [Gear](References/Gear-17/README.md) · [Intakes](References/Intakes-20/README.md)
- **DCS** · [First-flight plan](production/flight/ROADMAP.md) · [Display connections](production/flight/cockpit/CONNECTIONS.md) · [Reuse and sources](production/flight/README.md) · [Windows tests](production/flight/FIRST_FLIGHT.md)
- **Review history** · [P5 exterior](production/evidence/P5-r04/review.html) · [Production lessons](PROCESS.md) · [Decisions](production/DECISIONS.md) · [QA](production/QA_REPORT.md) · [Gates](production/QUALITY_GATES.md)

The [registry](production/COMPONENT_REGISTRY.json) records P5-r04 as the last exterior pass. P6 still needs viewer, simulator, reload and LOD evidence. Run `.venv/bin/python -B production/check.py --gate 5` on the research Mac or `py -3 -B production/check.py --gate 5` on Windows to check those records. Verify the working file separately.

## File identity and recovery

The [exterior log](production/evidence/mk1-exterior/README.md) identifies the current aircraft and the recoverable source revisions. Check the root SHA-256 with `shasum -a 256 Tejas-Mk1.blend` on macOS or `(Get-FileHash -Algorithm SHA256 .\Tejas-Mk1.blend).Hash` in PowerShell. The [reviewed H01](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend) is the original cockpit and film baseline.

```text
09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd
```

The [previous r45 master](https://github.com/gaurav-yadav/tejas-astra/blob/7c5f028fcdb93625bd0c1e638cced18bea993146/Tejas-Mk1.blend) and [H01 and T01 source files](https://github.com/gaurav-yadav/tejas-astra/tree/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/production/evidence) are preserved in Git. The [frozen checkpoint tree](https://github.com/gaurav-yadav/tejas-astra/tree/54b56d28126e970ca5aa0c3308176cb81ed074c1) preserves the previous P5-r04 root, four cockpit files and 43 visual files, including the [original r45](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r45/Tejas-Mk1-visual-r45.blend). Earlier Blender links lead to that snapshot. The historical study records describe the filenames and parents used at the time. See [recovery and provenance](production/history/index.html#mac) for earlier builds.
