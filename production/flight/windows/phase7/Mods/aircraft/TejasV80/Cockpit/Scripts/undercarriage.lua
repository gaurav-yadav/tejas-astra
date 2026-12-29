-- Tejas V80 simple flight model. DCS command numbers verified from the installed input table.
local dev=GetSelf()
local sensors=get_base_data()
local toggle,up,down=68,430,431
local target,position
local period=0.025
local motion=period/4 -- provisional four-second visual travel
for _,id in ipairs({toggle,up,down}) do dev:listen_command(id) end
make_default_activity(period)
local function grounded()
    for _,key in ipairs({"getWOW_NoseLandingGear","getWOW_LeftMainLandingGear","getWOW_RightMainLandingGear"}) do
        local ok,v=pcall(function() return sensors[key]() end)
        if not ok or v==nil or v==true or (type(v)=="number" and v>0.05) then return true end
    end
    return false
end
function SetCommand(id,value)
    if id~=toggle and id~=up and id~=down then return end
    if not target then
        position=get_aircraft_draw_argument_value(0)
        if type(position)~="number" or position<0 or position>1 then return end
        target=position>=0.5 and 1 or 0
    end
    local nextTarget=id==toggle and 1-target or (id==down and 1 or 0)
    if nextTarget==0 and grounded() then
        target=1
        return
    end
    target=nextTarget
end
function update()
    if not target then return end
    if target==0 and position>0 and grounded() then target=1 end
    if position<target then position=math.min(target,position+motion)
    elseif position>target then position=math.max(target,position-motion) end
    for _,arg in ipairs({0,3,5}) do set_aircraft_draw_argument_value(arg,position) end
end
need_to_be_closed=false
