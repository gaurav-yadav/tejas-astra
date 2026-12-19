-- Standalone Lua 5.1 study of fictional game-display readings.
-- See ../FLIGHT_INSTRUMENT_SOURCES.md for the source conventions and open questions.
--
-- convert(raw) -> sample, valid
-- Each input is a record {value = ..., unit = "...", valid = true}.
-- The caller establishes validity (including freshness) and units per sample.
-- Signed fields additionally require the positive-direction choice listed below.
-- Altitude, heading and fuel require an explicit reference/scope.
-- Output keys match samples.js. Lua nil represents an unavailable value.
-- valid always contains a boolean for every numeric field and each gear leg.
-- Each call makes a fresh result, including unknown fields after a lost sample.
--
-- Input            unit choices       positive direction / other qualifiers
-- ias              "m/s", "kt"
-- verticalSpeed    "m/s", "ft/min"    "climb", "descent"
-- pitch            "rad", "deg"      "nose-up", "nose-down"
-- bank             "rad", "deg"      "right-wing-down", "left-wing-down"
-- altitude         "m", "ft"         reference = "barometric"
-- heading          "rad", "deg"      "clockwise", "counterclockwise"
--                                    reference = "magnetic"
-- rpm              "fraction", "percent" (1 fraction = 100 percent)
-- fuel             "kg", "lb"        scope = "total"
-- gear.nose / left / right:
--   {valid = true, kind = "pose", value = "up" | "down" | "transit"}
--   {valid = true, kind = "flags", up = boolean, down = boolean,
--    moving = boolean or nil}
-- Flags are already interpreted as asserted pose endpoints by the caller.
-- moving means corroborated leg travel. Unknown or contradictory input clears
-- only that leg. States describe visual positions, with no lock semantics.

local readings = {}

local speedUnits = {["m/s"] = 3600 / 1852, kt = 1}
local verticalUnits = {["m/s"] = 60 / 0.3048, ["ft/min"] = 1}
local angleUnits = {rad = 180 / math.pi, deg = 1}
local altitudeUnits = {m = 1 / 0.3048, ft = 1}
local rpmUnits = {fraction = 100, percent = 1}
local fuelUnits = {kg = 1, lb = 0.45359237}

local numericFields = {
    "iasKt", "verticalSpeedFpm", "pitchDeg", "bankDeg", "altFt",
    "headingDeg", "rpmPct", "fuelKg"
}
local legs = {"nose", "left", "right"}

local function finite(value)
    return type(value) == "number"
        and value == value
        and value > -math.huge
        and value < math.huge
end

local function numberValue(field, units)
    if type(field) ~= "table" or field.valid ~= true
        or not finite(field.value) or type(field.unit) ~= "string" then
        return nil
    end
    local factor = units[field.unit]
    if factor == nil then return nil end
    local value = field.value * factor
    if not finite(value) then return nil end
    -- Canonicalise signed numeric zero for display.
    if value == 0 then return 0 end
    return value
end

local function signedValue(field, units, positive, negative)
    local value = numberValue(field, units)
    if value == nil then return nil end
    if field.positive == positive then return value end
    if field.positive == negative then
        if value == 0 then return 0 end
        return -value
    end
    return nil
end

local function inRange(value, minimum, maximum)
    if value ~= nil and value >= minimum and value <= maximum then
        return value
    end
    return nil
end

-- The visual heading is clockwise from magnetic north, in [0, 360).
-- Keep fractional degrees for drawing and wrap separately after any rounding.
local function wrapHeading(value)
    if value == nil then return nil end
    local wrapped = math.fmod(value, 360)
    if wrapped < 0 then wrapped = wrapped + 360 end
    if wrapped == 0 or wrapped >= 360 then return 0 end
    return wrapped
end

local function legPose(field)
    if type(field) ~= "table" or field.valid ~= true then return nil end

    if field.kind == "pose" then
        local value = field.value
        if value == "up" or value == "down" or value == "transit" then
            return value
        end
    elseif field.kind == "flags" then
        if type(field.up) ~= "boolean" or type(field.down) ~= "boolean"
            or (field.moving ~= nil and type(field.moving) ~= "boolean") then
            return nil
        end
        if field.up and field.down then return nil end
        if field.up or field.down then
            if field.moving == true then return nil end
            return field.up and "up" or "down"
        end
        if field.moving == true then return "transit" end
    end
    return nil
end

function readings.convert(raw)
    if type(raw) ~= "table" then raw = {} end

    -- Negative IAS, RPM and fuel mass are invalid. There is no assumed
    -- maximum RPM or fuel capacity. Fractional RPM may exceed 1 if the
    -- declared source uses an above-reference reading.
    local sample = {
        iasKt = inRange(numberValue(raw.ias, speedUnits), 0, math.huge),
        verticalSpeedFpm = signedValue(raw.verticalSpeed, verticalUnits, "climb", "descent"),
        pitchDeg = inRange(signedValue(raw.pitch, angleUnits, "nose-up", "nose-down"), -90, 90),
        bankDeg = inRange(signedValue(raw.bank, angleUnits,
            "right-wing-down", "left-wing-down"), -180, 180),
        rpmPct = inRange(numberValue(raw.rpm, rpmUnits), 0, math.huge),
        gear = {}
    }

    -- Pitch is signed relative to the horizon in [-90, 90]. Bank is a
    -- signed angle in [-180, 180]. Other attitude representations remain
    -- unavailable until explicitly interpreted by the caller.
    if type(raw.altitude) == "table" and raw.altitude.reference == "barometric" then
        sample.altFt = numberValue(raw.altitude, altitudeUnits)
    end
    if type(raw.heading) == "table" and raw.heading.reference == "magnetic" then
        sample.headingDeg = wrapHeading(
            signedValue(raw.heading, angleUnits, "clockwise", "counterclockwise"))
    end
    if type(raw.fuel) == "table" and raw.fuel.scope == "total" then
        sample.fuelKg = inRange(numberValue(raw.fuel, fuelUnits), 0, math.huge)
    end

    local valid = {gear = {}}
    for _, name in ipairs(numericFields) do
        valid[name] = sample[name] ~= nil
    end

    local gear = type(raw.gear) == "table" and raw.gear or {}
    for _, leg in ipairs(legs) do
        sample.gear[leg] = legPose(gear[leg])
        valid.gear[leg] = sample.gear[leg] ~= nil
    end

    return sample, valid
end

return readings
