import unittest

from eszkozok import utofeldolgozas as post

FOOLDAL = '<body><main><section class="section" id="hangulat" hidden></section></main></body>'
NAPI = '<body><main><p>elemzés</p><div class="pn"><a href="../">Összes</a></div></main></body>'
NAPI_UT = 'napi/2026-12-23/index.html'


class TelegramDobozTests(unittest.TestCase):
    def test_fooldalon_a_hangulat_elott(self):
        h, van = post.telegram_doboz(FOOLDAL, 'index.html')
        self.assertTrue(van)
        self.assertLess(h.index('class="cgf-tgd"'), h.index('id="hangulat"'))
        self.assertIn('href="https://t.me/CRGGRADAR"', h)
        self.assertIn('data-goatcounter-click="telegram-box-fooldal"', h)

    def test_napi_elemzes_vegen_a_lapozo_elott(self):
        h, van = post.telegram_doboz(NAPI, NAPI_UT)
        self.assertTrue(van)
        self.assertLess(h.index('elemzés</p>'), h.index('class="cgf-tgd"'))
        self.assertLess(h.index('class="cgf-tgd"'), h.index('class="pn"'))
        self.assertIn('data-goatcounter-click="telegram-box-napi"', h)

    def test_ketszer_futtatva_nem_duplaz(self):
        h, _ = post.telegram_doboz(NAPI, NAPI_UT)
        self.assertEqual(post.telegram_doboz(h, NAPI_UT), (h, True))

    def test_mas_oldalra_nem_kerul(self):
        for ut in ('napi/index.html', 'tanulj/index.html'):
            self.assertEqual(post.telegram_doboz(NAPI, ut), (NAPI, True))

    def test_jelzi_ha_nincs_meg_a_helye(self):
        self.assertEqual(post.telegram_doboz('<body></body>', 'index.html'), ('<body></body>', False))


if __name__ == '__main__':
    unittest.main()
