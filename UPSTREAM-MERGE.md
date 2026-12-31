# Active upstream update — 2026-12-31

Source baseline: `30089ef7a068ed8e810dfe990715fd2bd4a6a44f`, 52 commits beyond
`ef5f7656`. The update was activated on the desktop on December 31.

After reboot, two crashes occurred in `IconImageProvider::requestPixmap` through
Qt's background image reader while the native colour analyser also requested
themed icons. The `icon-loading` patch makes icon rendering synchronous across
the shell and file dialog. Media previews retain background loading. All 304
QML files compile and the 36 Python tests pass. The fixed shell starts and
answers IPC; reboot remains untested after this fix. The ten changed live files
are backed up under
`~/.local/state/caelestia-config-backups/icon-loading-20261231-200428`.

Retained features include the corner click, scratchpad history and labels,
manual Wi-Fi scans, scheduled night light, window opacity, Settings Escape,
wallpaper shortcut, compact recording controls, disabled source watching and
the existing startup idle-inhibition preference. The old screenshot picker is
archived. Its IPC names now invoke the new region picker and the existing save,
clipboard and Swappy workflow. Standalone shortcuts and monitor settings are
preserved at installation; the runtime adapter supports their old CLI syntax.

Matching native modules were built from the clone at `../shell`. The existing
private Quickshell binary matches Qt 6.12.1; the installed system Quickshell
reports a Qt build mismatch and is not selected by the prepared runtime.
CLI 2.0 and shared `caelestia-lib` remain supplied by system packages.

Build artifacts and logs are under `build/update-30089ef7/`. To rebuild the native
modules with the existing matching Quickshell binary in `runtime/bin/qs`:

```sh
cmake -S ../shell -B build/update-30089ef7/native-build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$PWD/build/update-30089ef7/runtime" \
  -DENABLE_MODULES=plugin -DINSTALL_QMLDIR=qml
cmake --build build/update-30089ef7/native-build --parallel 4
cmake --install build/update-30089ef7/native-build
python3 scripts/update-shell.py --prepare
```

Preparation requires a Wayland session and a new `prepared/` directory. It
compiles all 304 QML files without instantiating the desktop, copies the shell,
three helpers and private runtime, and records file hashes and dependency
versions. Installation refuses changed artifacts or dependency versions.

```sh
python3 scripts/update-shell.py
python3 scripts/update-shell.py --apply
```

The installer backs up the current shell, Caelestia configuration and state,
retains the previous private runtime, and checks drawer IPC after startup. A
startup failure triggers rollback. It also prints an explicit rollback command.
The live corner click, screenshot UI, recording, locking and suspend/resume
still need interaction checks after installation.

# Previous active upstream update — 2026-12-10

The checkout now uses shell `ef5f76563998a05d7a5dd3106975829b06e84af0`,
26 commits beyond the previous baseline. The shell and runtime selector were
activated on 2026-12-10 using matching private modules under
`~/.local/share/caelestia/runtime/ef5f7656`. The existing CLI was retained and the
full dotfiles installer was not run.

## Retained scratchpad behaviour

Workspace detection uses the new type/address fields and upstream Lua escaping.
Last-used names and empty-slot history remain independent of workspace objects,
so empty scratchpads stay reachable. Next/previous cycling, creating a new slot
past the end, open/toggle IPC commands, directional animations and bar labels
are retained. An empty scratchpad does not display the underlying app's name.
The baseline copies, integration sources and nine feature patches were updated
together. All 23 manifest entries now check cleanly.

The remaining upstream changes include Hyprland 0.57 support, lock restoration,
generic face authentication, Bluetooth pairing fixes, image cache fixes, idle
inhibition and utilities/sidebar fixes. No legacy Howdy keys are set in the
tracked shell preferences. CLI `cd85cd7b` is retained because later CLI commits
only change Nix dependency inputs.

## Verification and rollback

- 24 Python tests, 35 Lua shortcut/gesture checks and 48 JavaScript/Lua checks pass.
- All 304 checkout shell files match the generated shell, including custom links.
- Native modules built successfully from `ef5f7656`.
- All 288 QML files compile against those modules and installed Quickshell.
- Live IPC checks passed for populated scratchpad next/previous, new empty-slot
  creation, hide/reopen, empty-slot history and sidebar/utilities open/close.
- Original workspace/focus were restored and temporary test history was cleared
  by restarting the shell. One instance loads the matching private modules, with
  no system Caelestia module mixing, QML startup errors or Hyprland config errors.
- Reboot/login succeeded on kernel `7.3.8-arch1-1`; the Yoga Pro Mouse is
  connected and registered as a Hyprland input device. The earlier HID failure
  followed a kernel upgrade while `7.3.7` was still running; reboot resolved it.
