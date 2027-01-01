local M = {}

local function map(mode, lhs, rhs, desc, buffer)
  vim.keymap.set(mode, lhs, rhs, { silent = true, desc = desc, buf = buffer })
end

local function hover()
  vim.lsp.buf.hover({ border = 'rounded', max_width = 88, max_height = 24 })
end

-- Load global mappings after plugin setup.
function M.setup()
  map('n', '<leader>ww', '<cmd>write<CR>', 'Save File')
  map('n', '<leader>qq', '<cmd>quit!<CR>', 'Quit Without Saving')
  map('n', '<leader>fn', '<cmd>enew<CR>', 'New File')
  map('n', '<leader>o', '<cmd>Outline<CR>', 'Toggle Outline')

  -- Git views
  local git = require('core.git')
  map('n', '<leader>gd', git.diff, 'Review Git changes')
  map('n', '<leader>gc', function() git.history(false) end, 'Branch history')
  map('n', '<leader>gf', function() git.history(true) end, 'File history')
  map('n', '<leader>gb', git.branches, 'Compare branch with HEAD')
  map('n', '<leader>gs', git.status, 'Changed files')
  map('n', '<leader>gq', git.close, 'Close Diffview')

  -- Windows
  for _, prefix in ipairs({ '<C-w>', '<leader>w' }) do
    map('n', prefix .. '_', '<cmd>vsplit<CR>', 'Vertical Split')
    map('n', prefix .. '-', '<cmd>split<CR>', 'Horizontal Split')
  end
  for key, arrow in pairs({ h = 'Left', j = 'Down', k = 'Up', l = 'Right' }) do
    map('n', '<leader>w' .. key, '<C-w>' .. key, arrow)
    map('n', '<leader>w<' .. arrow .. '>', '<C-w>' .. key, arrow)
  end
  map('n', '<C-Left>', '<cmd>vertical resize +2<CR>', 'Increase Width')
  map('n', '<C-Right>', '<cmd>vertical resize -2<CR>', 'Decrease Width')
  map('n', '<C-Up>', '<cmd>resize -2<CR>', 'Decrease Height')
  map('n', '<C-Down>', '<cmd>resize +2<CR>', 'Increase Height')

  -- Buffers
  map('n', '<Tab>', '<cmd>bnext<CR>', 'Next Buffer')
  map('n', '<S-Tab>', '<cmd>bprevious<CR>', 'Previous Buffer')
  map('n', '<leader>x', '<cmd>bdelete<CR>', 'Delete Buffer')
  map('n', '<leader>bn', '<cmd>bnext<CR>', 'Next Buffer')
  map('n', '<leader>bp', '<cmd>bprevious<CR>', 'Previous Buffer')
  map('n', '<leader>bd', '<cmd>bdelete<CR>', 'Delete Buffer')

  -- File explorer
  map('n', '<leader>e', function()
    local tree = require('nvim-tree.api').tree
    if tree.is_visible() then
      tree.close()
    else
      tree.open({ focus = false, position = 'left' })
    end
  end, 'Toggle Explorer Without Focus')
  map('n', '<leader>ee', '<cmd>NvimTreeToggle<CR>', 'Toggle File Explorer')

  -- Built-in comment mappings
  vim.keymap.set('n', '<leader>/', 'gcc', { remap = true, desc = 'Toggle comment line' })
  vim.keymap.set({ 'n', 'x' }, '<leader>/c', 'gc', { remap = true, desc = 'Toggle comment' })
  local comment_block = vim.fn.maparg('gc', 'o', false, true).callback
  if comment_block then
    map({ 'o', 'x' }, 'ic', comment_block, 'Select comment block')
  end

  -- LSP and diagnostics
  local lsp = vim.lsp.buf
  map('n', '<leader>lrn', lsp.rename, 'Rename Symbol')
  map('n', '<leader>lK', hover, 'Hover')
  map('n', '<leader>lgd', lsp.definition, 'Go to Definition')
  map('n', '<leader>lgt', lsp.type_definition, 'Go to Type Definition')
  map('n', '<leader>lgi', lsp.implementation, 'Go to Implementation')
  map('n', '<leader>lgr', lsp.references, 'Go to References')
  map('n', '<leader><C-s>', lsp.signature_help, 'Signature Help')
  map('n', '<leader>lA', lsp.code_action, 'Code Actions')
  map('n', '<leader>lF', function()
    require('core.formatting').current()
  end, 'Format Code')
  map('n', '<leader>le', vim.diagnostic.open_float, 'Diagnostics')
  map('n', '<leader>lq', vim.diagnostic.setloclist, 'Open Diagnostics List')
  map('n', '<leader>ld', function()
    vim.diagnostic.jump({ count = -1, float = true })
  end, 'Previous Diagnostic')
  map('n', '<leader>lD', function()
    vim.diagnostic.jump({ count = 1, float = true })
  end, 'Next Diagnostic')

  -- Hop within the current line, including after an operator.
  local function hop(key, direction, offset)
    map('', key, function()
      require('hop').hint_char1({
        direction = require('hop.hint').HintDirection[direction],
        current_line_only = true,
        hint_offset = offset,
      })
    end, 'Hop ' .. key)
  end
  hop('f', 'AFTER_CURSOR')
  hop('F', 'BEFORE_CURSOR')
  hop('t', 'AFTER_CURSOR', -1)
  hop('T', 'BEFORE_CURSOR', 1)
