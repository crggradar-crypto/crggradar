import unittest
from pathlib import Path

from eszkozok import utofeldolgozas as post

ROOT = Path(__file__).resolve().parents[1]
OLDAL = ('<html><head><meta http-equiv="Content-Security-Policy" content="default-src \'self\'; script-src \'none\'; '
         'img-src \'self\' data:; connect-src \'none\'; object-src \'none\'"></head><body><p>x</p></body></html>')


class GoatCounterTests(unittest.TestCase):
    def test_beszurja_a_szamlalot_es_bovit_a_cspt(self):
        h, valtozott = post.goatcounter(OLDAL)
        self.assertTrue(valtozott)
        self.assertIn(post.GC_SZKRIPT + '\n</body>', h)
        self.assertIn("script-src https://gc.zgo.at;", h)
        self.assertIn("img-src 'self' data: https://crggradar.goatcounter.com;", h)
        self.assertIn("connect-src https://crggradar.goatcounter.com;", h)
        self.assertNotIn("'none'; img-src", h)

    def test_ketszer_futtatva_nem_duplaz(self):
        h, _ = post.goatcounter(OLDAL)
        h2, valtozott = post.goatcounter(h)
        self.assertFalse(valtozott)
        self.assertEqual(h, h2)

    def test_hianyzo_iranyelvet_felvesz(self):
        self.assertEqual(post._csp_bovites("default-src 'self'"),
                         "default-src 'self'; script-src 'self' https://gc.zgo.at; "
                         "connect-src 'self' https://crggradar.goatcounter.com; img-src 'self' https://crggradar.goatcounter.com")

    def test_adatkezelesi_szoveg_frissul(self):
        h, _ = post.goatcounter(OLDAL.replace('<p>x</p>', '<p>Nem gyűjtünk személyes adatot, nincs süti és nincs követőkód.</p>'))
        self.assertNotIn('nincs követőkód', h)
        self.assertNotIn('Nem gyűjtünk személyes adatot', h)
        self.assertIn('GoatCounter', h)

    def test_elo_oldalak_jogi_szovege_nem_allit_valotlant(self):
        for rel in ('index.html', 'tanulj/index.html'):
            with self.subTest(rel=rel):
                h, _ = post.goatcounter((ROOT / rel).read_text(encoding='utf-8'))
                for tiltott in ('Nem gyűjtünk személyes adatot', 'nem gyűjt személyes adatot', 'nincs követőkód'):
                    self.assertNotIn(tiltott, h)
                self.assertIn('<a href="/adatvedelem/">adatvédelmi tájékoztató</a>', h)


if __name__ == '__main__':
    unittest.main()
