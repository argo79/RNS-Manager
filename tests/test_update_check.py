import importlib.util
import io
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPDATE_MODULES = [
    ROOT / 'manager/modules/update_check.py',
    ROOT / 'messenger/update_check.py',
]


def load_module(path):
    spec = importlib.util.spec_from_file_location(f'update_check_{path.parent.name}', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def make_fetcher(payload):
    body = json.dumps(payload).encode('utf-8')
    calls = {'n': 0}

    def fetcher(request, timeout=None):
        calls['n'] += 1
        return FakeResponse(body)

    fetcher.calls = calls
    return fetcher


class UpdateCheckTests(unittest.TestCase):
    def setUp(self):
        self.modules = [load_module(path) for path in UPDATE_MODULES]

    def test_parse_version(self):
        for module in self.modules:
            self.assertEqual(module.parse_version('v1.4.5'), (1, 4, 5))
            self.assertEqual(module.parse_version('1.4.4'), (1, 4, 4))
            self.assertEqual(module.parse_version('v2.0'), (2, 0, 0))
            self.assertEqual(module.parse_version(''), (0, 0, 0))
            self.assertEqual(module.parse_version(None), (0, 0, 0))

    def test_update_available_when_newer(self):
        for module in self.modules:
            fetcher = make_fetcher({
                'tag_name': 'v9.9.9',
                'html_url': 'https://github.com/argo79/RNS-Manager/releases/tag/v9.9.9',
            })
            result = module.check_for_update(
                '1.4.4', 'https://github.com/argo79/RNS-Manager', force=True, fetcher=fetcher
            )
            self.assertEqual(result['current'], '1.4.4')
            self.assertEqual(result['latest'], '9.9.9')
            self.assertEqual(result['tag'], 'v9.9.9')
            self.assertTrue(result['update_available'])
            self.assertIsNone(result['error'])
            self.assertEqual(fetcher.calls['n'], 1)

    def test_no_update_when_same_or_older(self):
        for module in self.modules:
            fetcher = make_fetcher({'tag_name': 'v1.4.4', 'html_url': 'https://example.test/release'})
            result = module.check_for_update(
                '1.4.4', 'https://github.com/argo79/RNS-Manager', force=True, fetcher=fetcher
            )
            self.assertFalse(result['update_available'])
            self.assertEqual(result['latest'], '1.4.4')
            self.assertEqual(result['url'], 'https://example.test/release')

    def test_error_is_graceful(self):
        for module in self.modules:
            def failing_fetcher(request, timeout=None):
                raise OSError('offline')
            result = module.check_for_update(
                '1.4.4', 'https://github.com/argo79/RNS-Manager', force=True, fetcher=failing_fetcher
            )
            self.assertFalse(result['update_available'])
            self.assertEqual(result['current'], '1.4.4')
            self.assertIn('offline', result['error'])
            self.assertTrue(result['url'].endswith('/releases/latest'))

    def test_cache_avoids_repeat_requests(self):
        for module in self.modules:
            fetcher = make_fetcher({'tag_name': 'v1.4.4', 'html_url': 'https://example.test/release'})
            first = module.check_for_update('1.4.4', 'https://github.com/argo79/RNS-Manager', fetcher=fetcher)
            second = module.check_for_update('1.4.4', 'https://github.com/argo79/RNS-Manager', fetcher=fetcher)
            self.assertEqual(fetcher.calls['n'], 1)
            self.assertEqual(first, second)
            module.check_for_update(
                '1.4.4', 'https://github.com/argo79/RNS-Manager', force=True, fetcher=fetcher
            )
            self.assertEqual(fetcher.calls['n'], 2)


if __name__ == '__main__':
    unittest.main()
