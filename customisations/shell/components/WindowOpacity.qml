pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import Quickshell.Io
import Caelestia.I18n
import Caelestia.Services
import qs.modules.nexus.common

SliderRow {
    id: root

    property real windowOpacity: 1

    FileView {
        id: opacityConfig

        path: Quickshell.env("HOME") + "/.config/caelestia/hypr-vars.lua"
        blockWrites: true
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            const match = text().match(/\bwindowOpacity\s*=\s*([0-9.]+)/);
            root.windowOpacity = match ? Math.max(0, Math.min(1, Number(match[1]))) : 0.95;
        }
        onSaved: {
            reloadHypr.pending = true;
            if (!reloadHypr.running) {
                reloadHypr.pending = false;
                reloadHypr.running = true;
            }
        }
        onSaveFailed: Toaster.toast(Tr.tr("Could not save window opacity"), Tr.tr("Check your Hyprland user configuration"), "error")
    }

    Process {
        id: reloadHypr

        property bool pending: false
        command: ["hyprctl", "reload"]
        onExited: (exitCode, exitStatus) => {
            if (exitCode !== 0)
                Toaster.toast(Tr.tr("Could not apply window opacity"), Tr.tr("Hyprland reload failed"), "error");
            if (pending) {
                pending = false;
                running = true;
            }
        }
    }

    icon: "opacity"
    label: Tr.tr("Window opacity")
    valueLabel: Math.round(value * 100) + "%"
    value: root.windowOpacity
    enabled: opacityConfig.loaded
    onMoved: v => {
        const value = Math.round(Math.max(0, Math.min(1, v)) * 100) / 100;
        const source = opacityConfig.text();
        const setting = /\bwindowOpacity\s*=\s*[0-9.]+/;
        const updated = setting.test(source)
            ? source.replace(setting, "windowOpacity = " + value.toFixed(2))
            : source.replace(/return\s*\{/, "return {\n    windowOpacity = " + value.toFixed(2) + ",");
        if (updated === source)
            return;
        root.windowOpacity = value;
        opacityConfig.setText(updated);
    }
}
