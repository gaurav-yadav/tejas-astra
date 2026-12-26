# Tejas Mk1 · DCS input study

[Open the Mac test bench](../testbench/README.md) · [First flight](../FIRST_FLIGHT.md) · [Windows checks](../WINDOWS.md)

The [Tejas-Mk1](Tejas-Mk1/) directory contains nine Lua source files for one provisional module identity. The local tests load the draft entry point, two input profiles and one cockpit device. Keep this directory in the project. DCS registration, delivery of events and live instrument values remain untested. There is no aircraft database definition, player seat, flight provider, cockpit model or exported exterior here.

## Trace a command

1. [entry.lua](Tejas-Mk1/entry.lua) proposes the identity `Tejas-Mk1` and a profile root at `Input`. It ends registration without advertising a flyable aircraft. The [A-4E-C example](https://github.com/Community-A-4E/community-a4e-c/blob/master/A-4E-C/entry.lua) illustrates the role of an input profile. No third-party assets or flight code are included.
2. [command_defs.lua](Tejas-Mk1/Cockpit/Scripts/command_defs.lua) owns the private device ID, button and axis IDs, key names and labels. The generated [keyboard](Tejas-Mk1/Input/Tejas-Mk1/keyboard/default.lua) and [joystick](Tejas-Mk1/Input/Tejas-Mk1/joystick/default.lua) profiles are self-contained. They declare press and release separately. Hardware assignments are empty. See the community [binding examples](https://forum.dcs.world/topic/210134-convenient-controls-additions-rotaries-and-toggles/) for the general convention. These candidate command numbers carry no EDM argument meaning.
3. [device_init.lua](Tejas-Mk1/Cockpit/Scripts/device_init.lua) proposes a single Lua device. [controls.lua](Tejas-Mk1/Cockpit/Scripts/controls.lua) receives callbacks and publishes eleven private `TJ_TEST_` parameters. [state.lua](Tejas-Mk1/Cockpit/Scripts/state.lua) keeps input requests separate from the test bench's visual progress. The [community device guide](https://modding.caffeinesimulations.com/Aircraft/Lua/Devices/avLuaDevice/) describes this style of callback.
4. For **G**, the proposed key sends 3001 to device 1. A rising edge toggles the gear request and a release permits a later press. The host mock invokes `SetCommand` directly. The next update publishes `TJ_TEST_GEAR` as 0 for down requested or 1 for up requested. The [pose preview](../testbench/pose.lua) drives three separate leg indicators. Neither the command nor the indicators imply lock or contact.

## Shared panel callback

[panel_commands.lua](Tejas-Mk1/Cockpit/Scripts/panel_commands.lua) lists provisional study controls. [panel_state.lua](Tejas-Mk1/Cockpit/Scripts/panel_state.lua) owns power, lighting and the synthetic instrument sweeps. The same device callback publishes these as private `TJ_PANEL_` parameters. They stay independent of the existing `TJ_TEST_` input values. The browser opts into the panel catalog. Requests without this option retain the earlier input-only interface. The panel IDs have no confirmed DCS routing or physical model arguments.

Run `lua production/flight/testbench/panel.lua` from the project root to compare a direct instance of the shared state with the isolated host callbacks. The additional [panel tests](../testbench/test-panel.mjs) check known sample values and compare two independent channels. See the [bench](../testbench/README.md) for the combined runner.

## Panel selections

The private panel catalog includes 15 bezel commands in display order. IDs 9111–9115 address the left display, 9121–9125 the centre and 9131–9135 the right. The last digit selects Flight, Heading, Engine, Status or Route. IDs 9201–9205 select a point on the fictional schematic. Commands 9211 and 9212 move backwards and forwards in the list. Selections are one-based. Held buttons need a release before the next activation.

The module owns the three page numbers and shared point. The browser can send a group of page selections while the review clock is paused. Pointer, keyboard and direct test events all use the module callback. Bounds are local H01 screen rectangles only. No `clickabledata.lua` registration, model connector or argument has been validated in DCS.

## Display-only transitions

The preview accepts a cold-panel action (9301), a start or restart (9302) and a shutdown (9303). The shared state reports the current display stage and its tick. The initial stage is ready. Stage 0 is cold, 1 tests the displays, 2 allows normal use and 3 is closing. This state belongs to the artwork test alone. It is independent of aircraft power, engine and flight behaviour.

## Editing and testing

Change the definitions first. Regenerate the two profile files only when intended, then run all checks from the project root.

```sh
lua production/flight/testbench/profiles.lua --write
node production/flight/testbench/check.mjs
```

The checker never regenerates them. It checks exact contents and path spelling, profile cardinality and command uniqueness. When adding a command, extend [the independent expectations](../testbench/test-module.lua) and the relevant UI test. A changed profile alone should fail the check.

## What to verify on the target host

Follow the [separate Windows control case](../FIRST_FLIGHT.md#1-establish-a-control-case) first. On a permitted test package, record which build loads the entry point, recognises the profile and key names, instantiates the device, and delivers one press and release per action. Compare a button, held key and axis with the mock. Check whether direct device commands need additional registration, clickable definitions or explicit listeners. No command listener or live data source is presumed here. Test the device environment, path globals, callback delivery, parameter visibility, signs, axis ranges, reload and fresh launch individually. Leave unobserved items open.
