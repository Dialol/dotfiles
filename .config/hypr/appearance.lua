hl.env("XCURSOR_THEME", "Vanilla-DMZ")
hl.env("XCURSOR_SIZE", "24")

hl.config({
    general = {
        gaps_in = 5,
        gaps_out = 15,
    },
    decoration = {
        rounding = 6,
    },
})

hl.window_rule({
    name = "chrome-opacity",
    match = { class = "^chrome$" },
    opacity = "0.8",
})
