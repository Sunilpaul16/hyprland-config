import QtQuick
import Quickshell
import qs.services

Scope {
    InternalIpc.Handler {
        target: "picker"

        function openSave(): void {
            Quickshell.execDetached(["python3", Quickshell.env("HOME") + "/.config/caelestia/screenshot-save.py", "--region"]);
        }

        function open(): void {
            Quickshell.execDetached(["python3", Quickshell.env("HOME") + "/.config/caelestia/screenshot-save.py", "--region", "--edit"]);
        }
    }
}
