import json
import os
from pathlib import Path
import sys


def system_command(command):
    if command[0] == "qs":
        return ["/usr/bin/qs", *command[1:]]
    if command[0] != "caelestia":
        return command
    args = command[1:]
    if args[:1] == ["shell"]:
        if args[1:2] in (["-d"], ["-r"], []):
            args = ["shell", "restart" if "-r" in args else "start", *[a for a in args[1:] if a != "-r"]]
        elif args[1:2] not in (["start"], ["restart"], ["stop"], ["log"], ["ipc"], ["--help"], ["-h"]):
            return ["/usr/bin/qs", "-c", "caelestia", "ipc", "call", *args[1:]]
    elif args == ["wallpaper", "-r"]:
        args = ["wallpaper", "random"]
    elif args in (["record"], ["record", "-r"]):
        args = ["record", "toggle", "region" if "-r" in args else "screen"]
    elif args == ["screenshot", "-r"]:
        return [sys.executable, str(Path(__file__).with_name("screenshot-save.py")), "--region", "--edit"]
    return ["/usr/bin/caelestia", *args]


def native_environment(root, current):
    if not (root / "bin/qs").is_file() or not (root / "qml/Caelestia/Scheme/qmldir").is_file():
        raise RuntimeError(f"Incomplete Caelestia runtime under {root}")
    result = dict(current)
    for key in ("QML_IMPORT_PATH", "QML2_IMPORT_PATH", "LD_LIBRARY_PATH", "PYTHONPATH", "CAELESTIA_LIB_DIR"):
        result.pop(key, None)
    result["PATH"] = str(root / "bin") + os.pathsep + result.get("PATH", os.defpath)
    result["QML_IMPORT_PATH"] = str(root / "qml")
    result["LD_LIBRARY_PATH"] = str(root / "qml/Caelestia/lib")
    return result


def environment(root, current):
    for module in ("Multimedia", "State", "Shaders"):
        if not (root / "qml/Caelestia" / module / "qmldir").is_file():
            raise RuntimeError(f"Missing Caelestia runtime module {module} under {root}")
    python_dir = root / f"cli/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages"
    if not (python_dir / "caelestia/__main__.py").is_file():
        raise RuntimeError(f"Missing Caelestia CLI for this Python version under {root}")
    result = dict(current)
    for key, path in {
        "QML_IMPORT_PATH": root / "qml",
        "LD_LIBRARY_PATH": root / "qml/Caelestia/lib",
        "PYTHONPATH": python_dir,
        "PATH": root / "bin",
    }.items():
        result[key] = str(path) + (os.pathsep + result[key] if result.get(key) else "")
    result["PATH"] = str(root / "cli/bin") + os.pathsep + result["PATH"]
    result["CAELESTIA_LIB_DIR"] = str(root / "lib/caelestia")
    return result


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Pass a command to run with the pinned Caelestia runtime.")
    specification = json.loads(Path(__file__).with_name("runtime.json").read_text())
    default = Path.home() / ".local/share/caelestia/runtime" / specification["shell_commit"][:8]
    root = Path(os.environ.get("CAELESTIA_RUNTIME_ROOT", default))
    if specification.get("backend") == "native":
        try:
            prepared = native_environment(root, os.environ)
        except RuntimeError as error:
            raise SystemExit(str(error))
        command = system_command(sys.argv[1:])
        if command[0] == "/usr/bin/qs":
            command[0] = str(root / "bin/qs")
        os.execvpe(command[0], command, prepared)
    try:
        prepared = environment(root, os.environ)
    except RuntimeError as error:
        raise SystemExit(str(error))
    command = sys.argv[1:]
    if command[0] == "caelestia":
        command = [sys.executable, "-m", "caelestia", *command[1:]]
    os.execvpe(command[0], command, prepared)


if __name__ == "__main__":
    main()
