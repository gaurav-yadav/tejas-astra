shape_name = "Cockpit_Tejas"
is_EDM = true
new_model_format = true
draw_pilot = false
use_external_views = false

ambient_light = {255, 255, 255}
ambient_color_day_texture = {72, 100, 160}
ambient_color_night_texture = {40, 60, 150}
ambient_color_from_devices = {50, 50, 40}
ambient_color_from_panels = {35, 25, 25}
dusk_border = 0.4
-- Eye-relative control art. DCS SFM stick channel names are swapped in this profile.
local function channel(arg,name,low)
    local g=CreateGauge("parameter")
    g.arg_number=arg
    g.parameter_name=name
    g.input={low,1}
    g.output={low,1}
    return g
end
TejasPitch=channel(601,"TJ_STICK_PITCH",-1)
TejasRoll=channel(602,"TJ_STICK_ROLL",-1)
TejasPower=channel(603,"TJ_THROTTLE",0)
