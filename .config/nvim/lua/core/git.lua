local M = {}

local function current_path()
  if vim.bo.filetype == 'NvimTree' then
    local node = require('nvim-tree.api').tree.get_node_under_cursor()
    if node then
      return node.absolute_path
    end
  elseif vim.bo.buftype == '' then
    local path = vim.api.nvim_buf_get_name(0)
    if path ~= '' then
      return path
    end
  end
end

-- Resolve the file first, even when Telescope opened it from another project.
function M.root()
  local path = current_path() or vim.fn.getcwd()
  local root = vim.fs.root(path, '.git')
  if not root then
    vim.notify('No Git repository found for ' .. path, vim.log.levels.INFO)
  end
  return root
end

function M.diff()
  local root = M.root()
  if root then
    require('diffview').open({ '-C' .. root })
  end
end

function M.history(file_only)
  local root = M.root()
  if not root then
    return
  end
  local args = { '-C' .. root }
  if file_only then
    local path = current_path()
    if not path or vim.fn.isdirectory(path) == 1 then
      vim.notify('Select a file to view its history.', vim.log.levels.INFO)
      return
    end
    vim.list_extend(args, { '--follow', path })
  end
  require('diffview').file_history(nil, args)
end

function M.status()
  local root = M.root()
  if root then
    require('telescope.builtin').git_status({ cwd = root })
  end
end

function M.branches()
  local root = M.root()
  if not root then
    return
  end
  -- Use full ref names and compare snapshots without switching branches.
  local result = vim.system({
    'git', 'for-each-ref', '--format=%(refname)', 'refs/heads', 'refs/remotes',
  }, { cwd = root, text = true }):wait(3000)
  if result.code ~= 0 or result.stdout == '' then
    vim.notify('No branches available to compare.', vim.log.levels.INFO)
    return
  end
  local refs = vim.split(result.stdout, '\n', { trimempty = true })
  vim.ui.select(refs, {
    prompt = 'Compare branch with HEAD',
    format_item = function(ref)
      return (ref:gsub('^refs/heads/', ''):gsub('^refs/remotes/', ''))
    end,
  }, function(ref)
    if ref then
      require('diffview').open({ '-C' .. root, ref .. '..HEAD' })
    end
  end)
end

function M.close()
  if package.loaded.diffview then
    require('diffview').close()
  end
end

return M