end

function M.telescope()
  local builtin = require('telescope.builtin')
  map('n', '<leader>ff', builtin.find_files, 'Find Files (Current Directory)')
  map('n', '<leader>ft', builtin.live_grep, 'Search Text (Current Directory)')

  -- Include hidden files without changing Neovim's working directory.
  local function find_global(root, title)
    local command = {
      'rg', '--files', '--hidden', '--no-ignore', '--no-messages',
      '-g', '!.git/', '-g', '!.cache/', '-g', '!node_modules/',
    }
    if root == '/' then
      for _, dir in ipairs({ 'proc', 'sys', 'dev', 'run' }) do
        vim.list_extend(command, { '-g', '!/' .. dir .. '/' })
      end
    end
    builtin.find_files({ cwd = root, prompt_title = title, find_command = command })
  end

  map('n', '<leader>fg', function()
    find_global(vim.fn.expand('~'), 'Files in ~')
  end, 'Find Files (Home)')
  map('n', '<leader>f/', function()
    find_global('/', 'Files in /')
  end, 'Find Files (Root)')
  map('n', '<leader>fb', builtin.buffers, 'Buffers')
  map('n', '<leader>fh', builtin.help_tags, 'Help Tags')
end

function M.lsp(bufnr)
  map('n', '<leader>ca', vim.lsp.buf.code_action, 'LSP Code Actions', bufnr)
  map('n', 'K', hover, 'LSP Documentation', bufnr)
  map('n', 'gd', vim.lsp.buf.definition, 'LSP Go to Definition', bufnr)
end

function M.nvimtree(bufnr)
  local api = require('nvim-tree.api')
  api.config.mappings.default_on_attach(bufnr)
  map('n', '<BS>', api.tree.change_root_to_parent, 'Parent Directory', bufnr)
end

local terminal_key = [[<C-\>]]

function M.lazygit(open)
  map('n', '<leader>gg', open, 'Open LazyGit')
end

function M.terminal(open)
  map('n', terminal_key, open, 'Toggle Terminal')
  map('i', terminal_key, function()
    vim.cmd.stopinsert()
    open()
  end, 'Toggle Terminal')
end

function M.terminal_open(buf, toggle)
  map('t', terminal_key, toggle, 'Toggle Terminal', buf)
end

-- Register Git mappings only in buffers attached to Gitsigns.
function M.gitsigns(bufnr)
  local gs = require('gitsigns')
  local function git(lhs, rhs, desc)
    map('n', lhs, rhs, desc, bufnr)
  end

  for key, direction in pairs({ [']c'] = 'next', ['[c'] = 'prev' }) do
    git(key, function()
      if vim.wo.diff then
        vim.cmd.normal({ key, bang = true })
      else
        gs.nav_hunk(direction)
      end
    end, 'Git Hunk: ' .. direction)
  end

  git('<leader>hs', gs.stage_hunk, 'Stage Hunk')
  git('<leader>hr', gs.reset_hunk, 'Reset Hunk')
  map('v', '<leader>hs', function()
    gs.stage_hunk({ vim.fn.line('.'), vim.fn.line('v') })
  end, 'Stage Selection', bufnr)
  map('v', '<leader>hr', function()
    gs.reset_hunk({ vim.fn.line('.'), vim.fn.line('v') })
  end, 'Reset Selection', bufnr)
  git('<leader>hS', gs.stage_buffer, 'Stage Buffer')
  git('<leader>hR', gs.reset_buffer, 'Reset Buffer')
  git('<leader>hp', gs.preview_hunk, 'Preview Hunk')
  git('<leader>hi', gs.preview_hunk_inline, 'Preview Hunk Inline')
  git('<leader>hb', function() gs.blame_line({ full = true }) end, 'Blame Line')
  git('<leader>hd', gs.diffthis, 'Diff This')
  git('<leader>hD', function() gs.diffthis('~') end, 'Diff with Previous')
  git('<leader>hQ', function() gs.setqflist('all') end, 'All Git Changes')
  git('<leader>hq', gs.setqflist, 'Git Changes')
  git('<leader>tb', gs.toggle_current_line_blame, 'Toggle Line Blame')
  git('<leader>td', gs.toggle_deleted, 'Toggle Deleted Lines')
  git('<leader>tw', gs.toggle_word_diff, 'Toggle Word Diff')
  map({ 'o', 'x' }, 'ih', gs.select_hunk, 'Select Hunk', bufnr)
