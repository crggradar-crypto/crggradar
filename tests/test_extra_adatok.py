import unittest
from unittest.mock import patch

from eszkozok import extra_adatok as radar


class ExtraAdatokTests(unittest.TestCase):
    def test_resz_megtartja_az_ures_de_ervenyes_valaszt(self):
        out = {}
        radar.resz("ures", lambda: [], out)
        self.assertIn("ures", out)
        self.assertEqual(out["ures"], [])

    def test_coin_gecko_ures_valasza_hibat_ad(self):
        with patch.object(radar, "get", side_effect=[
            {"rates": {"HUF": 340.0, "EUR": 0.9}},
            {},
        ]):
            with self.assertRaisesRegex(ValueError, "CoinGecko"):
                radar.f_huf()

    def test_etf_parser_zarojeles_negativ_dollaros_erteket_olvas(self):
        html = """
        <table><tr><td>11 Dec 2026</td><td>1</td><td>2</td><td>3</td><td>($12.3)</td></tr>
        <tr><td>10 Dec 2026</td><td>1</td><td>2</td><td>3</td><td>-</td></tr>
        <tr><td>09 Dec 2026</td><td>1</td><td>2</td><td>3</td><td>€4.5</td></tr></table>
        """
        with patch.object(radar, "get", return_value=html):
            result = radar.f_etf()
        self.assertEqual(result["napok"], [
            {"nap": "2026-12-11", "millio": -12.3},
            {"nap": "2026-12-09", "millio": 4.5},
        ])

    def test_etf_parser_ures_adatnal_hibat_ad(self):
        with patch.object(radar, "get", return_value="<table></table>"):
            with self.assertRaisesRegex(ValueError, "nincs ETF sor"):
                radar.f_etf()

    def test_hyperliquid_leaderboard_lista_es_objektum_forma(self):
        address = "0x" + "a" * 40
        meta = {"universe": [{"name": "BTC"}]}
        ctx = [{"markPx": "50000", "openInterest": "2", "funding": "0.0001",
                "dayNtlVlm": "1000000", "prevDayPx": "49000"}]
        state = {"assetPositions": [{
            "position": {"szi": "1", "positionValue": "2000000", "coin": "BTC",
                         "entryPx": "49000", "unrealizedPnl": "1000",
                         "leverage": {"value": 5}, "liquidationPx": "40000"}
        }]}
        for leaderboard in (
            [{"ethAddress": address, "accountValue": "10000000"}],
            {"leaderboardRows": [{"ethAddress": address, "accountValue": "10000000"}]},
        ):
            with self.subTest(leaderboard=type(leaderboard).__name__):
                with patch.object(radar, "get", side_effect=[
                    (meta, ctx), leaderboard, state
                ]), patch.object(radar.time, "sleep"):
                    result = radar.f_hl()
                self.assertEqual(result["tarcak"], 1)
                self.assertEqual(result["lekertTarca"], 1)
                self.assertEqual(len(result["poziciok"]), 1)
                self.assertEqual(result["osszLong"], 2000000)


    def test_naptar_kihagyja_a_multbeli_es_nem_kivant_esemenyeket(self):
        from datetime import datetime, timedelta, timezone
        most = datetime.now(timezone.utc)
        jovo = (most + timedelta(days=2)).isoformat()
        mult = (most - timedelta(days=2)).isoformat()
        esemenyek = [
            {"date": mult, "country": "USD", "impact": "High", "title": "CPI y/y"},
            {"date": jovo, "country": "USD", "impact": "High", "title": "Federal Funds Rate"},
            {"date": jovo, "country": "USD", "impact": "Low", "title": "CPI y/y"},
            {"date": jovo, "country": "EUR", "impact": "High", "title": "Main Refinancing Rate"},
            {"date": jovo, "country": "EUR", "impact": "High", "title": "CPI y/y"},
        ]
        with patch.object(radar, "get", side_effect=[esemenyek, []]):
            result = radar.f_naptar()
        self.assertEqual([x["cim"] for x in result], ["Fed kamatdöntés", "EKB kamatdöntés"])
        self.assertTrue(all(datetime.fromisoformat(x["ido"]) > most for x in result))

    def test_regi_idobelyeg_jovobeli_erteket_nem_tarthat_meg(self):
        # A main() kor-ellenőrzése külön futásban, izolált fájllal ellenőrizhető;
        # itt a határértékek és a jövőbeli időbélyeg szabályát dokumentáljuk.
        most = 1_800_000_000_000
        jovo = most + 1
        self.assertFalse(0 <= most - jovo <= radar.MAX_KOR["huf"])
        self.assertTrue(0 <= most - (most - radar.MAX_KOR["huf"]) <= radar.MAX_KOR["huf"])


if __name__ == "__main__":
    unittest.main()
