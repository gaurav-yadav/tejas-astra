# Tejas Mk1 · Aircraft and finish sources

**Use [Tejas-Mk1-V94.blend](Tejas-Mk1-V94.blend).** The complete aircraft carries the V93 cockpit and six moving leading-edge slats. All 118 images are packed. Select **V94 • Left wing** or **V94 • Right wing** and scrub frames 349–445. [Review V94](../../evidence/wing-94/README.md) · [Verify a copy](../../flight/visual/wing-94/README.md) · [Windows transfer](../../flight/visual/wing-94/WINDOWS.md)

## Earlier aircraft

[Tejas-Mk1-V93.blend](Tejas-Mk1-V93.blend) is the parent. It includes the paired sill ends, cockpit controls, upholstery, canopy and the V80 exterior. All 118 images are packed. [Review V93](../../evidence/cockpit-31/README.md) · [Verify a copy](../../flight/visual/cockpit-31/README.md) · [Windows transfer](../../flight/visual/cockpit-31/WINDOWS.md)

[Tejas-Mk1-V92.blend](Tejas-Mk1-V92.blend) is the complete aircraft with a bent left upright, exposed display keys and nine softer switch highlights. [V92 review](../../evidence/cockpit-29/README.md) · [Check a copy](../../flight/visual/cockpit-29/README.md) · [Windows materials](../../flight/visual/cockpit-29/WINDOWS.md)

[Tejas-Mk1-V91.blend](Tejas-Mk1-V91.blend) is the complete aircraft with a lower right bolster crown and folded outer pedal shoulders. [V91 review](../../evidence/cockpit-27/README.md) · [Check a copy](../../flight/visual/cockpit-27/README.md) · [Windows materials](../../flight/visual/cockpit-27/WINDOWS.md)

[Tejas-Mk1-V90.blend](Tejas-Mk1-V90.blend) is the complete aircraft with a curved fitting and a stepped channel on the right canopy lining. [V90 review](../../evidence/cockpit-25/README.md) · [Check a copy](../../flight/visual/cockpit-25/README.md) · [Windows materials](../../flight/visual/cockpit-25/WINDOWS.md)

[Tejas-Mk1-V89.blend](Tejas-Mk1-V89.blend) is the complete aircraft with paired floor joints, a folded tray lip and recessed right switch plates. [V89 review](../../evidence/cockpit-23/README.md) · [Check a copy](../../flight/visual/cockpit-23/README.md) · [Windows materials](../../flight/visual/cockpit-23/WINDOWS.md)

[Tejas-Mk1-V88.blend](Tejas-Mk1-V88.blend) is the complete aircraft with a revised lap strap, cushion, pedal treads and centre boot. [V88 review](../../evidence/cockpit-21/README.md) · [Check a copy](../../flight/visual/cockpit-21/README.md) · [Windows materials](../../flight/visual/cockpit-21/WINDOWS.md)

[Tejas-Mk1-V87.blend](Tejas-Mk1-V87.blend) is the complete aircraft with folded liners below the sills and stepped display corners. [V87 review](../../evidence/cockpit-19/README.md) · [Check a copy](../../flight/visual/cockpit-19/README.md) · [Windows materials](../../flight/visual/cockpit-19/WINDOWS.md)

[Tejas-Mk1-V86.blend](Tejas-Mk1-V86.blend) is the complete aircraft with revised seat edges, ledges and switch visibility. [V86 review](../../evidence/cockpit-17/README.md) · [Check a copy](../../flight/visual/cockpit-17/README.md) · [Windows materials](../../flight/visual/cockpit-17/WINDOWS.md)

[Tejas-Mk1-V85.blend](Tejas-Mk1-V85.blend) is a [held comparison](../../evidence/cockpit-14/README.md). The [pilot-only inspection](../../evidence/cockpit-16/README.md) documents the same revision in isolation.

[Tejas-Mk1-V84.blend](Tejas-Mk1-V84.blend) carries the revised pilot station and the complete exterior. [Review V84](../../evidence/cockpit-12/README.md), [check a copy](../../flight/visual/cockpit-12/README.md) or [prepare the Windows transfer](../../flight/visual/cockpit-12/WINDOWS.md).

[Tejas-Mk1-V83.blend](Tejas-Mk1-V83.blend) adds the upper harness, head pad and fixed ledge returns. [Compare the V83 seat](../../evidence/cockpit-10/README.md).

