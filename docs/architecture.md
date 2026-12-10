# Configuration layout

- `quickshell/caelestia/`: laptop-reference shell at upstream `ef5f7656`, with links to personal integration sources.
- `customisations/shell/`: shared components, integration hooks, upstream baseline and feature patches. Use `scripts/shell-customisations.py` to check or reconstruct them.
- `customisations/standalone/`: personal Lua, scripts, monitor preferences and supporting config; `links.json` lists the original paths.
- `install.py`: copies resolved files into the home configuration with timestamped backups. Editing the checkout does not change the running desktop.

The desktop was aligned with laptop commit `74b6f80`. Shared changes include
native wallpaper playback, notification ownership, sidebar corner click,
window opacity, scratchpad history and new Files windows.

## Desktop differences

Preserve these when bringing in future laptop changes:

- `caelestia/hypr-user.lua`: DP-3 main and rotated DP-2, both 1440p/144 Hz, US keyboard, cursor/workspace placement and automatic HDR disabled.
- `caelestia/monitors/DP-2/shell.json`: secondary bar excluded and secondary lock disabled; no laptop eDP-1 preferences.
- `caelestia/my-shortcuts.lua`: right Win/right Alt scratchpad controls plus desktop terminal, session, utilities, OCR and Print aliases.
- `quickshell/caelestia-cheatsheet/refresh.py`: desktop shortcut presentation without touchpad section.
- `caelestia/cli.json`: GTK colour post-hook and recording CPU fallback/3840×2160.
- `caelestia/shell.json`, lock files/templates and `hypr/hyprland/execs.lua`: desktop preferences, external Hyprlock/Hypridle integration and GTK colours.
- `customisations/desktop-build-dependencies.json`: preserved desktop build pins including Qt 6.12.1; these describe the previous build inputs, not compatibility proof for the new runtime.

## Runtime and verification

`caelestia/runtime.json` selects shell `ef5f7656` and CLI `cd85cd7b`.
`bin/qs` and `bin/caelestia` both use `runtime.py`, which puts the selected
runtime binaries ahead of old desktop wrappers. It expects matching native modules under
`~/.local/share/caelestia/runtime/ef5f7656/qml` and a CLI under
`cli/lib/pythonX.Y/site-packages`. The old desktop runtime under
`~/.local/share/caelestia-custom` cannot be substituted directly.
The PC may also require its locally rebuilt Quickshell for the installed Qt.
Build/compile against the selected modules before installation or activation.
Laptop activation and test reports are historical evidence for that machine.

Source checks:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
lua tests/test_shortcuts.lua "$PWD/caelestia"
node tests/test_bar_and_scratchpads.js
```

Compile QML using `tests/check_shell_qml.py` only after staging the matching
runtime. No desktop deployment is implied by source tests.
