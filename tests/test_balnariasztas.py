import unittest
from unittest.mock import patch

from eszkozok import balnariasztas as b

CIM = '0x' + 'ab' * 20


def nincs_kotes(*_):
    return False, None


class HyperliquidTests(unittest.TestCase):
    def test_uj_nagy_pozicio_nyitas(self):
        e = b.hl_valtozas(CIM, 'BTC', None, {'szi': 600.0, 'ertek': 30e6, 'tokeattetel': 20, 'likvid': 40000.0}, 50000.0, 0, nincs_kotes)
        self.assertEqual(len(e), 1)
        self.assertIn('új 30,0 millió dolláros BTC long', e[0]['szoveg'])
        self.assertIn('/akademia/balnafigyeles/', e[0]['szoveg'])

    def test_kis_pozicio_nem_riaszt(self):
        self.assertEqual(b.hl_valtozas(CIM, 'BTC', None, {'szi': 400.0, 'ertek': 20e6}, 50000.0, 0, nincs_kotes), [])

    def test_likvidalt_pozicio(self):
        e = b.hl_valtozas(CIM, 'ETH', {'szi': -20000.0}, None, 1500.0, 0, lambda *_: (True, -3e6))
        self.assertEqual(len(e), 1)
        self.assertIn('Likvidálták', e[0]['szoveg'])
        self.assertIn('/akademia/long-short-tokeattetel/', e[0]['szoveg'])

    def test_zaras_eredmennyel(self):
        e = b.hl_valtozas(CIM, 'ETH', {'szi': 20000.0}, None, 1500.0, 0, lambda *_: (False, 2.5e6))
        self.assertIn('2,5 millió dollár nyereséggel', e[0]['szoveg'])

    def test_megfordulas(self):
        e = b.hl_valtozas(CIM, 'BTC', {'szi': 600.0}, {'szi': -600.0, 'ertek': 30e6}, 50000.0, 0, nincs_kotes)
        self.assertIn('megfordult', e[0]['szoveg'])

    def test_bovites_csak_meretvaltozasbol(self):
        e = b.hl_valtozas(CIM, 'BTC', {'szi': 300.0}, {'szi': 900.0, 'ertek': 45e6}, 50000.0, 0, nincs_kotes)
        self.assertIn('bővítette', e[0]['szoveg'])
        self.assertEqual(b.hl_valtozas(CIM, 'BTC', {'szi': 300.0}, {'szi': 301.0, 'ertek': 15e6}, 50000.0, 0, nincs_kotes), [])


class ApranTests(unittest.TestCase):
    def futtat(self, szik, lepes=1200):
        """A tárca BTC-mérete az egymás utáni ellenőrzéseknél; visszaadja körönként az események számát."""
        all_, ki = {'hl': {'tarcak': [CIM], 'tarcak_ido': 1e12}}, []
        for i, szi in enumerate(szik):
            st = {'assetPositions': [{'position': {'coin': 'BTC', 'szi': szi, 'positionValue': abs(szi) * 50000}}] if szi else []}
            valasz = lambda url, d, st=st, **_: [] if d['type'] == 'userFillsByTime' else st  # noqa: E731
            with patch.object(b, 'get', valasz), patch.object(b.time, 'sleep'):
                ki.append(len(b.f_hyperliquid(all_, 1_000_000 + i * lepes, {'BTC': 50000.0})))
        return ki

    def test_aprankent_epitett_pozicio_egyszer_riaszt(self):
        self.assertEqual(self.futtat([0, 150, 300, 450, 600, 650, 700]), [0, 0, 0, 0, 1, 0, 0])  # 600 BTC = 30 millió $

    def test_lassu_valtozas_nem_riaszt(self):
        self.assertEqual(sum(self.futtat([0, 100, 200, 300, 400, 500, 600, 700], lepes=3 * 3600)), 0)

    def test_meglevo_pozicio_nem_riaszt(self):
        self.assertEqual(self.futtat([2000, 2000, 0]), [0, 0, 1])

    def test_regi_allapot_formatum(self):
        all_ = {'hl': {'tarcak': [CIM], 'tarcak_ido': 1e12, 'ido': 999_000, 'poz': {CIM: {'BTC': {'szi': 5.0}}}}}
        with patch.object(b, 'get', return_value={'assetPositions': []}), patch.object(b.time, 'sleep'):
            self.assertEqual(b.f_hyperliquid(all_, 1_000_000, {'BTC': 50000.0}), [])


