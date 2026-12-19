-- From the project root:
--   luajit production/flight/cockpit/instruments/test-readings.lua
-- All fixtures are synthetic, using the arithmetic and signs in the research packet.

local readings = dofile("production/flight/cockpit/instruments/readings.lua")
local fields = {
    "iasKt", "verticalSpeedFpm", "pitchDeg", "bankDeg", "altFt",
    "headingDeg", "rpmPct", "fuelKg"
}
local legs = {"nose", "left", "right"}

local function near(actual, expected, tolerance)
    assert(type(actual) == "number", "missing number; expected " .. expected)
    assert(math.abs(actual - expected) <= (tolerance or 1e-7),
        tostring(actual) .. " != " .. tostring(expected))
end

local function unavailable(sample, valid, name)
    assert(sample[name] == nil, name .. " should be unavailable")
    assert(valid[name] == false, name .. " should be invalid")
end

local function gearState(sample, valid, leg, expected)
    assert(sample.gear[leg] == expected, leg .. " gear pose")
    assert(valid.gear[leg] == (expected ~= nil), leg .. " gear validity")
end

local function fixture()
    return {
        ias = {value = 100, unit = "m/s", valid = true},
        verticalSpeed = {value = 5.08, unit = "m/s", positive = "climb", valid = true},
        pitch = {value = math.pi / 6, unit = "rad", positive = "nose-up", valid = true},
        bank = {value = -math.pi / 6, unit = "rad", positive = "right-wing-down", valid = true},
        altitude = {value = 1000, unit = "m", reference = "barometric", valid = true},
        heading = {value = -math.pi / 2, unit = "rad", positive = "counterclockwise",
            reference = "magnetic", valid = true},
        rpm = {value = 0.55, unit = "fraction", valid = true},
        fuel = {value = 1000, unit = "kg", scope = "total", valid = true},
        gear = {
            nose = {kind = "pose", value = "down", valid = true},
            left = {kind = "pose", value = "transit", valid = true},
            right = {kind = "pose", value = "up", valid = true}
        }
    }
end

-- Known metric-to-display vectors from FLIGHT_INSTRUMENT_SOURCES.md.
do
    local sample, valid = readings.convert(fixture())
    near(sample.iasKt, 194.384449244, 1e-6)
    near(sample.verticalSpeedFpm, 1000)
    near(sample.pitchDeg, 30)
    near(sample.bankDeg, -30)
    near(sample.altFt, 3280.839895, 1e-6)
    near(sample.headingDeg, 90)
    near(sample.rpmPct, 55)
    near(sample.fuelKg, 1000)
    for _, field in ipairs(fields) do assert(valid[field] == true, field) end
    gearState(sample, valid, "nose", "down")
    gearState(sample, valid, "left", "transit")
    gearState(sample, valid, "right", "up")
end

-- Display-unit inputs match samples.js directly, including valid zero.
do
    local raw = {
        ias = {value = 245, unit = "kt", valid = true},
        verticalSpeed = {value = 0, unit = "ft/min", positive = "climb", valid = true},
        pitch = {value = 0, unit = "deg", positive = "nose-up", valid = true},
        bank = {value = 0, unit = "deg", positive = "right-wing-down", valid = true},
        altitude = {value = 3200, unit = "ft", reference = "barometric", valid = true},
        heading = {value = 348, unit = "deg", positive = "clockwise",
            reference = "magnetic", valid = true},
        rpm = {value = 85, unit = "percent", valid = true},
        fuel = {value = 1636, unit = "kg", scope = "total", valid = true},
        gear = {
            nose = {kind = "pose", value = "up", valid = true},
            left = {kind = "pose", value = "up", valid = true},
            right = {kind = "pose", value = "up", valid = true}
        }
    }
    local sample, valid = readings.convert(raw)
    local expected = {245, 0, 0, 0, 3200, 348, 85, 1636}
    for i, name in ipairs(fields) do
        near(sample[name], expected[i])
        assert(valid[name] == true)
    end
    for _, leg in ipairs(legs) do gearState(sample, valid, leg, "up") end

    for key, record in pairs(raw) do
        if key ~= "gear" then record.value = 0 end
    end
    raw.verticalSpeed.positive = "descent"
    raw.pitch.positive = "nose-down"
    raw.bank.positive = "left-wing-down"
    raw.heading.positive = "counterclockwise"
    sample, valid = readings.convert(raw)
    for _, name in ipairs(fields) do
        assert(sample[name] == 0 and valid[name] == true, name .. " valid zero")
        assert(1 / sample[name] == math.huge, name .. " canonical positive zero")
    end
