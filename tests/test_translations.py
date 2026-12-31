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


if __name__ == '__main__':
    unittest.main()
