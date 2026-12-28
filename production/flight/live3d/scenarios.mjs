// Repeatable art-review inputs. Preserve the Lua snapshots unmodified.
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { openChannel } from "../testbench/channel.mjs";
import { runtime } from "../testbench/serve.mjs";

export async function scenarios(lua = runtime().name) {
  assert.ok(["lua", "luajit"].includes(lua), "Expected lua or luajit");
  const session = openChannel(lua);
  try {
    const catalog = await session.catalog();
    await session.catalog(true); // Include the same panel readback as the cockpit.
    const commands = new Map(catalog.map(row => [row.name, row]));
    assert.equal(commands.size, catalog.length, "Duplicate command name");
    function step(ticks, ...names) {
      const tokens = ["step", ticks];
      for (const name of names) {
        const command = commands.get(name);
        assert.ok(command, "Unknown command " + name);
        tokens.push(command.id + ":1");
        if (command.mode === "toggle" || command.mode === "press") tokens.push(command.id + ":0");
      }
      return session.read(tokens.join(" "));
    }
    const poses = [];
    function save(name, state) {
      poses.push({name, state});
      return state;
    }

    const neutral = save("neutral", await session.read("reset"));
    for (const name of ["pitchUp", "pitchDown", "rollLeft", "rollRight",
                        "yawLeft", "yawRight", "steerLeft", "steerRight"]) {
      save(name, await step(1, name));
      assert.deepEqual(await session.read("release"), neutral, name + " release");
    }
    save("light", await step(1, "light"));
    assert.deepEqual(await step(1, "light"), neutral, "Light off");
    save("combined", await step(48, "pitchUp", "rollRight", "yawRight", "canopy", "airbrake"));
    await session.read("release");
    assert.deepEqual(await step(48, "canopy", "airbrake"), neutral, "Combined return");

    // Quarter intervals from the review clock. The air brakes take longer
    // to close. Each reversal uses the same device without resetting it.
    for (const [name, forward, back] of [["gear",24,24], ["canopy",12,12], ["airbrake",6,8]]) {
      save(name + "0", await session.read("reset"));
      for (let i = 1; i <= 4; i++) {
        const state = i === 1 ? await step(forward, name) : await step(forward);
        save(name + i * 25, state);
      }
      for (let i = 3; i >= 0; i--) {
        const state = i === 3 ? await step(back, name) : await step(back);
        if (name === "gear") save("gearReverse" + i * 25, state);
        assert.equal(state[name + "Travel"], i / 4, name + " reverse");
        if (!i) assert.deepEqual(state, neutral, name + " return");
      }
    }

    const trim = save("trimUp", await step(50, "trimUp"));
    assert.deepEqual(await session.read("release"), trim, "Trim must stay set");
    assert.equal((await step(100, "trimDown")).trim, -1, "Negative trim endpoint");
    await session.read("release");
    assert.deepEqual(await step(1, "trimReset"), neutral, "Trim centre");
    save("wheelBrake", await step(1, "wheelBrake"));
    assert.deepEqual(await session.read("release"), neutral, "Brake release");
    const throttle = save("throttle", await step(1, "throttle"));
    assert.deepEqual(await session.read("release"), throttle, "Throttle must stay set");
    assert.deepEqual(save("reset", await session.read("reset")), neutral, "Final reset");
    return {poses};
  } finally {
    session.close();
  }
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url)
  console.log(JSON.stringify(await scenarios(process.argv[2])));
