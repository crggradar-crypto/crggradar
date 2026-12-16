# CRGG Radar – a forintos árfolyamoldalak (/…-arfolyam-forint/) számai.
# Közzétételkor az utofeldolgozas.py hívja. Az oldalakat a reggeli frissítés építi, és a felső nagy árat a böngésző
# az adat/extra.json-ból frissíti; ez a modul ugyanabból az adatból írja át a többit is (átváltó táblázatok, gyakori
# kérdés, 7 napos grafikon), hogy egy oldalon belül minden szám egyezzen. Ha nincs adat, az oldal változatlan marad.
import re

from elo_szamok import szam, NB, BP, usd as _usd
from datetime import datetime

OLDAL = {'bitcoin-arfolyam-forint': ('bitcoin', 'BTC'), 'ethereum-arfolyam-forint': ('ethereum', 'ETH'),
         'solana-arfolyam-forint': ('solana', 'SOL'), 'hype-arfolyam-forint': ('hyperliquid', 'HYPE'),
         'stellar-arfolyam-forint': ('stellar', 'XLM')}
HONAP = ('január', 'február', 'március', 'április', 'május', 'június', 'július', 'augusztus', 'szeptember', 'október',
         'november', 'december')


def ft(v):
    return szam(v, 0 if v >= 100 else 2 if v >= 1 else 4) + NB + 'Ft'


def kripto(v):
    return szam(v, 4 if v >= 1 else 8)


def olvas(s):
    """„0,001” / „10 000” -> szám"""
    return float(re.sub(r'\s', '', s).replace(',', '.'))


def grafikon(h, arak, r):
    mn, mx = min(arak), max(arak)
    if len(arak) < 10 or mx <= mn:
        return h
    pontok = ' '.join(f'{i / (len(arak) - 1) * 600:.1f},{8 + (mx - v) / (mx - mn) * 144:.1f}' for i, v in enumerate(arak))
    szin = '#3dffa8' if arak[-1] >= arak[0] else '#ff6b6b'
    uj, n = re.subn(r'<polyline points="[^"]*" fill="none" stroke="#[0-9a-f]+"',
                    f'<polyline points="{pontok}" fill="none" stroke="{szin}"', h, count=1)
    uj, m = re.subn(r'Legalacsonyabb: [^·<]*· legmagasabb: [^(<]*\(',
                    lambda _: f'Legalacsonyabb: {ft(mn * r)} · legmagasabb: {ft(mx * r)} (', uj, count=1)
    return uj if n and m else h  # a vonal és a felirat csak együtt cserélhető


def frissit(h, oldal, extra):
    """(új html, sikerült-e)"""
    cid, jel = OLDAL[oldal]
    huf = (extra or {}).get('huf') or {}
    adat, r = (huf.get('arak') or {}).get(cid) or {}, huf.get('usdhuf')
    usd, ts = adat.get('usd'), (extra or {}).get('ts')
    if not (usd and r and ts):
        return h, False
    ar, v = usd * r, adat.get('chg24') or 0
    d = datetime.fromtimestamp(ts / 1000, BP)
    eredeti, hiany = h, []

    def csere(minta, uj, kell=1):
        nonlocal h
        h, n = re.subn(minta, uj, h)
        if n < kell:
            hiany.append(minta)

    csere(r'(id="ar">)[^<]*', lambda m: m[1] + ft(ar))
    csere(r'(id="usd">)[^<]*', lambda m: m[1] + _usd(usd, 5 if usd < 1 else 2))
    csere(r'(id="ch"><span class=")(?:up|dn)(">)[^<]*',
          lambda m: m[1] + ('up' if v >= 0 else 'dn') + m[2] + ('+' if v > 0 else '-' if v < 0 else '') + szam(abs(v), 2) + '%')
    csere(r'(id="fx">)[^<]*', lambda m: m[1] + f'1 USD = {szam(r, 2)} Ft')
    csere(r'(id="fr">)[^<]*', lambda m: m[1] + f'Frissítve: {HONAP[d.month - 1]} {d.day}. {d:%H:%M}')
    csere(r'(<input id="b"[^>]* value=")[^"]*', lambda m: m[1] + szam(ar, 0 if ar >= 100 else 2))
    csere(rf'(<td>([\d\s,]+) {jel}</td><td class="n">)[^<]*', lambda m: m[1] + ft(olvas(m[2]) * ar))
    csere(rf'(<td>([\d\s,]+)\sFt</td><td class="n">)[^<]*', lambda m: m[1] + kripto(olvas(m[2]) / ar) + ' ' + jel)
    csere(rf'(Most 1 {jel} körülbelül )[\d\s,]+Ft', lambda m: m[1] + ft(ar), 2)  # a kérdés és a keresőknek szóló JSON-LD
    csere(rf'(var id="{cid}",usd=)[\d.]+,r=[\d.]+', lambda m: f'{m[1]}{usd},r={r}')
    if hiany:
        return eredeti, False
    # 100 Ft alatti árnál (pl. XLM) az átváltó se kerekítsen egész forintra
    h = h.replace('b.value=hf(num(a.value)*usd*r,0)', 'var v=num(a.value)*usd*r;b.value=hf(v,v>=100?0:2)')
    h = h.replace('if(usd&&r)var v=num(a.value)*usd*r;b.value=hf(v,v>=100?0:2)',
                  'if(usd&&r){var v=num(a.value)*usd*r;b.value=hf(v,v>=100?0:2)}')
    sor = next((c for c in (extra.get('piac') or []) if c.get('id') == cid), {})
    arak = [x for x in (sor.get('sparkline_in_7d') or {}).get('price') or [] if x]
    if arak:
        h = grafikon(h, arak + [usd], r)
    return h, True
