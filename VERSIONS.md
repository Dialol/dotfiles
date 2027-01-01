# Version snapshot

Captured on 2027-01-01 from the installed Arch system.

[arch-packages.txt](arch-packages.txt) lists all 887 locally registered packages, including dependencies and software unrelated to the desktop. Use the [installation guide](README.md) to choose packages. The inventory records versions for comparison. It contains no package archives and cannot roll back the system.

## Desktop and development tools

| Arch package | Version or revision |
| --- | --- |
| adwaita-icon-theme | `51.0-1` |
| aquamarine | `0.16.0-2` |
| base-devel | `1-2` |
| bluez | `5.88-1` |
| bluez-utils | `5.88-1` |
| btop | `1.4.8-1` |
| curl | `8.24.0-1` |
| exo | `4.20.0-2` |
| fd | `10.5.2-1` |
| git | `2.98.0-1` |
| go | `2:1.27.5-1` |
| google-chrome | `138.0.7204.168-1` |
| gtk-layer-shell | `0.10.1-1` |
| gtk3 | `1:3.24.52-2` |
| gzip | `1.15-1` |
| hyprland | `0.57.2-6` |
| kitty | `0.51.1-1` |
| libnm | `1.58.1-3` |
| libpulse | `17.0+r134+g77d25a1e6-2` |
| linux | `7.3.11.arch1-2` |
| mesa | `1:26.3.3-1` |
| neovim | `0.13.0-1` |
| networkmanager | `1.58.1-3` |
| nm-connection-editor | `1.36.0-2` |
| nodejs | `26.15.1-1` |
| npm | `12.2.3-1` |
| pipewire | `1:1.6.12-1` |
| pipewire-audio | `1:1.6.12-1` |
| pipewire-pulse | `1:1.6.12-1` |
| python | `3.14.10-1` |
| python-gobject | `3.58.2-1` |
| ripgrep | `16.0.0-1` |
| rofi | `2.1.2-1` |
| rsync | `3.5.3-1` |
| swaybg | `1.2.2-1` |
| swaykbdd | `1.4-1` |
| tar | `1.35-5` |
| telegram-desktop | `7.5.4-1` |
| thunar | `4.20.11-1` |
| tmux | `3.8_b-1` |
| tree-sitter-cli | `0.26.9-1` |
| ttf-jetbrains-mono-nerd | `3.5.1-2` |
| unzip | `6.0-23` |
| waybar | `0.16.0-3` |
| wget | `1.25.0-6` |
| wireplumber | `0.5.21-1` |
| wl-clipboard | `1:2.3.0-1` |
| xcursor-vanilla-dmz | `0.4.5.3-1` |
| xdg-desktop-portal-gtk | `1.15.3-2` |
| xfconf | `4.20.0-2` |
| xorg-xwayland | `26.1.0-1` |
| zathura | `2026.12.22-1` |
| zathura-pdf-mupdf | `2026.12.23-1` |
| zip | `3.0-14` |
| zsh | `5.9.3-2` |

## User-installed tools

| Tool | Version or revision |
| --- | --- |
| LazyGit (local Go build) | `v0.69.0+dirty` |
| Oh My Zsh | `85eb471f60886ff4344dc7ede65b247640ccb287` |

## Neovim

All 26 plugin commits in [lazy-lock.json](.config/nvim/lazy-lock.json) matched the installed checkouts at capture time. Run `:Lazy restore` to restore those commits. Mason tools and Tree-sitter parsers update independently.

### Mason

Versions come from the installed package receipts.

| Package | Version or revision |
| --- | --- |
| bash-language-server | `5.8.1` |
| css-lsp | `4.10.0` |
| docker-compose-language-service | `1.0.0` |
| dockerfile-language-server | `0.15.0` |
| dockerfmt | `v1.0.0` |
| gopls | `v0.25.0` |
| html-lsp | `4.10.0` |
| json-lsp | `4.10.0` |
| lua-language-server | `3.19.4` |
| prettier | `3.10.3` |
| pyright | `1.1.414` |
| ruff | `0.17.8` |
| shfmt | `v3.15.0` |
| sql-formatter | `15.10.1` |
| sqls | `v0.2.48` |
| stylua | `v2.7.0` |
| typescript-language-server | `6.1.0` |
| yaml-language-server | `2.0.0` |

### Tree-sitter

These are the locally recorded parser revisions. Neovim also provides built-in parsers.

| Parser | Version or revision |
| --- | --- |
| bash | `a06c2e4415e9bc0346c6b86d401879ffb44058f7` |
| css | `dda5cfc5722c429eaba1c910ca32c2c0c5bb1a3f` |
| dockerfile | `971acdd908568b4531b0ba28a445bf0bb720aba5` |
| go | `v0.25.2` |
| html | `7112154f8297daeacebb8b87e4487362ce35bb0c` |
| javascript | `58404d8cf191d69f2674a8fd507bd5776f46cb11` |
| json | `254c42a6476413b776221e03982ac8ae159eeb72` |
| python | `v0.25.0` |
| sql | `3330a4b0ae331221b0ff9264224e8310acddc384` |
| tsx | `75b3874edb2dc714fb1fd77a32013d0f8699989f` |
| typescript | `75b3874edb2dc714fb1fd77a32013d0f8699989f` |
| yaml | `53883504a69172b4d9e94684ebeacf0b53dc1d83` |
