# V80 and Phase 7 · Material worksheets

[Windows start](../../../../WINDOWS_START.md) · [Complete preview](../ASSEMBLY.md) · [Measured results](summary.json) · [Studio inventory](../../../flight/studio/HANDOFF.md)

**Start with the material assigned to each face.** Reading just the mesh slot or the active UV loses information on this aircraft. The sheets describe the original Blender dependencies for a future conversion copy. No texture was baked, extracted or converted in this test.

## Follow one part

1. Open [bindings.csv](bindings.csv) in UTF-8. Choose `Both` **and** the revision you are inspecting, either `V80` or `Assembled`. Search the object name. Keep the zero-based slot, object or data link and material together. Read the attributes and coordinate references before separating a part from its parent.
2. In [samplers.csv](samplers.csv), filter the same way and match object, slot and material. Each row identifies an image node, its output, the UV actually sampled, extension, interpolation and upstream operations. One material can need several maps. For example, the centre display rockers use `UV_H01_Trim` for surround artwork while their render UV is `UV_H01`.
3. Look up that image in [images.csv](images.csv). Match its exact name and packed PNG digest. Preserve its colour space, channel use and alpha interpretation for review. A blank path is compatible with a packed image. Never unpack to stored workstation paths. If extraction is authorised later, choose new project-local destinations on the conversion copy.
4. Record the source part, intended output, moving parent, material assignment and matching viewer capture together. Compare the result in shade and grazing light. Check alpha against a contrasting background and verify the real viewer channel conventions with the installed sample.

**Reading the rows.** `Both` means that **row** matched in both files. Other rows on the same material or object can differ. First state identifies the earliest sampled configuration that adds a part. The clean rows include the closed rear cover. For cap and spread substitute the open cover. Add the fabric for spread. Pair adds the two tanks to the clean state. The pose samples record unchanged dependency sets, without asserting that image content, transforms or brightness stay fixed.

## Findings to use on Windows

| Parked at frame 1, presentation excluded | V80 | Complete Phase 7 |
| --- | ---: | ---: |
| Visible evaluated surface objects | 695 | 695 |
| Face-used slots | 1,680 | 1,680 |
| Object-linked slots among those | 417 | 528 |
| Distinct face-used materials | 473 | 479 |
| Materials with image samplers | 90 | 90 |
| Face-used slots with images | 213 | 213 |
| Slots sampling at least one UV other than the render UV | 115 | 115 |
| Image slots sampling several maps | 32 | 32 |
| Materials with an explicit coordinate object | 65 | 128 |
| Packed images reached from face-used materials | 94 | 94 |

The reference object is `TJ • Root`. Moving origin-dependent shaders into a different coordinate space can change their appearance. Keep those coordinates available during any future bake. Three objects use hook modifiers in this sample, the two upper forks and the nose stroke. Check them through travel. Five display materials and `M_TJ_Lens` have animated node trees. Keep the dynamic surfaces separate from static paint.

- **Visibility and assignments.** The earlier [Studio count](../../../flight/studio/HANDOFF.md) of 456 describes distinct names in evaluated mesh data slots, including presentation. This audit follows faces and object overrides. The 111 extra object-linked slots here and the 113 objects with changed assignments in the assembly check measure different things. Each parked view has 82 unused slots. Preserve them until their other uses are reviewed.
- **UVs.** Of 101 visible surfaces with no UV, 96 are dedicated cockpit parts. The other five are the painted flush heads, two divider markings and two outer main lips. Review solid and procedural materials individually. The 272 slot/map combinations on image-bearing materials all have usable area somewhere. Of those, 108 also have very small or flat triangles, and 70 extend outside the unit square. These categories overlap. Examine masks, tiling and sampler extension before changing a UV. No missing named UV was detected in the sampled sets.
- **Paths.** The two complete saves contain the same 108 distinct PNG payloads, totalling 75,210,210 bytes. Image datablocks have 106 Blender-relative paths and two blanks. The embedded packed records have 67 absolute paths, 24 Blender-relative paths and 17 blanks. The worksheet deliberately stores path classes only.
- **Images.** The clean view uses 77 Non-Color and 17 sRGB images. Alpha outputs from 19 images are connected. The paired option adds six objects and the V9 tank finish and markings. The open cover adds V35 primer. Fabric adds three objects. Across all samples 97 of the 108 images are reached. Preserve the remaining 11, including alternate artwork. Absence from this sample does not establish safe deletion.
- **Numbers and surfaces.** Raw triangle UV area at or below `1e-14` is counted as low area. Re-evaluation of a parked wing bevel produced values near `1e-19` instead of exact zero. The cross-check allows absolute rounding of `1e-7` in UV bounds only. It requires identical sampled layer names, counts and flags. It does not detect every overlap, internal UV shift, bad seam or texel-density problem.

