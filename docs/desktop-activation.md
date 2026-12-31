# Desktop activation — 2026-12-10

Aligned with laptop commit `74b6f80`; shell/native modules are pinned to
`ef5f76563998a05d7a5dd3106975829b06e84af0`, CLI to
`cd85cd7b543bee784eaaf0bfb9ae2bd39d136ffb`.

Installed runtime: `/home/spaul36/.local/share/caelestia/runtime/ef5f7656`.
Reused Quickshell `4f508be5`, previously built against system Qt 6.12.1.
Both user launchers route through the runtime selector. The runtime contains
its own Quickshell binary; old launchers cannot override its module paths.

## Verification

- 26 Python tests, 40 Lua checks and 48 JavaScript checks passed. JavaScript checks used VS Code's bundled Node via `ELECTRON_RUN_AS_NODE=1 /usr/share/code/code`.
- Native modules built successfully from the pinned upstream Git checkout.
- All 288 shell QML files compiled against the staged runtime.
- One live shell instance; 22 mapped Caelestia libraries all came from the selected runtime.
- Hyprland configuration errors empty. Both desktop monitors retained resolution, refresh, position and rotation.
- Wallpaper, brightness, night-light, drawer listing and scratchpad listing IPC responded. DP-2 reported 0.83 brightness.
- Current video wallpaper selection and enabled wallpaper preference preserved.
- Startup logged one `imageanalyser: analyse: image is null` warning. No QML startup errors observed.
- Physical shortcut interactions, suspend/resume, locking and reboot were not tested.

## Backup and rollback

Complete pre-activation backup: `/home/spaul36/.local/state/caelestia-config-backups/pre-activation-20261210-233024`.
The installer also created its own timestamped backup alongside it, including
configuration and Caelestia state. The old runtime under
`~/.local/share/caelestia-custom` remains available.

For rollback, stop Caelestia first, preserve the new configuration separately,
then restore the backup's `.config/hypr`, `.config/caelestia`, both Quickshell
configuration directories, `.local/bin/qs`, `.local/bin/caelestia` and
`.local/state/caelestia`. Reload Hyprland and start the old shell using the
restored launcher. Dunst was masked by the installer; undo that only if restoring
a configuration that deliberately uses Dunst instead of Caelestia notifications.

## Build evidence

Ignored `build/` contains `shell-source` and `cli-ef5f7656-source` checkouts,
`desktop-ef5f7656` CMake build, `staged-ef5f7656` runtime, build/install logs,
`desktop-qml-check.log`, `desktop-activation.log` and activation metadata.
Upstream CMake was configured with `ENABLE_MODULES=extras;plugin`,
`INSTALL_QMLDIR=qml`, `INSTALL_LIBDIR=lib/caelestia`, the pinned Git revision and
`VERSION=2.5.0`. Rebuild modules when changing the shell baseline. Validate QML
with the selected runtime, not the system modules.

## Second-output recovery after reboot

After reboot, DP-2 appeared enlarged/distorted despite reporting the saved
1440p/144 Hz, scale 1 and portrait transform. Cursor zoom was 1. Captures of DP-2
timed out while DP-3 captured normally. Hyprland's rolling log showed repeated
Aquamarine atomic DRM commit failures (`Invalid argument`) during mode setting,
including fallback modes. Reapplying 144 Hz, trying 120 Hz and stopping the shell
did not recover it. Disabling DP-2 through `hl.monitor`, then enabling it with
its original mode/layout recovered capture. The shell was restarted and the
resulting 1440×2560 screenshot showed the terminal at normal scale. The boot-time
trigger remained unconfirmed at that audit; no persistent workaround was added then.

The same failure recurred on 2026-12-31 with Hyprland 0.57.2, Aquamarine
0.16.0 and NVIDIA 580.196.11. DP-2 reported the correct mode, scale and transform,
but repeated atomic commit failures coincided with roughly 99% Hyprland CPU.
Disabling DP-2 and re-enabling it with `disabled = false` restored rendering;
CPU measured 11% over five seconds, with no new compositor log entries, and a
temporary capture completed at 1440×2560. The user confirmed recovery.

Upstream [discussion #16720](https://github.com/hyprwm/Hyprland/discussions/16720)
reports the same symptoms on 0.57.2 and successful cold boots with
`supports_hdr = -1` set before startup. The affected DP-2 rule now includes that
setting, retaining its original mode and layout. Automatic HDR was already off;
this additionally disables advertised HDR support for that output. This is a
targeted mitigation for the suspected HDR metadata path, not confirmation of
the exact rejected DRM property on this machine. The upstream metadata fix is
[Aquamarine PR #477](https://github.com/hyprwm/aquamarine/pull/477).
Prevention across a fresh login or reboot remains to be verified.
