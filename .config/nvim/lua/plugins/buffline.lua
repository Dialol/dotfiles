local api = vim.api
local icons = require('nvim-web-devicons')
local M = {}

function M.select(buf, _, button)
  if button == 'm' or button == 'r' then
    M.close(buf)
  elseif api.nvim_buf_is_valid(buf) then
    api.nvim_set_current_buf(buf)
  end
end

function M.close(buf)
  require('mini.bufremove').delete(buf, false)
end

function M.render()
  local tabs, active, seen = {}, 1, {}
  for _, buf in ipairs(api.nvim_list_bufs()) do
    if vim.bo[buf].buflisted then
      local path = api.nvim_buf_get_name(buf)
      local name = vim.fn.fnamemodify(path, ':t')
      if name == '' then name = '[No Name]' end
      seen[name] = (seen[name] or 0) + 1
      tabs[#tabs + 1] = { buf = buf, name = name }
      if buf == api.nvim_get_current_buf() then active = #tabs end
    end
  end

  local function tab(i)
    local buf, name = tabs[i].buf, tabs[i].name
    local icon = icons.get_icon(name, nil, { default = true })
    local suffix = seen[name] > 1 and ' #' .. buf or ''
    local label = ' ' .. icon .. ' ' .. name .. suffix .. (vim.bo[buf].modified and ' ● ' or ' ')
    local group = i == active and 'TabLineSel' or 'TabLine'
    local text = '%#' .. group .. '#%' .. buf .. '@v:lua.BufferTabs.select@'
      .. label:gsub('%%', '%%%%') .. '%X%' .. buf .. '@v:lua.BufferTabs.close@× %X'
    return text, vim.fn.strdisplaywidth(label) + 2
  end

  -- Keep the active buffer visible even when the whole list cannot fit.
  if #tabs == 0 then return '' end
  local current, width = tab(active)
  local parts, first, last = { current }, active, active
  for i = active - 1, 1, -1 do
    local text, size = tab(i)
    if width + size > vim.o.columns - 2 then break end
    table.insert(parts, 1, text)
    first, width = i, width + size
  end
  for i = active + 1, #tabs do
    local text, size = tab(i)
    if width + size > vim.o.columns - 2 then break end
    table.insert(parts, text)
    last, width = i, width + size
  end
  return (first > 1 and '‹' or '') .. table.concat(parts)
    .. '%#TabLineFill#%=' .. (last < #tabs and '›' or '')
end

_G.BufferTabs = M
vim.o.tabline = '%!v:lua.BufferTabs.render()'
vim.o.showtabline = 2
