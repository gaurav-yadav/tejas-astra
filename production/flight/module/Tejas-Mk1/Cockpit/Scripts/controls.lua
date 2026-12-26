-- Candidate host adapter. Only private study parameters are published.
local path = assert(_G.LockOn_Options.script_path)
local controls = dofile(path .. "state.lua").new(dofile(path .. "command_defs.lua"))
local commands = dofile(path .. "panel_commands.lua")
local display = dofile(path .. "panel_state.lua")
local panel = display.new(commands)
local function handles(prefix, values)
    local map = {}
    for key in pairs(values) do
        map[key] = _G.get_param_handle(prefix .. string.upper(key))
    end
    return map
end
local inputs = handles("TJ_TEST_", controls.read())
local outputs = handles("TJ_PANEL_", panel.read(controls.read()))
local function publish()
    local values = controls.read()
    for name, value in pairs(values) do inputs[name]:set(value) end
    for name, value in pairs(panel.read(values)) do outputs[name]:set(value) end
end

_G.make_default_activity(1 / 24)
_G.need_to_be_closed = false
function _G.post_initialize()
    controls.reset()
    panel = display.new(commands)
    publish()
end
function _G.SetCommand(id, value)
    -- Page selection can also be inspected with the review clock paused.
    if controls.command(id, value) or panel.command(id, value) then publish() end
end
function _G.update()
    controls.tick()
    panel.tick()
    publish()
end
