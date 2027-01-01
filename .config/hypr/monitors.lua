local left, right = "DP-1", "HDMI-A-1"

hl.monitor({ output = left, mode = "2560x1440@179.88", position = "0x0", scale = 1 })
hl.monitor({ output = right, mode = "2560x1440@60", position = "2560x0", scale = 1 })
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = 1 })

-- Set initial positions only. Workspaces can still follow the focused monitor.
hl.on("hyprland.start", function()
    if hl.get_monitor(left) and hl.get_monitor(right) then
        hl.dispatch(hl.dsp.focus({ monitor = right }))
        hl.dispatch(hl.dsp.focus({ workspace = 2, on_current_monitor = true }))
        hl.dispatch(hl.dsp.focus({ monitor = left }))
        hl.dispatch(hl.dsp.focus({ workspace = 1, on_current_monitor = true }))
    end
end)