## Moving the packed files

A local check decompressed both Blender saves with Zstandard and read the embedded PNGs in memory, without looking up the original paths. It checked every PNG chunk checksum and matched each image’s byte count, SHA-256 and dimensions to [images.csv](images.csv). Pillow decoded all 108 images in each save, totalling 437,721,304 pixels per file. Every pair matched.

Blender 5.1.1 opened each copy alone in a new folder with spaces and non-Latin characters in the path. It reported zero unpacked local dependencies. The check read every RGBA value through Blender’s image API and compared the complete buffers, colour spaces and alpha settings. All 108 matched. Both checks ran on the Mac. Check the appearance and material assignments again in the Windows viewer.

## Fin-base exception

The sole missing geometry input in every inventory is `TJ_BrakeOverlap` on `SM_TJ_FinBase`, slot 0, 5,913 faces. Do not remove the authored attribute from the body, spine or either airbrake.

In a disposable V80 session the [fin test](../../../flight/visual/cockpit-07/fin_check.py) isolated that material. The four adjacent chute materials remained as black occluders. It compared the existing input with explicit zero and explicit one, reconnecting all three downstream links. Two opposing orthographic cameras sampled the mask and the colour, roughness and encoded normal entering the surface shader. Cycles wrote 24 linear 32-bit EXR passes at 1,200 × 408 with a fixed seed, one sample and no denoising. The explicit-one mask selected the target faces and transparent edges were excluded.

[Results](fin.json) match zero exactly at 112,217 port and 112,308 starboard pixels in all four passes. One changed each output on both sides. A zero constant is a supported **fin-base-only test candidate** if this missing input needs substitution on a future copy. Check the converted rendering again. The test covers the sampled views in Blender, with no claim about exporter fallbacks, rear occluded areas or runtime normals. The warning remains in the worksheet.

## Reproduce

Check the published tables from the project root using only Python 3. The Windows command is

```powershell
py -3 -B .\production\flight\visual\cockpit-07\map_report.py
```

This validates the pinned sources, worksheet and capture-script hashes, plus the recorded fin controls. The two local captures independently produced identical tables. They used Blender 5.1.1 on macOS, a byte-identical V80 scratch copy and the verified [complete study](../ASSEMBLY.md). To resample on the Mac, set up that copy and the [background function](../../../flight/visual/cockpit-07/README.md#independent-development). Choose new tags each time.

```sh
runCabinCheck maps MapReview
runCabinCheck fin_check FinReview
.venv/bin/python -B production/flight/visual/cockpit-07/map_report.py --raw MapReview
```

The raw inventories sample frames 1, 73, 289, 337 and 601 and three isolated optional configurations. They use the active view layer, evaluated surfaces, and reachable shader paths. They skip instance expansion. Frame 289 samples motion, 337 the retracted gear and 601 the raised brakes. Visibility of the pair, rear cover and fabric is set only in working memory. The fin run writes a separate local result under `.research/phase7/FinReview`. The [report builder](../../../flight/visual/cockpit-07/map_report.py) can populate an empty publication directory with `--raw MapReview --fin FinReview --write`. It refuses to replace the existing sheets.
