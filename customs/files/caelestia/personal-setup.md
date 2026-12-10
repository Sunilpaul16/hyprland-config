# Restored laptop-caelestia customisations

Source: ~/hyprland-caelestia, branch desktop-caelestia, based on origin/laptop-caelestia at 2e18346.
Adaptation details: ~/hyprland-caelestia/DESKTOP-ADAPTATION.md.
Activate: ~/.local/bin/activate-desktop-setup (from your desktop terminal).

Top-right 20x20 corner click toggles the sidebar. Super+/ opens the shortcut cheatsheet.
Super+B toggles the bar. Super+T opens the custom wallpaper picker.
Super+Shift+T chooses a random wallpaper. Wallpapers live in ~/Pictures/Wallpapers.
Night light runs at 5200K from 19:00 to 07:00, with its toggle in Settings > Services.
DP-3 controls video playback on both monitors; the same video plays on all outputs.
Native touchpad gestures restored. The optional two-finger Files navigation plugin is
not built on this machine; see the branch README for its build instructions.

The installer completed file copying and cheatsheet generation. Its final systemd
reload was unavailable in the agent sandbox; the activation script performs that step.
Existing Oh My Zsh, Powerlevel10k, wallpapers and runtime state were preserved.
