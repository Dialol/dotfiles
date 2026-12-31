local wk = require('which-key')

wk.setup({})
wk.add({
  { '<leader>f', group = 'file' },
  { '<leader>w', proxy = '<C-w>', group = 'windows' },
  {
    '<leader>b',
    group = 'buffers',
    expand = function()
      return require('which-key.extras').expand.buf()
    end,
  },
  { '<leader>g', group = 'Git' },
  { '<leader>h', group = 'Git hunks' },
  { '<leader>t', group = 'toggles' },
  { '<leader>l', group = 'LSP' },
  { '<leader>e', group = 'nvim-tree' },
})
