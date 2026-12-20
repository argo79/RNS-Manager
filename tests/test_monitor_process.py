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

    def test_monitor_reset_and_copy_ui_hooks(self):
        monitor_html = (ROOT / 'manager/templates/monitor.html').read_text(encoding='utf-8')
        index_html = (ROOT / 'manager/templates/index.html').read_text(encoding='utf-8')
        css = (ROOT / 'manager/static/rns_monitor.css').read_text(encoding='utf-8')

        # Reset senza confirm() nativo e con modale di conferma affidabile
        self.assertNotIn("if (confirm('💥 RESET TOTALE", monitor_html)
        self.assertIn('showConfirmDialog', monitor_html)
        self.assertIn('performReset', monitor_html)
        self.assertIn('window._allAnnounces = [];', monitor_html)
        self.assertIn('window._liveAnnounces = [];', monitor_html)

        # Il reset non deve mai usare alert() bloccante e deve sempre recuperare
        # l'UI (pulsante + SSE) anche se la fetch non risponde.
        self.assertNotIn('alert(', monitor_html)
        self.assertIn('recoverResetUI', monitor_html)
        self.assertIn('recoverResetUI(6000)', monitor_html)
        self.assertIn('recoverResetUI(300)', monitor_html)

        # Regressione annunci doppi: _allAnnounces e _liveAnnounces non devono
        # condividere lo stesso array (altrimenti l'unshift SSE aggiunge due volte).
        self.assertIn('window._liveAnnounces = liveData.announces.slice();', monitor_html)
        self.assertIn('window._allAnnounces = liveData.announces.slice();', monitor_html)
        self.assertIn('window._allAnnounces = (data.announces || []).slice();', monitor_html)
        self.assertIn('window._liveAnnounces = (data.announces || []).slice();', monitor_html)
        self.assertNotIn('window._liveAnnounces = liveData.announces;', monitor_html)
        self.assertNotIn('window._allAnnounces = liveData.announces;', monitor_html)

        # Selezione e copia del testo in modali/output
        self.assertIn('copyModalOutput', monitor_html)
        self.assertIn('copyTextToClipboard', monitor_html)
        self.assertIn('copyCommandOutput', index_html)
        self.assertNotIn('dedupAnnounces', monitor_html)
        self.assertIn("state.cacheSource = 'cache';", monitor_html)
        self.assertIn('title="${escapeHtml(a)}"', monitor_html)
        self.assertIn('user-select: text', css)
        self.assertIn('-webkit-user-select: text', css)

        # Deduplica automatica nel DB + TTL statistiche breve
        monitor_py = (ROOT / 'manager/modules/rns_monitor.py').read_text(encoding='utf-8')
        self.assertIn('INSERT OR IGNORE INTO announces', monitor_py)
        self.assertIn('idx_packet_hash_unique', monitor_py)
        self.assertIn("RNS_STATS_CACHE_TTL', '5'", monitor_py)
        self.assertIn('_is_duplicate_announce', monitor_py)

    def test_listener_deduplicates_same_announce(self):
        manager = monitor.RNSMonitorManager.__new__(monitor.RNSMonitorManager)
        manager._packet_dedup = monitor.AnnounceDeduplicator(window=86400.0, max_entries=1000)
        manager._content_dedup = monitor.AnnounceDeduplicator(window=10.0, max_entries=1000)

        ann = {'packet_hash': 'pk1', 'dest_hash': 'd1', 'identity_hash': 'i1', 'data': 'hello'}
        self.assertFalse(manager._is_duplicate_announce(ann))
        # Stessa copia (stesso packet_hash) -> duplicato
        self.assertTrue(manager._is_duplicate_announce(dict(ann)))
        # Stesso contenuto ma packet_hash diverso (es. ristampato) -> duplicato ravvicinato
        ann2 = {'packet_hash': 'pk2', 'dest_hash': 'd1', 'identity_hash': 'i1', 'data': 'hello'}
        self.assertTrue(manager._is_duplicate_announce(ann2))
        # Annuncio diverso -> accettato
        ann3 = {'packet_hash': 'pk3', 'dest_hash': 'd2', 'identity_hash': 'i2', 'data': 'other'}
        self.assertFalse(manager._is_duplicate_announce(ann3))

    def test_native_window_enables_localstorage(self):
        """La finestra pywebview deve avere storage persistente (localStorage)
        per lingua e caricamento identità, e i template devono essere difensivi."""
        mgr = (ROOT / 'manager/rns_manager.py').read_text(encoding='utf-8')
        msg = (ROOT / 'messenger/lxmf_chat.py').read_text(encoding='utf-8')
        for src in (mgr, msg):
            self.assertIn('private_mode=False', src)
            self.assertIn('storage_path=', src)
            self.assertNotIn('webview.start()', src)

        index_html = (ROOT / 'manager/templates/index.html').read_text(encoding='utf-8')
        self.assertIn('function storageGet(', index_html)
        self.assertIn('function storageSet(', index_html)
        self.assertNotIn("localStorage.getItem('rns_language')", index_html)
        self.assertNotIn("localStorage.setItem('rns_language'", index_html)

        messenger_html = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('function storageGet(', messenger_html)
        self.assertNotIn("localStorage.getItem('rns_messenger_language')", messenger_html)


if __name__ == '__main__':
    unittest.main()
