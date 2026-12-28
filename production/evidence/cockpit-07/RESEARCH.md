# Phase 7 · Sources and decisions

[Phone review](README.md) · [Phase 6 visual study](../cockpit-06/RESEARCH.md)

## Knobs, hardware and panel finish

- The [DELOPT panel photograph](https://www.delopt.co.in/wp-content/uploads/2022/10/up-front-control-panel.jpg) shows a low row of two dark short controls, one prominent red index, two dark knobs and a round insert. The [Frontlines cockpit view](https://www.youtube.com/watch?v=aneh4XkzOgY&t=208s) supports the red element in an installation. The metal under the controls is difficult to resolve. The synthetic menu and indicator states remain artwork.
- The [Korry knob range](https://www.korryelectronics.com/Products/Knobs) separates the appearance of the indicator from the outer grip. The [OEP knob catalogue](https://oep.com/Products/ControlKnobs/controlknobs2.aspx) shows fluted mouldings, subtle top textures and indicator lines. Both are comparisons for materials. Neither identifies a Tejas part.
- [Blender's Principled shader documentation](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html) distinguishes base reflection from the upper coat. Use an edge mask and local surface roughness for handling. Keep the existing camera, printing, illumination and relief underneath. Avoid a metallic chip on moulded plastic. Check dark recesses beside turned surfaces under direct, diffuse and oblique light.

## Outside the cockpit

The [Studio inventory](../../flight/studio/HANDOFF.md) measured 1,069,023 evaluated triangles in the V80 review frame. The H01 display frames and control head accounted for 512,280. A distant exterior experiment can test a lower cost without changing the pilot view. The count alone cannot predict frame rate.

The [handoff requirements](../../flight/WINDOWS.md) and [registry](../../COMPONENT_REGISTRY.json) still call for a simulator, viewer, reload and LOD evidence. Testing recorded motion on Mac only checks the existing visual sequence. The actual simulator and a new capture remain separate checks.
