import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'manager'))

import rns_tools  # noqa: E402


class RNSToolsDispatcherTests(unittest.TestCase):
    def test_known_tools_are_exposed(self):
        self.assertEqual(
            set(rns_tools.TOOLS),
            {'rnid', 'rnstatus', 'rnpath', 'rnprobe'},
        )

    def test_no_arguments_returns_usage_error(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = rns_tools.main([])
        self.assertEqual(code, 2)
        self.assertIn('Uso:', stderr.getvalue())

    def test_help_returns_success(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = rns_tools.main(['--help'])
        self.assertEqual(code, 0)
        self.assertIn('rnid', stderr.getvalue())

    def test_unknown_tool_returns_usage_error(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = rns_tools.main(['not-a-tool'])
        self.assertEqual(code, 2)
        self.assertIn('sconosciuto', stderr.getvalue())

    def test_dispatches_to_module_main(self):
        calls = []

        class FakeModule:
            @staticmethod
            def main():
                calls.append(list(sys.argv))
                return 7

        with mock.patch.dict(rns_tools.TOOLS, {'fake': 'fake.module'}):
            with mock.patch.object(rns_tools.importlib, 'import_module', return_value=FakeModule):
                code = rns_tools.main(['fake', '--flag', 'value'])

        self.assertEqual(code, 7)
        self.assertEqual(calls, [['fake', '--flag', 'value']])

    def test_system_exit_is_propagated_as_code(self):
        class FakeModule:
            @staticmethod
            def main():
                raise SystemExit(3)

        with mock.patch.dict(rns_tools.TOOLS, {'fake': 'fake.module'}):
            with mock.patch.object(rns_tools.importlib, 'import_module', return_value=FakeModule):
                code = rns_tools.main(['fake'])

        self.assertEqual(code, 3)

    def test_provides_exit_builtins_for_frozen_tools(self):
        import builtins
        saved_exit = getattr(builtins, 'exit', None)
        saved_quit = getattr(builtins, 'quit', None)
        try:
            if hasattr(builtins, 'exit'):
                del builtins.exit
            if hasattr(builtins, 'quit'):
                del builtins.quit
            with redirect_stderr(io.StringIO()):
                rns_tools.main([])
            self.assertTrue(callable(getattr(builtins, 'exit', None)))
            self.assertTrue(callable(getattr(builtins, 'quit', None)))
        finally:
            if saved_exit is not None:
                builtins.exit = saved_exit
            if saved_quit is not None:
                builtins.quit = saved_quit


if __name__ == '__main__':
    unittest.main()
