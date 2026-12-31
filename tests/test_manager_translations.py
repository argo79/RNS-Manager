import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TRANSLATIONS = ROOT / 'manager/static/index_translations.json'
INDEX_TEMPLATE = ROOT / 'manager/templates/index.html'
MONITOR_TEMPLATE = ROOT / 'manager/templates/monitor.html'
LANGS = ['it', 'en', 'fr', 'es', 'de', 'pt', 'ru', 'zh', 'ja', 'ar', 'hi', 'bn', 'ur', 'tr', 'pl']


class ManagerTranslationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(TRANSLATIONS.read_text(encoding='utf-8'))
        cls.index_src = INDEX_TEMPLATE.read_text(encoding='utf-8')
        cls.monitor_src = MONITOR_TEMPLATE.read_text(encoding='utf-8')
        cls.sources = {'index.html': cls.index_src, 'monitor.html': cls.monitor_src}

    def test_language_key_parity(self):
        base_keys = set(self.data['it'])
        self.assertEqual(set(self.data), set(LANGS))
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
        for name, source in self.sources.items():
            attributes = re.findall(
                r'data-i18n(?:-placeholder|-title|-value|-html)?="([^"]+)"',
                source,
            )
            missing = sorted({key for key in attributes if key not in self.data['it']})
            self.assertEqual(missing, [], name)

    def test_inline_t_keys_exist(self):
        for name, source in self.sources.items():
            # Solo chiavi letterali complete (esclude concatenazioni tipo t('prefix_' + x))
            keys = set(re.findall(r"\bt\('([A-Za-z0-9_]+)'\s*[,)]", source))
            missing = sorted(key for key in keys if key not in self.data['it'])
            self.assertEqual(missing, [], name)

    def test_monitor_has_i18n_and_selector(self):
        self.assertIn('data-i18n="mon_subtitle"', self.monitor_src)
        self.assertIn('id="monitorLanguageSelector"', self.monitor_src)
        self.assertIn('loadTranslations(initialLanguage())', self.monitor_src)
        self.assertIn('rns_language', self.monitor_src)
        for lang in LANGS:
            self.assertIn(f'value="{lang}"', self.monitor_src)


if __name__ == '__main__':
    unittest.main()
