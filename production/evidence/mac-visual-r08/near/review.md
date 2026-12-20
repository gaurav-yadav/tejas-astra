# Supplement · The tail and the rear view

[Side-by-side viewer](review.html) · [Source notes](../../../../References/Finish-19f/README.md) · [Camera record](registration.json) · [07 hold](../../mac-visual-r07/review.md#independent-decision) · [08 inspection](../review.md)

**The fin reads short in two more views with the tail completely outside the camera fit.** The aft foot lies close to the photograph on both sides. The crown is conspicuously lower in both renders. The model’s wheels also fall lower. The full apparent difference at the top would overstate a sensible change to the parked height.

## Independent side checks

[Starboard · R21](review.html#runR/day/reference) and [port · L21](review.html#runL/day/reference) both show LA-5021 with the gear down. The two photographs are separate views of one serial. The [AFP frame](../../../../References/Finish-19f/AFP-LA5021.jpg) carries more detail and has the stronger credit. Its trailing line, locally raised panels and different external fit make precise stance comparisons uncertain. L21 has a less certain publication history. The wing roots, glare, nozzle perspective and visible leg lengths vary.

I marked the tip of the opaque nose and the centre of the metal rim, then the horizontal and vertical displacement between the two main hubs. These give six scalar constraints on a long-lens approximation. They determine the primary fit completely, so a small residual on those controls offers no assurance of fidelity. Neither fit uses the fin, the rear fairing, the roundel or the pale insert. I also fitted a sensitivity case with the absolute hubs, a nose wheel, the upper glass and the fine point. The different pitch and roll move some of the error towards the foot of the fin.

| Reading grid | Crown below photo | Rear foot below photo | Apparent shortage in crown to foot | Strip higher relative to roundel | Near hub below photo |
| --- | ---: | ---: | ---: | ---: | ---: |
| R21 at 1,365 × 540 | 33.9 px | 2.9 px | 31.0 px | 12.7 px | 20.7 px |
| L21 at 1,200 × 414 | 25.9 px | −1.5 px | 27.4 px | 10.5 px | 22.1 px |
| R21 sensitivity | 22.9 px | −9.6 px | 32.5 px | 12.6 px | 10.0 px |
| L21 sensitivity | 13.0 px | −15.5 px | 28.4 px | 10.2 px | 9.8 px |

Grid values are projected offsets in the crop, positive down, with a positive shortage for a shorter projected fin. The horizontal errors are significant too. The roundel runs forward by roughly 23 and 30 px in the primary views, as does the cockpit crown by roughly 30 and 39 px. Do not move these together from these fits. Loading, a different apparent pitch, wheel separation, occlusion and lens assumptions can all shift the inferred camera. The marks describe an artist’s reading. They do not specify physical changes.

Bernoulli read the unaltered files independently. For R21 the opaque tip, rim, crown and foot were (3800, 1987), (348, 1924), (553, 1160) and (472, 1690) in native pixels. For L21 they were (89, 379), (1080, 354), (1016, 142) and (1043, 291). The picks agree to roughly 5 px in the larger original and 2 px in the smaller. Both the rounded crown and rim have endpoint uncertainty.

Use the [published envelope](../../../../References/Finish-19e/README.md#dimension-sources-checked-on-19-december-2026) and the recurring direction of error for a conservative shape trial. The photographed height difference is too sensitive to stance to prescribe the mesh. Preserve the approved nose gear, main tyres and forebody for this pass. Leave the aft insert in place. Reassess apparent stance with a matched, level, unloaded reference later.

## How much does the headrest hide?

The [wider field](review.html#wideL/day/pair) at the 144° turn adds peripheral view but the headrest still blocks most of the central rearward sightline. Changing the turn to [115° left](review.html#crossL/day/pair) or [right](review.html#crossR/day/pair) exposes much more of the horizon with the same 92° field. At [95°](review.html#glanceR/day/pair) only the nearer edge of the seat is prominent. Compare the [low-light pair](review.html#wideR/night/pair). Both headrest geometry and the deliberately strong turn matter. The actual seat, eye motion and roof shape are uncertain. Keep the proposed default eye and the front panel. Treat the aft view as unresolved.

## Capture note

The two first side renders used a world eye directly as the local position on an already parented camera. That repeated the vertical offset of 0.086 artwork units. The preliminary [record](../v06/day-runR.json) is retained for traceability and both images are excluded. The [corrected renders](../v06/day-runR@1.json) use the parent inverse, with the same 06 file at frame 1. The [viewer](pictures.json) checks rotation, eye in world coordinates, shift and span against the frozen registration. The new yaw and field checks use the stored eye. No model transforms, actions, glass or cockpit geometry were changed.
