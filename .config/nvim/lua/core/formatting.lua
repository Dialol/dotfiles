local api = vim.api
local M = {}

-- Send buffer contents over stdin so formatters never edit the file directly.
local function run(cmd, path, input)
  local result = vim.system(cmd, {
    cwd = vim.fs.dirname(path),
    stdin = input,
    text = true,
  }):wait(5000)
  if result.code ~= 0 or not result.stdout then
    local message = vim.trim(result.stderr or '')
    error(cmd[1] .. ': ' .. (message ~= '' and message or 'код выхода ' .. result.code), 0)
  end
  if not result.stdout:find('%S') and input:find('%S') then
    error(cmd[1] .. ': получен пустой результат', 0)
  end
  return result.stdout
end

local function python(path, input)
  local sorted = run({
    'ruff', 'check', '--select', 'I001', '--fixable', 'I001', '--fix-only',
    '--no-unsafe-fixes', '--no-cache', '--stdin-filename', path, '-',
  }, path, input)
  return run({ 'ruff', 'format', '--no-cache', '--stdin-filename', path, '-' }, path, sorted)
end

local function prettier(path, input)
  return run({ 'prettier', '--no-config', '--stdin-filepath', path }, path, input)
end

local function shell(path, input)
  return run({ 'shfmt', '-i', '2', '--filename', path }, path, input)
end

local formatters = {
  python = python,
  javascript = prettier,
  javascriptreact = prettier,
  typescript = prettier,
  typescriptreact = prettier,
  html = prettier,
  css = prettier,
  json = prettier,
  jsonc = prettier,
  markdown = prettier,
  yaml = prettier,
  ['yaml.docker-compose'] = prettier,
  sh = shell,
  bash = shell,
  lua = function(path, input)
    return run({
      'stylua', '--verify', '--indent-type', 'Spaces', '--indent-width', '2',
      '--quote-style', 'AutoPreferSingle', '--stdin-filepath', path, '-',
    }, path, input)
  end,
  go = function(path, input)
    return run({ 'gofmt' }, path, input)
  end,
  dockerfile = function(path, input)
    return run({ 'dockerfmt', '-i', '2' }, path, input)
  end,
  sql = function(path, input)
    -- Skip SQL templates because sql-formatter cannot parse Airflow's Jinja expressions.
    if input:find('{{', 1, true) or input:find('{%', 1, true) or input:find('{#', 1, true) then
      return input
    end
    return run({ 'sql-formatter' }, path, input)
  end,
}

local function apply(buf, formatter)
  local path = api.nvim_buf_get_name(buf)
  if path == '' or vim.bo[buf].buftype ~= '' or not vim.bo[buf].modifiable or vim.bo[buf].binary then
    return
  end
  local tick = api.nvim_buf_get_changedtick(buf)
  local input = table.concat(api.nvim_buf_get_lines(buf, 0, -1, false), '\n') .. '\n'
  if not input:find('%S') then
    return
  end
  local output = formatter(path, input)
  if output:sub(-1) ~= '\n' then
    output = output .. '\n'
  end
  if output == input or tick ~= api.nvim_buf_get_changedtick(buf) then
    return
  end

  -- Apply changes from the bottom up to keep line numbers stable.
  local lines = vim.split(output, '\n', { plain = true })
  local changes = vim.text.diff(input, output, { result_type = 'indices' })
  for i = #changes, 1, -1 do
    local from, count, new_from, new_count = unpack(changes[i])
    local start = count == 0 and from or from - 1
    local replacement = new_count == 0 and {} or vim.list_slice(lines, new_from, new_from + new_count - 1)
    if i < #changes then
      vim.cmd.undojoin()
    end
    api.nvim_buf_set_lines(buf, start, start + count, true, replacement)
  end
end

local function format(buf, manual)
  local ft = vim.bo[buf].filetype
  local formatter = formatters[ft]
  if manual and not formatter then
    vim.lsp.buf.format({ bufnr = buf, async = false })
    return
  end
  if formatter then
    local ok, err = pcall(apply, buf, formatter)
    if not ok then
      vim.notify('Форматирование пропущено. ' .. tostring(err), vim.log.levels.WARN)
    end
  end
end

function M.current()
  format(api.nvim_get_current_buf(), true)
end

api.nvim_create_autocmd('BufWritePre', {
  group = api.nvim_create_augroup('FormatOnSave', { clear = true }),
  desc = 'Format supported files on save',
  callback = function(args)
    if not vim.b[args.buf].format_disabled then
      format(args.buf, false)
    end
  end,
})

api.nvim_create_user_command('FormatDisable', function()
  vim.b.format_disabled = true
end, { desc = 'Disable format on save for this buffer' })

api.nvim_create_user_command('FormatEnable', function()
  vim.b.format_disabled = false
end, { desc = 'Enable format on save for this buffer' })

return M
