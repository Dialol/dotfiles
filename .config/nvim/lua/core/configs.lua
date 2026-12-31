-- The Compose language server requires a more specific filetype than YAML.
vim.filetype.add({
  filename = {
    ['compose.yaml'] = 'yaml.docker-compose',
    ['compose.yml'] = 'yaml.docker-compose',
    ['docker-compose.yaml'] = 'yaml.docker-compose',
    ['docker-compose.yml'] = 'yaml.docker-compose',
  },
})

-- Use the system clipboard for yanks and pastes.
vim.opt.clipboard = "unnamedplus"

-- Hide the built-in cursor position indicator.
vim.opt.ruler = false

-- Suppress completion messages.
vim.opt.shortmess:append("c")

-- Insert spaces for tabs.
vim.opt.expandtab = true

-- Indent width
vim.opt.shiftwidth = 4

-- Display width of a tab
vim.opt.tabstop = 4

-- Tab width while editing
vim.opt.softtabstop = 4

-- Use two spaces for Lua, web files and shell scripts.
vim.opt.smartindent = true
vim.api.nvim_create_autocmd('FileType' ,{
    pattern = {
        'lua',
        'javascript',
        'javascriptreact',
        'typescript',
        'typescriptreact',
        'html',
        'css',
        'json',
        'jsonc',
        'yaml',
        'yaml.docker-compose',
        'sh',
        'bash',
    },
    callback = function()
        vim.opt_local.shiftwidth = 2
        vim.opt_local.tabstop = 2
        vim.opt_local.softtabstop = 2
    end,
})

-- Show line numbers.
vim.wo.number = true

-- Show relative line numbers.
vim.wo.relativenumber = true

-- Mark the default filetype detection rules as loaded.
vim.g.did_load_filetypes = 1

-- Text formatting options
vim.opt.formatoptions:append("qrn1")

-- Let the status line display the current mode.
vim.opt.showmode = false

-- Delay in milliseconds before CursorHold and swap file updates.
vim.opt.updatetime = 100

-- Keep the sign column visible to prevent layout shifts.
vim.wo.signcolumn = "yes"

-- Keep context above and below the cursor.
vim.opt.scrolloff = 8

-- Disable line wrapping by default.
vim.opt.wrap = false

-- Break at word boundaries when wrapping is enabled.
vim.wo.linebreak = true

-- Allow block selections past the end of a line.
vim.opt.virtualedit = "block"

-- Keep undo history across sessions.
vim.opt.undofile = true

-- Use Zsh for shell commands.
vim.opt.shell = "/bin/zsh"

-- Enable the mouse in all modes.
vim.opt.mouse = "a"

-- Focus the window under the mouse pointer.
vim.opt.mousefocus = true
