import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "build/update-30089ef7/prepared"
SNAPSHOTS = {
    "shell": ".config/quickshell/caelestia",
    "config": ".config/caelestia",
    "state": ".local/state/caelestia",
}
PACKAGES = (
    "qt6-base", "qt6-declarative", "qt6-multimedia", "qt6-m3shapes-git",
    "caelestia-lib", "caelestia-cli",
)


def prepare(stage):
    runtime = stage.parent / "runtime"
    if stage.exists():
        raise RuntimeError(f"Prepared update already exists: {stage}")
    environment = dict(os.environ)
    environment["CAELESTIA_CHECK_QS"] = str(runtime / "bin/qs")
    environment["QML_IMPORT_PATH"] = str(runtime / "qml")
    environment["LD_LIBRARY_PATH"] = str(runtime / "qml/Caelestia/lib")
    subprocess.run([sys.executable, str(ROOT / "tests/check_shell_qml.py")], env=environment, check=True, timeout=40)
    packages = subprocess.check_output(["pacman", "-Q", *PACKAGES], text=True)
    shutil.copytree(ROOT / "quickshell/caelestia", stage / "shell")
    shutil.copytree(runtime, stage / "runtime")
    helpers = stage / "helpers"
    helpers.mkdir()
    for name in ("runtime.py", "runtime.json", "screenshot-save.py"):
        shutil.copy2(ROOT / "caelestia" / name, helpers / name)
    specification = json.loads((helpers / "runtime.json").read_text())
    manifest = {"shell_commit": specification["shell_commit"], "packages": packages, "files": hashes(stage)}
    (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Prepared and validated {stage}")


def hashes(stage):
    return {
        str(path.relative_to(stage)): hashlib.sha256(path.read_bytes()).hexdigest()
        for folder in ("shell", "runtime", "helpers")
        for path in sorted((stage / folder).rglob("*")) if path.is_file()
    }


def runtime_hashes(root):
    return {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(root.rglob("*")) if path.is_file()}


def verify(stage):
    manifest = json.loads((stage / "manifest.json").read_text())
    if hashes(stage) != manifest["files"]:
        raise RuntimeError("The prepared update has changed; validate and prepare it again.")
    names = [line.split()[0] for line in manifest["packages"].splitlines()]
    installed = subprocess.check_output(["pacman", "-Q", *names], text=True)
    if installed != manifest["packages"]:
        raise RuntimeError("Runtime dependencies have changed since validation; prepare the update again.")
    return manifest


def control(home, *args, check=True):
    return subprocess.run([
        sys.executable, str(home / ".config/caelestia/runtime.py"), "qs", "-c", "caelestia", *args,
    ], check=check, capture_output=True, text=True, timeout=20)


def stop_shell(home):
    result = control(home, "kill", check=False)
    deadline = time.monotonic() + 10
    while True:
        instances = control(home, "list", "-j")
        output = instances.stdout.strip()
        if not output or output.startswith("No running instances") or not json.loads(output):
            return
        if time.monotonic() >= deadline:
            raise RuntimeError("The previous shell did not stop. " + result.stdout + result.stderr)
        time.sleep(0.1)


def start_shell(home, log):
    result = control(home, "-d", "--no-duplicate", check=False)
    log.write_text(result.stdout + result.stderr)
    if result.returncode or "already running" in result.stdout + result.stderr:
        raise RuntimeError(f"The shell did not start. See {log}")
    deadline = time.monotonic() + 15
    while True:
        result = control(home, "ipc", "call", "drawers", "list", check=False)
        if result.returncode == 0 and "bar" in result.stdout.splitlines():
            return
        if time.monotonic() >= deadline:
            with log.open("a") as output:
                output.write(result.stdout + result.stderr)
            raise RuntimeError(f"The shell did not become ready. See {log}")
        time.sleep(0.2)


def rollback(backup, home):
    if not (backup / "backup.json").is_file():
        raise RuntimeError(f"Not an update backup: {backup}")
    saved = json.loads((backup / "backup.json").read_text())
    if saved["home"] != str(home):
        raise RuntimeError("This backup belongs to a different home directory.")
    stop_shell(home)
    displaced = backup / ("replaced-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    for name, relative in SNAPSHOTS.items():
        live = home / relative
        if live.exists():
            displaced.mkdir(exist_ok=True)
            live.rename(displaced / name)
        if name in saved["present"]:
            live.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(backup / name, live, symlinks=True)
    start_shell(home, backup / "rollback-startup.log")
    print(f"Restored the previous desktop from {backup}")


def apply(stage, home):
    manifest = verify(stage)
    runtime = home / ".local/share/caelestia/runtime" / manifest["shell_commit"][:8]
    if runtime.exists() and runtime_hashes(runtime) != runtime_hashes(stage / "runtime"):
        raise RuntimeError(f"Runtime already exists; refusing to overwrite it: {runtime}")
    backup = home / ".local/state/caelestia-config-backups" / (
        "shell-update-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    backup.mkdir(parents=True)
    print(f"Backup: {backup}", flush=True)
    present = []
    for name, relative in SNAPSHOTS.items():
        source = home / relative
        if source.exists():
            shutil.copytree(source, backup / name, symlinks=True)
            present.append(name)
    (backup / "backup.json").write_text(json.dumps({"home": str(home), "present": present}, indent=2) + "\n")
    runtime.parent.mkdir(parents=True, exist_ok=True)
    if not runtime.exists():
        shutil.copytree(stage / "runtime", runtime)
    try:
        stop_shell(home)
        shell = home / SNAPSHOTS["shell"]
        if shell.exists():
            shell.rename(backup / "stopped-shell")
        shell.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(stage / "shell", shell)
        config = home / SNAPSHOTS["config"]
        config.mkdir(parents=True, exist_ok=True)
        for source in (stage / "helpers").iterdir():
            shutil.copy2(source, config / source.name)
        start_shell(home, backup / "startup.log")
    except BaseException:
        print("Update failed; restoring the previous shell.", file=sys.stderr)
        rollback(backup, home)
        raise
    print("Updated shell started and answered IPC. Check corner click, screenshots and your scratchpads.")
    print(f"Rollback: python3 {Path(__file__).resolve()} --rollback {backup}")


def main():
    parser = argparse.ArgumentParser(description="Install the prepared Caelestia shell without replacing desktop preferences.")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--prepare", action="store_true")
    actions.add_argument("--apply", action="store_true")
    actions.add_argument("--rollback", type=Path)
    args = parser.parse_args()
    try:
        if args.prepare:
            prepare(STAGE)
        elif args.rollback:
            rollback(args.rollback.resolve(), Path.home())
        elif args.apply:
            apply(STAGE, Path.home())
        else:
            manifest = verify(STAGE)
            print(f"Prepared {manifest['shell_commit'][:8]}: {len(manifest['files'])} validated files.")
            print("Validation complete. Pass --apply to install this prepared version with a backup.")
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        raise SystemExit(str(error))


if __name__ == "__main__":
    main()
