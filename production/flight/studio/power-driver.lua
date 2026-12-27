-- Separate review timer. Nothing here enters the device catalog or saved tape.
local systems = dofile("production/flight/studio/systems.lua")
local system = systems.new("parked")
local function process(line)
    local name, value, throttle = line:match("^(%a+) (%S+) (%S+)$")
    value, throttle = tonumber(value), tonumber(throttle)
    local accepted = false
    if name == "tick" and value and value >= 0 and value <= 0.25 then
        accepted = system.step(value, throttle)
    elseif (name == "cold" or name == "running" or name == "parked") and value == 1 then
        accepted = system.reset(name)
    elseif name then
        accepted = system.command(name, value)
    end
    local fields = {accepted and "accepted=1" or "accepted=0"}
    for key, number in pairs(system.read()) do
        fields[#fields+1] = key .. "=" .. string.format("%.17g", number)
    end
    return table.concat(fields, " ")
end
io.stdout:setvbuf("line")
for line in io.lines() do print(process(line)) end
