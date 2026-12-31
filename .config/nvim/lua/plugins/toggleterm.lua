local mappings = require('core.mappings')

require('toggleterm').setup({
  size = 15,
  direction = 'horizontal',
  close_on_exit = true,
  auto_scroll = true,

  on_open = mappings.terminal_open,

  highlights = {
    Normal = { guibg = 'NONE' },
    NormalFloat = { guibg = 'NONE' },
  },
})

mappings.toggleterm(function()
  require('toggleterm').toggle()
end)

-- Keep one floating LazyGit terminal per worktree.
local sessions = {}

mappings.lazygit(function()
  local bin = vim.fn.exepath('lazygit')
  if bin == '' then
    bin = vim.fn.expand('~/.local/bin/lazygit')
    if vim.fn.executable(bin) ~= 1 then
      vim.notify('Install lazygit to open the Git panel.', vim.log.levels.WARN)
      return
    end
  end

  local root = require('core.git').root()
  if not root then
    return
  end

  if not sessions[root] then
    sessions[root] = require('toggleterm.terminal').Terminal:new({
      cmd = vim.fn.shellescape(bin),
      dir = root,
      direction = 'float',
      float_opts = { border = 'rounded' },
      display_name = 'LazyGit · ' .. vim.fs.basename(root),
      hidden = true,
      close_on_exit = true,
      on_open = function()
        vim.cmd.startinsert()
      end,
      on_exit = function()
        sessions[root] = nil
        vim.schedule(function()
          vim.cmd.checktime()
        end)
      end,
    })
  end
  sessions[root]:toggle()
end)
