import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('runtime', ROOT / 'caelestia/runtime.py')
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


class RuntimeTests(unittest.TestCase):
    def test_missing_modules_fail_before_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(RuntimeError, 'Missing Caelestia runtime module'):
                runtime.environment(Path(directory), {})

    def test_selected_runtime_precedes_old_desktop_wrappers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for module in ('Multimedia', 'State', 'Shaders'):
                path = root / 'qml/Caelestia' / module / 'qmldir'
                path.parent.mkdir(parents=True)
                path.touch()
            cli = root / f'cli/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages'
            (cli / 'caelestia').mkdir(parents=True)
            (cli / 'caelestia/__main__.py').touch()
            env = runtime.environment(root, {'PATH': '/old/bin', 'QML_IMPORT_PATH': '/old/qml'})
            self.assertEqual(env['PATH'].split(':')[:2], [str(root / 'cli/bin'), str(root / 'bin')])
            self.assertEqual(env['QML_IMPORT_PATH'].split(':')[0], str(root / 'qml'))
            self.assertEqual(env['PYTHONPATH'], str(cli))

    def test_native_runtime_replaces_old_library_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'bin').mkdir()
            (root / 'bin/qs').touch()
            (root / 'qml/Caelestia/Scheme').mkdir(parents=True)
            (root / 'qml/Caelestia/Scheme/qmldir').touch()
            env = runtime.native_environment(root, {
                'PATH': '/old/bin', 'PYTHONPATH': '/old/python',
                'QML_IMPORT_PATH': '/old/qml', 'LD_LIBRARY_PATH': '/old/lib',
            })
            self.assertNotIn('PYTHONPATH', env)
            self.assertEqual(env['QML_IMPORT_PATH'], str(root / 'qml'))
            self.assertEqual(env['LD_LIBRARY_PATH'], str(root / 'qml/Caelestia/lib'))
            self.assertEqual(env['PATH'].split(':')[0], str(root / 'bin'))

    def test_personal_commands_work_with_cli_two(self):
        cases = [
            (['caelestia', 'shell', '-r', '-d'], ['/usr/bin/caelestia', 'shell', 'restart', '-d']),
            (['caelestia', 'shell', '-d'], ['/usr/bin/caelestia', 'shell', 'start', '-d']),
            (['caelestia', 'shell', 'drawers', 'toggle', 'utilities'], ['/usr/bin/qs', '-c', 'caelestia', 'ipc', 'call', 'drawers', 'toggle', 'utilities']),
            (['caelestia', 'wallpaper', '-r'], ['/usr/bin/caelestia', 'wallpaper', 'random']),
            (['caelestia', 'record', '-r'], ['/usr/bin/caelestia', 'record', 'toggle', 'region']),
            (['caelestia', 'record'], ['/usr/bin/caelestia', 'record', 'toggle', 'screen']),
        ]
        for command, expected in cases:
            with self.subTest(command=command):
                self.assertEqual(runtime.system_command(command), expected)