[Tejas-Mk1-V82.blend](Tejas-Mk1-V82.blend) combines the complete aircraft with the revised centre grip, seat and webbing. [Compare the changes](../../evidence/cockpit-09/README.md), [verify a new copy](../../flight/visual/cockpit-09/README.md) or [prepare Windows materials](../../flight/visual/cockpit-09/WINDOWS.md).

[Tejas-Mk1-V81.blend](Tejas-Mk1-V81.blend) is the complete V81 art file. [Compare the controls](../../evidence/cockpit-08/README.md), [verify a new copy](../../flight/visual/cockpit-08/README.md) or [prepare Windows materials](../../flight/visual/cockpit-08/WINDOWS.md). Its packed images already include the selected finish. Keep the sources below for earlier paint studies.

## T01 paint and finish sources

[Service grey · 13 renders](../../evidence/texture-t01/README.md) · [Archived Blender files and checks](../../flight/visual/texture-t01/README.md) · [Production status](../../PROGRESS.md)

T01 tested two fictional identities on a copy of Mac visual r45. The gallery shows **IAF grey LA-5097** with the Service finish. **Slate LA-5086** tested a change of colour and numbers. The [H01 source artwork](../../flight/visual/hardware-h01/README.md#original-texture-sources) belongs to a separate study. The T01 checks covered the r45 study only. Compatibility with V80 and DCS remains unverified.

## Why these folders are separate

Each livery pairs ten six-digit sRGB swatches in `livery.json` with two transparent number sheets. Both schemes use the shared markings in `Textures/IAF`. Its [fin](Textures/IAF/Tail.png) and [door](Textures/IAF/Covers.png) sheets omit the numbers.

| Livery manifest | Fin registration · `Tail.png` | Main doors · `Covers.png` |
| --- | --- | --- |
| [IAF grey](Liveries/IAF-5097/livery.json) | [LA-5097](Liveries/IAF-5097/Tail.png) | [97](Liveries/IAF-5097/Covers.png) |
| [Slate](Liveries/Slate-5086/livery.json) | [LA-5086](Liveries/Slate-5086/Tail.png) | [86](Liveries/Slate-5086/Covers.png) |

- **Colour only.** Change `swatches_srgb` in a copy of the livery folder. Keep both number sheets. The swatches describe the artist’s base paint before wear and lighting.
- **Number only.** Keep the palette. Set `registration` to `LA-` plus four digits and `door_digits` to the last two as a string. Update both number sheets to match, preserving transparency and both UV islands. The fin uses `UV_Fin` at 2048 × 2048 pixels and the doors use `UV_Covers` at 1536 × 768.
- **Finish only.** The [Line service profile](Finishes/Line-service.json) softens the wing finish, the red boundary and the NO STEP lettering. It leaves the palette and images intact.

## What a swap changes

The [paint checks](../../evidence/texture-t01/paint-check.json) used the same saved Service grey LA-5097 for three swaps. All three retained the finish and 12 shared source files. Grey LA-5086 and Slate LA-5097 were temporary combinations. The expanded comparison viewer is incomplete and stays local.

| Test | Changed image contents | Changed material summaries (262 checked) |
| --- | --- | --- |
| Grey LA-5086 · numbers only | Tail and Covers | 3 · fin paint, rudder and door digits |
| Slate LA-5097 · colour only | None | 17 |
| Slate LA-5086 · colour and numbers | Tail and Covers | The same 17, including the three numbered materials |

The [slot inventory](../../evidence/texture-t01/paint-slots.json) maps `door` to the door paint and numbered panels, and `cuff` to the two cuffs and six bands. These assignments alone cannot show which faces are visible from a given camera.

## What the channels mean

The [Blender materials](../../flight/visual/texture-t01/finish.py) read the following masks as `Non-Color` data. The shared markings and number sheets use sRGB. Keep these authoring masks separate from any future RoughMet bake.

| Mask | Red | Green | Blue |
| --- | --- | --- | --- |
| [Upper paint](Textures/Common/upper-paint.png) and [flanks](Textures/Common/flank-returns.png) | Light and dark variation | Local roughness | Warm film |
| [Wing stencils](Textures/Common/wing-stencils.png) | Port lettering | Starboard lettering | Red boundary |
| [Nozzle](Textures/Common/nozzle.png) | Petal grain and tone | Roughness | Oxide tint |
| [Keys](Cockpit/Textures/keys.png) | Fingertip polish | Lip wear | Deposits around the key |
| [Bezels](Cockpit/Textures/bezels.png) | Dust around buttons | Edge wear | Button contact |
