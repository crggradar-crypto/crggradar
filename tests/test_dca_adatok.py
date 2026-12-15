import unittest

from eszkozok import dca_adatok as dca, fejlec


class DcaAdatokTests(unittest.TestCase):
    def test_atalakit(self):
        r = dca.atalakit({'prices': [[1000 * i, 1.23456789 + i] for i in range(366)]})
        self.assertEqual((r['s'], r['e'], len(r['p'])), (0, 365000, 366))
        self.assertEqual(r['p'][0], 1.2346)

    def test_hibas_adatot_elutasit(self):
        for sor in ([[1, 1.0]] * 5, [[i, 0] for i in range(366)], [[i, float('nan')] for i in range(366)], None):
            with self.assertRaises(ValueError):
                dca.atalakit({'prices': sor})

    def test_a_menuben_szerepel(self):
        self.assertIn('href="/dca/"', fejlec.fejlec_html('Eszközök'))


if __name__ == '__main__':
    unittest.main()
