# Phase 4 · V80 control preview

[Launch instructions](../../flight/live3d/README.md) · [Compare 46 renders](review.html) · [Watch the rechecked film](recheck/motion.mp4) · [Compare the return](review.html#motion/077) · [Live viewport](viewport.png)

The Mac cockpit now sends its Lua control state to a separate V80 Blender session. The original [V80](../../../Tejas-Mk1.blend) stays unchanged. Its [recorded digest](../mk1-exterior/log/V80.json) is checked before the session and again after exit. The source is copied locally and the control link runs in memory. The scene does not require a trusted embedded script.

## What moved

| View | Observed result |
| --- | --- |
| [Trailing edges](review.html#trailing/rollRight/neutral/pair) | Four panels move together in pitch and in opposite pairs for roll. Mixed inputs stay within the existing artwork sweeps. |
| [Fin](review.html#tail/yawRight/yawLeft/pair) | Left and right inputs move the rear panel in opposite directions. |
| [Nose carrier](review.html#nose/steerRight/steerLeft/pair) | The fork and both wheels turn together. The lamp switches between off and lit. |
| [Underside](review.html#underside/gear50/gear0/pair) | Nose and main supports, door leaves, returns and brace follow the authored retraction. |
| [Canopy](review.html#canopy/canopy100/canopy0/pair) | The shell and its rim lift to one side. The windscreen remains fixed. |
| [Upper air brakes](review.html#brakes/airbrake100/airbrake0/pair) | Both plates rise. Two constrained diagonal links follow their existing targets. |
| [Exterior](review.html#exterior/combined/neutral/pair) | Pitch, roll, rudder, canopy and upper brakes can be displayed simultaneously. |

The optional wheel loop is a constant-rate visual test. Wheel brakes hold the loop and gear travel stops it. Throttle is displayed as an input only. No speed, thrust, ground reaction or flight model is inferred. Controller coverage is simulated. A physical joystick remains to be tried.

## Evidence

- [Blender pose test](verification.json) covers 34 Lua poses and 19 direct comparisons with the original action frames. The 26 animated objects have 122 sampled channels, plus the lamp shader. Measurements are in the copy's local review coordinates, with the aircraft root held at its unloaded position. The largest difference against the original action matrices was below 0.000001.
- [Forward and return test](scrub.json) tracks 158 moving and 336 fixed meshes across 193 samples. All 14,976 matching return comparisons agreed. Brake panels close on a different schedule, so only equal travel fractions are compared. This checks transforms, not mesh intersection or continuous clearance.
- [Interactive results](interactive.json) cover the real Blender viewport, a local Chrome session, the Lua device and the per-session file relay. The browser exercised keyboard, pointer and simulated controller inputs, disconnect, reset, the 673-frame bench cycle, a recorded air-brake exercise, all 46 stills and video seeking. Separate cases covered an idle hold, a silent connection loss and recovery in a new session. [Wide viewer](review-wide.png) · [Small viewer](review-mobile.png)
- [Bench regression](bench.json) compares the original Lua and LuaJIT tests and checks the V80 identity. All 28 offline checks passed. The existing Chrome cockpit run also passed all 135 screen and data comparisons.
- The first steering test caught neutral poses at both endpoints. The corrected sampler uses frames 157 and 181 around neutral frame 169. The first viewport framing also put a wingtip under the sidebar. The current view centres the jet in the unobstructed area.

A separate startup and cleanup review found that a failed server bind could strand a preview copy. The launcher now binds before copying. A simulated bind error and an interrupted startup left no session copy. A pre-existing edit remained intact. The review also found that the relay could keep a crashed browser’s last pose active. The live browser now renews a six-second session. Tests held a static pose across the timeout, suppressed updates, checked for neutral, reconnected and exercised a new command.

## Motion playback on 29 December

Use the [rechecked clip](recheck/README.md) for comparisons. Local changes in the port seat were visible on return in the [original clip](motion.mp4), although its movement checks passed. The new viewer uses a fresh render from the same V80 control sequence. The still images and the original recording remain available.

## Review limits

Initial independent review found the opposite main wheel and upper nose bay were hard to inspect. The second set adds [port gear](review.html#main/gear50/gear0/pair), [nose bay](review.html#bay/gear50/gear0/pair) and [canopy hinge](review.html#hinge/canopy100/canopy0/pair) angles. The film shows trailing panels and canopy above, with the main and nose gear below. It uses a synthetic Lua input sweep and real Blender frames at 24 fps.

The [motion sources](../../../Tejas-Mk1-accessories-and-animation.md) support broad silhouettes. The travel, mixed inputs, timing and opening angle are illustrative. The launcher samples poses directly, so closing retraces the opening path. The archived presentation can use different return curves. There are no verified EDM arguments, DCS bindings, flight controls or simulator results here. P6 remains open.

Independent review passed the revised offline preview with a minor visual note. Both sides of the main gear, the front bay and the other side of the canopy were visible in the added views. The reviewer sampled frames 036, 062, 096, 130 and 156 from each camera. A narrow dark seam remains at the main doors near closure, visible in the main gear view around samples 062 and 130. The inherited canopy opening of about 79° is still provisional. No change to the master was made to address these appearance limits.

## Two-hour checkpoint

The first [background run](repeat-initial.json) verified 1,600 rounds of 15 control poses. After the browser timeout and startup changes, the [second run](repeat-final.json) verified another 1,200 rounds. That is 42,000 pose observations in total. The state, lamp and 26-object transform digest for each of the 15 cases matched the [visible Blender session](interactive.json) in both runs. Each repeat compared all matrices with its first round. Sequence numbers and elapsed times may differ.

[Unit checks](unit.txt) cover the launcher preparation, relay, session ownership, injected receiver faults, real Lua scenarios and reversal. Run `.venv/bin/python -B production/evidence/mac-live-04/check.py` from the project root to compare the saved evidence and master identity. For live verification use the [Blender tests](../../flight/live3d/README.md#tests).
