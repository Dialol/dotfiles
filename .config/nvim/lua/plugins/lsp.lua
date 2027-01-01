-- Match Pyright's position encoding when both servers attach to Python.
vim.lsp.config('ruff', {
  capabilities = { general = { positionEncodings = { 'utf-16' } } },
  init_options = { settings = { logLevel = 'warn' } },
})

-- Recognize Go templates supported by gopls.
vim.filetype.add({ extension = { gotmpl = 'gotmpl' } })

-- GitLab and Helm files use plain YAML here. Compose has its own filetype.
vim.lsp.config('yamlls', {
  filetypes = { 'yaml', 'yaml.docker-compose' },
})

-- Use the Python interpreter from the project virtual environment.
vim.lsp.config("pyright", {
    
    before_init = function(_, config)
        if not config.root_dir then
            return
        end

        local python_path = vim.fs.joinpath(
            config.root_dir, ".venv", "bin", "python"
        )
        
        if vim.fn.executable(python_path) == 1 then
            config.settings.python.pythonPath = python_path
        end
    end,
  settings = {
    python = {
      analysis = {
        autoImportCompletions = true,
        useLibraryCodeForTypes = true,
        autoSearchPaths = true,
        importFormat = "absolute",
        typeCheckingMode = "basic",
        diagnosticMode = "workspace"
      }
    }
  }
})


-- Use the existing mini.nvim picker only for LSP code actions.
local default_select = vim.ui.select
local pick = require('mini.pick')
pick.setup()
vim.ui.select = function(items, opts, on_choice)
  if not opts or opts.kind ~= 'codeaction' then
    return default_select(items, opts, on_choice)
  end

  return pick.ui_select(items, opts, on_choice, {
    window = { config = {
      relative = 'cursor', anchor = 'NW', row = 1, col = 0,
      border = 'rounded', width = math.min(72, vim.o.columns - 2),
      height = math.min(#items, 10),
    } },
  })
end

local highlight_group = vim.api.nvim_create_augroup("lsp_document_highlight", {
  clear = true,
})

vim.api.nvim_create_autocmd("LspAttach", {
  callback = function(args)
    local client = vim.lsp.get_client_by_id(args.data.client_id)
    local bufnr = args.buf
    if not client then
      return
    end

    require('core.mappings').lsp(bufnr)

    -- Pyright may attach after the first InsertEnter event.
    if client:supports_method("textDocument/completion", bufnr) then
      vim.schedule(function()
        if not vim.api.nvim_buf_is_loaded(bufnr)
          or not vim.lsp.buf_is_attached(bufnr, client.id) then
          return
        end

        vim.api.nvim_buf_call(bufnr, function()
          vim.api.nvim_exec_autocmds("InsertEnter", {
            group = "cmp_nvim_lsp",
            modeline = false,
          })
        end)
      end)
    end

    -- Refresh handlers for this buffer only.
    if client:supports_method("textDocument/documentHighlight", bufnr) then
      vim.api.nvim_clear_autocmds({
        group = highlight_group,
        buf = bufnr,
      })

      vim.api.nvim_create_autocmd("CursorHold", {
        group = highlight_group,
        buf = bufnr,
        callback = vim.lsp.buf.document_highlight,
        desc = "Highlight References",
      })

      vim.api.nvim_create_autocmd("CursorMoved", {
        group = highlight_group,
        buf = bufnr,
        callback = vim.lsp.buf.clear_references,
        desc = "Clear References",
      })
    end
  end,
})

-- Diagnostics
vim.diagnostic.config({
  virtual_text = true,
  signs = {
    text = {
      [vim.diagnostic.severity.ERROR] = "",
      [vim.diagnostic.severity.WARN] = "",
      [vim.diagnostic.severity.INFO] = "",
      [vim.diagnostic.severity.HINT] = "",
    }
  },
  underline = true,
  update_in_insert = false,
  severity_sort = true,
})


