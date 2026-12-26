-- Exercise both callback paths with the exact same command rows and test inputs.
local host = dofile("production/flight/testbench/host.lua")
local device, other = host.open(), host.open()
local path = host.root .. "/Cockpit/Scripts/"
local defs = dofile(path .. "panel_commands.lua")
local panel = dofile(path .. "panel_state.lua").new(defs)
local ids = {}
for _, group in ipairs({device.defs.buttons, device.defs.axes, defs}) do
    for _, row in ipairs(group) do
        assert(not ids[row[1]], "duplicate command ID")
        ids[row[1]] = true
    end
end

local function compare()
    local expected = panel.read(device.values)
    for name, value in pairs(expected) do
        assert(device.panel[name] == value, "shared cockpit readback " .. name)
    end
    for name in pairs(device.panel) do assert(expected[name] ~= nil, "unknown output " .. name) end
end

local function apply(id, value)
    device.command(id, value)
    panel.command(id, value)
    panel.tick()
    device.tick()
    compare()
end
compare()
for _, row in ipairs(defs) do
    for _, bad in ipairs({false, {}, 0/0, 2, -2, math.huge, "1"}) do
        assert(not panel.command(row[1], bad))
        apply(row[1], bad)
    end
    for _, value in ipairs({1, 1, 0, -1, -.5, 0, .5, 1, 0}) do apply(row[1], value) end
end
for _, row in ipairs(device.defs.axes) do
    for i = -10, 10 do apply(row[1], i / 10) end
end
assert(other.panel.brightness == .9 and other.panel.iasKt == 120)
assert(other.panel.panelPower == 1 and other.panel.lampTest == 0)
device.reset()
for name, value in pairs(other.panel) do assert(device.panel[name] == value, name) end
print("Private panel channel, invalid input, callback equality, isolation and reset passed")
