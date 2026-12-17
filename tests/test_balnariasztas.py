import unittest
from unittest.mock import patch

from eszkozok import balnariasztas as b

CIM = '0x' + 'ab' * 20


def nincs_kotes(*_):
    return False, None


class HyperliquidTests(unittest.TestCase):
    def test_uj_nagy_pozicio_nyitas(self):
        e = b.hl_valtozas(CIM, 'BTC', None, {'szi': 300.0, 'ertek': 15e6, 'tokeattetel': 20, 'likvid': 40000.0}, 50000.0, 0, nincs_kotes)
        self.assertEqual(len(e), 1)
        self.assertIn('új 15,0 millió dolláros BTC long', e[0]['szoveg'])
        self.assertIn('/akademia/balnafigyeles/', e[0]['szoveg'])

    def test_kis_pozicio_nem_riaszt(self):
        self.assertEqual(b.hl_valtozas(CIM, 'BTC', None, {'szi': 10.0, 'ertek': 5e5}, 50000.0, 0, nincs_kotes), [])

    def test_likvidalt_pozicio(self):
        e = b.hl_valtozas(CIM, 'ETH', {'szi': -10000.0}, None, 1500.0, 0, lambda *_: (True, -3e6))
        self.assertEqual(len(e), 1)
        self.assertIn('Likvidálták', e[0]['szoveg'])
        self.assertIn('/akademia/long-short-tokeattetel/', e[0]['szoveg'])

    def test_zaras_eredmennyel(self):
        e = b.hl_valtozas(CIM, 'ETH', {'szi': 10000.0}, None, 1500.0, 0, lambda *_: (False, 2.5e6))
        self.assertIn('2,5 millió dollár nyereséggel', e[0]['szoveg'])

    def test_megfordulas(self):
        e = b.hl_valtozas(CIM, 'BTC', {'szi': 300.0}, {'szi': -300.0, 'ertek': 15e6}, 50000.0, 0, nincs_kotes)
        self.assertIn('megfordult', e[0]['szoveg'])

    def test_bovites_csak_meretvaltozasbol(self):
        e = b.hl_valtozas(CIM, 'BTC', {'szi': 300.0}, {'szi': 600.0, 'ertek': 30e6}, 50000.0, 0, nincs_kotes)
        self.assertIn('bővítette', e[0]['szoveg'])
        self.assertEqual(b.hl_valtozas(CIM, 'BTC', {'szi': 300.0}, {'szi': 301.0, 'ertek': 15e6}, 50000.0, 0, nincs_kotes), [])


class LancTests(unittest.TestCase):
    def test_btc_visszajaro_nelkul_szamol(self):
        tx = {'hash': 'h1', 'inputs': [{'prev_out': {'addr': 'A', 'value': 2000e8}}],
              'out': [{'addr': 'B', 'value': 1500e8}, {'addr': 'A', 'value': 499e8}]}
        e = b.btc_tx_esemeny(tx, 50000.0)
        self.assertIn('1 500 BTC', e['szoveg'])
        self.assertEqual(e['ertek'], 1500 * 50000.0)

    def test_btc_atrendezes_sajat_cimre_nem_riaszt(self):
        tx = {'hash': 'h2', 'inputs': [{'prev_out': {'addr': 'A', 'value': 2000e8}}], 'out': [{'addr': 'A', 'value': 1999e8}]}
        self.assertIsNone(b.btc_tx_esemeny(tx, 50000.0))

    def test_usdt_kibocsatas(self):
        log = {'address': b.USDT, 'topics': [b.T_ISSUE], 'data': hex(1_000_000_000 * 10**6), 'transactionHash': '0x1', 'logIndex': '0x0'}
        e = b.stable_esemeny(log)
        self.assertIn('1,00 milliárd dollár új USDT', e['szoveg'])

    def test_usdc_egeto(self):
        log = {'address': b.USDC, 'topics': [b.T_TRANSFER, '0x' + '1' * 64, b.NULLA32], 'data': hex(200_000_000 * 10**6),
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
        t = b.okx_tetelek(self.valasz((most * 1000 - 5, 'long', 12000)), 'BTC', 0.01)  # 6 millió $
        e = b.okx_feldolgoz(all_, 'BTC', t, most)
        kulcsok = {x['kulcs'] for x in e}
        self.assertTrue(any(k.startswith('okx:BTC') for k in kulcsok))
        self.assertIn('hullam:BTC:long', kulcsok)
        # ugyanaz a tétel másodszor már nem új
        self.assertEqual([x for x in b.okx_feldolgoz(all_, 'BTC', t, most) if x['kulcs'].startswith('okx:')], [])


class SpamTests(unittest.TestCase):
    def ev(self, k, v):
        return b.esemeny(k, v, 'c', 'm', 'l')

    def test_hules_es_oras_keret(self):
        all_ = {}
        self.assertEqual(len(b.valogat(all_, [self.ev('a', 1), self.ev('a', 1)], 1000)), 1)
        self.assertEqual(b.valogat(all_, [self.ev('a', 1)], 1100), [])
        b.valogat(all_, [self.ev('b', 1)], 1200)
        b.valogat(all_, [self.ev('c', 1)], 1300)
        self.assertEqual(b.valogat(all_, [self.ev('d', 1)], 1400), [])  # óránként max 3 poszt
        self.assertEqual(len(b.valogat(all_, [self.ev('e', 1)], 1000 + 3601)), 1)

    def test_max_tetel_a_legnagyobbak(self):
        t = b.valogat({}, [self.ev(str(i), i) for i in range(10)], 1)
        self.assertEqual([x['kulcs'] for x in t], ['9', '8', '7', '6'])

    def test_uzenet_figyelmeztetessel(self):
        self.assertIn('nem befektetési tanács', b.uzenet([self.ev('a', 1)]))
        self.assertIn('https://crggradar.hu', b.uzenet([self.ev('a', 1)]))


if __name__ == '__main__':
    unittest.main()
