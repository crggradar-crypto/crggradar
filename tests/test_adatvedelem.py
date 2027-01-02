import re
import shutil
import tempfile
import unittest
from pathlib import Path

from eszkozok import szotar
from eszkozok.szotar_fogalmak import FOGALMAK


ROOT = Path(__file__).resolve().parents[1]


class AdatvedelemEsSzotarTests(unittest.TestCase):
    def test_adatvedelmi_oldal_tartalmazza_a_kotelezo_alapblokkokat(self):
        oldal = (ROOT / "adatvedelem" / "index.html").read_text(encoding="utf-8")
        for resz in (
            "Adatvédelmi tájékoztató",
            "Adatkezelő és kapcsolat",
            "GoatCounter",
            "CoinGecko",
            "localStorage",
            "A jogaid",
            "Jogalap:",
            "Megőrzés:",
            "Szingapúr",
            "NAIH",
            "info@crggradar.hu",
        ):
            with self.subTest(resz=resz):
                self.assertIn(resz, oldal)

    def test_adatvedelmi_oldalon_nincs_felkesz_szoveg(self):
        oldal = (ROOT / "adatvedelem" / "index.html").read_text(encoding="utf-8")
        for resz in ("véglegesíteni", "kiinduló változat", "ellenőrizni kell", "ellenőriznie kell"):
            with self.subTest(resz=resz):
                self.assertNotIn(resz, oldal)

    def test_szotargenerator_50_fogalmat_es_keresot_epit(self):
        with tempfile.TemporaryDirectory() as ideiglenes:
            cel = Path(ideiglenes) / "szotar"
            cel.mkdir()
            shutil.copyfile(ROOT / "szotar" / "index.html", cel / "index.html")
            for fogalom in FOGALMAK:
                mappa = cel / fogalom[0]
                mappa.mkdir()
                (mappa / "index.html").write_text("<html><title>Mit jelent?</title></html>", encoding="utf-8")
            regi_sz = szotar.SZ
            try:
                darab = szotar.csak_lista(ideiglenes)
            finally:
                szotar.SZ = regi_sz
            html = (cel / "index.html").read_text(encoding="utf-8")
            self.assertEqual(darab, 50)
            self.assertEqual(len(re.findall(r'<li><a href="[^"]+/">', html)), 50)
            self.assertIn('id="kereso"', html)
            self.assertIn('src="kereso.js"', html)
            self.assertIn("script-src 'self'", html)


if __name__ == "__main__":
    unittest.main()
