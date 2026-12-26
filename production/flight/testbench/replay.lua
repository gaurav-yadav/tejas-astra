-- Offline fixture adapter. No DCS calls. Input is a list of gear transitions
-- followed by the number of frames to emit, supplied by check.mjs.
local convert = dofile("production/flight/cockpit/instruments/readings.lua").convert
local legs = {"nose", "left", "right"}

local function flags(pose)
    assert(pose == "up" or pose == "down" or pose == "transit", "invalid pose")
    return {
        kind = "flags", valid = true, up = pose == "up",
        down = pose == "down", moving = pose == "transit"
    }
end

local count = assert(tonumber(io.read("*l")))
local changes = {}
for _ = 1, count do
    local line = assert(io.read("*l"))
    local at, nose, left, right = line:match("^(%d+) (%a+) (%a+) (%a+)$")
    changes[assert(tonumber(at))] = {nose = flags(nose), left = flags(left), right = flags(right)}
end
local frames = assert(tonumber(io.read("*l")))
local current
for frame = 1, frames do
    current = changes[frame] or current
    local sample, valid = convert({gear = current})
    for _, leg in ipairs(legs) do
        assert(valid.gear[leg], "missing " .. leg .. " at frame " .. frame)
    end
    print(frame, sample.gear.nose, sample.gear.left, sample.gear.right)
end

-- Independent display examples in metric units. These are hand-written
-- inputs for the browser presets, never values read back from the display.
local cases = {
    -- name, airspeed (m/s), vertical speed (m/s), nose, left, right
    {"level", 126.03888888889, 0, "up", "up", "up"},
    {"climb", 147.13111111111, 7.62, "up", "up", "up"},
    {"descent", 160.50666666667, -5.08, "up", "up", "up"},
    {"zero", 0, 0, "down", "down", "down"},
    {"lost"},
    {"restored", 137.87111111111, 2.54, "up", "up", "up"},
    {"partial", 86.42666666667, nil, "down", "transit", nil},
    {"approach", 74.59444444444, -3.556, "down", "down", "down"}
}
for _, row in ipairs(cases) do
    local input = {
        ias = {value = row[2], unit = "m/s", valid = row[2] ~= nil},
        verticalSpeed = {value = row[3], unit = "m/s", positive = "climb", valid = row[3] ~= nil},
        gear = {}
    }
    for index, leg in ipairs(legs) do
        local pose = row[index + 3]
        if pose then input.gear[leg] = flags(pose) end
    end
    local sample, valid = convert(input)
    local function show(value, available)
        assert(available == (value ~= nil), "inconsistent validity for " .. row[1])
        return value or "-"
    end
    print(row[1], show(sample.iasKt, valid.iasKt), show(sample.verticalSpeedFpm, valid.verticalSpeedFpm),
        show(sample.gear.nose, valid.gear.nose), show(sample.gear.left, valid.gear.left),
        show(sample.gear.right, valid.gear.right))
end
