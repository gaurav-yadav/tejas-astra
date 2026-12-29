-- Port and starboard pages use the original eye-relative MFD connectors.
local live = MakeFont({class="ceUITTF", ttf="PTM75F.ttf", size=20}, {130,238,255,255})
local absent = MakeFont({class="ceUITTF", ttf="PTM75F.ttf", size=20}, {255,194,93,255})
local M = {}

function M.text(name, x, y, label, conditions, key, unavailable)
    local el = CreateElement "ceStringPoly"
    el.name = name
    el.material = unavailable and absent or live
    el.init_pos = {x, y, 0}
    el.alignment = "CenterCenter"
    el.stringdefs = {0.0092, 0.0062, 0, 0}
    local params, controllers = {}, {}
    if key then
        el.formats = {label}
        params[1] = key
        controllers[1] = {"text_using_parameter", 0, 0}
    else
        el.value = label
    end
    for _, pair in ipairs(conditions) do
        controllers[#controllers+1] = {"parameter_in_range", #params, pair[2] - 0.1, pair[2] + 0.1}
        params[#params+1] = pair[1]
    end
    el.element_params = params
    el.controllers = controllers
    Add(el)
end

function M.row(key, x, y, format, placeholder, test)
    local valid = key .. "_VALID"
    local show = {{valid, 1}}
    local hide = {{valid, 0}}
    if test then
        show[2] = {test, 0}
        hide[2] = {test, 0}
    end
    M.text(key .. "_live", x, y, format, show, key)
    M.text(key .. "_missing", x, y, placeholder, hide, nil, true)
end
return M
