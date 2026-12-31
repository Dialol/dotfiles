vim.g.mapleader = " "
vim.g.maplocalleader = " "

-- Basic
require('core.plugins')
require('core.mappings').setup()
require('core.configs')
require('core.formatting')
vim.cmd.colorscheme('theme')

-- Plugins
-- Plugin configs are loaded from lazy.nvim specs

vim.opt.swapfile = true