end

-- Direction is declared independently of units. A finite signed barometric
-- altitude can be negative. No donor RPM or fuel limits are imposed.
do
    local raw = fixture()
    raw.verticalSpeed.positive = "descent"
    raw.pitch.positive = "nose-down"
    raw.bank.positive = "left-wing-down"
    raw.altitude.value = -100
    raw.heading.value = math.pi / 2
    raw.heading.positive = "clockwise"
    raw.rpm = {value = 55, unit = "percent", valid = true}
    raw.fuel = {value = 100, unit = "lb", scope = "total", valid = true}
    local sample = readings.convert(raw)
    near(sample.verticalSpeedFpm, -1000)
    near(sample.pitchDeg, -30)
    near(sample.bankDeg, 30)
    near(sample.altFt, -328.0839895)
    near(sample.headingDeg, 90)
    near(sample.rpmPct, 55)
    near(sample.fuelKg, 45.359237)

    raw.verticalSpeed.value = -5.08
    raw.verticalSpeed.positive = "climb"
    raw.rpm = {value = 1.03, unit = "fraction", valid = true}
    sample = readings.convert(raw)
    near(sample.verticalSpeedFpm, -1000)
    near(sample.rpmPct, 103)

    raw.rpm = {value = 0.55, unit = "percent", valid = true}
    raw.pitch.value = math.pi / 2
    raw.bank.value = -math.pi
    sample = readings.convert(raw)
    near(sample.rpmPct, 0.55)
    near(sample.pitchDeg, -90)
    near(sample.bankDeg, 180)
end

-- Signed and unwrapped angular input, both directions through north.
do
    local raw = fixture()
    for _, vector in ipairs({
        {-math.pi / 2, "rad", "clockwise", 270},
        {-math.pi / 2, "rad", "counterclockwise", 90},
        {math.pi / 2, "rad", "clockwise", 90},
        {math.pi / 2, "rad", "counterclockwise", 270},
        {2 * math.pi, "rad", "clockwise", 0},
        {-2 * math.pi, "rad", "clockwise", 0},
        {-1, "deg", "clockwise", 359},
        {359, "deg", "clockwise", 359},
        {359.6, "deg", "clockwise", 359.6},
        {360, "deg", "clockwise", 0},
        {-360, "deg", "clockwise", 0},
        {361, "deg", "clockwise", 1},
        {-721, "deg", "clockwise", 359},
        {-1, "deg", "counterclockwise", 1},
        {361, "deg", "counterclockwise", 359}
    }) do
        raw.heading.value = vector[1]
        raw.heading.unit = vector[2]
        raw.heading.positive = vector[3]
        local sample, valid = readings.convert(raw)
        assert(valid.headingDeg == true)
        assert(sample.headingDeg >= 0 and sample.headingDeg < 360)
        near(sample.headingDeg, vector[4])
    end
end

-- Individual invalids: missing records, missing declarations, malformed
-- values, overflow, negative masses/speed and noncanonical attitude angles.
do
    local raw = fixture()
    raw.ias.value = -1
    raw.verticalSpeed.positive = nil
    raw.pitch.value = math.pi
    raw.bank.value = 2 * math.pi
    raw.altitude.reference = "radar"
    raw.heading.reference = "grid"
    raw.rpm.unit = nil
    raw.fuel.value = -1
    local sample, valid = readings.convert(raw)
    for _, name in ipairs(fields) do unavailable(sample, valid, name) end

    raw = fixture()
    raw.ias.unit = "unknown"
    raw.verticalSpeed.value = 0 / 0
    raw.pitch.value = math.huge
    raw.bank.value = "30"
    raw.altitude.value = -math.huge
    raw.heading.positive = "unknown"
    raw.rpm.value = 1e308 -- multiplication by 100 overflows
    raw.fuel.scope = "internal"
    sample, valid = readings.convert(raw)
    for _, name in ipairs(fields) do unavailable(sample, valid, name) end

    raw = fixture()
    raw.ias = {value = 0, unit = "kt"}  -- validity omitted
    raw.verticalSpeed.valid = 1       -- only explicit true is accepted
    raw.pitch.valid = false
    raw.bank = false
    raw.altitude = nil
    raw.heading = {value = 0, unit = "deg", valid = true, reference = "magnetic"}
    raw.rpm = {value = 0, unit = "unknown", valid = true}
    raw.fuel = {value = 0, unit = "kg", valid = true} -- total scope omitted
    sample, valid = readings.convert(raw)
    for _, name in ipairs(fields) do unavailable(sample, valid, name) end

    raw = fixture()
    raw.rpm.value = -0.1
    raw.verticalSpeed.value = false
    raw.heading.value = nil
    sample, valid = readings.convert(raw)
    unavailable(sample, valid, "rpmPct")
    unavailable(sample, valid, "verticalSpeedFpm")
    unavailable(sample, valid, "headingDeg")
    assert(valid.iasKt == true and valid.fuelKg == true)
