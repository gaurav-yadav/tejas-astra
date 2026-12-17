# Animation preparation · P4-prep-r02

[P4-prep-r02 archive record](../../history/index.html#P4-prep-r02) · [Control membership and test data](controls.json) · [Source](../../prepare_poses.py)

The coordinator branched directly from P3-r12. Its SHA-256 was checked before and after. All work used Blender Python. The two saved scenes are neutral. No actions, keyframes, animation timing or export bindings have been assigned. The study images were made in memory after saving. They are illustrative pose tests and do not establish real travel.

## Control map

Search the Outliner for `CTRL_TJ_`. The parked scene has all 20 handles. The airborne scene shares six. Coordinate frames prefixed `FRAME_TJ_` orient the rear panel controls. The scene opens with overlays hidden. Select a handle in the Outliner and use its local transform fields. All handles rest at zero rotation. The custom review_axis field indicates the channel used for the isolation test.

| Visual group | Handles | What follows |
|---|---:|---|
| Canopy | 1 | Rear glazing, new arch and rails, rear frame and seal. Fixed windscreen, bow and sill stay with the body. |
| Wing edges and fin | 5 | Two rear panels per wing and the separated fin panel. Sloping local frames follow the visible mesh boundaries. |
| Supports and nose carrier | 4 | Left and right main supports, nose support and its nested carrier. |
| Wheels | 4 | Tyres, hubs, centres, rims and visible hub details. |
| Doors | 4 | Separate main and front doors with inset, rib and edge artwork. |
| Light groups | 2 | Paired housings, masks and glass follow the nose support. No lighting behaviour has been assigned. |

## Geometry and checks

Removed the overlapping wing backing under the four panel shells and closed the exposed edges. Split the fin at the existing visible rear boundary. Reopening the file confirmed manifold edges on both wings, their four panels and both fin pieces. All four parked tyre minima remained at ground level. Each handle underwent an isolated temporary rotation and reset. The test compared all descendant world transforms with the expected rigid transform and checked unrelated objects stayed put. These checks do not assess collisions.

- quarter · [r12](before_quarter.png) / [prepared](after_quarter.png)
- parked quarter · [r12](before_parked_quarter.png) / [prepared](after_parked_quarter.png)
- upper · [r12](before_upper.png) / [prepared](after_upper.png)
- back · [r12](before_back.png) / [prepared](after_back.png)
- cockpit · [r12](before_cockpit.png) / [prepared](after_cockpit.png)
- wheels · [r12](before_wheels.png) / [prepared](after_wheels.png)

## Visual studies and open work

- [Port canopy](study_port.png) · [starboard](study_glass.png) · [whole parked pose](study_parked.png). Compare [closed glazing](../../../References/AviationWall/AW_00-30.jpg) with [open LA-5022](../../../References/IAF_2024_LA5022_open.jpg). The two aircraft and perspectives differ. Check the front bow, sill and rear seal through intermediate poses before committing to a clip.
- [Wing edges](study_edges.png) · [fin](study_fin.png). Compare [banked view](../../../References/AviationWall/AW_02-52-5.jpg). The angled frames reduced separation in the first trial. Remaining dark seams need a close check during motion. The images do not establish coordinated movement.
- [Parked gear](after_wheels.png) · [early](../../../References/Franklin/PF_8.5.jpg) and [later](../../../References/Franklin/PF_12.5.jpg) airborne photographs. Gear-down and gear-hidden looks still use separate collections. Shallow recess proxies, closed skins, door alignment and intermediate clearance require a dedicated geometry pass before continuous motion. No sequence was inferred from the photographs.

Kant (Luna) reviewed the references. Pascal (Terra) checked coverage and inspected the revised pose studies. The reviewer found no obvious parked silhouette regression and flagged canopy overlap in projection, a lower fin seam and wing panel joins. Full travel, reverse and combined-pose checks remain open. P4 remains pending.
