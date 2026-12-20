# Tejas Mk1 · Visual r45

**[Open Tejas-Mk1.blend](Tejas-Mk1.blend)** · [Compare r44 and r45](production/evidence/mac-visual-r45/review.html#brow/pair) · [Motion guide](production/flight/MAC_MOTION.md) · [Windows handoff](production/flight/WINDOWS.md)

**20 December 2026** · The root file on `main` is the selected r45 aircraft. It combines the exterior, empty cockpit, paint, optional tanks, moving surfaces and five displays with synthetic readings in one Blender scene. The fictional IAF identity is **LA-5097**. DCS export and flight tests remain open.

[![r45 from the seat, showing the runway, HUD glass, instrument panel and synthetic flight indications](production/evidence/mac-visual-r45/views/45-forward.webp)](production/evidence/mac-visual-r45/review.html#forward/45)

## Open the aircraft

1. Open the root file in Blender. It was checked in **5.1.1** with 48 packed images and no linked libraries or external file dependencies. Frame 1 is parked, canopy closed and tanks hidden.
2. Press **Numpad 0** for the seated camera, `Review • Eye`. Use Material Preview or Rendered view to see the displays. Orbit out of the camera for the exterior. The text blocks **MAC • Seated review**, **MAC • Motion review** and **MAC • Flight displays** describe the later work. **START HERE • Tejas Mk1** describes the earlier P5 exterior.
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

Open the HTML files locally with their neighbouring files. The rendered views travel with the repository. Source photographs and footage stay on the research Mac. Each comparison represents the revision named in its link.

| Area | Evidence | Remaining question |
| --- | --- | --- |
| r45 cockpit | [Forward](production/evidence/mac-visual-r45/review.html#forward/45) · [Landing](production/evidence/mac-visual-r45/review.html#landing/45) · [Shroud](production/evidence/mac-visual-r45/review.md) · [Low eye](production/evidence/mac-visual-r45/sight.html#low) | The wider crest hides a little more lower glass. The eye position, depth beyond the glass and in-game view remain provisional. |
| Exterior | [r44 wing tips](production/evidence/mac-visual-r44/review.html#highR/pair) · [r41 intake](production/evidence/mac-visual-r41/review.html#Rlow/pair) · [r20 stance](production/evidence/mac-visual-r20/review.html#runR/1/overlay) | Verify the moving tip in continuous footage. Camera angle and gear loading affect the stance comparison. |
| Movement | [r43 head turn](production/evidence/mac-visual-r43/turn.html#1/all/forward) · [r36 wheels and doors](production/evidence/mac-flight-36/close.html#door/319/marks) · [r32 canopy](production/evidence/mac-visual-r32/travel.html#25/all/forward) · [r30 full sequence](production/evidence/mac-cycle-30/review.html#1/cycle/forward) | Earlier films illustrate the motion. No complete r45 film or simulator playback has been accepted. |

## Continue from r45

Create an isolated copy of the **root file** for the next change. Keep the selected file intact. Preserve the hidden cockpit cutter, the rig under `TJ • Root`, the paired tank instances and the matching fin and cover numbers. The studio, horizon and review cameras are for presentation. Earlier build scripts expect particular parents and can discard later work if used to regenerate the aircraft.

- **Visual work** · [Current state](production/PROGRESS.md) · [Production plan](production/MASTER_PLAN.md) · [Mac checklist](production/flight/MAC_TODO.md) · [Cockpit research](production/flight/cockpit/RESEARCH.md) · [Instrument lab](production/flight/cockpit/instruments/index.html)
- **References** · [Visual specification](Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) · [Accessories and movement](Tejas-Mk1-accessories-and-animation.md) · [Numbered photos](Tejas-Mk1-photo-guide.html) · [Gear](References/Gear-17/README.md) · [Intakes](References/Intakes-20/README.md)
- **DCS** · [First-flight plan](production/flight/ROADMAP.md) · [Display connections](production/flight/cockpit/CONNECTIONS.md) · [Reuse and sources](production/flight/README.md) · [Windows tests](production/flight/FIRST_FLIGHT.md)
- **Review history** · [P5 exterior](production/evidence/P5-r04/review.html) · [Production lessons](PROCESS.md) · [Decisions](production/DECISIONS.md) · [QA](production/QA_REPORT.md) · [Gates](production/QUALITY_GATES.md)

The [registry](production/COMPONENT_REGISTRY.json) records P5-r04 as the last exterior pass. P6 still needs viewer, simulator, reload and LOD evidence. Run `.venv/bin/python -B production/check.py --gate 5` on the research Mac or `py -3 -B production/check.py --gate 5` on Windows to check those records. Verify the working file separately.

## File identity and recovery

The root file matches the [r45 study](production/evidence/mac-visual-r45/study.json) and [reopen record](production/evidence/mac-visual-r45/reopen.json) byte for byte. Compare the file SHA-256 with `shasum -a 256 Tejas-Mk1.blend` on macOS or `(Get-FileHash -Algorithm SHA256 .\Tejas-Mk1.blend).Hash` in PowerShell.

```text
4ecc6ab7d798943d5d62cf6757e0e5c3bbd5b6f4d576543ca705380c385a9d67
```

The [frozen checkpoint tree](https://github.com/gaurav-yadav/tejas-astra/tree/54b56d28126e970ca5aa0c3308176cb81ed074c1) preserves the previous P5-r04 root, four cockpit files and 43 visual files, including the [original r45](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r45/Tejas-Mk1-visual-r45.blend). Earlier Blender links lead to that snapshot. The historical study records describe the filenames and parents used at the time. See [recovery and provenance](production/history/index.html#mac) for earlier builds.
