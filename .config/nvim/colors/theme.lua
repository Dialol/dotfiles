vim.cmd('highlight clear')
vim.o.termguicolors = true
vim.o.background = 'dark'
vim.g.colors_name = 'theme'

-- Palette
local c = {
  none       = 'NONE',
  foreground = '#F0E6DF',
  background = '#211924',
  surface    = '#302730',
  selection  = '#51435F',
  reference  = '#392F45',
  search     = '#59436B',
  menuSelect = '#514052',

  purple     = '#C4A0F6',
  blue       = '#82B4FF',
  lightblue  = '#B5DDF7',
  cyan       = '#97C9E4',
  green      = '#98E88A',
  red        = '#E58B89',
  orange     = '#FFB86C',
  yellow     = '#FFD580',
  turquoise  = '#78DCE8',
  pink       = '#F5A9D0',

  gray       = '#9899A3',
  darkgray   = '#746874',
  comment    = '#A3B5A6',

  error      = '#C75050',
  errorUnderline = '#B83B46',
  warning    = '#B83B46',
  info       = '#89B4FA',
  hint       = '#94E2D5',
  muteblue   = '#89AEC9',
}

-- Define a highlight group
local function hl(group, opts)
  vim.api.nvim_set_hl(0, group, opts)
end

-- =========================================================
-- Neovim UI
-- =========================================================

hl('TabLine',     { fg = c.lightblue, bg = c.none })
hl('TabLineSel',  { fg = c.purple, bg = c.none, bold = true })
hl('TabLineFill', { bg = c.none })

hl('Normal',       { fg = c.foreground, bg = c.none })
hl('NormalNC',     { fg = c.foreground, bg = c.none })
hl('NormalFloat',  { fg = c.foreground, bg = c.none })
hl('FloatBorder',  { fg = c.purple, bg = c.none })
hl('FloatTitle',   { fg = c.purple, bold = true })

hl('LineNr',       { fg = c.darkgray })
hl('CursorLineNr', { fg = c.yellow, bold = true })
hl('CursorLine',   { bg = c.surface })
hl('CursorColumn', { bg = c.surface })
hl('ColorColumn',  { bg = c.none })
hl('SignColumn',   { bg = c.none })

hl('Visual',       { bg = c.selection })
hl('Search',       { bg = c.search })
hl('IncSearch',    { bg = c.search })
hl('CurSearch',    { bg = c.search, bold = true })
hl('MatchParen',   { fg = c.yellow, bold = true })

hl('WinSeparator', { fg = c.darkgray })
hl('EndOfBuffer',  { fg = c.darkgray })
hl('NonText',      { fg = c.darkgray })
hl('Whitespace',   { fg = c.darkgray })

hl('StatusLine',   { fg = c.foreground, bg = c.surface })
hl('StatusLineNC', { fg = c.gray, bg = c.surface })

-- =========================================================
-- Base syntax highlighting
-- =========================================================

hl('Comment',     { fg = c.comment, italic = true })
hl('String',      { fg = c.green })
hl('Character',   { fg = c.green })
hl('Number',      { fg = c.orange })
hl('Float',       { fg = c.orange })
hl('Boolean',     { fg = c.orange })
hl('Constant',    { fg = c.lightblue })

hl('Identifier',  { fg = c.lightblue })
hl('Function',    { fg = c.blue })
hl('Keyword',     { fg = c.purple })
hl('Statement',   { fg = c.purple })
hl('Conditional', { fg = c.purple })
hl('Repeat',      { fg = c.purple })
hl('Exception',   { fg = c.purple })
hl('Include',     { fg = c.purple })

hl('Operator',    { fg = c.cyan })
hl('Delimiter',   { fg = c.gray })
hl('Type',        { fg = c.turquoise })
hl('Structure',   { fg = c.yellow })
hl('Special',     { fg = c.pink })
hl('PreProc',     { fg = c.purple })

-- =========================================================
-- Tree-sitter
-- =========================================================

-- Variables
hl('@variable',                     { fg = c.lightblue })
hl('@variable.builtin',             { fg = c.red })
hl('@variable.parameter',           { fg = c.lightblue })
hl('@variable.parameter.reference', { fg = c.lightblue })
hl('@variable.member',              { fg = c.lightblue })
hl('@property',                     { fg = c.lightblue })
hl('@module',                       { fg = c.lightblue })

-- Functions
hl('@function',             { fg = c.blue })
hl('@function.call',        { fg = c.blue })
hl('@function.method',      { fg = c.blue })
hl('@function.method.call', { fg = c.blue })
hl('@function.builtin',     { fg = c.red })

