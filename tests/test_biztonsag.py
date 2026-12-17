import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'eszkozok'))
import biztonsag as b  # noqa: E402
import telegram_biztonsag as t  # noqa: E402


class BiztonsagTeszt(unittest.TestCase):
    def test_oldal(self):
        h = b.oldal()
        self.assertIn("script-src 'self'", h)
        self.assertIn('gyorsteszt.js', h)
        self.assertEqual(h.count('type="checkbox" value="1"'), len(b.GYORSTESZT))
        self.assertIn('Ha már megtörtént', h)

    def test_tipp_korbeforog(self):
        self.assertEqual(t.uzenet(0), t.uzenet(len(b.TIPPEK)))
        self.assertNotEqual(t.uzenet(0), t.uzenet(1))
        self.assertIn('https://crggradar.hu/biztonsag/', t.uzenet(3))


if __name__ == '__main__':
    unittest.main()
