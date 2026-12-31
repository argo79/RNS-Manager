import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'messenger/templates/lxmf_chat.html'
TRANSLATIONS = ROOT / 'messenger/static/messenger_translations.json'


class TranslationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(TRANSLATIONS.read_text(encoding='utf-8'))
        cls.source = TEMPLATE.read_text(encoding='utf-8')

    def test_language_key_parity(self):
        base_keys = set(self.data['it'])
        expected = {'it', 'en', 'fr', 'es', 'de', 'pt', 'ru', 'zh', 'ja', 'ar', 'hi', 'bn', 'ur', 'tr', 'pl'}
        self.assertEqual(set(self.data), expected)
        placeholders = re.compile(r'\{[A-Za-z0-9_]+\}')
        for lang, values in self.data.items():
            self.assertEqual(set(values), base_keys, lang)
            self.assertTrue(
                all(isinstance(v, str) and v.strip() for v in values.values()),
                f'empty translation in {lang}',
            )
            for key in base_keys:
                self.assertEqual(
                    set(placeholders.findall(values[key])),
                    set(placeholders.findall(self.data['en'][key])),
                    f'placeholder mismatch: {lang}/{key}',
                )

    def test_template_translation_keys_exist(self):
        attributes = re.findall(
            r'data-i18n(?:-placeholder|-title)?="([^"]+)"',
            self.source,
        )
        missing = sorted({key for key in attributes if key not in self.data['it']})
        self.assertEqual(missing, [])

    def test_selector_contains_initial_languages(self):
        self.assertIn('id="messengerLanguageSelector"', self.source)
        for lang in ('it', 'en', 'fr', 'es', 'de', 'pt', 'ru', 'zh', 'ja', 'ar', 'hi', 'bn', 'ur', 'tr', 'pl'):
            self.assertIn(f'value="{lang}"', self.source)
        self.assertIn('RTL_LANGS', self.source)
        self.assertIn('/static/messenger_translations.json', self.source)
        self.assertIn('rns_messenger_language', self.source)

    def test_global_permission_note_is_translated(self):
        # L'avviso sui permessi globali deve passare dal sistema di traduzione
        # (data-i18n) e non essere scritto solo in italiano.
        self.assertIn('data-i18n="global_permission_note"', self.source)
        for lang, values in self.data.items():
            self.assertTrue(values.get('global_permission_note', '').strip(), lang)

    def test_peer_permission_tooltips_are_translated(self):
        # I tooltip dei pulsanti telemetria/comandi sui contatti devono usare t()
        # e non essere scritti a mano in italiano dentro displayPeers().
        for key in (
            'peer_perm_telemetry_on', 'peer_perm_telemetry_off',
            'peer_perm_commands_on', 'peer_perm_commands_off',
            'peer_perm_allow', 'peer_perm_deny',
        ):
            self.assertIn(f"'{key}'", self.source, key)
            self.assertIn(key, self.data['it'])
        self.assertNotIn('clic per cambiare)', self.source)
        self.assertNotIn("title=\"Telemetria ${", self.source)
        self.assertNotIn("title=\"Comandi ${", self.source)

    def test_inline_t_keys_exist(self):
        # Ogni chiave letterale passata a t('...') nel template deve esistere.
        keys = set(re.findall(r"\bt\('([A-Za-z0-9_]+)'", self.source))
        missing = sorted(key for key in keys if key not in self.data['it'])
        self.assertEqual(missing, [])


if __name__ == '__main__':
    unittest.main()
