-- Completion sources and mappings
local cmp = require'cmp'
local luasnip = require'luasnip'

cmp.setup({
  completion = {
    autocomplete = {
      cmp.TriggerEvent.InsertEnter,
      cmp.TriggerEvent.TextChanged,
    },
  },
  snippet = {
    expand = function(args)
      luasnip.lsp_expand(args.body)
    end,
  },
  mapping = require('core.mappings').cmp(cmp, luasnip),
  sources = {
    { name = 'nvim_lsp' },
    { name = 'luasnip' },
    { name = 'buffer' },
    { name = 'path' },
  },
})
