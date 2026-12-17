import datetime as dt, os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'eszkozok'))
import telegram_altcoin as t  # noqa: E402
from altcoin_lista import ALTCOINOK  # noqa: E402

MEZOK = {'slug', 'cg', 'nev', 'jel', 'indulas', 'alapito', 'kategoria', 'rovid', 'mire', 'hogyan', 'erossegek', 'kockazatok', 'erdekesseg'}


class AltcoinTeszt(unittest.TestCase):
    def test_lista(self):
        self.assertEqual(len({a['slug'] for a in ALTCOINOK}), len(ALTCOINOK))
        for a in ALTCOINOK:
            self.assertEqual(set(a), MEZOK, a['slug'])
            self.assertTrue(a['erossegek'] and a['kockazatok'])

    def test_sorszam_kedd_pentek(self):
        self.assertEqual(t.sorszam(dt.date(2026, 12, 18)), 0)   # péntek
        self.assertEqual(t.sorszam(dt.date(2026, 12, 21)), 0)   # hétfő: még az előző
        self.assertEqual(t.sorszam(dt.date(2026, 12, 22)), 1)   # kedd
        self.assertEqual(t.sorszam(dt.date(2026, 12, 25)), 2)   # péntek

    def test_uzenet_szamokkal(self):
        sz, url = t.uzenet(ALTCOINOK[0], {'current_price': 123.456, 'market_cap_rank': 6, 'price_change_percentage_7d_in_currency': -3.21})
        self.assertIn('ár: 123,46 dollár', sz)
        self.assertIn('6. a piaci érték szerint', sz)
        self.assertIn('7 nap: −3,2%', sz)
        self.assertIn(url, sz)
        self.assertIn('nem befektetési tanács', sz)

    def test_uzenet_adat_nelkul(self):
        sz, _ = t.uzenet(ALTCOINOK[1], None)
        self.assertNotIn('📊', sz)

    def test_oldalak_leteznek(self):
        gy = os.path.join(os.path.dirname(__file__), '..', 'altcoinok')
        for a in ALTCOINOK:
            self.assertTrue(os.path.isfile(os.path.join(gy, a['slug'], 'index.html')), a['slug'])


if __name__ == '__main__':
    unittest.main()
