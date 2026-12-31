require('mason').setup()

require('mason-lspconfig').setup({
  ensure_installed = {
    'pyright',
    'ruff',
    'bashls',
    'cssls',
    'html',
    'lua_ls',
    'ts_ls',
    'gopls',
    'sqls',
    'dockerls',
    'docker_compose_language_service',
    'yamlls',
    'jsonls',
  },
  automatic_enable = true,
})

-- Install standalone formatters separately from language servers.
local registry = require('mason-registry')
local missing = vim.tbl_filter(function(name)
  return not registry.is_installed(name)
end, { 'prettier', 'stylua', 'shfmt', 'sql-formatter', 'dockerfmt' })

if #missing > 0 then
  registry.refresh(function()
    for _, name in ipairs(missing) do
      if registry.has_package(name) then
        local package = registry.get_package(name)
        if not package:is_installed() and not package:is_installing() then
          package:install()
        end
      end
    end
  end)
end

