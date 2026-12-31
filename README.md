# Arch Linux · Hyprland dotfiles

A two-monitor Wayland desktop with a Rofi launcher, custom Waybar menus, Kitty, Zsh, tmux and Neovim. The files mirror the layout of a user's home directory. The desktop uses US and Russian keyboard layouts.

[Install](#installation) · [Restore one app](#restore-one-app) · [Desktop](#desktop) · [Rofi](#rofi) · [Waybar](#waybar) · [Kitty and Zsh](#kitty-and-zsh) · [tmux](#tmux) · [Neovim](#neovim) · [Thunar](#thunar) · [Zathura](#zathura) · [btop](#btop) · [Troubleshooting](#troubleshooting)

> **Compatibility** — The desktop was captured on Hyprland **0.54.3** and Neovim **0.12.1**. The saved [hyprland.conf](.config/hypr/hyprland.conf) uses Hyprlang. [Hyprland 0.55 introduced Lua](https://wiki.hypr.land/0.55.0/configuring/start/) and deprecated this format. On a Lua setup, keep your current compositor configuration and use the individual app instructions below. Renaming a .conf file to .lua will not convert it.

## Installation

Start with an installed Arch system, a normal user with sudo access, networking and working graphics drivers. Use Bash for the commands below. Only package installation and system service management require sudo. This is a manual setup. There is no install.sh in this snapshot.

### 1. Get the files

If you already have this directory, open it in a terminal and skip the clone. Otherwise, once this snapshot has been published, use a fresh destination.

```bash
sudo pacman -Syu --needed git rsync
git clone https://github.com/Dialol/dotfiles.git "$HOME/dotfiles-arch"
cd "$HOME/dotfiles-arch"
```

Run the remaining commands from the directory containing this README. Review the shell scripts before installing. [VERSIONS.md](VERSIONS.md) lists the versions found on the original machine.

### 2. Choose the components

On a fresh system, install the groups you need. The first command performs a full Arch upgrade. On a machine already running the legacy desktop, review the proposed upgrade before proceeding because it may change Hyprland versions.

**Shell, terminal and utilities**

```bash
sudo pacman -Syu --needed git rsync zsh tmux kitty btop wl-clipboard \
  ttf-jetbrains-mono ttf-jetbrains-mono-nerd ttf-inconsolata \
  thunar exo gvfs tumbler zathura zathura-pdf-mupdf
```

**Desktop and popovers**

```bash
sudo pacman -S --needed hyprland xorg-xwayland swaybg rofi waybar \
  xdg-desktop-portal-hyprland xdg-desktop-portal-gtk hyprpolkitagent \
  xcursor-vanilla-dmz adwaita-icon-theme inter-font python python-gobject gtk3 gtk-layer-shell \
  networkmanager libnm nm-connection-editor bluez bluez-utils \
  pipewire pipewire-audio pipewire-pulse wireplumber libpulse
pacman -Q hyprland
```

**Editor, Git and language tooling**

```bash
sudo pacman -S --needed neovim lazygit base-devel ripgrep fd curl wget \
  unzip zip tar gzip tree-sitter-cli nodejs npm go python git zsh wl-clipboard
```

- **Browser** — The desktop shortcut and `chrome` alias expect `google-chrome-stable`. To use Chromium, install `chromium` and change the executable in both the Hyprland binding and the alias in your home directory.
- **Screen lock** — Configure and test hyprlock or swaylock separately to enable the lock button. The sleep action does not lock the screen.
- **Audio** — The sound menu uses `pactl`. Review any proposed replacement of an existing PulseAudio setup before confirming.

### 3. Prepare the user session

The saved .zshrc loads Oh My Zsh with the alanpeabody theme and Git plugin. Keep an existing installation. If the directory is absent, install the framework without running its interactive installer.

```bash
if [ ! -e "$HOME/.oh-my-zsh" ]; then
  git clone --depth 1 https://github.com/ohmyzsh/ohmyzsh.git "$HOME/.oh-my-zsh"
fi
test -r "$HOME/.oh-my-zsh/oh-my-zsh.sh" && echo "Oh My Zsh ready"
```

On a fresh setup using NetworkManager and Bluetooth, enable the services you need. Skip NetworkManager if another service already manages your connection. Switching managers can interrupt a remote session.

```bash
sudo systemctl enable --now NetworkManager.service
sudo systemctl enable --now bluetooth.service
```

### 4. Preview and copy the full desktop

Use this route only with a compatible Hyprland setup. For an existing desktop or a Lua configuration, skip to [Restore one app](#restore-one-app). Close apps that save preferences on exit. Work from a TTY outside the graphical session so Hyprland cannot reload a partially copied configuration.

The following Bash function selects the home files listed in [.gitignore](.gitignore). Run it and the preview in the same shell you will use for installation. Review the proposed changes and check for symlinks in existing targets.

```bash
sync_dotfiles() {
  sed -nE 's@^!/(\.(config/.*|local/.*|zshrc|tmux\.conf))$@\1@p' .gitignore |
    rsync -rtci "$@" --files-from=- ./ "$HOME/"
}
sync_dotfiles --dry-run
```

If the preview looks right, run the following block once. It creates a private backup directory for replaced files and leaves unrelated files alone. Keep the printed path for recovery.

```bash
backup=$(mktemp -d "$HOME/dotfiles-backup.XXXXXXXX") &&
  echo "Backup directory is $backup" &&
  sync_dotfiles --backup --backup-dir="$backup"
```

Repeat the preview before editing machine-specific settings. It should report no pending file changes.

```bash
sync_dotfiles --dry-run
test -x "$HOME/.config/rofi/launchers/type-4/launcher.sh" && echo "Launcher ready"
```

If an archive lost the executable bit, restore it with `chmod u+x ~/.config/rofi/launchers/type-4/launcher.sh`. Copies are independent. Keep the source until you have tested a complete login.

### 5. Adapt the desktop before login

Edit `~/.config/hypr/hyprland.conf` in your home directory. The saved profile expects two specific outputs. If the names or modes differ, replace **both** monitor lines with this fallback and comment out the initial `hyprctl --batch` line that names the old outputs.

```ini
monitor = ,preferred,auto,1
```

Check the Chrome executable and the keyboard layouts. If your session has no graphical authentication agent, start one such as hyprpolkitagent for privileged desktop actions. The saved config does not start one explicitly.

The copied .zshrc runs `exec start-hyprland` when Zsh starts on tty1 with no DISPLAY. Comment out that block before changing shells if you use a display manager or want manual startup. Test the session first from another local TTY.

```bash
start-hyprland
```

Inside Kitty, inspect the running session. Verify output names and refresh rates, open the launcher and try each Waybar menu.

```bash
hyprctl configerrors
hyprctl monitors
nmcli device status
pactl info
```

Once the session works, make Zsh the login shell if desired. Log out and back in for the change to take effect.

```bash
chsh -s /bin/zsh
```

### 6. Start Neovim

Open `nvim` with internet access. Check `:Lazy` for plugins, `:Mason` for language tools and `:TSLog` for parsers. Restart after downloads finish. Open a source file, enter Insert mode and check `:CmpStatus` and `:checkhealth vim.lsp`. Use `:Lazy restore` to return to the plugin revisions in [lazy-lock.json](.config/nvim/lazy-lock.json).

## Restore one app

Install rsync and the relevant dependency group above first. For example, restore Neovim while keeping your desktop and shell intact. Preview with the first command. The remaining commands back up replaced files. Extra files already in the target directory remain in place.

```bash
rsync -rtcin --mkpath .config/nvim/ "$HOME/.config/nvim/"

backup=$(mktemp -d "$HOME/nvim-backup.XXXXXXXX") &&
  echo "Backup directory is $backup" &&
  rsync -rtci --mkpath --backup --backup-dir="$backup" .config/nvim/ "$HOME/.config/nvim/"
```

| Component | Paths relative to the home directory |
| --- | --- |
| Hyprland | [.config/hypr](.config/hypr/) and [.config/wallpapers](.config/wallpapers/). Check every autostart command and launcher path |
| Waybar | [.config/waybar](.config/waybar/) including the menus directory, CSS and palette |
| Rofi | [.config/rofi](.config/rofi/) including the launcher and apps.rasi |
| Kitty | [.config/kitty](.config/kitty/) and [.config/colors](.config/colors/). Requires /bin/zsh |
| Zsh | [.zshrc](.zshrc) and [.local/bin/env](.local/bin/env). Install Oh My Zsh separately |
| tmux | [.tmux.conf](.tmux.conf) |
| Neovim | [.config/nvim](.config/nvim/) including hidden .luarc.json and the lockfile |
| Other apps | [Thunar](.config/Thunar/), [Zathura](.config/zathura/) and [btop](.config/btop/) |

**Rollback** — For a full desktop backup, preview `rsync -rtcin "$backup/" "$HOME/"`. For the Neovim-only example, the destination is `"$HOME/.config/nvim/"` instead. Use the actual saved directory if the shell variable has expired. After checking the preview, remove the `n` flag to restore the previous files. Newly added files did not have earlier copies and must be reviewed separately. This does not undo package, service or login shell changes.

## Shortcut notation

`+` means hold the keys together. Spaces separate successive keys. Super is the Windows key. Uppercase letters in Neovim and tmux sequences mean Shift. The tables describe this configuration unless a row or section is marked as a default.

## Desktop

[hyprland.conf](.config/hypr/hyprland.conf) starts swaybg and Waybar. DP-1 starts on the left at 2560×1440, 179.88 Hz and HDMI-A-1 on the right at 2560×1440, 60 Hz. Both use scale 1. Workspaces 1 and 2 start on the left and right respectively. They can move between monitors.

| Shortcut | Action |
| --- | --- |
| Super + Enter / Q | Open Kitty / close the focused window |
| Super + Space | Toggle the Rofi app launcher. Type to filter, Enter to launch, Esc to cancel |
| Super + C / E | Open Google Chrome Stable / Thunar |
| Super + X / F | Open the power menu / toggle fullscreen |
| Super + H, J, K, L or arrows | Focus left, down, up or right |
| Super + left / right drag | Move / resize a window |
| Super + 1–9 | Bring that workspace to the focused monitor |
| Super + Shift + 1–9 | Move the active window to a workspace |
| Alt + Space | Switch US and Russian layouts |

### Keyboard layouts

Hyprland switches between US and Russian with `Alt+Space` using `grp:alt_space_toggle`. The launcher uses `Super+Space`. The legacy swaykbdd autostart entry is for Sway and is unnecessary for these shortcuts.

## Rofi

The [launcher](.config/rofi/launchers/type-4/launcher.sh) toggles Rofi. [apps.rasi](.config/rofi/launchers/type-4/apps.rasi) lists desktop applications by name with fuzzy matching and no icons. The [global configuration](.config/rofi/config.rasi) defines the editing keys.

| Keys | Action |
| --- | --- |
| Type a name, then Enter or Ctrl+J | Launch the selected application |
| Esc or Ctrl+G | Cancel |
| Up / Down, Page Up / Page Down | Navigate results by row or page |
| Home / End | First / last result |
| Ctrl+Space | Copy the selected entry into the input |
| Ctrl+W | Clear the search text |
| Ctrl+A / Ctrl+E | Move to the beginning / end of the input |
| Ctrl+Left / Ctrl+Right | Move by word |
| Ctrl+Backspace | Remove the previous word |
| Ctrl+U / Ctrl+K | Delete to the beginning / end of the input |
| Ctrl+V | Paste clipboard text |
| Alt+S | Take a screenshot of the menu |

## Waybar

[Waybar settings](.config/waybar/config) call [Python GTK menus](.config/waybar/menus/). The bar uses style.css and palette.css. The popovers use menus/style.css.

| Control | Left click | Other controls |
| --- | --- | --- |
| Workspace | Switch workspace | |
| Task | Activate window | Right click closes it |
| Clock | Open calendar | Arrows or scroll change months, Home returns to today |
| Wi-Fi | Scan, choose a network and connect | Right click opens network settings |
| Bluetooth | Scan, pair and manage devices | Right click opens settings |
| Sound | Adjust outputs, inputs and apps | Right click toggles mute, scroll changes volume by 5% |
| Power | Lock, sleep, log out, restart or shut down | Sleep does not lock the screen. Lock requires hyprlock or swaylock |

Esc closes a popover. In the calendar, Left and Page Up go back a month, Right and Page Down go forward, and Home jumps to today. Wi-Fi uses NetworkManager and the interface pattern `wl*`. Bluetooth uses BlueZ. The sound panel exposes application routing and device profiles when the audio server offers them.

## Kitty and Zsh

[Kitty](.config/kitty/kitty.conf) starts /bin/zsh, uses JetBrains Mono at 12 pt and imports [the terminal palette](.config/colors/colors.conf). Background opacity is set to 0.02. The terminal is intentionally very transparent.

| Keys | Action | Source |
| --- | --- | --- |
| Ctrl+H or Backspace | Send the DEL byte | Custom |
| Ctrl+Shift+C / V | Copy selection / paste clipboard | Kitty default |
| Ctrl+Shift+Enter / W | New Kitty window in the current tab / close window | Kitty default |
| Ctrl+Shift+T / Q | New tab / close tab | Kitty default |
| Ctrl+Shift+Left / Right | Previous / next tab | Kitty default |
| Ctrl+Shift+H | Open scrollback | Kitty default |
| Ctrl+Shift+Plus / Minus / Backspace | Increase / decrease / reset font size | Kitty default |

The [Zsh configuration](.zshrc) loads ~/.local/bin into PATH. Run `alias gst` to check what the installed Oh My Zsh Git plugin defines. The private SSH alias and Git identity are intentionally excluded.

| Command | Expansion or purpose |
| --- | --- |
| `chrome` | Start Google Chrome Stable on Wayland at scale 1 |
| `gst` / `gd` | Git status / unstaged diff |
| `glog` | Compact decorated commit graph |
| `ga` / `gco` | Git add / checkout |
| `gl` / `gp` | Git pull / push |

## tmux

Start with `tmux new -s work`. Use `tmux ls` to list sessions and `tmux attach -t work` to reconnect. Windows and panes start at 1. Mouse support starts enabled.

Press **Ctrl+B** or **Ctrl+A**, release it, then use a key below. For example, Ctrl+A followed by `_` puts two shells side by side. These are [configured bindings](.tmux.conf) unless marked as defaults.

### Sessions and windows

| After prefix | Action |
| --- | --- |
| Ctrl+C | Create a session |
| Ctrl+F | Switch to a session by name |
| Shift+Tab | Return to the last session |
| d / s | Detach / choose a session (defaults) |
| c / w | Create a window / open the window tree (defaults) |
| 1–9 / comma | Select a numbered window / rename the current window (defaults) |
| Tab | Return to the last window |
| Ctrl+H / Ctrl+L | Previous / next window. Kitty maps Ctrl+H to Backspace, which can intercept this binding |
| Ctrl+Shift+H / Ctrl+Shift+L | Swap the window left / right if the terminal sends distinct keys |
| Ctrl+A | Forward the second prefix to a nested session |
| ? | Show the active bindings (default) |

The usual `n` and `p` window navigation bindings are removed. Lowercase `p` pastes a buffer here.

### Panes and clipboard

| After prefix | Action |
| --- | --- |
| - | Split into top and bottom panes |
| _ | Split into left and right panes |
| h / j / k / l | Focus left / down / up / right |
| H / J / K / L | Resize by two cells in that direction |
| < / > | Swap with the previous / next pane |
| z | Zoom or restore a pane (default) |
| m / M | Enable / disable mouse mode |
| Enter | Enter copy mode |
| b / p / P | List buffers / paste / choose a buffer |
| e / r / y | Edit local config / reload / export the buffer. These hooks refer to external tmux variables or clipboard helpers that may be missing |

In **vi copy mode**, use `v` to begin selection, `Ctrl+V` for a rectangle, `H` and `L` for line boundaries, `y` to copy and `Esc` to cancel. No prefix is needed inside copy mode. Check `tmux show-window-options -gv mode-keys` if these keys behave differently. The file defines vi keys without forcing vi mode.

**Ctrl+L without a prefix clears the display and tmux history.** To reload without the external helper, use `tmux source-file ~/.tmux.conf` in a running session.

## Neovim

[Editor configuration](.config/nvim/README.md) · [Mappings](.config/nvim/lua/core/mappings.lua) · [Theme](.config/nvim/colors/theme.lua) · [Formatters](.config/nvim/lua/core/formatting.lua)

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

### NvimTree

With focus in the tree, press `f`, type part of a name and press Enter to finish filtering. Press `F` to clear the filter. To jump to visible text without filtering, use the built-in `/name` search followed by `n` or `N`.

| Tree keys | Action |
| --- | --- |
| Enter / q | Open a node / close the tree |
| Ctrl+V / Ctrl+X / Ctrl+T | Open in a vertical split / horizontal split / new tab |
| H / R | Toggle hidden files / refresh |
| a / r | Create / rename |
| g? | Show active NvimTree bindings |

These are plugin defaults. Backspace is a local override. The tree tracks the focused file and shows dotfiles initially.

### Windows and buffers

| Keys | Action |
| --- | --- |
| `Space w _` / `Space w -` or `Ctrl+W _` / `Ctrl+W -` | Split vertically / horizontally |
| `Space w` then `h`, `j`, `k`, `l` or an arrow | Focus the adjacent window |
| `Ctrl+Left` / `Ctrl+Right` | Increase / decrease window width |
| `Ctrl+Up` / `Ctrl+Down` | Increase / decrease window height |
| `Tab` / `Shift+Tab` | Next / previous buffer |
| `Space b n` / `Space b p` | Next / previous buffer |
| `Space x` or `Space b d` | Close the current buffer |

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
| `K` / `gd` / `Space c a` | Show documentation / go to definition / show code actions with Lspsaga |
| `Space l K` / `Space l g d` / `Space l A` | Use Neovim's built-in hover / definition / code actions |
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
The regular terminal remains on `Ctrl+\`. No custom LazyGit theme is required.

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

### Formatting on save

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

## Thunar

[accels.scm](.config/Thunar/accels.scm) records the standard shortcuts as comments. [Open Terminal Here](.config/Thunar/uca.xml) is a custom context menu action. It runs exo-open with the selected directory and uses the preferred terminal emulator.

| Default keys | Action |
| --- | --- |
| Ctrl+L / Ctrl+F | Enter a path / search |
| Alt+Up / Alt+Home | Parent / home directory |
| Ctrl+H | Show or hide dotfiles |
| Ctrl+T / Ctrl+W / Ctrl+N | New tab / close tab / new window |
| F2 / F3 / F5 | Rename / toggle split view / reload |

## Zathura

| [Configured keys](.config/zathura/zathurarc) | Action |
| --- | --- |
| f / o | Toggle fullscreen / document index |
| Up / Down | Scroll up / down |
| Left / Right | Previous / next page |
| + or = / - | Zoom in / out |
| 0 | Reset zoom to 100% |
| F1 / F2 | One / two pages per row |

## btop

Run `btop` to see CPU, memory, network and process panels. The [saved settings](.config/btop/btop.conf) select the kyli0x theme, a transparent background and a two-second refresh interval. Vim keys are disabled. Use the standard `Esc` menu, `h` for help, `f` to filter processes and `q` to quit.

## Troubleshooting

| Symptom | First check |
| --- | --- |
| Desktop starts with sample bindings | Check `hyprctl version` and `hyprctl configerrors`. Verify which config format the session reads |
| A display is missing | Compare `hyprctl monitors all` with both monitor lines and the startup workspace command |
| No application menu | Run `bash ~/.config/rofi/launchers/type-4/launcher.sh` from Kitty and inspect the theme path |
| Missing icons | Check `fc-match "JetBrainsMono Nerd Font"` and restart the affected application after installing fonts |
| A Waybar menu closes immediately | Run `/usr/bin/python3 -B ~/.config/waybar/menus/wifi.py` inside the Wayland session. Substitute bluetooth.py, dates.py, sound.py or power.py as needed |
| Network or audio controls are empty | Check `nmcli device status`, `systemctl status bluetooth` and `pactl info` for the affected service |
| Neovim cannot find a formatter | Inspect `:MasonLog`, `:messages` and `:checkhealth`. Go formatting requires gofmt from the Go package |
| A key behaves differently in tmux | Compare `tmux list-keys` with Kitty mappings and check the active key table |

## Maintaining the snapshot

The [.gitignore](.gitignore) uses an allowlist. Add each new file under .config or .local with an explicit path such as `!/.config/example/settings.conf`. Review new files for secrets. Keep credentials, private keys, local Git identity and personal application state outside the repository.
