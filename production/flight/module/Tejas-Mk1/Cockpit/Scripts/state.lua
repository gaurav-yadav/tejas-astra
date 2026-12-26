-- Unitless positions for reviewing inputs. No flight dynamics, switches or interlocks are inferred.
local M = {}
local function clamp(x, low, high)
    return math.max(low, math.min(high, x))
end

function M.new(defs)
    local byId = {}
    for _, group in ipairs({defs.axes, defs.buttons}) do
        for _, row in ipairs(group) do
            assert(not byId[row[1]], "duplicate command ID")
            byId[row[1]] = row
        end
    end
    local held, targets, axes, trim, throttle
    local state = {}

    function state.release()
        held = {}
        axes = {pitch = 0, roll = 0, yaw = 0, steer = 0, wheelBrake = 0}
    end

    function state.reset()
        state.release()
        targets = {gear = 0, canopy = 0, airbrake = 0, light = 0}
        trim, throttle = 0, 0
    end

    function state.accepts(id, value)
        local row = byId[id]
        if not row or type(value) ~= "number" then return false end
        if row[5] then return value == 0 or value == 1 end
        return value >= -1 and value <= 1
    end

    function state.command(id, value)
        if not state.accepts(id, value) then return false end
        local row = byId[id]
        local name, mode = row[2], row[5]
        if not mode then
            if name == "throttle" then
                throttle = (value + 1) / 2
            elseif name == "wheelBrake" then
                axes[name] = (value + 1) / 2
            else
                axes[name] = value
            end
        else
            if value == 1 and not held[name] then
                if mode == "toggle" then targets[name] = 1 - targets[name] end
                if name == "trimReset" then trim = 0 end
            end
            held[name] = value == 1 or nil
        end
        return true
    end

    local function pair(plus, minus, fallback)
        if held[plus] or held[minus] then
            return (held[plus] and 1 or 0) - (held[minus] and 1 or 0)
        end
        return fallback
    end

    function state.tick()
        -- Fixed review steps, decoupled from render rate.
        throttle = clamp(throttle + pair("throttleUp", "throttleDown", 0) / 50, 0, 1)
        trim = clamp(trim + pair("trimUp", "trimDown", 0) / 50, -1, 1)
    end

    function state.read()
        return {
            pitch = pair("pitchUp", "pitchDown", axes.pitch),
            roll = pair("rollRight", "rollLeft", axes.roll),
            yaw = pair("yawRight", "yawLeft", axes.yaw),
            steer = pair("steerRight", "steerLeft", axes.steer),
            brake = held.brake and 1 or axes.wheelBrake, throttle = throttle, trim = trim,
            gear = targets.gear, canopy = targets.canopy, airbrake = targets.airbrake, light = targets.light
        }
    end

    state.reset()
    return state
end
return M