- Remaining cosmetic warnings concern missing battery/mouse icons and `~/.face`.
- Shell/monitor JSON preferences are unchanged. Physical gestures, locking,
  authentication and suspend/resume remain untested on the new shell.
- FFmpeg emits the previously observed missing NVIDIA VDPAU backend warning;
  hardware decoding efficiency was not tested.

Build artifacts and activation evidence are in `/home/spaul16/Projects/caelestia-update-ef5f7656/`:
`runtime/`, `shell/`, `runtime.json`, build/check logs, `activation.json` and
`live-checks.json`. The refreshed rollback backup is
`rollback-20261210-225858/`, containing the previous shell and runtime selector.
The previous `5cbf60e7` installed runtime remains available. To roll back, stop
Caelestia, restore that backup’s `shell/` to `~/.config/quickshell/caelestia` and
`runtime.json` to `~/.config/caelestia/runtime.json`, then run
`python3 ~/.config/caelestia/runtime.py caelestia shell -d`.

## Previous accepted update — 2026-11-10

The following records the previous deployment and its validation, not the
December update.

The update branch accepts upstream shell commit
`5cbf60e7c6dbdd2b94faa5444435b8d9cac7bd46`. All four source conflicts are
resolved. The previous live-tested setup remains committed as `3197e0c` in the
clean `laptop-caelestia` working copy. The accepted update was activated on 2026-11-10; see the native upgrade report.

## Archived and disconnected

| Custom implementation | Upstream replacement / resulting behaviour |
|---|---|
| mpvpaper bridge and wallpaper systemd unit | Native video playback inside the shell |
| Frame cache, generated-name cleanup and custom picker directory | Native wallpaper directory, image/video discovery and moving previews |
| Static/video toggle | Upstream Display wallpaper plus separate play/pause control |
| Custom game-mode wallpaper stop/restore and session flag | Upstream game-mode daemon and RuntimeState; automatic wallpaper pausing is no longer added |
| 20×20 sidebar click target, input region and hover/drag suppression | Upstream sidebar hover, drag and shortcut interactions |
| Old service loader | NightLight initialisation moved into the new shell startup block |

The previous source versions, baseline copies, old feature patches, standalone
wallpaper script/service and live-wallpaper test are preserved under
[`customisations/shell/archive/5cbf60e7/`](customisations/shell/archive/5cbf60e7/README.md).
The archived sources have no active runtime links. `resolution.json` records the
original conflicts and the decision to accept upstream in each case.

## Still connected

Personal app shortcuts and gestures, empty-scratchpad cycling/history, app and
scratchpad bar labels, manual Wi-Fi scanning, screenshot saving, Settings Escape,
cheatsheet and scheduled NightLight remain active in the source configuration.
The small wallpaper-picker shortcut remains, but it opens the native picker.
Super + Shift + T now uses `caelestia wallpaper -r`. Login no longer launches the
old wallpaper script, and the installer no longer installs its systemd unit.

The custom manifest/baseline now records the incoming upstream commit. Twenty-one
active custom source files are now tracked in eight feature patches. Native
wallpaper/game-mode files and the sidebar interaction controller use upstream
source. The corner-click hook was subsequently restored as a separate feature;
see `customisations/SIDEBAR-CORNER.md`.

## Validation and activation status

- 22 Python tests pass, including isolated restore and feature-patch reconstruction.
  The old wallpaper-helper regression tests explicitly target the archived source.
- 35 Lua checks and 36 JavaScript checks pass for retained personal features.
- The source rebuild matches all 300 runtime files; archived-source preservation
  and link checks pass. All 285 runtime QML files pass syntax parsing. These
  checks are separate from executing the new shell.
- Matching native modules were built successfully at upstream `5cbf60e7`, and
  the video-capable CLI was built from `cd85cd7b`. Using those private builds,
  all 285 QML files compiled successfully without instantiating the live shell.
- The private runtime was installed under
  `~/.local/share/caelestia/runtime/5cbf60e7` and the targeted live upgrade passed.
  Native playback/resource release, game-mode restart persistence and retained
  custom-feature interaction checks passed; original preferences were restored.

The new shell is now live. System packages remain available, and the old custom
implementations remain archived and disconnected. See
[`customisations/NATIVE-UPGRADE-REPORT.md`](customisations/NATIVE-UPGRADE-REPORT.md)
for exact versions, test limits and the rollback backup. Build artifacts and
upstream source clones remain outside this dotfiles repository. No push was
performed; the new live test/report files have not been committed.
