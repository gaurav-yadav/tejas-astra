-- Candidate host adapter. Expose only private input parameters, never flight or EDM writes.
local path = assert(_G.LockOn_Options.script_path)
local controls = dofile(path .. "state.lua").new(dofile(path .. "command_defs.lua"))
local handles = {}
for name in pairs(controls.read()) do
    handles[name] = _G.get_param_handle("TJ_TEST_" .. string.upper(name))
end
local function publish()
    for name, value in pairs(controls.read()) do handles[name]:set(value) end
end

_G.make_default_activity(1 / 24)
_G.need_to_be_closed = false
function _G.post_initialize()
    controls.reset()
    publish()
end
function _G.SetCommand(id, value)
    controls.command(id, value)
end
function _G.update()
    controls.tick()
    publish()
end
