local mod = "SUPER + "
local dsp = hl.dsp

hl.bind(mod .. "RETURN", dsp.exec_cmd("kitty"))
hl.bind(mod .. "Q", dsp.window.close())
hl.bind(mod .. "SPACE", dsp.exec_cmd("~/.config/rofi/launchers/type-4/launcher.sh"))
hl.bind(mod .. "C", dsp.exec_cmd("/usr/bin/google-chrome-stable"))
hl.bind(mod .. "T", dsp.exec_cmd("/usr/bin/Telegram"))
hl.bind(mod .. "X", dsp.exec_cmd("/usr/bin/python3 -B ~/.config/waybar/menus/power.py"))
hl.bind(mod .. "E", dsp.exec_cmd("thunar"))
hl.bind(mod .. "F", dsp.window.fullscreen({ mode = "fullscreen" }))

for direction, key in pairs({ left = "H", down = "J", up = "K", right = "L" }) do
    hl.bind(mod .. direction, dsp.focus({ direction = direction }))
    hl.bind(mod .. key, dsp.focus({ direction = direction }))
end

hl.bind(mod .. "mouse:272", dsp.window.drag(), { mouse = true })
hl.bind(mod .. "mouse:273", dsp.window.resize(), { mouse = true })

for i = 1, 9 do
    hl.bind(mod .. i, dsp.focus({ workspace = i, on_current_monitor = true }))
    hl.bind(mod .. "SHIFT + " .. i, dsp.window.move({ workspace = i }))
end
