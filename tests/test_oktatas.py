"""Az oktatási központ javításai a reggeli újragenerálás után is megmaradnak (eszkozok/utofeldolgozas.py)."""
import os
import re
import shutil
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'eszkozok'))
import akademia_abrak  # noqa: E402
import akademia_leckek as al  # noqa: E402
import elo_szamok  # noqa: E402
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

    def test_mini_kviz(self):
        with open(os.path.join(REPO, 'tanulj', 'index.html'), encoding='utf-8') as f:
            h, van = u.tanulj_kviz(f.read())
        self.assertTrue(van)
        self.assertEqual(u.tanulj_kviz(h), (h, True))
        self.assertEqual(u.tanulj_kviz('mas'), ('mas', False))
        leghosszabb = 0
        for q, v, m in u.TANULJ_KVIZ:
            self.assertIn(q, h)
            self.assertEqual(len(set(v)), 3, q)
            rossz = max(map(len, v[1:]))
            self.assertLessEqual(len(v[0]), rossz * 1.25 + 2, q)
            leghosszabb += len(v[0]) > rossz
        self.assertLess(leghosszabb, len(u.TANULJ_KVIZ) * 0.5)


class Kviz(unittest.TestCase):
    def test_eredmeny_a_megfelelo_szintre_mutat(self):
        for pont, sz in ((0, 1), (6, 1), (7, 2), (8, 2), (9, 3), (10, 3)):
            rel = f'kviz/eredmeny/{pont}/index.html'
            with open(os.path.join(REPO, rel), encoding='utf-8') as f:
                h = u.kviz_akademia(f.read(), rel)
            self.assertIn(f'/akademia/#szint-{sz}"', h)
            self.assertNotIn('útmutatóin', h)


class Abrak(unittest.TestCase):
    def test_minden_abra_a_helyere_kerul_es_ervenyes(self):
        import xml.dom.minidom
        torzs = {L['slug']: L['torzs'] for L in al.LECKEK}
        for slug, lista in akademia_abrak.ABRAK.items():
            h = akademia_abrak.beszur(slug, torzs[slug])
            abrak = re.findall(r'<figure class="abra">.*?</figure>', h, re.S)
            self.assertEqual(len(abrak), len(lista), slug)
            for a in abrak:
                xml.dom.minidom.parseString(a)


class Forrasok(unittest.TestCase):
    def test_minden_leckenek_van_forrasa_es_datuma(self):
        from datetime import date
        self.assertEqual(set(al.FORRASOK), {L['slug'] for L in al.LECKEK})
        self.assertTrue(set(al.ELLENORIZVE) <= set(al.FORRASOK))
        for d in [al.ELLENORIZVE_ALAP, *al.ELLENORIZVE.values()]:
            date.fromisoformat(d)
        for slug, f in al.FORRASOK.items():
            self.assertTrue(f and all(n and u.startswith('https://') for n, u in f), slug)

    def test_funding_alapertek_nem_tulsuly(self):
        s = {'deriv': {'totalOpenInterest': {'current': '286.69 B', 'percentage_change_24h': '+8.45%'}}, 'ts': 1}
        x = lambda f: {'hl': {'piac': {'BTC': {'funding': f}}}, 'frissitve': {'hl': 1}}
        self.assertIn('nem jelez túlsúlyt', elo_szamok.oi(x(1.25e-05), s, None)[1])
        self.assertIn('felett', elo_szamok.oi(x(5e-05), s, None)[1])
        self.assertIn('Negatív', elo_szamok.oi(x(-1e-05), s, None)[1])


class EloSzamok(unittest.TestCase):
    def test_minden_lecke_helyorzoje_megvan(self):
        for slug in elo_szamok.LECKE:
            with open(os.path.join(REPO, 'akademia', slug, 'index.html'), encoding='utf-8') as f:
                self.assertEqual(f.read().count(elo_szamok.HELY.format(slug)), 1, slug)

    def test_hianyzo_vagy_regi_adatnal_nincs_szam(self):
        for slug in elo_szamok.LECKE:
            self.assertEqual(elo_szamok.doboz(slug, {}, {}, None), '')
        arak = {'bitcoin': {'usd': 43856, 'huf': 15087786, 'chg24': -2.58}}
        regi = {'huf': {'arak': arak}, 'frissitve': {'huf': 1700000000000}}
        self.assertEqual(elo_szamok.doboz('mi-a-bitcoin', regi, {}, None), '')

    def test_szamok_magyarul(self):
        import time
        arak = {'bitcoin': {'usd': 43856, 'huf': 15087786, 'chg24': -2.58}}
        d = elo_szamok.doboz('mi-a-bitcoin', {'huf': {'arak': arak}, 'frissitve': {'huf': time.time() * 1000}}, {}, None)
        for s in ('$43\u00a0856', '15,09\u00a0millió Ft', '−2,58%'):
            self.assertIn(s, d)

    def test_etf_nyitott_nap_kimarad(self):
        n = [{'nap': f'2026-12-{i}', 'millio': v} for i, v in (('10', 5.0), ('11', -1.0), ('14', -2.0), ('15', 0.0))]
        elemek, olvasat, _, _ = elo_szamok.etf({'etf': {'napok': n}, 'frissitve': {'etf': 1}}, {}, None)
        self.assertEqual(elemek[0][0], 'dec. 14.')
        self.assertIn('a 2. egymást', olvasat)


class NagyKviz(unittest.TestCase):
    def test_kerdesek_csereje(self):
        with open(os.path.join(REPO, 'kviz', 'index.html'), encoding='utf-8') as f:
            h, ok = u.kviz_kerdesek(f.read())
        self.assertTrue(ok)
        self.assertEqual(h.count('var ALL='), 1)
        self.assertIn('var Q=kev(', h)


class Kvizkerdesek(unittest.TestCase):
    def test_a_valasz_hossza_nem_arulja_el_a_jot(self):
        mind = [(k[0], k[1], k[2]) for L in al.LECKEK for k in L['kviz']] + [(q, v, 0) for _, q, v, _ in al.ZARO_KERDESEK]
        leghosszabb = 0
        for q, v, j in mind:
            self.assertEqual(len(v), 3, q)
            self.assertEqual(len(set(v)), 3, q)
            tobbi = max(len(x) for i, x in enumerate(v) if i != j)
            self.assertLessEqual(len(v[j]), tobbi * 1.25 + 2, q)
            leghosszabb += len(v[j]) > tobbi
        self.assertLess(leghosszabb / len(mind), 0.4)

    def test_zaro_kerdesek(self):
        szint = {L['slug']: L['szint'] for L in al.LECKEK}
        leckes = {k[0] for L in al.LECKEK for k in L['kviz']}
        for s, q, _, _ in al.ZARO_KERDESEK:
            self.assertIn(s, szint)
            self.assertNotIn(q, leckes)
        for sz in al.SZINTEK:
            self.assertGreaterEqual(sum(szint[z[0]] == sz for z in al.ZARO_KERDESEK), 10)


if __name__ == '__main__':
    unittest.main()
