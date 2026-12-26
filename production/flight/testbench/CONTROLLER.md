# Mac controller setup

Use **Bindings** in the [local bench](README.md). This page controls one browser-visible controller at a time. Browser assignments and calibration stay in this tab. The bench does not write simulator profiles or change Mac device settings. The tests use simulated controller data. Real HOTAS hardware and DCS input delivery remain unverified.

## Map a control

1. Press a button on the controller, choose **Scan devices** and select the device. Scanning or changing devices clears the assignments. Use **Session profile** first to keep a copy.
2. Keep the bench in manual mode with the clock running. Move one control at a time. The monitor shows raw axes such as **A0** and currently pressed button numbers. Both start at zero. A button and an axis may share a number. Assigning the same physical input to two actions blocks activation.
3. Select an axis or button in its row. Choose **Unassigned** to remove it. Check **Flip** if an axis moves in the wrong direction. The number beside **Calibrate** shows raw input followed by the adjusted percentage.
4. Choose **Enable input**. Current axes take effect immediately. A button already held at activation must be released and pressed again to trigger a toggle. Use **Disable input** to edit the mapping.
5. In the cockpit select **Lua inputs**. Check the HUD and control readouts. Click outside input fields to use the keyboard shortcuts. The keyboard list on **Bindings** shows the available keys. Use the arrow keys for pitch and roll, **G** for gear, and **Page Up / Page Down** for throttle.

Loss of focus, pause, reset, controller disconnection or a changed device layout disables input. Spring-centred axes and held buttons release. Throttle normally stays at its last position. Reset also clears throttle. Re-enable the controller after focus returns, or rescan after disconnecting it.

## Adjust an axis

Expand **Calibrate** on the axis. Move it to both stops and enter its lowest and highest raw values in **Low** and **High**. For signed axes, release the control and enter the resting value in **Centre**. Low and high must lie between −1 and +1, with the centre strictly inside that range.

- **Pitch, roll, rudder and steering** have independent ranges on either side of the centre. A 5% dead zone suppresses small movements within 5% of each side's travel.
- **Throttle and wheel brakes** use the entire range from 0% to 100%. A 5% dead zone suppresses the first 5% of travel at idle, including when flipped.

The rest of the travel is rescaled so the endpoint remains reachable. The dead zone accepts 0–50%. **Reset axis** restores the default range, direction and zero dead zone while keeping the selected axis. **Clear** resets all assignments.

## Carry a setup between sessions

With input disabled, expand **Session profile**. Choose **Show profile** and copy the selected JSON with Command+C. Save it yourself if needed. In another session, scan the controller, paste the JSON into the field and choose **Apply profile**. Applying a profile replaces the mapping only after all checks pass. It does not activate the controller.

Profiles include assigned command IDs, physical input numbers, calibration, format version and controller axis/button counts. They contain no device name. A different device can expose the same counts in another order, so check the raw monitor and adjusted values before enabling.

## Run the standalone checks

From the project root run `node production/flight/testbench/test-controller.mjs`. This checks signed and idle response, reversal, dead zones, profile round trips and rejection, duplicate assignments, held buttons and missing inputs.
