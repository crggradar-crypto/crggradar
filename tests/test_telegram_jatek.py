import datetime as dt, html, os, re, sys, unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'eszkozok'))
import telegram_jatek as t  # noqa: E402

HET = dt.date(2027, 1, 4)


def ido(nap, ora, perc=0):
    return t.helyi(HET + dt.timedelta(days=nap), ora, perc)


def lathato(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s))


class Tippverseny(unittest.TestCase):
    def test_savok(self):
        for ar in (900, 9000, 38123, 94210, 150000):
            h = t.hatarok(ar)
            self.assertEqual(h, sorted(set(h)))
            self.assertEqual(t.nyertes_sav(h, ar), 2)
        self.assertEqual(t.nyertes_sav([10, 20, 30, 40], 9.99), 0)
        self.assertEqual(t.nyertes_sav([10, 20, 30, 40], 10), 1)
        self.assertEqual(t.nyertes_sav([10, 20, 30, 40], 40), 4)

    def test_eredmeny_szoveg(self):
        x = {'het': '2027-01-04', 'ar': 100000, 'hatarok': t.hatarok(100000), 'szavazatok': [1, 2, 3, 10, 4]}
        s = t.eredmeny_szoveg(x, 104000)
        self.assertIn('50%-a', s)
        self.assertIn('január 10.', s)
        self.assertIn('+4,0%', s)
        self.assertIn('A legtöbben a jó sávra', s)
        self.assertIn('15%-a', t.eredmeny_szoveg(x, 100000))
        self.assertIn('nem érkezett tipp', t.eredmeny_szoveg(dict(x, szavazatok=[0] * 5), 1))
        self.assertIn('senki', t.eredmeny_szoveg(dict(x, szavazatok=[0, 1, 0, 0, 0]), 1))

    def test_teljes_het(self):
        """Hétfőtől a következő hétfőig, ál-Telegrammal: minden pontosan egyszer megy ki."""
        hivasok = []

        def hiv(modszer, adat):
            hivasok.append(modszer + ':' + adat.get('type', ''))
            if modszer == 'stopPoll':
                return {'options': [{'voter_count': n} for n in (1, 2, 3, 4, 5)]}
            return {'message_id': 7}
        a = {}
        with mock.patch.object(t, 'hiv', hiv), mock.patch.object(t, 'ment'), \
                mock.patch.object(t, 'get', return_value={'bitcoin': {'usd': 90000}}), \
                mock.patch.object(t, 'ar_ekkor', return_value=91000) as ar:
            ts = ido(0, 0).timestamp()
            while ts < ido(7, 12).timestamp():
                most = dt.datetime.fromtimestamp(ts, t.BP)
                for m in t.esedekes(a, most):
                    t.MODOK[m](a, most)
                ts += 300
        self.assertEqual(hivasok, ['sendPoll:regular', 'sendPoll:quiz', 'stopPoll:', 'sendMessage:'])
        ar.assert_called_once_with(int(ido(6, 20).timestamp()))
        self.assertNotIn('tipp', a)

    def test_torolt_poszt(self):
        a = {'tipp': {'uzenet': 1, 'het': HET.isoformat()}}
        with mock.patch.object(t, 'hiv', side_effect=t.TelegramHiba('stopPoll: Bad Request: message with poll to stop not found')):
            t.zaras(a, ido(2, 20))
        self.assertNotIn('tipp', a)
        a = {'tipp': {'uzenet': 1, 'het': HET.isoformat()}}
        with mock.patch.object(t, 'hiv', side_effect=t.TelegramHiba('stopPoll: Too Many Requests')):
            self.assertRaises(t.TelegramHiba, t.zaras, a, ido(2, 20))
        self.assertIn('tipp', a)


class Utemezes(unittest.TestCase):
    def test_ablakok(self):
        self.assertEqual(t.esedekes({}, ido(0, 12, 10)), [])
        self.assertEqual(t.esedekes({}, ido(0, 12, 15)), ['tipp'])
        self.assertEqual(t.esedekes({}, ido(0, 23)), [])
        self.assertEqual(t.esedekes({}, ido(1, 9)), ['tipp'])
        self.assertEqual(t.esedekes({}, ido(2, 16)), ['kviz'])
        a = {'tipp_het': HET.isoformat(), 'tipp': {'het': HET.isoformat()}, 'kviz_het': HET.isoformat()}
        self.assertEqual(t.esedekes(a, ido(2, 20)), ['zaras'])
        self.assertEqual(t.esedekes(a, ido(6, 20, 5)), ['eredmeny'])
        self.assertEqual(t.esedekes(a, ido(6, 23)), [])
        self.assertEqual(t.esedekes(a, ido(7, 13)), ['eredmeny', 'tipp'])


class Kviz(unittest.TestCase):
    def test_telegram_korlatok(self):
        for n in range(0, 150):
            k = t.kviz_szavazas(HET + dt.timedelta(weeks=n))
            self.assertLessEqual(len(k['question']), 300)
            self.assertLessEqual(len(lathato(k['explanation'])), 200)
            self.assertTrue(all(len(o['text']) <= 100 for o in k['options']))
            slug = re.search(r'/akademia/([^/]+)/', k['explanation']).group(1)
            jo = k['options'][k['correct_option_ids'][0]]['text']
            L = next(x for x in t.LECKEK if x['slug'] == slug)
            self.assertIn(jo, [q[1][q[2]] for q in L['kviz']])
            self.assertTrue(os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'akademia', slug, 'index.html')))
        p = t.tipp_szavazas(94210, HET)
        self.assertLessEqual(len(p['question']), 300)
        self.assertLessEqual(len(lathato(p['description'])), 1024)

    def test_minden_kerdes_sorra_kerul(self):
        k = {t.kviz_szavazas(HET + dt.timedelta(weeks=n))['question'] for n in range(3 * len(t.LECKEK))}
        self.assertGreater(len(k), 2.5 * len(t.LECKEK))


if __name__ == '__main__':
    unittest.main()