class LancTests(unittest.TestCase):
    def test_btc_visszajaro_nelkul_szamol(self):
        tx = {'hash': 'h1', 'inputs': [{'prev_out': {'addr': 'A', 'value': 5000e8}}],
              'out': [{'addr': 'B', 'value': 4000e8}, {'addr': 'A', 'value': 999e8}]}
        e = b.btc_tx_esemeny(tx, 50000.0)
        self.assertIn('4 000 BTC', e['szoveg'])
        self.assertEqual(e['ertek'], 4000 * 50000.0)

    def test_btc_atrendezes_sajat_cimre_nem_riaszt(self):
        tx = {'hash': 'h2', 'inputs': [{'prev_out': {'addr': 'A', 'value': 5000e8}}], 'out': [{'addr': 'A', 'value': 4999e8}]}
        self.assertIsNone(b.btc_tx_esemeny(tx, 50000.0))

    def test_usdt_kibocsatas(self):
        log = {'address': b.USDT, 'topics': [b.T_ISSUE], 'data': hex(1_000_000_000 * 10**6), 'transactionHash': '0x1', 'logIndex': '0x0'}
        e = b.stable_esemeny(log)
        self.assertIn('1,00 milliárd dollár új USDT', e['szoveg'])

    def test_usdc_egeto(self):
        log = {'address': b.USDC, 'topics': [b.T_TRANSFER, '0x' + '1' * 64, b.NULLA32], 'data': hex(600_000_000 * 10**6),
               'transactionHash': '0x2', 'logIndex': '0x1'}
        self.assertIn('kivonva', b.stable_esemeny(log)['szoveg'])

    def test_kis_usdc_nem_riaszt(self):
        log = {'address': b.USDC, 'topics': [b.T_TRANSFER, b.NULLA32, '0x' + '1' * 64], 'data': hex(5 * 10**6)}
        self.assertIsNone(b.stable_esemeny(log))


class LikvidacioTests(unittest.TestCase):
    def valasz(self, *tetelek):
        return {'data': [{'instId': 'BTC-USDT-SWAP', 'details': [
            {'ts': str(ts), 'posSide': o, 'side': 'sell', 'sz': str(sz), 'bkPx': '50000'} for ts, o, sz in tetelek]}]}

    def test_elso_futas_csak_alapallapot(self):
        all_ = {}
        t = b.okx_tetelek(self.valasz((1000, 'long', 10000)), 'BTC', 0.01)
        self.assertEqual(b.okx_feldolgoz(all_, 'BTC', t, 10), [])
        self.assertEqual(all_['okx']['BTC'], 1000)

    def test_nagy_egyedi_es_hullam(self):
        most = 100000
        all_ = {'okx': {'BTC': 1}}
        t = b.okx_tetelek(self.valasz((most * 1000 - 5, 'long', 40000)), 'BTC', 0.01)  # 20 millió $
        e = b.okx_feldolgoz(all_, 'BTC', t, most)
        kulcsok = {x['kulcs'] for x in e}
        self.assertTrue(any(k.startswith('okx:BTC') for k in kulcsok))
        self.assertIn('hullam:BTC:long', kulcsok)
        # ugyanaz a tétel másodszor már nem új
        self.assertEqual([x for x in b.okx_feldolgoz(all_, 'BTC', t, most) if x['kulcs'].startswith('okx:')], [])


class SpamTests(unittest.TestCase):
    def ev(self, k, v):
        return b.esemeny(k, v, 'c', 'm', 'l')

    def test_hules_es_napi_keret(self):
        all_ = {}
        self.assertEqual(len(b.valogat(all_, [self.ev('a', 1), self.ev('a', 1)], 1000)), 1)
        self.assertEqual(b.valogat(all_, [self.ev('a', 1)], 1100), [])
        self.assertEqual(b.valogat(all_, [self.ev('b', 1)], 1000 + 23 * 3600), [])  # naponta max 1 poszt
        self.assertEqual(len(b.valogat(all_, [self.ev('c', 1)], 1000 + 24 * 3600)), 1)

    def test_max_tetel_a_legnagyobbak(self):
        t = b.valogat({}, [self.ev(str(i), i) for i in range(10)], 1)
        self.assertEqual([x['kulcs'] for x in t], ['9', '8'])

    def test_uzenet_figyelmeztetessel(self):
        self.assertIn('nem befektetési tanács', b.uzenet([self.ev('a', 1)]))
        self.assertIn('https://crggradar.hu', b.uzenet([self.ev('a', 1)]))


if __name__ == '__main__':
    unittest.main()
