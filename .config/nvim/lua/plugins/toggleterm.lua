local api = vim.api
local mappings = require('core.mappings')
local sessions = {}

local function window(root)
  if not root then
    return { split = 'below', win = -1, height = 15, style = 'minimal' }
  end

  local width = math.max(1, math.floor(vim.o.columns * 0.9))
  local height = math.max(1, math.floor(vim.o.lines * 0.85) - 2)
  return {
    relative = 'editor', style = 'minimal', border = 'rounded',
    title = ' LazyGit · ' .. vim.fs.basename(root) .. ' ', title_pos = 'center',
    width = width, height = height,
    row = math.floor((vim.o.lines - height - 2) / 2),
    col = math.floor((vim.o.columns - width - 2) / 2),
  }
end

-- Keep the shell and each worktree's LazyGit process alive while hidden.
local function toggle(cmd, root)
  local key = root or 'shell'
  local buf = sessions[key]
  if buf and api.nvim_buf_is_valid(buf) then
    local win = vim.fn.bufwinid(buf)
    if win ~= -1 then
      if #api.nvim_tabpage_list_wins(0) == 1 then
        vim.cmd.enew()
      else
        api.nvim_win_hide(win)
      end
      return
    end
    api.nvim_open_win(buf, true, window(root))
  else
    buf = api.nvim_create_buf(false, true)
    api.nvim_open_win(buf, true, window(root))
    local function cleanup()
      if sessions[key] == buf then sessions[key] = nil end
      if api.nvim_buf_is_valid(buf) then api.nvim_buf_delete(buf, { force = true }) end
      if root then vim.cmd.checktime() end
    end
    local ok, job = pcall(vim.fn.jobstart, cmd, {
      term = true, cwd = root, on_exit = vim.schedule_wrap(cleanup),
    })
    if not ok or job <= 0 then
      cleanup()
      vim.notify('Terminal failed to start: ' .. tostring(job), vim.log.levels.ERROR)
      return
    end
    sessions[key] = buf
    vim.bo[buf].bufhidden = 'hide'
    vim.bo[buf].buflisted = false
    mappings.terminal_open(buf, function() toggle(cmd, root) end)
  end
  vim.cmd.startinsert()
end

mappings.terminal(function() toggle({ vim.o.shell }) end)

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
  if root then toggle({ bin }, root) end
end)
