import re
import unittest
from pathlib import Path
from unittest import mock

from eszkozok import utofeldolgozas as post


class SzakszavakTests(unittest.TestCase):
    def test_nem_tesz_linket_masik_linkbe(self):
        fooldal = (Path(__file__).parents[1] / 'index.html').read_text(encoding='utf-8')
        rovid = {slug: 'magyarázat' for _, _, slug in post.SZAKSZAVAK}
        with mock.patch.object(post, '_szotar_rovid', return_value=rovid):
            h = post.szakszavak(fooldal)
        self.assertIn('class="cgf-sz"', h)
        nyitva = False
        for m in re.finditer(r'<a\b[^>]*>|</a>', h.split('const SNAP')[0]):
            if m.group(0) == '</a>':
                nyitva = False
            else:
                self.assertFalse(nyitva, 'egymásba tett link: ' + m.group(0)[:80])
                nyitva = True


if __name__ == '__main__':
    unittest.main()
