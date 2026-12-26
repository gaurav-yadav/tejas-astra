-- Line protocol for a single local review session. Only registered numeric events are accepted.
local host = dofile("production/flight/testbench/host.lua")
local poses = dofile("production/flight/testbench/pose.lua")
local panels = dofile("production/flight/testbench/panel.lua")
local device, preview, buttons, axes, panel
local function reload()
    if panel then panel = panels.new() end
    device, preview = host.open(), poses.new()
    buttons, axes = {}, {}
    for _, row in ipairs(device.defs.buttons) do buttons[row[1]] = row end
    for _, row in ipairs(device.defs.axes) do axes[row[1]] = row end
end
reload()

local function snapshot()
    local fields = {}
    for _, source in ipairs({device.values, preview.read(), panel and panel.read(device.values)}) do
        for key, value in pairs(source) do fields[#fields + 1] = key .. "=" .. tostring(value) end
    end
    table.sort(fields)
    return table.concat(fields, " ")
end

local function catalog(groups)
    local rows = {}
    for _, group in ipairs(groups) do
        for _, row in ipairs(group) do
            rows[#rows + 1] = table.concat({row[1], row[2], row[3], row[4] or "", row[5] or "axis"}, "|")
        end
    end
    return table.concat(rows, "\t")
end

local function dispatch(line)
    if line == "catalog" then return catalog({device.defs.buttons, device.defs.axes}) end
    if line == "panel" then
        panel = panel or panels.new()
        return catalog({panels.controls})
    end
    if line == "reload" then
        reload()
    elseif line == "reset" then
        if panel then panel = panels.new() end
        device.reset()
        preview = poses.new()
    elseif line == "release" then
        if panel then panel.release() end
        for id in pairs(buttons) do device.command(id, 0) end
        for id, row in pairs(axes) do
            if row[2] ~= "throttle" then device.command(id, row[2] == "wheelBrake" and -1 or 0) end
        end
        device.tick()
    elseif line == "heap" then
        collectgarbage("collect")
        return tostring(collectgarbage("count"))
    else
        local ticks, data = line:match("^step (%d+)(.*)$")
        ticks = tonumber(ticks)
        if not ticks or ticks < 1 or ticks > 192 or #data > 4096 then return "error step" end
        local events = {}
        for token in data:gmatch("%S+") do
            local id, value = token:match("^(%d+):([^:]+)$")
            id, value = tonumber(id), tonumber(value)
            local extra = panel and panel.control(id)
            local row = extra or buttons[id] or axes[id]
            if not row or not value or value ~= value or value < -1 or value > 1
                or (row[5] and value ~= 0 and value ~= 1) then return "error event" end
            events[#events + 1] = {id, value, extra and panel or device}
        end
        -- Validation of the entire packet precedes mutation.
        for _, event in ipairs(events) do event[3].command(event[1], event[2]) end
        for _ = 1, ticks do
            device.tick()
            preview.tick(device.values)
        end
    end
    return snapshot()
end

io.stdout:setvbuf("line")
for line in io.lines() do print(dispatch(line)) end
