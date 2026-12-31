import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('shell_update', ROOT / 'scripts/update-shell.py')
update = importlib.util.module_from_spec(spec)
spec.loader.exec_module(update)


class ShellUpdateTests(unittest.TestCase):
    def control(self, home, *args, **options):
        output = '[]' if args == ('list', '-j') else 'bar\n' if args[:2] == ('ipc', 'call') else ''
        return subprocess.CompletedProcess([], 0, output, '')

    def prepare(self, root):
        stage = root / 'stage'
        for name in ('shell', 'runtime', 'helpers'):
            (stage / name).mkdir(parents=True)
        (stage / 'shell/shell.qml').write_text('new shell')
        (stage / 'helpers/runtime.py').write_text('new launcher')
        home = root / 'home'
        for relative in update.SNAPSHOTS.values():
            (home / relative).mkdir(parents=True)
        (home / '.config/quickshell/caelestia/shell.qml').write_text('old shell')
        (home / '.config/caelestia/runtime.py').write_text('old launcher')
        (home / '.config/caelestia/shell.json').write_text('personal preferences')
        (home / '.local/state/caelestia/state.json').write_text('old state')
        return stage, home

    def test_targeted_update_and_rollback_preserve_preferences(self):
        with tempfile.TemporaryDirectory() as directory:
            stage, home = self.prepare(Path(directory))
            with patch.object(update, 'verify', return_value={'shell_commit': '12345678'}), \
                 patch.object(update, 'control', side_effect=self.control), \
                 patch.object(update.time, 'sleep'):
                update.apply(stage, home)
                self.assertEqual((home / '.config/quickshell/caelestia/shell.qml').read_text(), 'new shell')
                self.assertEqual((home / '.config/caelestia/shell.json').read_text(), 'personal preferences')
                backup = next((home / '.local/state/caelestia-config-backups').iterdir())
                update.rollback(backup, home)
                self.assertEqual((home / '.config/caelestia/runtime.py').read_text(), 'old launcher')
                self.assertEqual((home / '.config/quickshell/caelestia/shell.qml').read_text(), 'old shell')

    def test_failed_start_restores_old_shell(self):
        with tempfile.TemporaryDirectory() as directory:
            stage, home = self.prepare(Path(directory))
            with patch.object(update, 'verify', return_value={'shell_commit': '12345678'}), \
                 patch.object(update, 'stop_shell'), \
                 patch.object(update, 'start_shell', side_effect=[RuntimeError('startup failed'), None]), \
                 patch.object(update.time, 'sleep'):
                with self.assertRaisesRegex(RuntimeError, 'startup failed'):
                    update.apply(stage, home)
                self.assertEqual((home / '.config/caelestia/runtime.py').read_text(), 'old launcher')
                self.assertEqual((home / '.config/quickshell/caelestia/shell.qml').read_text(), 'old shell')

    def test_changed_artifact_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            stage, home = self.prepare(Path(directory))
            (stage / 'manifest.json').write_text(json.dumps({'files': update.hashes(stage)}))
            (stage / 'shell/shell.qml').write_text('unvalidated change')
            with self.assertRaisesRegex(RuntimeError, 'prepared update has changed'):
                update.verify(stage)

    def test_shutdown_waits_until_old_instance_disappears(self):
        results = [subprocess.CompletedProcess([], 0, '', ''),
                   subprocess.CompletedProcess([], 0, '[{"pid": 123}]', ''),
                   subprocess.CompletedProcess([], 0, 'No running instances for configuration', '')]
        with patch.object(update, 'control', side_effect=results) as control, \
             patch.object(update.time, 'sleep') as sleep:
            update.stop_shell(Path('/unused'))
            self.assertEqual(control.call_count, 3)
            sleep.assert_called_once_with(0.1)

    def test_startup_waits_for_ipc(self):
        results = [subprocess.CompletedProcess([], 0, 'launching', ''),
                   subprocess.CompletedProcess([], 255, '', 'not ready'),
                   subprocess.CompletedProcess([], 0, 'bar\n', '')]
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(update, 'control', side_effect=results), \
             patch.object(update.time, 'sleep') as sleep:
            log = Path(directory) / 'startup.log'
            update.start_shell(Path('/unused'), log)
            self.assertEqual(log.read_text(), 'launching')
            sleep.assert_called_once_with(0.2)

    def test_retry_reuses_identical_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            stage, home = self.prepare(Path(directory))
            (home / '.local/share/caelestia/runtime/12345678').mkdir(parents=True)
            with patch.object(update, 'verify', return_value={'shell_commit': '12345678'}), \
                 patch.object(update, 'control', side_effect=self.control):
                update.apply(stage, home)
            self.assertEqual((home / '.config/quickshell/caelestia/shell.qml').read_text(), 'new shell')
