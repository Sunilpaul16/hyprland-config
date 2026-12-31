import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def main():
    manifest = json.loads((ROOT / "customisations/shell/manifest.json").read_text())
    with tempfile.TemporaryDirectory(prefix="cq-") as directory:
        temporary = Path(directory)
        config = temporary / "config"
        shutil.copytree(ROOT / "quickshell/caelestia", config)
        (config / "original-shell.qml").write_bytes((config / "shell.qml").read_bytes())
        sources = sorted(p for p in config.rglob("*.qml") if p.name != "original-shell.qml")
        paths = ["qs:@/qs/" + ("original-shell.qml" if p == config / "shell.qml" else p.relative_to(config).as_posix()) for p in sources]
        imports = sorted({match for p in sources for match in re.findall(r"^import (qs[.][\w.]+)", p.read_text(), re.MULTILINE)})
        runner = """import QtQuick
import Quickshell
IMPORTS
ShellRoot {
    settings.watchFiles: false
    Component.onCompleted: Qt.callLater(() => {
        let failures = 0;
        for (const path of PATHS) {
            const component = Qt.createComponent(path, Component.PreferSynchronous);
            if (component.status !== Component.Ready) {
                console.log("COMPILE_ERROR", path, component.errorString());
                failures++;
            }
        }
        console.log("COMPILE_RESULT", PATHS.length, failures);
        Qt.quit();
    })
}
""".replace("PATHS", json.dumps(paths)).replace("IMPORTS", "\n".join(
            f"import {name} as Check{index}" for index, name in enumerate(imports)))
        (config / "shell.qml").write_text(runner)
        runtime = temporary / "run"
        runtime.mkdir(mode=0o700)
        display = os.environ.get("WAYLAND_DISPLAY")
        if not display:
            raise SystemExit("Run this compilation check from a Wayland session.")
        if not display.startswith("/"):
            display = str(Path(os.environ["XDG_RUNTIME_DIR"]) / display)
        environment = {
            **os.environ,
            "HOME": str(temporary),
            "QT_QPA_PLATFORM": "wayland",
            "WAYLAND_DISPLAY": display,
            "XDG_RUNTIME_DIR": str(runtime),
            "XDG_CONFIG_HOME": str(temporary / "xdg"),
            "XDG_STATE_HOME": str(temporary / "state"),
            "XDG_CACHE_HOME": str(temporary / "cache"),
        }
        executable = os.environ.get("CAELESTIA_CHECK_QS", "qs")
        result = subprocess.run([executable, "--no-color", "-p", str(config)],
                                env=environment, capture_output=True, text=True, timeout=25)
        output = result.stdout + result.stderr
        print(output)
        if result.returncode or "Quickshell was built against Qt" in output or f"COMPILE_RESULT {len(paths)} 0" not in output:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
