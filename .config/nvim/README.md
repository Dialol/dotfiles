# Neovim for Arch Linux

A Lua configuration for Neovim 0.13.0 with a custom dark theme, a project dashboard, Telescope search, LSP completion and formatting on save.

[Setup](#setup) · [Languages](#languages) · [Keybindings](#keybindings) · [Configuration](#configuration) · [Troubleshooting](#troubleshooting)

## Setup

1. Install the system tools on Arch Linux. The configuration uses `/bin/zsh` and the system clipboard. This example assumes Wayland.

   ```sh
   sudo pacman -S --needed neovim git lazygit zsh ripgrep fd curl unzip tar base-devel tree-sitter-cli nodejs npm go python wl-clipboard
   ```

2. Select a Nerd Font in your terminal for dashboard and file icons. On X11, use a clipboard provider such as `xclip` instead of `wl-clipboard`.
3. Back up any existing configuration. Place this directory at `~/.config/nvim` so that `init.lua`, `colors/`, `lua/`, `.luarc.json` and `lazy-lock.json` are directly inside it.
4. Start `nvim` with internet access. Leave it open while lazy.nvim downloads plugins, Mason installs tools and Tree-sitter builds missing parsers. Check progress with `:Lazy`, `:Mason` and `:TSLog`.
5. Restart Neovim after installation. Open a source file and run `:checkhealth vim.lsp` to see which servers attached.

The lockfile records plugin revisions. Neovim, system packages and Mason tools have separate versions. Use `:Lazy restore` to restore the plugin revisions in the lockfile.

## Languages

| Files | Language servers | Formatter on save |
| --- | --- | --- |
| Python, including Airflow DAGs | `pyright`, `ruff` | Ruff sorts imports and formats code |
| JavaScript, TypeScript, JSX, TSX | `ts_ls` | Prettier |
| HTML, CSS | `html`, `cssls` | Prettier |
| JSON, JSONC | `jsonls` | Prettier |
| YAML | `yamlls` | Prettier |
| Docker Compose | `docker_compose_language_service`, `yamlls` | Prettier |
| Dockerfile | `dockerls` | dockerfmt |
| Go | `gopls` | gofmt from Go |
| SQL | `sqls` | sql-formatter |
| Lua | `lua_ls` | StyLua |
| Shell scripts | `bashls` | shfmt |
| Markdown | — | Prettier |

- Pyright uses `.venv/bin/python` when it exists and is executable in the project root.
- Compose detection covers `compose.yml`, `compose.yaml`, `docker-compose.yml` and `docker-compose.yaml`.
- Prettier runs with `--no-config`. Project Prettier configuration files are ignored.
- SQL files containing Jinja markers such as `{{ ds }}` are skipped. SQL inside Python strings is left to the Python formatter.
- `:FormatDisable` pauses automatic formatting for the current buffer. `:FormatEnable` resumes it. Manual formatting remains available. A formatter error produces a warning and lets the save continue.

## Keybindings

**Space** is the leader key. Press keys in sequence, for example `Space f t`. Pause after a prefix to see which-key hints. Shortcuts use Normal mode unless a different mode is listed.

### Dashboard

| Key | Action |
| --- | --- |
| `f` | Find files in the current directory |
| `p` | Choose a project from the visible subdirectories of `~/Documents` |
| `c` | Edit `init.lua` |
| `u` | Update plugins with lazy.nvim |
| `q` | Quit |

### Files and search

| Keys | Action |
| --- | --- |
| `Space w w` | Save the current file |
| `Space q q` | Quit the current window and discard unsaved changes if the buffer closes |
| `Space f n` | Open a new empty buffer |
| `Space f f` / `Space f t` | Find files / search text in the current directory |
| `Space f g` / `Space f /` | Find files under the home directory / filesystem root |
| `Space f b` / `Space f h` | Search open buffers / help tags |
| `Space e` / `Space e e` | Toggle the file tree without moving focus / toggle with default focus behavior |
| `Backspace` in the tree | Move the tree root to its parent |
| `Space o` | Toggle the symbol outline |
| `Ctrl+\` | Toggle the terminal from Normal, Insert or Terminal mode |

Home and root searches include hidden and ignored files but skip `.git`, `.cache` and `node_modules`. Root search also excludes `/proc`, `/sys`, `/dev` and `/run`.

### Windows and buffers

| Keys | Action |
| --- | --- |
| `Space w _` / `Space w -` | Split vertically / horizontally |
| `Space w` then `h`, `j`, `k`, `l` or an arrow | Focus the adjacent window |
| `Ctrl+Left` / `Ctrl+Right` | Increase / decrease window width |
| `Ctrl+Up` / `Ctrl+Down` | Increase / decrease window height |
| `Tab` / `Shift+Tab` | Next / previous buffer |
| `Space b n` / `Space b p` | Next / previous buffer |
| `Space x` or `Space b d` | Close the current buffer |
| Click a buffer tab / click its `×` | Select / close a buffer. A dot marks unsaved changes |

### Editing and completion

| Keys | Action |
| --- | --- |
| `Space /` | Toggle a comment on the current line |
| `Space / c` | Toggle comments on a Visual selection or follow with a motion in Normal mode |
| `ic` | Select the surrounding comment block in Visual or operator-pending mode |
| `f` / `F`, `t` / `T` | Use Hop to jump to or just before a character on the current line, forward or backward |
| `Ctrl+Space` / `Ctrl+e` in Insert mode | Open / dismiss completion |
| `Tab` / `Shift+Tab` during completion | Select the next / previous suggestion or move through snippet fields |
| `Enter` during completion | Confirm the selected suggestion or accept the first one |
| `Ctrl+d` / `Ctrl+f` during completion | Scroll documentation up / down |

### Language tools and diagnostics

| Keys | Action |
| --- | --- |
| `K` / `gd` / `Space c a` | Show LSP documentation / go to definition / choose a code action with mini.pick |
| `Space l K` / `Space l g d` / `Space l A` | Alternate keys for the same built-in LSP actions |
| `Space l g t` / `Space l g i` / `Space l g r` | Go to type definition / implementation / references |
| `Space l r n` | Rename a symbol |
| `Space Ctrl+s` | Show signature help |
| `Space l F` | Format the buffer, falling back to LSP for unlisted filetypes |
| `Space l e` / `Space l q` | Show diagnostic details / open the diagnostic list |
| `Space l d` / `Space l D` | Jump to the previous / next diagnostic |

### Git

Press `Space g g` to open LazyGit in a floating terminal for the current file's repository.
In NvimTree the selected path determines the repository. In an empty buffer the working directory is used.
Save edits first so Git can see them. Press `?` for help or `q` to quit LazyGit.
Press `Ctrl+\` in the shell or LazyGit to hide its window and keep the process running. Use `Ctrl+\` from the editor to reopen the shell or `Space g g` to reopen LazyGit for the same worktree.

| Keys | Action |
| --- | --- |
| `Space g g` | Open LazyGit |
| `Space g d` | View changes in Diffview, including unresolved merge conflicts |
| `Space g s` | Find changed files in Telescope |
| `Space g c` | Browse the current branch's commit history |
| `Space g f` | Follow the selected file's history across renames |
| `Space g b` | Compare a selected branch with HEAD without checking it out |
| `Space g q` | Close the current Diffview tab |

In Diffview, press `Enter` on a file to inspect it. During a merge, select a conflicted file
and use `[x` and `]x` to navigate conflicts. Review the result before saving and staging it.
Branch comparisons show committed snapshots. Use `Space g d` for local edits.

These mappings are available in buffers attached to Gitsigns.

| Keys | Action |
| --- | --- |
| `[c` / `]c` | Previous / next hunk |
| `Space h s` / `Space h r` | Stage / reset a hunk or Visual selection |
| `Space h S` / `Space h R` | Stage / reset changes in the entire buffer |
| `Space h p` / `Space h i` | Preview a hunk in a popup / inline |
| `Space h b` | Show full blame information for the current line |
| `Space h d` / `Space h D` | Show a diff / compare with the previous revision |
| `Space h q` / `Space h Q` | Open the quickfix list for this buffer / all changed files |
| `Space t b` / `Space t d` / `Space t w` | Toggle line blame / deleted lines / word diff |
| `ih` | Select a hunk in Visual or operator-pending mode |

## Configuration

| Path | What to change |
| --- | --- |
| `init.lua` | Startup order, leader keys and active colorscheme |
| `colors/theme.lua` | Palette, syntax colors, diagnostics and plugin highlights |
| `lua/core/configs.lua` | Indentation, clipboard, line numbers and editor behavior |
| `lua/core/plugins.lua` | Plugin list and loading rules |
| `lua/core/mappings.lua` | Global, dashboard and plugin shortcuts |
| `lua/core/formatting.lua` | Formatter commands and save behavior |
| `lua/plugins/mason.lua` | Language servers and standalone tools to install |
| `lua/plugins/lsp.lua` | Pyright, Ruff, YAML, code action picker and LSP attachment |
| `lua/plugins/buffline.lua` | Clickable buffer tabs and unsaved change markers |
| `lua/plugins/toggleterm.lua` | Built-in terminal and per-worktree LazyGit sessions |
| `lua/plugins/treesitter.lua` | Parser list and highlighting |

## Troubleshooting

- **Telescope** — The captured Plenary revision can trigger a `vim.F.if_nil` warning on Neovim 0.13 after opening a picker. Check the first file in each traceback with `:checkhealth vim.deprecated`.
- **Missing suggestions** — Open a source file, enter Insert mode once, then check `:CmpStatus` and `:checkhealth vim.lsp`.
- **Missing server or formatter** — Check `:Mason` and `:MasonLog`. For Go, check `:echo executable('gofmt')`. A result of `1` means Neovim can find it.
- **Unexpected highlighting** — Check `:set filetype?`, `:checkhealth nvim-treesitter` and `:TSLog`.
- **Startup errors** — Review `:messages` and `:checkhealth`.
