local ts = require('nvim-treesitter')

ts.setup({
  install_dir = vim.fn.stdpath('data') .. '/site',
})

-- Neovim ships with Lua and Markdown parsers. nvim-treesitter maps
-- JSX, TSX and JSONC filetypes to their parsers.
local parsers = {
  'python',
  'html',
  'css',
  'javascript',
  'typescript',
  'tsx',
  'json',
  'bash',
  'go',
  'sql',
  'yaml',
  'dockerfile',
}

local function highlight(buf)
  -- Keep the default highlighting and indentation if no parser is available.
  pcall(vim.treesitter.start, buf)
end

vim.api.nvim_create_autocmd('FileType', {
  group = vim.api.nvim_create_augroup('TreesitterHighlight', { clear = true }),
  callback = function(args)
    highlight(args.buf)
  end,
})

-- Install only missing parsers.
local installed = ts.get_installed('parsers')
local missing = vim.tbl_filter(function(lang)
  return not vim.list_contains(installed, lang)
end, parsers)

if #missing > 0 then
  ts.install(missing):await(vim.schedule_wrap(function(err, ok)
    if err or not ok then
      vim.notify(
        'Tree-sitter: проверь установку парсеров через :TSLog',
        vim.log.levels.WARN
      )
    end
    for _, buf in ipairs(vim.api.nvim_list_bufs()) do
      if vim.api.nvim_buf_is_loaded(buf) then
        local lang = vim.treesitter.language.get_lang(vim.bo[buf].filetype)
        if vim.list_contains(missing, lang) then
          highlight(buf)
        end
      end
    end
  end))
end
