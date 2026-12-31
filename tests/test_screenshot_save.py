import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('screenshot_save', ROOT / 'caelestia/screenshot-save.py')
capture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(capture)


class ScreenshotTests(unittest.TestCase):
    def test_native_region_capture_is_saved_and_copied_before_swappy(self):
        data = b'\x89PNG\r\n\x1a\nexample'
        commands = []
        def run(command, **options):
            commands.append((command, options))
            if command[0] == '/usr/bin/caelestia':
                Path(command[command.index('--save') + 1]).write_bytes(data)
            return subprocess.CompletedProcess(command, 0)
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(capture.Path, 'home', return_value=Path(directory)), \
             patch('sys.argv', ['screenshot-save.py', '--region', '--edit']), \
             patch.object(capture.subprocess, 'run', side_effect=run), \
             patch.object(capture.subprocess, 'Popen') as editor:
            capture.main()
            saved = list((Path(directory) / 'Pictures/Screenshots').glob('*.png'))
            self.assertEqual(len(saved), 1)
            self.assertEqual(saved[0].read_bytes(), data)
            self.assertEqual(commands[1][0], ['wl-copy', '--type', 'image/png'])
            self.assertEqual(commands[1][1]['input'], data)
            editor.assert_called_once_with(['swappy', '-f', str(saved[0]), '-o', str(saved[0])], start_new_session=True)

    def test_cancelled_region_does_not_save_or_open_editor(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(capture.Path, 'home', return_value=Path(directory)), \
             patch('sys.argv', ['screenshot-save.py', '--region', '--edit']), \
             patch.object(capture.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1)) as run, \
             patch.object(capture.subprocess, 'Popen') as editor:
            capture.main()
            self.assertFalse((Path(directory) / 'Pictures').exists())
            self.assertEqual(run.call_count, 1)
            editor.assert_not_called()