end

function M.cmp(cmp, luasnip)
  local has_words_before = function()
    local line, col = unpack(vim.api.nvim_win_get_cursor(0))
    return col ~= 0 and vim.api.nvim_buf_get_lines(0, line - 1, line, true)[1]:sub(col, col):match("%s") == nil
  end

  return {
    ['<C-d>'] = cmp.mapping.scroll_docs(-4),
    ['<C-f>'] = cmp.mapping.scroll_docs(4),
    ['<C-Space>'] = cmp.mapping.complete(),
    ['<C-e>'] = cmp.mapping.abort(),
    ['<CR>'] = cmp.mapping.confirm({ select = true }),
    ['<Tab>'] = cmp.mapping(function(fallback)
      if cmp.visible() then
        cmp.select_next_item()
      elseif luasnip.expand_or_jumpable() then
        luasnip.expand_or_jump()
      elseif has_words_before() then
        cmp.complete()
      else
        fallback()
      end
    end, { 'i', 's' }),
    ['<S-Tab>'] = cmp.mapping(function(fallback)
      if cmp.visible() then
        cmp.select_prev_item()
      elseif luasnip.jumpable(-1) then
        luasnip.jump(-1)
      else
        fallback()
      end
    end, { 'i', 's' }),
  }
end

-- Dashboard
function M.dashboard_files(path)
  require('telescope.builtin').find_files({ cwd = path })
end

function M.pick_project()
  local root = vim.fs.joinpath(vim.env.HOME, 'Documents')
  if vim.fn.isdirectory(root) == 0 then
    vim.notify('Нет каталога ' .. root, vim.log.levels.WARN)
    return
  end

  local projects = {}
  for name, kind in vim.fs.dir(root) do
    if kind == 'directory' and name:sub(1, 1) ~= '.' then
      table.insert(projects, name)
    end
  end
  table.sort(projects)

  local actions = require('telescope.actions')
  local state = require('telescope.actions.state')
  require('telescope.pickers').new({}, {
    prompt_title = 'Projects · ~/Documents',
    finder = require('telescope.finders').new_table({ results = projects }),
    sorter = require('telescope.config').values.generic_sorter({}),
    attach_mappings = function(prompt)
      actions.select_default:replace(function()
        local entry = state.get_selected_entry()
        if not entry then
          return
        end
        local path = vim.fs.joinpath(root, entry.value)
        actions.close(prompt)
        vim.schedule(function()
          vim.api.nvim_set_current_dir(path)
          M.dashboard_files(path)
        end)
      end)
      return true
    end,
  }):find()
end

local dashboard = {
  { 'f', icon = '', 'Files', M.dashboard_files },
  { 'p', icon = '', 'Projects', M.pick_project },
  { 'c', icon = '', 'Config', function()
    vim.cmd.edit(vim.fn.stdpath('config') .. '/init.lua')
  end },
  { 'u', icon = '󰊳', 'Update', '<cmd>Lazy update<CR>' },
  { 'q', icon = '', 'Quit', '<cmd>quit<CR>' },
}

-- Build compact labels to place each shortcut before its name.
function M.dashboard_shortcuts()
  local labels = {}
  local letters = 'abcdefghilmnopqrstuvwxyz'
  for _, item in ipairs(dashboard) do
    local key, label = item[1], item[2]
    table.insert(labels, item.icon .. '[' .. key .. ']' .. label)
    letters = letters:gsub(key, '') -- Reserve dashboard keys.
  end

  vim.api.nvim_create_autocmd('FileType', {
    group = vim.api.nvim_create_augroup('DashboardKeys', { clear = true }),
    pattern = 'dashboard',
    callback = function(args)
      for _, item in ipairs(dashboard) do
        vim.keymap.set('n', item[1], item[3], {
          buffer = args.buf, desc = item[2], silent = true, nowait = true,
        })
      end
    end,
  })
  return { { desc = table.concat(labels, '    ') } }, letters
end

return M
