# Tejas Mk1 · Paint and surface artwork

[Working aircraft](../../../Tejas-Mk1.blend) · [Material scripts](../../flight/visual/texture-t01/) · [DCS research](../../flight/SOURCES.md)

## H01 working aircraft

[Hardware](Hardware/) contains the authored masks for the control head, lightplate, display frames, centre test graphic, service panel and rear metal. Fourteen are packed alongside the 48 images inherited from r45. The remaining image belongs to the early display trial. Use the [material controls](../../flight/visual/hardware-h01/README.md#study-controls) for wear, light and display framing. The [source guide](../../flight/visual/hardware-h01/README.md#original-texture-sources) explains the channels. Keep these independent of exterior paint.

## T01 paint experiments

The following livery system belongs to the [separate T01 study](../../evidence/texture-t01/README.md). The artist can give the aircraft another identity by changing a palette and two small transparent sheets. The same mesh, UVs, cockpit graphics, lamp colours, finish masks and relief stay in use. **IAF grey LA-5097** is the working identity. **Slate LA-5086** is a deliberately conspicuous paint swap test. Both identities are fictional.

| Location | Purpose | What changes with a serial |
|---|---|---|
| [Textures/Common](Textures/Common/) | Independent upper paint variation, flank deposits, nozzle grain and technical stencils | Nothing |
| [Textures/IAF](Textures/IAF/) | Shared IAF roundels, flash, warnings and printed detail, including the fin and doors without numbers | Nothing |
| [Cockpit/Textures](Cockpit/Textures/) | Contact patterns for the keys, button wells and display rims | Nothing |
| [Finishes](Finishes/) | Wear strength by material group and opacity of the extra wing printing | Nothing |
| [Liveries/IAF-5097](Liveries/IAF-5097/) | Palette, fin registration on both UV islands and 97 on the two covers | Replace the registration and both digits together |
| [Liveries/Slate-5086](Liveries/Slate-5086/) | Second palette, LA-5086 and 86 | Reuses all three shared folders |

The T01 study packs the textures it uses for portability. The r45 parent retains its own 48 original maps. T01 preserves those bytes, including the superseded numbered sheets for provenance. It uses the split markings for the registration on the fin and doors. Other r45 sources, including the synthetic displays, remain in the master. A change to a source PNG takes effect when an artist rebuilds or swaps the paint. Opening an older packed copy reproduces its saved appearance.

### Choose what to change

| Artist's change | Edit | Keep |
|---|---|---|
| New number in the same colours | Copy a livery folder. Set `registration` and the matching last two `door_digits` in its JSON. Redraw its two transparent plates. | The ten swatches, common markings, all surface maps and finish recipe |
| Different grey with the same number | Copy a folder and change only its six-digit sRGB swatches. | Both transparent sheets, shared artwork and finish |
| Different amount of wear | Apply [Line service](Finishes/Line-service.json) to a full study with either livery. | All image files, serials and paint swatches |
| Update a warning shared by the fleet | Edit the relevant common IAF sheet and rebuild from the master. | Both serial sheets and all geometry |

The [build notes](../../flight/visual/texture-t01/README.md) include the exact commands. Keep the existing dimensions, transparency and both UV islands on each new plate. The palette has ten named colour families. The ten swatches describe input paint before lighting and wear. They do not represent measured IAF colours. The two included skins support uniform base paint within each family. A full multicolour design would need additional diffuse artwork.

**Order check.** The [saved service study](https://github.com/gaurav-yadav/tejas-astra/blob/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/production/evidence/texture-t01/line/Tejas-Mk1-texture-t01.blend) can receive Slate paint. The Slate trial can receive the service finish. Both routes produced the same 55 material records, ten additional packed maps and active palette. In the [two matched renders](../../evidence/texture-t01/order-check.json), 25 pixels in the upper quarter and 29 in profile differed by at most one 8-bit level in a channel. This checks these two combinations in Blender.

### What the channels mean

The diffuse art and registration sheets use sRGB with transparency. The finish masks contain **non-colour authoring data**. The channels below are independent instructions to the Blender materials.

| Source | Red | Green | Blue |
|---|---|---|---|
| Upper paint and flank returns | Value change about mid-grey | Local roughness | Warm film |
| Wing stencils | Port words | Starboard words | Boundary paint |
| Nozzle | Grain and petal value | Surface roughness variation | Oxide tint |
| Keys | Finger contact | Broken lip wear | Deposits at the seat |
| Bezels | Dust around buttons | Edge rub | Contact on button faces |

The red and green stencil channels keep the lettering readable on the shared wing UV. Coordinates, wear masks and swatches describe the artist model. No photograph, simulator skin or third-party mesh is inside these sources.

### Why these folders are separate

The [Gripen mod at be0739d](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/entry.lua#L48-L69) mounts the resources below separately.

| Gripen source at the pictured revision | What the repository shows |
|---|---|
| [Shapes/Aircrafts](https://github.com/whisky-actual/Community-JAS-39-C/tree/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Shapes/Aircrafts) | Aircraft EDM files and LOD definitions. The geometry is shared across paint schemes. |
| [Liveries](https://github.com/whisky-actual/Community-JAS-39-C/tree/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Liveries) | The tree contains 30 `description.lua` files under each of `JAS39Gripen`, `JAS39Gripen_AG` and `JAS39Gripen_BVR`. The 90 entries include repeated choices across identifiers. |
| [Textures](https://github.com/whisky-actual/Community-JAS-39-C/tree/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Textures) | Separate base, common, operator, fictional and tank archives, including `JAS39_Common.zip` and `JAS39_SwAF_1.zip`. |
| [Cockpit/Textures/JAS39_Cockpit](https://github.com/whisky-actual/Community-JAS-39-C/tree/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Cockpit/Textures/JAS39_Cockpit) | The cockpit has its own texture directory. The cockpit shape has its own mount as well. |

Compare the first three material slots in [base paint](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Liveries/JAS39Gripen/00_JAS-39C-Base%20Paint/description.lua#L6-L17), [Swedish forest](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Liveries/JAS39Gripen/02_JAS-39C-SwAF-131-Forest/description.lua#L6-L17) and [bare metal](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Liveries/JAS39Gripen/05_JAS-39C-SwAF-25-Bare%20Metal/description.lua#L6-L17). Forest switches two diffuse names and keeps all three normal and RoughMet names. Bare metal switches all three colour and RoughMet names while retaining the normals. The directory tree and material references establish the arrangement. No mod artwork was imported or unpacked.

For Tejas, keep shape and cockpit resources separate from exterior paint. Keep a single set of panel relief and ordinary paint response when only the colour changes. Give any future genuinely different coating its own response. Both included recipes use the IAF marking family and the same coating.

### Later DCS work

These folders are **authoring sources**. The JSON selects Blender paint. A future DCS build would need stable exported material names, flattened colour and tangent normals, and an actual RoughMet bake with red for occlusion, green for roughness and blue for metallic. [Heatblur’s F-4E guide](https://f4.manuals.heatblur.se/dcs/modding/liveries.html) documents those channels and the ModelViewer material check. Never bind the masks in the table directly as RoughMet. Validate DDS mipmaps, material bindings, glass and the cockpit independently on Windows before claiming simulator compatibility.
