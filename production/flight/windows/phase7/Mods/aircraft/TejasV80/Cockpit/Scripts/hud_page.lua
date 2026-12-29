-- Flight data only. Shares the passive cockpit's sensor channels.
dofile(LockOn_Options.common_script_path .. "elements_defs.lua")
SetScale(MILLYRADIANS)
local green = MakeFont({class="ceUITTF", ttf="PTM75F.ttf", size=20}, {0,255,70,255})

local function line(key, y, fmt, missing)
    for state=0,1 do
        local row = CreateElement "ceStringPoly"
        row.name = "HUD_" .. key .. (state==1 and "_live" or "_missing")
        row.material = green
        row.collimated = true
        row.additive_alpha = false
        row.use_mipfilter = true
        row.init_pos = {0, y, 0}
        row.alignment = "CenterCenter"
        row.stringdefs = {0.0165, 0.0108, 0, 0}
        row.element_params = {key .. "_VALID"}
        row.controllers = {{"parameter_in_range", 0, state-0.1, state+0.1}}
        if state==1 then
            row.formats = {fmt}
            row.element_params = {key, key .. "_VALID"}
            row.controllers = {{"text_using_parameter", 0, 0}, {"parameter_in_range", 1, 0.9, 1.1}}
        else
            row.value = missing
        end
        Add(row)
    end
end

line("TEJAS_MAGNETIC_HEADING_DEG", 23, "HDG %03.0f MAG", "HDG --- MAG")
line("TEJAS_IAS_KT", 0, "IAS %.0f KT", "IAS --- KT")
line("TEJAS_BARO_FT", -23, "ALT %.0f FT", "ALT --- FT")
