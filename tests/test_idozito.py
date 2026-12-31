import datetime as dt, os, re, sys, unittest
from unittest import mock

GYOKER = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, os.path.join(GYOKER, 'eszkozok'))
import idozito as t  # noqa: E402

HETFO = dt.date(2027, 1, 4)


def ido(nap, ora, perc=0, het=HETFO):
    return dt.datetime.combine(het + dt.timedelta(days=nap), dt.time(ora, perc), t.BP)


def het_szimulacio(het, lepes=630):
    """Egy teljes hét a megadott lépésközzel: (kulcs, időpont) lista."""
    a, ki, ts = {}, [], ido(0, 0, het=het).timestamp()
    while ts < ido(6, 23, 59, het).timestamp():
        most = dt.datetime.fromtimestamp(ts, t.BP)
        for kulcs, _, _ in t.posztok(a, most):
            a[kulcs] = most.date().isoformat()
            ki.append((kulcs, most))
        ts += lepes
    return ki


class Menetrend(unittest.TestCase):
    def test_minden_poszt_idoben_es_egyszer(self):
        for het in (HETFO, dt.date(2027, 7, 5), dt.date(2027, 3, 22)):  # tél, nyár, óraátállítás hete
            ki = het_szimulacio(het)
            self.assertEqual(len(ki), sum(len(m[1]) for m in t.MENETREND))
            for kulcs, mikor in ki:
                _, napok, ora, perc, _, _ = next(m for m in t.MENETREND if m[0] == kulcs)
                keses = (mikor.replace(tzinfo=None) - dt.datetime.combine(mikor.date(), dt.time(ora, perc))).total_seconds()
                self.assertIn(mikor.weekday(), napok)
                self.assertLess(keses, 25 * 60, kulcs)

    def test_ejjel_nincs_poszt(self):
        for nap in range(7):
            for ora in (22, 23, 0, 3, 6):
                self.assertEqual(t.posztok({}, ido(nap, ora)), [])

    def test_egy_sorbol_egyszerre_egy(self):
        fajlok = [t.SOR.get(f, f) for _, f, _ in t.posztok({}, ido(1, 21))]
        self.assertEqual(len(fajlok), len(set(fajlok)))

    def test_elso_futas_nem_ismetel(self):
        a = t.kezdoallapot(ido(1, 20))
        self.assertTrue(all(f == 'telegram-jatek.yml' for _, f, _ in t.posztok(a, ido(1, 20))))
        self.assertNotEqual(t.posztok(a, ido(2, 10)), [])

    def test_gyakoriak(self):
        self.assertEqual(len(t.gyakoriak({}, 1e9)), 3)
        self.assertEqual(t.gyakoriak({'balna': 1e9, 'riasztas': 1e9, 'adatok': 1e9}, 1e9 + 600), [])

    def test_kovetkezo(self):
        kezd = ido(0, 4).timestamp()
        self.assertEqual(t.kovetkezo({}, kezd, kezd + t.VARAKOZAS), ido(0, 7, 15).timestamp())
        self.assertIsNone(t.kovetkezo({}, kezd, kezd + 3600))


class Futas(unittest.TestCase):
    def futtat(self, perc, indit):
        with mock.patch.dict(os.environ, ALLAPOT='/nincs/ilyen', ALLAPOT_AG='x'), mock.patch.object(t, 'ment'), \
                mock.patch.object(t, 'varakozasi_perc', return_value=perc), mock.patch.object(t, 'indit', side_effect=indit), \
                mock.patch.object(t, 'kovetkezo', return_value=None):
            t.main()

    def test_lanc_hiba_utan_is_folytatodik(self):
        hivasok = []

        def indit(fajl, be=None):
            hivasok.append(fajl)
            if fajl != 'idozito.yml':
                raise OSError('teszt')
        self.futtat(10, indit)
        self.assertEqual(hivasok[-1], 'idozito.yml')

    def test_varakozasi_ido_nelkul_nem_lancol(self):
        hivasok = []
        self.futtat(0, lambda fajl, be=None: hivasok.append(fajl))
        self.assertNotIn('idozito.yml', hivasok)


class Munkafolyamatok(unittest.TestCase):
    def olvas(self, fajl):
        with open(os.path.join(GYOKER, '.github', 'workflows', fajl), encoding='utf-8') as f:
            return f.read()

    def test_fajlok_es_bemenetek(self):
        for _, _, _, _, fajl, be in t.MENETREND:
            s = self.olvas(fajl)
            self.assertIn('workflow_dispatch:', s)
            self.assertNotIn('schedule:', s)  # különben kétszer posztolna
            if be:
                lehet = re.search(r'options: \[(.*?)\]', s).group(1).split(', ')
                self.assertIn(be['mod'], lehet)
        for _, _, fajl in t.GYAKORI:
            self.assertIn('workflow_dispatch:', self.olvas(fajl))


if __name__ == '__main__':
    unittest.main()
