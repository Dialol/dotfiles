-- Bootstrap lazy.nvim
local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
if not vim.uv.fs_stat(lazypath) then
  vim.fn.system({
    "git",
    "clone",
    "--filter=blob:none",
    "https://github.com/folke/lazy.nvim.git",
    "--branch=stable", 
    lazypath,
  })
end
vim.opt.rtp:prepend(lazypath)

-- Configure lazy.nvim and register plugins
require("lazy").setup({
    {
      'smoka7/hop.nvim',
      config = function()
        require('plugins.hop')
      end,
    },
    {
      'nvim-treesitter/nvim-treesitter',
      build = ':TSUpdate',
      config = function()
        require('plugins.treesitter')
      end,
    },
    { 'nvim-tree/nvim-web-devicons'}, 
    {
      "nvimdev/lspsaga.nvim",
      event = "LspAttach",
      dependencies = {
        "nvim-treesitter/nvim-treesitter",
        "nvim-tree/nvim-web-devicons"
      },
      config = function()
        require('plugins.lspsaga')
      end,
    }, 
    {
      'neovim/nvim-lspconfig',
      config = function()
        require('plugins.lsp')
      end,
    },
    {
      'williamboman/mason.nvim',
      config = function()
        require('plugins.mason')
      end,
    },
    { 'williamboman/mason-lspconfig.nvim' },
    {
      'hrsh7th/nvim-cmp',
      config = function()
        require('plugins.cmp')
      end,
    },
    { 'hrsh7th/cmp-nvim-lsp' },
    { 'hrsh7th/cmp-buffer' },
    { 'hrsh7th/cmp-path' },
    {
      'L3MON4D3/LuaSnip',
      dependencies = { 'rafamadriz/friendly-snippets' },
      config = function()
        require('plugins.luasnip')
      end,
    },
    { 'saadparwaiz1/cmp_luasnip' },
    {
      'nvim-telescope/telescope.nvim',
      tag = 'v0.2.1',
      dependencies = { 'nvim-lua/plenary.nvim' },
      config = function()
        require('plugins.telescope')
      end,
    },
 --   { 'dense-analysis/ale' },
    {
      'windwp/nvim-autopairs',
      event = "InsertEnter",
      config = function()
        require('plugins.autopairs')
      end,
    },
    {
      'windwp/nvim-ts-autotag',
      config = function()
        require('plugins.autotag')
      end,
    },
    {
      'akinsho/bufferline.nvim',
      version = "*",
      dependencies = 'nvim-tree/nvim-web-devicons',
      config = function()
        require('plugins.buffline')
      end,
    },
    { 'echasnovski/mini.nvim' },
    {
      'nvim-tree/nvim-tree.lua',
      config = function()
        require('plugins.nvimtree')
      end,
    },
    {
      'nvimdev/dashboard-nvim',
      event = 'VimEnter',
      dependencies = {'nvim-tree/nvim-web-devicons'},
      config = function()
        require('plugins.dashboard')
      end,
    },
    {
      'sindrets/diffview.nvim',
      cmd = { 'DiffviewOpen', 'DiffviewFileHistory', 'DiffviewClose', 'DiffviewToggleFiles' },
      opts = {},
    },
    {
      'lewis6991/gitsigns.nvim',
      config = function()
        require('plugins.gitsigns')
      end,
    },
    {
      'nvim-lualine/lualine.nvim',
      dependencies = { 'nvim-tree/nvim-web-devicons' },
      config = function()
        require('plugins.lualine')
      end,
    },
    {
      'hedyhli/outline.nvim',
      config = function()
        require('plugins.outline')
      end,
    },
    {
      'folke/which-key.nvim',
      event = 'VeryLazy',
      config = function()
        require('plugins.whichkey')
      end,
    },
    {
      'akinsho/toggleterm.nvim',
      version = "*",
      config = function()
        require('plugins.toggleterm')
      end,
    },
}, {
  rocks = {
    enabled = false,
  },
})
