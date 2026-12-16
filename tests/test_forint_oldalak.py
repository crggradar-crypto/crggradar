import os
import re
import sys
import unittest

GYOKER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(GYOKER, 'eszkozok'))
import forint_oldalak as fo  # noqa: E402


def adat(usd, gorbe=None):
    return {'ts': 1797461840133, 'huf': {'usdhuf': 340.0, 'arak': {c: {'usd': usd, 'chg24': -2.5} for c, _ in fo.OLDAL.values()}},
            'piac': [{'id': c, 'sparkline_in_7d': {'price': gorbe or []}} for c, _ in fo.OLDAL.values()]}


class ForintOldalak(unittest.TestCase):
    def lap(self, o):
        with open(os.path.join(GYOKER, o, 'index.html'), encoding='utf-8') as f:
            return f.read()

    def test_minden_szam_egyezik(self):
        for o, (_, jel) in fo.OLDAL.items():
            for usd in (50000.0, 0.12):
                with self.subTest(oldal=o, usd=usd):
                    h, van = fo.frissit(self.lap(o), o, adat(usd, [usd * (1 + i / 100) for i in range(42)]))
                    self.assertTrue(van)
                    ar = fo.ft(usd * 340)
                    self.assertIn(f'id="ar">{ar}<', h)
                    self.assertIn(f'<td>1 {jel}</td><td class="n">{ar}</td>', h)
                    self.assertEqual(h.count(f'Most 1 {jel} körülbelül {ar}.'), 2)
                    self.assertIn(f'Legalacsonyabb: {ar} ', h)
                    self.assertIn('{var v=num(a.value)*usd*r;', h)
                    self.assertEqual(len(re.search(r'points="([^"]*)"', h)[1].split()), 43)

    def test_adat_nelkul_valtozatlan(self):
        o = 'bitcoin-arfolyam-forint'
        h = self.lap(o)
        self.assertEqual(fo.frissit(h, o, {}), (h, False))


if __name__ == '__main__':
    unittest.main()
