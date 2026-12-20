# Tejas Mk1 · Paint and surface artwork

[Working aircraft](../../../Tejas-Mk1.blend) · [Material scripts](../../flight/visual/texture-t01/) · [DCS research](../../flight/SOURCES.md)

The artist can give the aircraft another identity by changing a palette and two small transparent sheets. The same mesh, UVs, cockpit, lamp colours, finish masks and relief stay in use. **IAF grey LA-5097** is the working identity. **Slate LA-5086** is a deliberately conspicuous paint swap test. Both identities are fictional.

| Location | Purpose | What changes with a serial |
|---|---|---|
| [Textures/Common](Textures/Common/) | Independent upper paint variation, flank deposits, nozzle grain and technical stencils | Nothing |
| [Textures/IAF](Textures/IAF/) | Shared IAF roundels, flash, warnings and printed detail, including the fin and doors without numbers | Nothing |
| [Cockpit/Textures](Cockpit/Textures/) | Contact patterns for the keys, button wells and display rims | Nothing |
| [Liveries/IAF-5097](Liveries/IAF-5097/) | Palette, fin registration on both UV islands and 97 on the two covers | Replace the registration and both digits together |
| [Liveries/Slate-5086](Liveries/Slate-5086/) | Second palette, LA-5086 and 86 | Reuses all three shared folders |

The T01 study packs its active sources for portability. The r45 master retains its own 48 original maps. T01 preserves those bytes, including the superseded numbered sheets for provenance, and routes only the new split artwork into the fin and door shaders. The assembly reads the source set in this folder. Other r45 sources, including the five synthetic display graphics, remain in the master.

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

The [Gripen mod at be0739d](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/entry.lua#L48-L69) mounts models, liveries, cockpit textures and common texture families separately. Its [livery tree](https://github.com/whisky-actual/Community-JAS-39-C/tree/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Liveries) has 30 descriptions for each of three aircraft identifiers. Each description refers to textures by name. Compare the first three material slots in [base paint](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Liveries/JAS39Gripen/00_JAS-39C-Base%20Paint/description.lua#L6-L17), [Swedish forest](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Liveries/JAS39Gripen/02_JAS-39C-SwAF-131-Forest/description.lua#L6-L17) and [bare metal](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Liveries/JAS39Gripen/05_JAS-39C-SwAF-25-Bare%20Metal/description.lua#L6-L17). Forest switches two diffuse names and keeps all three normal and RoughMet names. Bare metal also switches all three RoughMet names while retaining the normals. The tree and text files establish the arrangement. We did not import the mod or unpack its textures.

For Tejas, keep shape and cockpit resources separate from exterior paint. Keep a single set of panel relief and ordinary paint response when only the colour changes. Give any future genuinely different coating its own response. Both included recipes use the IAF marking family and the same coating.

### Later DCS work

These folders are **authoring sources**. The JSON selects Blender paint. A future DCS build would need stable exported material names, flattened colour and tangent normals, and an actual RoughMet bake with red for occlusion, green for roughness and blue for metallic. [Heatblur’s F-4E guide](https://f4.manuals.heatblur.se/dcs/modding/liveries.html) documents those channels and the ModelViewer material check. Never bind the masks in the table directly as RoughMet. Validate DDS mipmaps, material bindings, glass and the cockpit independently on Windows before claiming simulator compatibility.
