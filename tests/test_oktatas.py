"""Az oktatási központ javításai a reggeli újragenerálás után is megmaradnak (eszkozok/utofeldolgozas.py)."""
import os
import re
import shutil
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'eszkozok'))
import szotar  # noqa: E402
import utofeldolgozas as u  # noqa: E402

SNAP = 'const SNAP = {"global":{"totalMarketCapUsd":1672004722593.2}};\n'
PIAC = 'A teljes piac értéke ma kb. 2 600 milliárd dollár.'


class Szotarlista(unittest.TestCase):
    def test_minden_fogalom_a_listaban(self):
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(os.path.join(REPO, 'szotar'), os.path.join(d, 'szotar'))
            n = szotar.csak_lista(d)
            self.assertEqual(szotar.csak_lista(d), n)  # kétszer futtatva is ugyanaz
            with open(os.path.join(d, 'szotar', 'index.html'), encoding='utf-8') as f:
                h = f.read()
            listaban = re.findall(r'<li><a href="([^"/]+)/">', h)
            oldalak = [x for x in os.listdir(os.path.join(d, 'szotar')) if os.path.isdir(os.path.join(d, 'szotar', x))]
            self.assertEqual(sorted(listaban), sorted(oldalak))
            self.assertEqual(h.count('id="kereso"'), 1)
            self.assertEqual(h.count('src="kereso.js"'), 1)


class Tanulj(unittest.TestCase):
    def test_cserek(self):
        regi = ''.join(r for r, _ in u.TANULJ_CSERE) + PIAC + SNAP
        h, hiany = u.tanulj_javitas(regi)
        self.assertEqual(hiany, [])
        self.assertIn('1\u00a0670 milliárd', h)
        for r, _ in u.TANULJ_CSERE:
            self.assertNotIn(r, h)
        self.assertEqual(u.tanulj_javitas(h), (h, []))

    def test_friss_adat_nelkul_nincs_elavult_szam(self):
        h, _ = u.tanulj_javitas(PIAC)
        self.assertNotIn('2 600', h)

    def test_hianyzo_minta_jelzese(self):
        self.assertTrue(u.tanulj_javitas('mas')[1])


class Kviz(unittest.TestCase):
    def test_eredmeny_a_megfelelo_szintre_mutat(self):
        for pont, sz in ((0, 1), (6, 1), (7, 2), (8, 2), (9, 3), (10, 3)):
            rel = f'kviz/eredmeny/{pont}/index.html'
            with open(os.path.join(REPO, rel), encoding='utf-8') as f:
                h = u.kviz_akademia(f.read(), rel)
            self.assertIn(f'/akademia/#szint-{sz}"', h)
            self.assertNotIn('útmutatóin', h)


if __name__ == '__main__':
    unittest.main()
