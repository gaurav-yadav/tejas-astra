local host = dofile("production/flight/testbench/host.lua")
local a, b = host.open(), host.open()
local initial = {gear=0, canopy=0, airbrake=0, light=0, pitch=0, roll=0,
    yaw=0, throttle=0, brake=0, trim=0, steer=0}
local function expect(device, changes)
    for key, value in pairs(initial) do
        local want = changes[key] or value
        assert(device.values[key] == want, key .. " expected " .. want .. ", got " .. tostring(device.values[key]))
    end
    for key in pairs(device.values) do assert(initial[key], "unknown parameter " .. key) end
end
expect(a, {})
local defs, keyboard, joystick = a.defs, a.keyboard, a.joystick
assert(#defs.buttons == 18 and #defs.axes == 6 and #keyboard.axisCommands == 0)
assert(#keyboard.keyCommands == #defs.buttons and #joystick.keyCommands == #defs.buttons)
assert(#joystick.axisCommands == #defs.axes)
local ids, keys, names = {}, {}, {}
local function register(row)
    local id, name = row[1], row[2]
    assert(id % 1 == 0 and id > 3000 and not ids[id] and not names[name], "duplicate/invalid " .. name)
    ids[id], names[name] = true, id
end
local function event(input, pressed)
    local id = pressed and input.down or input.up
    a.command(id, pressed and input.value_down or input.value_up)
    a.tick()
end
local held = {
    brake = {brake = 1}, pitchUp = {pitch = 1}, pitchDown = {pitch = -1},
    rollLeft = {roll = -1}, rollRight = {roll = 1}, yawLeft = {yaw = -1}, yawRight = {yaw = 1},
    steerLeft = {steer = -1}, steerRight = {steer = 1},
    throttleUp = {throttle = .02}, throttleDown = {throttle = 0},
    trimUp = {trim = .02}, trimDown = {trim = -.02}, trimReset = {}
}
for i, row in ipairs(defs.buttons) do
    register(row)
    local id, name, label, key, mode = row[1], row[2], row[3], row[4], row[5]
    assert(not keys[key], "duplicate key " .. key)
    keys[key] = true
    local kb, joy = keyboard.keyCommands[i], joystick.keyCommands[i]
    assert(kb.combos[1].key == key and #kb.combos == 1 and not joy.combos)
    for _, input in ipairs({kb, joy}) do
        assert(input.cockpit_device_id == defs.device and input.name == label)
        assert(input.down == id and input.up == id and input.value_down == 1 and input.value_up == 0)
        a.reset()
        event(input, true)
        if mode == "toggle" then
            expect(a, {[name] = 1})
            event(input, true)
            event(input, false)
            expect(a, {[name] = 1})
            event(input, true)
            expect(a, {})
        else
            expect(a, assert(held[name]))
            event(input, false)
            expect(a, (name:match("^trim") or name:match("^throttle")) and held[name] or {})
        end
        expect(b, {})
    end
end
for i, row in ipairs(defs.axes) do
    register(row)
    local axis = joystick.axisCommands[i]
    assert(axis.action == row[1] and axis.cockpit_device_id == defs.device and axis.name == row[3])
    local name = row[2] == "wheelBrake" and "brake" or row[2]
    a.reset()
    for _, value in ipairs({-1, -.5, 0, .5, 1}) do
        a.command(axis.action, value)
        a.tick()
        expect(a, {[name] = (name == "brake" or name == "throttle") and (1 + value) / 2 or value})
    end
end
a.reset()
a.command(names.pitch, .25)
a.command(names.pitchUp, 1)
a.tick()
expect(a, {pitch=1})
a.command(names.pitchDown, 1)
a.tick()
expect(a, {})
a.command(names.pitchUp, 0)
a.command(names.pitchDown, 0)
a.tick()
expect(a, {pitch=.25})
a.reset()
for _, v in ipairs({1.2, -2, 0/0, math.huge, false, "1", {}}) do
    a.command(names.gear, v)
    a.command(names.roll, v)
    a.tick()
    expect(a, {})
end
a.command(9999, 1)
a.command(names.gear, .5)
a.tick()
expect(a, {})
for _, direction in ipairs({"Up", "Down"}) do
    a.command(names["trim" .. direction], 1)
    a.command(names["throttle" .. direction], 1)
    for _ = 1, 150 do a.tick() end
    a.command(names["trim" .. direction], 0)
    a.command(names["throttle" .. direction], 0)
    expect(a, direction == "Up" and {trim=1, throttle=1} or {trim=-1})
end
a.command(names.trimReset, 1)
a.tick()
expect(a, {})
a.command(names.brake, 1)
a.command(names.canopy, 1)
a.tick()
expect(a, {brake=1, canopy=1})
a.reset()
a.tick()
expect(a, {})
expect(b, {})
expect(host.open(), {})
print("Registration, 18 keys, 18 bindable joystick buttons, 6 axes, two isolated devices and restart")
