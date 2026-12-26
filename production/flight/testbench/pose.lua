-- Normalized TEST DATA for the panel. Endpoints follow the archived art timeline.
-- Interpolation is illustrative and reversible. No DCS arguments or geometry writes.
local convert = dofile("production/flight/cockpit/instruments/readings.lua").convert
local M = {}
local function progress(f, start, finish)
    return math.max(0, math.min(1, (f - start) / (finish - start)))
end
local function pulse(f, start, high, low, finish)
    return math.min(progress(f, start, high), 1 - progress(f, low, finish))
end
local function flags(position)
    return {
        kind = "flags", valid = true, down = position == 0, up = position == 1,
        moving = position > 0 and position < 1
    }
end
local function advance(current, target, limit, forward, backward)
    if target == 1 then return math.min(limit, current + forward) end
    return math.max(0, current - backward)
end

function M.new()
    local gear, canopy, airbrake = 0, 0, 0
    local preview = {}
    function preview.tick(request)
        -- Integer ticks preserve endpoints on reversal. 96 brake units allow 24 up and 32 down steps.
        gear = advance(gear, request.gear, 96, 1, 1)
        canopy = advance(canopy, request.canopy, 48, 1, 1)
        airbrake = advance(airbrake, request.airbrake, 96, 4, 3)
    end
    function preview.read()
        local frame = 241 + gear
        local nose = progress(frame, 264, 316)
        local main = progress(frame, 250, 314)
        local sample = convert({gear = {nose = flags(nose), left = flags(main), right = flags(main)}})
        return {
            gearTravel = gear / 96, canopyTravel = canopy / 48, airbrakeTravel = airbrake / 96,
            nose = sample.gear.nose, left = sample.gear.left, right = sample.gear.right,
            noseTravel = nose, mainTravel = main,
            frontDoor = 1 - progress(frame, 315, 334),
            frontLeaf = pulse(frame, 248, 272, 315, 337),
            mainLeaf = pulse(frame, 258, 273, 282, 312)
        }
    end
    return preview
end
return M
