-- Private study IDs. These are not simulator keys, model connectors or EDM arguments.
-- Columns: ID, signal, label, browser key, button mode, selector, value.
-- Axis controls use -1..1. Selector commands fire once per press.
local rows = {
    {9001, "panelPower", "Display power", "P", "toggle"},
    {9002, "night", "Night lighting", "N", "toggle"},
    {9003, "hudPower", "HUD power", "U", "toggle"},
    {9004, "lampTest", "Lamp test", "T", "hold"},
    {9051, "brightness", "Display brightness"},
    {9052, "flood", "Panel light"},
    {9053, "hudLevel", "HUD brightness"}
}

-- The five top bezel positions use the same order for all three displays.
for i, side in ipairs({"left", "centre", "right"}) do
    for j, page in ipairs({"Flight", "Heading", "Engine", "Status", "Route"}) do
        local key = side == "centre" and page == "Route" and "R" or ""
        rows[#rows + 1] = {
            9100 + 10 * i + j, side .. page, side .. " display / " .. page, key,
            "select", side .. "Page", j
        }
    end
end
for i, word in ipairs({"1", "2", "3", "4", "5"}) do
    rows[#rows + 1] = {9200 + i, "point" .. word, "Test point " .. word, "Digit" .. word, "select", "point", i}
end
rows[#rows + 1] = {9211, "prevPoint", "Previous test point", "BracketLeft", "select", "advance", -1}
rows[#rows + 1] = {9212, "nextPoint", "Next test point", "BracketRight", "select", "advance", 1}
-- H01 preview bounds, in pixels on pilot.off.webp (1552 x 873).
-- Each rectangle holds a local UI name, x, y, width and height. The WP
-- key and centre Route bezel button deliberately share one command.
local zones = {
    [9001] = {"panelPower", 1277, 679, 63, 52},
    [9002] = {"night", 1205, 679, 63, 52},
    [9003] = {"hudPower", 730, 491, 33, 34},
    [9004] = {"lampTest", 630, 488, 39, 38},
    [9051] = {"brightness", 214, 673, 63, 61},
    [9052] = {"flood", 285, 673, 63, 61},
    [9053] = {"hudLevel", 192, 731, 63, 61},
    [9211] = {"prev", 607, 432, 34, 36},
    [9212] = {"next", 683, 432, 34, 36}
}
local bezel = {{351,389,428,466,505}, {689,732,776,819,863}, {1046,1084,1123,1162,1200}}
for i, side in ipairs({"left", "centre", "right"}) do
    for j, key in ipairs({"left", "centre", "right", "status", "route"}) do
        zones[9100 + 10 * i + j] = {side .. "-" .. key, bezel[i][j] - 18, i == 2 and 540 or 361, 36, 38}
    end
end
for i, x in ipairs({615,655,695,617,657}) do
    zones[9200 + i] = {"point-" .. i, x - 18, i > 3 and 291 or 252, 36, 36}
end
for _, row in ipairs(rows) do
    row.areas = {assert(zones[row[1]])}
    if row[1] == 9125 then row.areas[2] = {"wp", 675, 212, 39, 37} end
end
-- Review-strip commands. These have no position on the source plate.
rows[#rows + 1] = {9301, "cold", "Cold panel", "", "press"}
rows[#rows + 1] = {9302, "start", "Start or restart display test", "", "press"}
rows[#rows + 1] = {9303, "shutdown", "Shut down display test", "", "press"}
return rows
