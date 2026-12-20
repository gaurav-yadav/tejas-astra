# From the seat · visual 36

[Forward view with samples](review.html#forward/day/1280/centre/marks) · [Centre display at 1080p](review.html#panel/day/1920/centre) · [Dim upper menu](review.html#panel/dim/1920/menu) · [Source copy](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r36/Tejas-Mk1-visual-r36.blend) · [Motion record](../../flight/MAC_MOTION.md)

**Keep the provisional eye, display sizes and grip for the next art pass.** In the forward view the grip covers a small portion of the centre face below the gear indications. Changing the viewing angle brings the displays into frame. It cannot reveal the portion behind the grip. The two observations call for different decisions.

## How to inspect

Start at **Forward** and turn on Guides. Choose a screen in the picture or the list to see actual pixels in two separate renders. The large picture fits the browser. The two crops use one CSS pixel per source pixel, which can occupy several physical pixels on a high-density screen. A cropped panel can extend past an inspection window. The striped region beyond the source frame contains no picture. Press **G** to hide the outlines for a clean reading test.

| Glance | Tilt down | Horizontal field | Result on frame 373 |
| --- | ---: | ---: | --- |
| [Level](review.html#level/day/1280/left/marks) | 0° | 92° | Useful forward horizon and glass. The centre face falls below the image. Only the top of each outer main face remains. |
| [Forward](review.html#forward/day/1280/centre/marks) | 17° | 92° | Large values and all three gear indications are visible. Upper marks are small, especially on the 720p frame. |
| [Look down](review.html#look/day/1280/centre) | 30° | 92° | Shows the grip, lower ledges and both console edges together. The heading and gear graphics still clear the grip in this sample. |
| [Zoom ahead](review.html#zoom/day/1920/menu) | 17° | 61° | The menu occupies more pixels. All of the lower centre face and some of the side faces leave the frame. |
| [Panel scan](review.html#panel/day/1920/menu) | 30° | 61° | The main faces and upper panel share one image. This is the easiest of these five framings for checking small type. The view omits most outside context. |

## What is visible

- In the wide 720p forward frame, I can distinguish **265**, **288**, **355°**, **+1000** and the three **UP** cues. The small scale numbers, units, secondary controls and upper-right text are much harder to read. These are synthetic examples for the visual study. They do not describe the photographed aircraft.
- The lower centre display spans about **125 × 117 pixels** in the 720p forward picture and **188 × 176 pixels** at 1080p, using projected rectangular bounds. The same plate covers about **313 × 268 pixels** in the 1080p panel scan. The separate upper menu at 1080p grows from about **131 × 120** in the forward glance to **231 × 207** in the panel scan. The four menu entries become easier to distinguish. None of these are physical dimensions.
- Straight ahead, 155 of 961 sampled points on each outer main face are in frame and the centre has none. With the 17° wide glance all 961 samples reach each outer face. On the centre face, 928 reach the artwork, 20 first touch the grip cap and 13 the grip crown. The orange dots show this last group of 33. The 30° views show the same obstruction. These counts describe the chosen grid. They give no readability score.
- The grip becomes more obtrusive from a [lower eye in the earlier study](../mac-visual-r35/review.html#low/change). A user with head tracking, a different aspect ratio or a different seated offset could get different results. Keep the [Windows comparison](../../flight/WINDOWS.md) open.

## Independent review

Banach inspected all 20 original images and native crops of the menu, upper right and centre. Forward provides the best balance of outside context and main readings in these samples. The dim 1080p panel scan shows all four menu entries. Small upper captions remain hard at 720p. The recommendation is to retain the provisional eye, grip and display sizes. Check a lower eye and a longer gear legend before treating this neutral pose as representative.

[Offline viewer checks](viewer-check.json) cover all 20 images at five viewport widths, 50 face selections and the keyboard and direct links. The image review and the browser checks answer different questions.

## Method and limits

All photographs of the original aircraft remain local. This page uses original Blender renders only. The [source study](../mac-visual-r36/study.json) supplies the synthetic card sequence, daylight stage and a single provisional seated eye in parent-art coordinates. These values do not specify a real seat position or a DCS configuration. The flight indicators use [offline data](../../flight/cockpit/CONNECTIONS.md). The apparent horizon is a background for the framing study.

[Capture code](../../flight/cockpit/eye36/sight.py) fixes the frame and position, invokes the existing camera model and renders both sizes in day and subdued studio light. The dim light scales the review stage by 0.205. The display emissions are held fixed. Neither lighting setup calibrates a real cockpit. [Field sampling](../../flight/cockpit/eye36/field.py) casts from the shared eye to a 31 × 31 grid on each main face. It accounts for points that fall off the image before counting obstructions. The upper panels and strips have outline guides only. Motion, exposure, DCS projection, live brightness, VR and actual cockpit controls remain untested here.

[Captured views](captures.json) · [Surface samples](field.json) · [Packaging checks](../../flight/cockpit/eye36/build.py) · [Aircraft verification](../mac-visual-r36/reopen.json)
