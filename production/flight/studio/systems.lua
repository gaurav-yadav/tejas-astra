-- Fictional, local game-display exercise. Timings, percentages and colours
-- are artwork conventions. No real procedures, measurements or host writes.
local P = {cold = 0, ready = 1, starting = 2, idle = 3, run = 4, stopping = 5}
local M = {phase = P}
local startTime, stopTime, testTime = 3, 2, 1
local idleMark, lowMark = 55, 15
local epsilon = 1e-9

local function flag(value)
    return value and 1 or 0
end

local function finite(n)
    return type(n) == "number" and n >= 0 and n < math.huge
end

local function remaining(time, dt)
    return time - dt > epsilon and time - dt or 0
end

function M.new(preset)
    local system = {}
    local phase, battery, manualTest, testLeft, phaseLeft, stopMark, rpm, fuel
    -- Pacing is a viewer preference. The check is a separate visual cue.
    local review, checkState, ramp = true, 0, false

    function system.reset(mode)
        if mode == nil then mode = "cold" end
        if mode ~= "cold" and mode ~= "running" and mode ~= "parked" then return false end
        battery = mode ~= "cold"
        checkState = battery and 1 or 0
        ramp = mode ~= "running"
        phase, rpm = battery and P.idle or P.cold, battery and idleMark or 0
        manualTest, testLeft, phaseLeft, stopMark, fuel = false, 0, 0, 0, 100
        return true
    end

    local function stopped()
        phase, phaseLeft, rpm = battery and P.ready or P.cold, 0, 0
    end

    local function stop()
        checkState, ramp = 0, true
        if phase == P.stopping then return end
        if rpm == 0 then stopped()
        else phase, phaseLeft, stopMark = P.stopping, stopTime, rpm end
    end

    local function power(on)
        if battery == on then return end
        battery, manualTest, testLeft = on, false, on and testTime or 0
        if not on then stop()
        elseif phase == P.cold then phase = P.ready end
    end

    -- Battery and lampTest take a level. The other commands act on press.
    -- Rejected input never changes the state. Repeated presses cannot extend
    -- a countdown already in progress.
    function system.command(name, value)
        if name == "progress" then
            if not review or phase ~= P.starting or not finite(value) or value > 1 then return false end
            rpm = idleMark * value
            if value == 1 then phase, checkState = P.idle, 1 end
            return true
        end
        if value ~= 0 and value ~= 1 then return false end
        if name == "review" then
            if phase == P.starting then return false end
            review = value == 1
        elseif name == "check" then
            if value ~= 1 or checkState < 1 or checkState >= 3 then return false end
            checkState = checkState + 1
        elseif name == "battery" then
            power(value == 1)
        elseif name == "lampTest" then
            if value == 1 and not battery then return false end
            manualTest = value == 1
        elseif name == "starter" then
            if value == 1 then
                if phase ~= P.ready or fuel == 0 then return false end
                phase, phaseLeft = P.starting, review and 0 or startTime
            end
        elseif name == "shutdown" then
            if value == 1 then stop() end
        elseif name == "powerDown" then
            if value == 1 then power(false) end
        else
            return false
        end
        return true
    end

    -- Consume each segment separately. A single long step can finish the
    -- start animation, exhaust the test bar and finish its closing fade.
    function system.step(dt, throttle)
        if not finite(dt) or not finite(throttle) or throttle > 1 then return false end
        if dt == 0 then return true end
        testLeft = remaining(testLeft, dt)
        if phase == P.starting then
            if review then return true end
            local elapsed = math.min(dt, phaseLeft)
            phaseLeft, dt = remaining(phaseLeft, elapsed), remaining(dt, elapsed)
            rpm = idleMark * (1 - phaseLeft / startTime)
            if phaseLeft == 0 then phase, checkState = P.idle, 1 end
        end
        if phase == P.idle or phase == P.run then
            phase = throttle == 0 and P.idle or P.run
            local target = idleMark + (100 - idleMark) * throttle
            local rate = 0.1 + 0.4 * throttle
            local elapsed = math.min(dt, fuel / rate)
            local sweep = (100 - idleMark) * elapsed
            rpm = math.max(rpm - sweep, math.min(target, rpm + sweep))
            fuel = remaining(fuel, elapsed * rate)
            dt = remaining(dt, elapsed)
            if fuel == 0 then stop() end
        end
        if phase == P.stopping then
            phaseLeft = remaining(phaseLeft, dt)
            rpm = stopMark * phaseLeft / stopTime
            if phaseLeft == 0 then stopped() end
        end
        return true
    end

    function system.read()
        local running = phase == P.idle or phase == P.run
        local testing = testLeft > 0 or manualTest
        local low = fuel <= lowMark + epsilon
        local caution = battery and (not running or low)
        return {
            review = flag(review), checkState = checkState, ramp = flag(ramp),
            progress = running and 1 or (phase == P.starting and rpm / idleMark or 0),
            phase = phase, battery = flag(battery), starter = flag(phase == P.starting),
            running = flag(running), rpmPct = rpm, fuelPct = fuel,
            selfTest = flag(testLeft > 0), lampTest = flag(manualTest),
            caution = flag(caution), lowFuel = flag(battery and low),
            cautionLamp = flag(testing or caution),
            starterLamp = flag(testing or phase == P.starting),
            runningLamp = flag(testing or running), fuelLamp = flag(testing or (battery and low))
        }
    end

    assert(system.reset(preset), "Expected cold, parked or running preset")
    return system
end
return M
