# C13 · Side-console shapes

[Complete V84](../../../art/Tejas-Mk1/Tejas-Mk1-V84.blend) · [Compare](../../../evidence/cockpit-12/README.md) · [C12 assembly](../cockpit-12/README.md) · [Windows](../cockpit-12/WINDOWS.md)

C13 and C12 share **one aircraft save**. The names describe art tasks. The seat and both ledges from [V83](../../../evidence/cockpit-10/README.md) remain on the aircraft. All added side controls are fixed artwork.

## What we could see

The [vacant cockpit published in 2019](https://x.com/delhidefence/status/1088737396886302725) has a dark group immediately below the right stack, a wider plate toward the seat and a transverse change in finish. The [2016 Udayblr image](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) and the [indexed oblique view](../../../../References/Cockpit-18/README.md) help distinguish the upper angled face from the deck below. Their layouts and colours differ. The [IAF LIMA display footage](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) constrains the **front** right bezel. It does not settle the layout of the shelf below.

The shutter, exposure, viewing direction and individual aircraft are uncertain. The relative rise toward each outer display has better support than individual switch counts, rake, exact positioning or legible legends. All size values in the code are local model millimetres. No manufacturer dimensions or wiring assignments follow from them.

## Art decisions

- [Left return](return_l.py) moves the upper six existing keys into a small recessed cheek. A wide, steeper first trial covered a display fixing from some low inspection angles. The chosen trial uses 81% of the earlier key-group size and a 22° face in model coordinates. The two dials and the throttle end stay low. The group remains provisional.
- [Right forward face](lens.py) has a shaped skirt, a perimeter lip and fifteen dark optical windows in three columns. [Artwork](filters.py) supplies smoked inserts, a few amber glints and a separate surround for the lower posts. The count and pattern are visual interpretations. Nothing here reports a system state.
- [Right deck](bank.py) separates the lower control plates. [Aft tray](aft.py) carries three stems with different collar heights, a stepped lip, a dial and two keys. Its base meets the floor and the sidebox. The continuation toward the seat remains narrow.
- [Markings](markings.py) revises selected small swatches. C12 packs them with the [footwell finish](../cockpit-12/rubber.py) and protects the original light mask. The visible lettering on both sides is donor-independent placeholder artwork from this project. The front displays and their illumination remain on the approved material graphs.

These features are authored in Python as separate closed pieces within existing objects. The material, UV layer, origin and parent stay compatible with the V81 station names. An artist can change a group here and run the [reopen and inspection sequence](../cockpit-12/README.md) on another copy.
