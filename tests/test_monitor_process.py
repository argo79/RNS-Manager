import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'manager'))

import modules.rns_monitor as monitor  # noqa: E402


class MonitorProcessTests(unittest.TestCase):
    def test_monitor_process_is_not_daemonic(self):
        """RNS avvia processi figli per gli stamp: il monitor non deve essere daemon."""
        captured = {}

        class FakeProcess:
            def __init__(self, target=None, args=(), daemon=None, **kwargs):
                captured['daemon'] = daemon
                captured['target'] = target
                captured['args'] = args
                self.pid = 123

            def start(self):
                captured['started'] = True

            def is_alive(self):
                return False

            def terminate(self):
                pass

            def join(self, timeout=None):
                pass

        manager = monitor.RNSMonitorManager.__new__(monitor.RNSMonitorManager)
        manager.is_windows = False
        manager.socket_path = tempfile.mktemp(suffix='.sock')
        manager.aspects = []
        manager.host = None
        manager.port = None

        original_process = monitor.multiprocessing.Process
        original_sleep = monitor.time.sleep
        monitor.multiprocessing.Process = FakeProcess
        monitor.time.sleep = lambda *_: None
        try:
            manager.start_monitor_process()
        finally:
            monitor.multiprocessing.Process = original_process
            monitor.time.sleep = original_sleep

        self.assertIs(captured.get('daemon'), False)
        self.assertTrue(captured.get('started'))

    def test_announce_deduplicator_filters_same_packet(self):
        dedup = monitor.AnnounceDeduplicator(window=5.0)
        key = 'a' * 64
        self.assertFalse(dedup.is_duplicate(key))
        self.assertTrue(dedup.is_duplicate(key))
        self.assertFalse(dedup.is_duplicate('b' * 64))

    def test_announce_deduplicator_ignores_empty_key(self):
        dedup = monitor.AnnounceDeduplicator(window=5.0)
        self.assertFalse(dedup.is_duplicate(None))
        self.assertFalse(dedup.is_duplicate(''))
        self.assertFalse(dedup.is_duplicate(None))

    def test_announce_deduplicator_allows_reannounce_after_window(self):
        dedup = monitor.AnnounceDeduplicator(window=0.05)
        key = 'c' * 64
        self.assertFalse(dedup.is_duplicate(key))
        time.sleep(0.08)
        self.assertFalse(dedup.is_duplicate(key))


if __name__ == '__main__':
    unittest.main()