-- Keywords
hl('@keyword',             { fg = c.purple })
hl('@keyword.function',    { fg = c.purple })
hl('@keyword.return',      { fg = c.purple })
hl('@keyword.import',      { fg = c.purple })
hl('@keyword.conditional', { fg = c.purple })
hl('@keyword.repeat',      { fg = c.purple })
hl('@keyword.exception',   { fg = c.purple })
hl('@keyword.operator',    { fg = c.purple })

-- Strings
hl('@string',        { fg = c.green })
hl('@string.escape', { fg = c.pink })
hl('@string.regexp', { fg = c.green })

-- Numbers and booleans
hl('@number',           { fg = c.orange })
hl('@number.float',     { fg = c.orange })
hl('@boolean',          { fg = c.orange })
hl('@constant',         { fg = c.lightblue })
hl('@constant.builtin', { fg = c.orange })

-- Types and classes
hl('@type',         { fg = c.yellow })
hl('@type.builtin', { fg = c.turquoise })
hl('@constructor',  { fg = c.yellow })
hl('@attribute',    { fg = c.pink })

-- Operators and delimiters
hl('@operator',              { fg = c.cyan })
hl('@punctuation.delimiter', { fg = c.cyan })
hl('@punctuation.bracket',   { fg = c.gray })
hl('@punctuation.special',   { fg = c.pink })

-- Comments
hl('@comment',         { fg = c.comment, italic = true })
hl('@comment.todo',    { fg = c.yellow, bold = true })
hl('@comment.warning', { fg = c.warning, bold = true })
hl('@comment.error',   { fg = c.error, bold = true })

-- Lua
hl('@constructor.lua', { fg = c.gray })
hl('@constant.lua',    { fg = c.lightblue })

-- Python
hl('@constructor.python', { fg = c.yellow })

-- =========================================================
-- LSP
-- =========================================================

hl('@lsp.type.class',     { fg = c.yellow })
hl('@lsp.type.function',  { fg = c.blue })
hl('@lsp.type.method',    { fg = c.blue })
hl('@lsp.type.variable',  { fg = c.lightblue })
hl('@lsp.type.parameter', { fg = c.lightblue })
hl('@lsp.type.property',  { fg = c.lightblue })
hl('@lsp.type.namespace', { fg = c.lightblue })

-- Symbol references
hl('LspReferenceText',  { bg = c.reference })
hl('LspReferenceRead',  { bg = c.reference })
hl('LspReferenceWrite', { bg = c.reference })

-- =========================================================
-- Diagnostics
-- =========================================================

hl('DiagnosticError', { fg = c.error })
hl('DiagnosticWarn',  { fg = c.warning })
hl('DiagnosticInfo',  { fg = c.info })
hl('DiagnosticHint',  { fg = c.hint })

hl('DiagnosticVirtualTextError', { fg = c.error, italic = true })
hl('DiagnosticSignError', { fg = c.error })
hl('DiagnosticUnderlineError', {
  underline = true,
  sp = c.errorUnderline,
})

hl('DiagnosticUnderlineWarn', {
  undercurl = true,
  sp = c.warning,
})

-- =========================================================
-- Completion menu
-- =========================================================

hl('Pmenu',      { fg = c.foreground, bg = c.surface })
hl('PmenuSel',   { fg = c.foreground, bg = c.menuSelect })
hl('PmenuSbar',  { bg = c.surface })
hl('PmenuThumb', { bg = c.gray })

hl('CmpItemAbbr',         { fg = c.foreground })
hl('CmpItemAbbrMatch',    { fg = c.blue, bold = true })
hl('CmpItemKindFunction', { fg = c.blue })
hl('CmpItemKindMethod',   { fg = c.blue })
hl('CmpItemKindVariable', { fg = c.lightblue })
hl('CmpItemKindClass',    { fg = c.yellow })
hl('CmpItemKindKeyword',  { fg = c.purple })
hl('CmpItemKindSnippet',  { fg = c.green })
hl('CmpItemMenu',         { fg = c.gray })

-- =========================================================
-- Git
-- =========================================================

hl('GitSignsAdd',    { fg = c.green })
hl('GitSignsChange', { fg = c.blue })
hl('GitSignsDelete', { fg = c.red })

-- =========================================================
-- NvimTree
-- =========================================================

-- Background and file names
hl('NvimTreeNormal',   { fg = c.lightblue, bg = c.none })
hl('NvimTreeNormalNC', { fg = c.lightblue, bg = c.none })