end

-- Independent gear-leg states. Both flags false need explicit movement.
-- Numeric flags are deliberately invalid until converted to known booleans.
do
    local raw = fixture()
    raw.gear = {
        nose = {kind = "flags", up = false, down = true, valid = true},
        left = {kind = "flags", up = false, down = false, moving = true, valid = true},
        right = {kind = "flags", up = true, down = false, moving = false, valid = true}
    }
    local sample, valid = readings.convert(raw)
    gearState(sample, valid, "nose", "down")
    gearState(sample, valid, "left", "transit")
    gearState(sample, valid, "right", "up")

    raw.gear.nose = {kind = "flags", up = true, down = true, valid = true}
    raw.gear.left.moving = false
    raw.gear.right = {kind = "flags", up = 1, down = 0, valid = true}
    sample, valid = readings.convert(raw)
    for _, leg in ipairs(legs) do gearState(sample, valid, leg, nil) end

    raw.gear.nose = {kind = "flags", up = true, down = false, moving = true, valid = true}
    raw.gear.left = {kind = "pose", value = "locked", valid = true}
    raw.gear.right = {kind = "flags", up = false, valid = true}
    sample, valid = readings.convert(raw)
    for _, leg in ipairs(legs) do gearState(sample, valid, leg, nil) end

    raw.gear.nose = {kind = "pose", value = "down", valid = false}
    raw.gear.left = {kind = "flags", up = false, down = false, valid = true}
    raw.gear.right = {kind = "pose", value = "up", valid = true}
    sample, valid = readings.convert(raw)
    gearState(sample, valid, "nose", nil)
    gearState(sample, valid, "left", nil)
    gearState(sample, valid, "right", "up")
end

-- Partial loss, complete loss and recovery with independent validity.
do
    local raw = fixture()
    local original, originalValid = readings.convert(raw)
    raw.verticalSpeed.valid = false
    raw.fuel = nil
    raw.gear.right = nil
    local sample, valid = readings.convert(raw)
    unavailable(sample, valid, "verticalSpeedFpm")
    unavailable(sample, valid, "fuelKg")
    gearState(sample, valid, "right", nil)
    gearState(sample, valid, "nose", "down")
    gearState(sample, valid, "left", "transit")
    near(sample.iasKt, original.iasKt)
    assert(valid.iasKt == true)

    for _, lost in ipairs({{}, false, "unavailable"}) do
        sample, valid = readings.convert(lost)
        for _, name in ipairs(fields) do unavailable(sample, valid, name) end
        for _, leg in ipairs(legs) do gearState(sample, valid, leg, nil) end
    end
    sample, valid = readings.convert(nil)
    for _, name in ipairs(fields) do unavailable(sample, valid, name) end
    for _, leg in ipairs(legs) do gearState(sample, valid, leg, nil) end

    sample, valid = readings.convert(fixture())
    for _, name in ipairs(fields) do
        near(sample[name], original[name])
        assert(valid[name] == true and originalValid[name] == true)
    end
    for _, leg in ipairs(legs) do gearState(sample, valid, leg, original.gear[leg]) end
    assert(original.gear.right == "up", "earlier sample unchanged")
    sample.gear.nose = "up"
    local fresh = readings.convert(fixture())
    assert(fresh.gear.nose == "down", "caller mutation does not leak to later samples")
end

print("Synthetic reading conversion and validity checks passed")
