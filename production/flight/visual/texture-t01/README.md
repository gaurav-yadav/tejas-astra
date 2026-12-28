# T01 · Archived Blender finish study on r45

[Service grey · 13 renders](../../../evidence/texture-t01/README.md) · [Paint sources and swap results](../../../art/Tejas-Mk1/README.md) · [Windows handoff](../../WINDOWS.md)

**Keep the V80 root file on main intact.** T01 was a separate Mac study in Blender 5.1.1. Both the build and verification steps check the SHA-256 of the r45 root. The study provides no runtime evidence for `finish` or `livery`. [P6 remains open](../../../PROGRESS.md).

## Files in Git history

The full current tree on main includes the T01 artwork, gallery and checks. The sparse Windows checkout omits `production/art/Tejas-Mk1/` and `production/evidence/texture-t01/`. Both depth-one clone options omit the older commit. V80 is the only Blender file on main.

[Commit `ab28925e`](https://github.com/gaurav-yadav/tejas-astra/tree/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9) holds all three historical files. In a clone with history, each file has the Git address `ab28925e:<path>`. The hash links give the full SHA-256 records.

| Version | Path at `ab28925e` | SHA-256 prefix |
| --- | --- | --- |
| r45 parent | [Tejas-Mk1.blend](https://github.com/gaurav-yadav/tejas-astra/blob/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/Tejas-Mk1.blend) | [`4ecc6ab7d798943d`](../../../evidence/mac-visual-r45/study.json) |
| T01 Full | [production/evidence/texture-t01/Tejas-Mk1-texture-t01.blend](https://github.com/gaurav-yadav/tejas-astra/blob/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/production/evidence/texture-t01/Tejas-Mk1-texture-t01.blend) | [`bf4fc7407c17f532`](../../../evidence/texture-t01/study.json) |
| T01 Service | [production/evidence/texture-t01/line/Tejas-Mk1-texture-t01.blend](https://github.com/gaurav-yadav/tejas-astra/blob/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/production/evidence/texture-t01/line/Tejas-Mk1-texture-t01.blend) | [`8afabfd21a13e502`](../../../evidence/texture-t01/line/study.json) |

The [standalone Service check](../../../evidence/texture-t01/line/portable.json) decoded all 58 packed images with the blend alone in its folder. The [reopen record](../../../evidence/texture-t01/line/reopen.json) identifies 48 inherited images and 10 additions. A paint swap or finish change requires the matching `study.json` beside the input file.

## How the Mac trials worked

These background Blender scripts use an isolated r45 project root. Each scratch trial gets a fresh `<tag>` under `.research/texture-t01/`, using one lowercase letter and one or two digits.

| Input | Script and arguments | Result |
| --- | --- | --- |
| r45 root | [study.py](study.py) `build <tag> 1 full IAF-5097` | Full grey trial with 55 material records |
| Full before Line service | [treatment.py](treatment.py) `apply Line-service <tag>` | Service copy with `Wings satin` at 0.54 on Delta and EdgePanels, boundary opacity at 0.65 and lettering at 0.83 |
| Grey Full or Service | [swap.py](swap.py) `Slate-5086 <tag>` | Separate copy with the Slate palette and LA-5086 plates |

On reopening a scratch copy, `study.py verify <tag>` checks the saved file, source hashes, inherited scene data, packed images and material links. For Service, `treatment.py check Line-service` also checks the [profile](../../../art/Tejas-Mk1/Finishes/Line-service.json). The [rebuild](../../../evidence/texture-t01/line/rebuild.json) matched the listed records even though saving again produced different binary hashes.

A swap needs a different livery folder named with letters, digits or hyphens. [livery.py](livery.py) requires a fresh r45 build for changes to shared markings. The tracked plates preserve the lettering drawn with [identity.py](identity.py) and the original Mac fonts. The checks verify manifest values and image bytes. Confirm the painted numbers visually on both sides of the fin and both doors.

## Limits of the comparisons

- The [Full round trip](../../../evidence/texture-t01/livery-roundtrip.json) returned from Slate to grey. The [material summaries](../../../evidence/texture-t01/livery-bindings.json) matched the starting set. Across seven views, the largest return difference was one level per colour channel.
- The [order check](../../../evidence/texture-t01/order-check.json) applied Line service and Slate in both orders. All 55 material records and 10 added images matched. Differences affected 25 pixels in `blade` and 29 in `runR`, by at most one level per channel.