-- Directories
hl('NvimTreeRootFolder',        { fg = c.purple, bold = true })
hl('NvimTreeFolderName',        { fg = c.purple })
hl('NvimTreeOpenedFolderName',  { fg = c.purple, bold = true })
hl('NvimTreeEmptyFolderName',   { fg = c.purple })
hl('NvimTreeSymlinkFolderName', { fg = c.purple })

-- Directory icons
hl('NvimTreeFolderIcon',       { fg = c.purple })
hl('NvimTreeOpenedFolderIcon', { fg = c.purple })
hl('NvimTreeClosedFolderIcon', { fg = c.purple })

-- Tree arrows and guides
hl('NvimTreeFolderArrowOpen',   { fg = c.gray })
hl('NvimTreeFolderArrowClosed', { fg = c.gray })
hl('NvimTreeIndentMarker',      { fg = c.darkgray })

-- Files
hl('NvimTreeExecFile',    { fg = c.lightblue })
hl('NvimTreeSpecialFile', { fg = c.lightblue })
hl('NvimTreeImageFile',   { fg = c.lightblue })
hl('NvimTreeSymlink',     { fg = c.lightblue })

-- Git
hl('NvimTreeGitDirty',   { fg = c.orange })
hl('NvimTreeGitNew',     { fg = c.green })
hl('NvimTreeGitDeleted', { fg = c.red })
hl('NvimTreeGitIgnored', { fg = c.darkgray })

-- Current line
hl('NvimTreeCursorLine', { bg = c.surface })

-- =========================================================
-- Dashboard
-- =========================================================

-- Day of the week
hl('DashboardHeader', { fg = c.muteblue, bold = true })

-- Shortcuts
hl('DashboardShortCut',     { fg = c.blue })
hl('DashboardShortCutIcon', { fg = c.purple })

-- Recent projects
hl('DashboardProjectTitle',     { fg = c.purple, bold = true })
hl('DashboardProjectTitleIcon', { fg = c.purple })
hl('DashboardProjectIcon',      { fg = c.lightblue })
hl('DashboardRecentProjectIcon',{ fg = c.lightblue })

-- Recent files
hl('DashboardMruTitle', { fg = c.purple, bold = true })
hl('DashboardMruIcon',  { fg = c.purple })
hl('DashboardFiles',    { fg = c.lightblue })

-- Footer
hl('DashboardFooter', { fg = c.comment, italic = true })

-- HTML, JSX and TSX
hl('@tag',           { fg = c.purple })
hl('@tag.builtin',   { fg = c.purple })
hl('@tag.attribute', { fg = c.blue })
hl('@tag.delimiter', { fg = c.gray })

-- CSS selectors, properties and directives
hl('@type.css',              { fg = c.purple })
hl('@constant.css',          { fg = c.blue })
hl('@property.css',          { fg = c.lightblue })
hl('@keyword.directive.css', { fg = c.purple })
hl('@keyword.modifier.css',  { fg = c.pink })

-- JavaScript and TypeScript share the default function and variable colors.
hl('@keyword.type',        { fg = c.purple })
hl('@keyword.modifier',    { fg = c.purple })
hl('@keyword.coroutine',   { fg = c.purple })
hl('@string.special.url',  { fg = c.cyan, underline = true })
hl('@property.json',       { fg = c.lightblue })

-- Markdown
hl('@markup.heading',       { fg = c.purple, bold = true })
hl('@markup.heading.1',     { fg = c.purple, bold = true })
hl('@markup.heading.2',     { fg = c.blue, bold = true })
hl('@markup.heading.3',     { fg = c.green, bold = true })
hl('@markup.heading.4',     { fg = c.orange, bold = true })
hl('@markup.heading.5',     { fg = c.pink, bold = true })
hl('@markup.heading.6',     { fg = c.cyan, bold = true })
hl('@markup.strong',        { fg = c.yellow, bold = true })
hl('@markup.italic',        { fg = c.pink, italic = true })
hl('@markup.strikethrough', { fg = c.gray, strikethrough = true })
hl('@markup.raw',           { fg = c.green })
hl('@markup.raw.block',     { fg = c.lightblue })
hl('@markup.link',          { fg = c.purple })
hl('@markup.link.label',    { fg = c.blue })
hl('@markup.link.url',      { fg = c.cyan, underline = true })
hl('@markup.list',          { fg = c.purple })
hl('@markup.list.checked',  { fg = c.green })
hl('@markup.list.unchecked', { fg = c.orange })
hl('@markup.quote',         { fg = c.comment, italic = true })
