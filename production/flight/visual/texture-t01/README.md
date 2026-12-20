# T01 · Material studies on r45

[Art sources and livery layout](../../../art/Tejas-Mk1/README.md) · [Production state](../../../PROGRESS.md) · [Working aircraft](../../../../Tejas-Mk1.blend)

Use background Blender 5.1.1 in a separate checkout of the [archived study](https://github.com/gaurav-yadav/tejas-astra/tree/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9). The scripts require its r45 root as input. The working root on main is now H01. They check its hash and refuse to overwrite a trial. Examples below use a fresh local tag and write to the ignored project scratch folder. Use another letter and number for subsequent trials.

```sh
B="/Applications/Blender.app/Contents/MacOS/Blender"
Q="production/flight/visual/texture-t01"
T=".research/texture-t01"
mkdir -p "$T/tmp"
export TMPDIR="$PWD/$T/tmp" PYTHONDONTWRITEBYTECODE=1
tejas_review() {
    local source="$1" script="$2"
    shift 2
    "$B" --background --factory-startup --disable-autoexec --offline-mode "$source" --python-exit-code 2 --python "$Q/$script" -- "$@"
}
A="$T/x1/Tejas-Mk1-texture-t01.blend"
tejas_review Tejas-Mk1.blend study.py build x1 1 full IAF-5097
tejas_review "$A" study.py verify x1
tejas_review "$A" swap.py Slate-5086 x2
tejas_review "$T/x2/Tejas-Mk1-texture-t01.blend" study.py verify x2
```

The `build` arguments are a new tag, finish strength from above zero to one, `sample` or `full`, and the livery folder name. Use `final` only for a fresh evidence folder. The `verify` step checks the reopened file against the original object, topology, UV, slot, action, light, camera and packed data records. The paint swap operates directly on the reopened study and keeps the original save intact. The only variable images in these two schemes are Tail and Covers. Use the node group **TJ • Livery • paint** to inspect the shared colour swatches.

### Choose a finish separately from the identity

The [Line service profile](../../../art/Tejas-Mk1/Finishes/Line-service.json) adjusts two wing material inputs and the opacity of the boundary and lettering. The other layers keep their values from the full study. All values are artist controls. No image is replaced when applying this profile. Use a freshly built full study as `A` or the [saved full trial](https://github.com/gaurav-yadav/tejas-astra/blob/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/production/evidence/texture-t01/Tejas-Mk1-texture-t01.blend).

```sh
tejas_review "$A" treatment.py apply Line-service x3
C="$T/x3/Tejas-Mk1-texture-t01.blend"
tejas_review "$C" treatment.py check Line-service
tejas_review "$C" study.py verify x3
tejas_review "$C" swap.py Slate-5086 x4
tejas_review "$T/x4/Tejas-Mk1-texture-t01.blend" treatment.py check Line-service
tejas_review "$T/x4/Tejas-Mk1-texture-t01.blend" study.py verify x4
```

You can also start from the [saved service proposal](https://github.com/gaurav-yadav/tejas-astra/blob/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/production/evidence/texture-t01/line/Tejas-Mk1-texture-t01.blend) as `C` and run just the last three commands. Keep its adjacent `study.json` with the file. This is a Blender paint change. The livery JSON stays in the artwork tree.

### Compare from saved files

Run one lighting family per process. Here the camera, frame, samples and lighting are repeated at the same width on the two files. The temporary review cameras and lights are discarded on process exit.

```sh
tejas_review Tejas-Mk1.blend photograph.py original 1920 16 wing wingL rake metal
tejas_review "$A" photograph.py variant 1920 16 wing wingL rake metal
tejas_review "$A" photograph.py variant 1920 18 bank runR runL aft
tejas_review "$A" photograph.py variant 1920 19 parked paired brake closed nose nozzle
tejas_review "$A" photograph.py variant 1920 20 touch touchSun panel forward rim sun landing
```

For new art, `draw.py` evaluates the numerical field recipes in `fields.py` on the original master. Run it via `tejas_review Tejas-Mk1.blend draw.py`. For registration plates use `.venv/bin/python -B "$Q/identity.py"` on the original Mac with its existing fonts. Both write proposed sources beneath `.research/texture-t01/drawing/`. Review new sources before publishing them in the art folders. Other platforms can consume the committed PNGs directly. Archived frames and source photos stay outside the aircraft.
