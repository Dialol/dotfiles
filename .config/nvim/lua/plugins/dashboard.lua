local db = require('dashboard')
local shortcuts, letters = require('core.mappings').dashboard_shortcuts()

db.setup({
  theme = 'hyper',
  letter_list = letters,
  config = {
    week_header = {
      enable = true,
    },
    shortcut = shortcuts,
    footer = { '', 'Do what you want to do, then die' },
  },
})
