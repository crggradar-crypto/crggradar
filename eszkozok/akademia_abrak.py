# CRGG Akadémia – a leckék ábrái (kézzel írt, egyszerű SVG-k). Az akademia.py szúrja be őket a lecke szövegébe.
# ABRAK: lecke -> [(horgony, leírás képernyőolvasónak, SVG-tartalom, magasság, képaláírás)]
# A horgony a lecke szövegének az a része, amely ELÉ az ábra kerül; '' = a szöveg végére.
# A rajz szélessége mindig 360 egység, így telefonon is olvasható a 13-as betű.
import html
import math

W = 360
MIN = chr(0x2212)  # valódi mínuszjel


def t(x, y, s, c='', a='middle', m=13, b=False):
    c = 'mt' if c == 'm' else c  # az oldal .m osztálya a betűméretet is átírná
    return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{m}"{f" class={chr(34)}{c}{chr(34)}" if c else ""}{" font-weight=" + chr(34) + "600" + chr(34) if b else ""}>{html.escape(s)}</text>'


def doboz(x, y, w, h, c=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" class="db {c}"/>'


def von(x1, y1, x2, y2, c='m', sz=1.5, szag=False):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="v-{c}" stroke-width="{sz}"{" stroke-dasharray=" + chr(34) + "5 4" + chr(34) if szag else ""}/>'


def nyil(x1, y1, x2, y2, c='m', sz=2):
    """Egyenes nyíl, a hegye (x2, y2)."""
    h = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / h, (y2 - y1) / h
    bx, by = x2 - ux * 8, y2 - uy * 8
    return (von(x1, y1, round(bx, 1), round(by, 1), c, sz) +
            f'<path d="M{x2} {y2}L{bx - uy * 5:.1f} {by + ux * 5:.1f}L{bx + uy * 5:.1f} {by - ux * 5:.1f}z" class="f-{c}"/>')


def vonal(pontok, c, sz=2.5):
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pontok)}" class="v-{c}" fill="none" stroke-width="{sz}" stroke-linejoin="round" stroke-linecap="round"/>'


def kulcs(x, y):
    return (f'<g class="v-g" fill="none" stroke-width="2.2" stroke-linecap="round"><circle cx="{x}" cy="{y}" r="5"/>'
            f'<path d="M{x + 5} {y}h13m-4 0v5m-5-5v4"/></g>')


def kinalat():
    x = lambda ev: 40 + (ev - 2009) / 31 * 300
    y = lambda m: 180 - m / 21 * 140
    p, s, ev, adag = [(x(2009), y(0))], 0, 2009, 10.5
    for kov in (2012.9, 2016.5, 2020.4, 2024.3, 2028.3, 2032.3, 2036.3, 2040):
        s += adag
        adag /= 2
        p.append((x(kov), y(s)))
    ki = von(40, y(21), 340, y(21), 'd', 1.5, True) + t(44, y(21) - 8, 'Felső határ: 21 millió', 'd', 'start')
    ki += von(40, 180, 340, 180) + vonal(p, 'n')
    for e_ in (2012.9, 2016.5, 2020.4, 2024.3):
        i = (2012.9, 2016.5, 2020.4, 2024.3).index(e_)
        ki += f'<circle cx="{p[i + 1][0]:.1f}" cy="{p[i + 1][1]:.1f}" r="4" class="f-g"/>'
    ki += t(150, 128, 'felezések', 'g', 'start') + nyil(147, 122, p[1][0] + 8, p[1][1] + 4, 'g', 1.2)
    for e_ in (2010, 2020, 2030, 2040):
        ki += t(min(x(e_), 338), 198, str(e_), 'm')
    return ki


def lanc():
    ki = ''
    for i, (sajat, elozo) in enumerate((('A1', '–'), ('B7', 'A1'), ('C4', 'B7'))):
        x = 6 + i * 122
        ki += doboz(x, 20, 104, 108) + t(x + 52, 42, f'{i + 1}. blokk', 'g', b=True) + t(x + 52, 62, 'utalások', 'm')
        ki += t(x + 52, 87, f'előző: {elozo}', 'n' if i else 'm') + t(x + 52, 111, f'saját: {sajat}', b=True)
        if i:
            ki += nyil(x - 1, 83, x - 17, 103, 'n')
    return ki


def tarcak():
    ki = t(88, 20, 'Tőzsdei tárca', 'g', b=True) + t(272, 20, 'Saját tárca', 'g', b=True)
    ki += von(180, 8, 180, 222, 'm', 1)
    for x in (88, 272):
        ki += doboz(x - 62, 34, 124, 42) + t(x, 60, 'Te', b=True)
        ki += doboz(x - 62, 174, 124, 42) + t(x, 200, 'Blokklánc', b=True)
    ki += nyil(88, 78, 88, 100) + doboz(26, 102, 124, 46, 'fig') + t(76, 130, 'Tőzsde', b=True) + kulcs(112, 125) + nyil(88, 150, 88, 172)
    ki += kulcs(298, 55) + nyil(272, 78, 272, 172, 'n')
    ki += t(284, 130, 'közvetlenül', 'm', 'start', 12)
    return ki


def csalo():
    ki = doboz(8, 30, 214, 152, 'rossz')
    for i, s in enumerate(('Szia! Az ügyfélszolgálattól', 'írok. A fiókod ma éjfélkor', 'lejár! Küldd el a 12 szavas', 'kódodat, és megoldom.')):
        ki += t(20, 58 + i * 34, s, '', 'start')
    ki += t(8, 18, 'Példa egy csaló üzenetre', 'm', 'start')
    for y, s1, s2 in ((54, 'Ő ír rád', 'elsőként'), (98, 'Sürget', ''), (146, 'A kódodat', 'kéri')):
        ki += nyil(252, y, 226, y, 'd') + t(258, y + (4 if not s2 else -3), s1, 'd', 'start', b=True) + (t(258, y + 13, s2, 'd', 'start', b=True) if s2 else '')
    return ki


def ado():
    ki = doboz(90, 6, 180, 34, 'fig') + t(180, 28, 'Mit teszel a kriptóddal?', b=True)
    for x, cim, c, ered in ((8, ('Tartod, vagy másik', 'kriptóra cseréled'), 'jo', ('Nincs adó', '')), (186, ('Pénzre váltod, vagy', 'vásárolsz vele'), 'arany', ('15% szja', 'a nyereség után'))):
        k = x + 83
        ki += nyil(180 + (-30 if x < 100 else 30), 42, k, 66) + doboz(x, 68, 166, 50) + t(k, 89, cim[0]) + t(k, 107, cim[1])
        ki += nyil(k, 120, k, 142) + doboz(x, 144, 166, 50, c) + t(k, 174 if not ered[1] else 166, ered[0], 'n' if c == 'jo' else 'g', b=True) + (t(k, 184, ered[1], 'm') if ered[1] else '')
    return ki


def retegek():
    ki = ''
    for y, a_, b_, c in ((8, 'Alkalmazások', 'tokenek, DeFi, NFT', ''), (76, 'Második réteg (layer 2)', 'olcsó és gyors', 'jo'), (144, 'Ethereum fő lánc', 'biztonságos, de drágább lehet', 'arany')):
        ki += doboz(40, y, 280, 48, c) + t(180, y + 21, a_, b=True) + t(180, y + 38, b_, 'm')
    return ki + nyil(180, 58, 180, 74) + nyil(180, 126, 180, 142)


def rwa():
    ki = ''
    for i, (a_, b_, c) in enumerate((('Valódi eszköz', 'arany, állampapír', 'arany'), ('Kibocsátó', 'őrzi és tokenizálja', 'fig'), ('Token', 'egy kis rész belőle', 'jo'))):
        y = 6 + i * 66
        ki += doboz(16, y, 176, 46, c) + t(104, y + 20, a_, b=True) + t(104, y + 37, b_, 'm')
        if i:
            ki += nyil(104, y - 18, 104, y - 2)
    ki += t(214, 34, 'Létezik valóban?', 'g', 'start') + t(214, 93, 'Megbízható?', 'g', 'start') + t(214, 110, 'Ha csődbe megy?', 'g', 'start') + t(214, 166, 'Visszaváltható?', 'g', 'start')
    return ki


def pool():
    ki = doboz(126, 14, 108, 84, 'jo') + t(180, 40, 'Pool', b=True) + t(180, 62, 'ETH + USDC', 'n') + t(180, 82, 'okosszerződés', 'm')
    ki += doboz(6, 30, 56, 52) + t(34, 61, 'Te', b=True) + doboz(298, 30, 56, 52) + t(326, 61, 'Te', b=True)
    ki += nyil(64, 56, 124, 56) + t(94, 46, 'USDC', 'm') + nyil(236, 56, 296, 56, 'n') + t(266, 46, 'ETH', 'n')
    ki += doboz(76, 146, 208, 46, 'arany') + t(180, 166, 'Likviditást adó felhasználók', b=True) + t(180, 183, 'tokent tesznek be, díjat kapnak', 'm', m=12)
    ki += nyil(154, 144, 154, 100) + t(146, 126, 'token', 'm', 'end') + nyil(206, 100, 206, 144, 'g') + t(214, 126, 'díj', 'g', 'start')
    return ki


def jutalom():
    ki = von(14, 170, 346, 170)
    for i, (ev, j) in enumerate(((2009, 50), (2012, 25), (2016, 12.5), (2020, 6.25), (2024, 3.125))):
        h, x = j / 50 * 128, 20 + i * 66
        ki += f'<rect x="{x}" y="{170 - h:.1f}" width="48" height="{h:.1f}" rx="4" class="{"f-g" if i == 4 else "f-n"}" fill-opacity="{1 if i == 4 else .55}"/>'
        ki += t(x + 24, round(170 - h - 8, 1), str(j).replace('.', ','), 'g' if i == 4 else '', b=True) + t(x + 24, 188, str(ev), 'm')
    return ki + t(346, 20, 'BTC blokkonként', 'm', 'end')


def etf():
    ki = ''
    for y, cim, c, d1, d2 in ((8, 'Beáramlás', 'n', 'pénz', 'vétel'), (112, 'Kiáramlás', 'd', 'pénz', 'eladás')):
        ki += t(8, y + 12, cim, c, 'start', b=True) + t(352, y + 12, 'keresletet jelent' if c == 'n' else 'eladói nyomást jelent', 'm', 'end')
        for x, s in ((8, 'Befektető'), (136, 'ETF'), (264, 'Bitcoin')):
            ki += doboz(x, y + 26, 88, 44) + t(x + 44, y + 53, s, b=True)
        for x, s in ((98, d1), (226, d2)):
            ki += (nyil(x, y + 52, x + 36, y + 52, c) if c == 'n' or s == 'eladás' else nyil(x + 36, y + 52, x, y + 52, c)) + t(x + 18, y + 42, s, 'm', m=12)
    return ki


def tamasz():
    p = [(8, 120), (34, 60), (58, 86), (82, 142), (108, 98), (134, 58), (160, 100), (186, 141), (210, 104), (232, 92), (252, 142), (272, 182), (290, 168), (308, 147), (326, 172), (350, 200)]
    ki = f'<rect x="0" y="46" width="{W}" height="12" class="f-d" fill-opacity=".22"/><rect x="0" y="140" width="{W}" height="12" class="f-n" fill-opacity=".22"/>'
    ki += t(8, 36, 'Ellenállás: itt megfogják az eladók', 'd', 'start') + t(8, 172, 'Támasz: itt megfogják a vevők', 'n', 'start')
    ki += vonal(p, 'f')
    ki += t(352, 106, 'A letört támasz', 'g', 'end', b=True) + t(352, 122, 'itt már ellenállás', 'g', 'end') + f'<circle cx="308" cy="147" r="9" class="v-g" fill="none" stroke-width="2"/>'
    return ki


def skala():
    ki = ''
    for x0, cim, f in ((46, 'Lineáris', lambda v: v / 10000), (226, 'Logaritmikus', lambda v: (math.log10(v) - 1) / 3)):
        ki += t(x0 + 59, 16, cim, 'g', b=True) + von(x0, 28, x0, 168) + von(x0, 168, x0 + 118, 168)
        adat = [(10, 0), (100, 1), (1000, 2), (10000, 3)]
        y = lambda v: 168 - f(v) * 128
        pt = [(x0 + 4 + i / 30 * 110, y(10 ** (1 + i / 10))) for i in range(31)]
        ki += vonal(pt, 'n')
        for v, i in adat:
            if x0 > 100 or v in (1000, 10000):
                ki += von(x0 - 4, round(y(v), 1), x0, round(y(v), 1)) + t(x0 - 7, round(y(v), 1) + 4, {10: '10', 100: '100', 1000: '1000', 10000: '10 000'}[v], 'm', 'end', 11)
    return ki


def dca():
    ki = von(20, 168, 340, 168)
    for i, (ho, ar, btc, txt) in enumerate((('1. hónap', 20, .5, '0,000500'), ('2. hónap', 16, .625, '0,000625'), ('3. hónap', 25, .4, '0,000400'))):
        x = 72 + i * 108
        h1, h2 = ar / 25 * 112, btc / .625 * 112
        ki += f'<rect x="{x - 40}" y="{168 - h1:.1f}" width="34" height="{h1:.1f}" rx="4" class="f-g" fill-opacity=".75"/><rect x="{x + 6}" y="{168 - h2:.1f}" width="34" height="{h2:.1f}" rx="4" class="f-n" fill-opacity=".75"/>'
        ki += t(x - 23, round(168 - h1 - 6, 1), f'{ar} M', 'g', m=12) + t(x + 23, round(168 - h2 - 6, 1), txt, 'n', m=11) + t(x, 186, ho, 'm')
    ki += f'<rect x="20" y="6" width="12" height="12" rx="3" class="f-g"/>' + t(38, 17, 'BTC ára (Ft)', '', 'start') + f'<rect x="150" y="6" width="12" height="12" rx="3" class="f-n"/>' + t(168, 17, 'ennyi BTC-t kapsz 10 000 Ft-ért', '', 'start', 12)
    return ki


def funding():
    ki = ''
    for y, cim, c, bal in ((6, 'Pozitív funding', 'n', True), (106, 'Negatív funding', 'd', False)):
        ki += t(180, y + 12, cim, c, b=True)
        ki += doboz(8, y + 24, 112, 50, 'jo' if bal else '') + t(64, y + 46, 'Longok', b=True) + t(64, y + 64, 'erősebb kereslet' if bal else 'ők kapják', 'm', m=12)
        ki += doboz(240, y + 24, 112, 50, '' if bal else 'rossz') + t(296, y + 46, 'Shortok', b=True) + t(296, y + 64, 'ők kapják' if bal else 'erősebb kereslet', 'm', m=12)
        ki += (nyil(124, y + 50, 236, y + 50, c) if bal else nyil(236, y + 50, 124, y + 50, c)) + t(180, y + 42, 'fizetnek', 'm')
    return ki


def ora():
    ki, cx, cy, r = '', 180, 168, 124
    szel = ((0, 25, 'd', 1), (25, 45, 'd', .5), (45, 55, 'm', .6), (55, 75, 'n', .5), (75, 100, 'n', 1))
    pt = lambda v, q: (cx - q * math.cos(math.pi * v / 100), cy - q * math.sin(math.pi * v / 100))
    for a_, b_, c, o in szel:
        (x1, y1), (x2, y2) = pt(a_ + .6, r), pt(b_ - .6, r)
        ki += f'<path d="M{x1:.1f} {y1:.1f}A{r} {r} 0 0 1 {x2:.1f} {y2:.1f}" fill="none" class="v-{c}" stroke-opacity="{o}" stroke-width="20"/>'
    x, y = pt(20, 92)
    ki += von(cx, cy, round(x, 1), round(y, 1), 'f', 4) + f'<circle cx="{cx}" cy="{cy}" r="8" class="f-f"/>'
    ki += t(56, 192, '0', 'm') + t(304, 192, '100', 'm') + t(180, 28, '50', 'm')
    ki += t(8, 78, 'Félelem', 'd', 'start', b=True) + t(352, 78, 'Kapzsiság', 'n', 'end', b=True) + t(186, 118, 'Példa: 20', '', 'start') + t(186, 134, 'rendkívüli félelem', 'm', 'start', 12)
    return ki


def balnak():
    ki = von(180, 34, 180, 166) + t(172, 20, '← nettó short', 'd', 'end') + t(188, 20, 'nettó long →', 'n', 'start')
    for y, s, h in ((44, 'Csúcsragadozók', -96), (88, 'Élesek', -52), (132, 'Tömeg', 118)):
        ki += f'<rect x="{180 + min(h, 0)}" y="{y}" width="{abs(h)}" height="26" rx="4" class="{"f-n" if h > 0 else "f-d"}" fill-opacity=".75"/>'
        ki += t(190 if h < 0 else 170, y + 18, s, '', 'start' if h < 0 else 'end', b=True)
    return ki


def szintek():
    ki = ''
    for y, c, s1, s2 in ((10, 'n', 'Fordulat', '30 napos csúcs'), (54, 'n', 'Pattanás', '7 napos csúcs felett'), (98, 'g', 'Alap', '7 napos átlag körül'), (142, 'd', 'Esés, 1. támasz', '7 napos mélypont'), (186, 'd', 'Esés, 2. támasz', '30 napos mélypont')):
        ki += von(8, y + 14, 150, y + 14, c, 2.5 if c != 'g' else 12) if c != 'g' else f'<rect x="8" y="{y + 6}" width="142" height="16" class="f-g" fill-opacity=".35"/>'
        ki += t(162, y + 11, s1, c, 'start', b=True) + t(162, y + 28, s2, 'm', 'start', 12)
    ki += vonal([(10, 74), (26, 62), (42, 90), (58, 112), (76, 138), (92, 150), (108, 128), (126, 120), (144, 133)], 'f') + '<circle cx="144" cy="133" r="4.5" class="f-f"/>'
    return ki


def meglepetes():
    ki = von(180, 8, 180, 176, 'm', 1)
    for x, cim, teny, p, ered, c in ((0, 'Nincs meglepetés', 'várt: 3,0%  tény: 3,0%', [(14, 112), (40, 108), (66, 114), (90, 110), (112, 104), (136, 113), (166, 109)], 'kis mozgás', 'm'),
                                     (180, 'Van meglepetés', 'várt: 3,0%  tény: 3,4%', [(14, 92), (40, 88), (66, 94), (90, 90), (98, 138), (112, 124), (136, 142), (166, 134)], 'nagy mozgás', 'd')):
        ki += t(x + 90, 20, cim, 'g', b=True) + t(x + 90, 40, teny, '', m=12) + von(x + 90, 56, x + 90, 150, 'm', 1, True)
        ki += vonal([(x + a_, b_) for a_, b_ in p], 'n' if c == 'm' else 'd') + t(x + 90, 170, ered, c if c == 'd' else 'n', b=True)
    return ki


ABRAK = {
    'mi-a-bitcoin': [('<h2>Miért ingadozik', 'Grafikon: a forgalomban lévő bitcoin mennyisége egyre lassabban nő, és 21 milliónál áll meg.', kinalat, 206, 'Ennyi bitcoin van forgalomban: minden felezés után lassabban nő, és sosem lépi át a 21 milliót.')],
    'blokklanc': [('<h2>Ki írja', 'Ábra: három egymás utáni blokk, mindegyik tartalmazza az előző blokk ujjlenyomatát.', lanc, 138, 'Ha valaki átírja az 1. blokkot, megváltozik az ujjlenyomata (A1), és a 2. blokk már nem illik hozzá.')],
    'tarcak-es-seed-phrase': [('<h2>A helyreállító kód', 'Ábra: tőzsdei tárcánál a tőzsde őrzi a kulcsot, saját tárcánál te.', tarcak, 226, 'A különbség a kulcs: a tőzsdén a szolgáltatónál van, saját tárcánál nálad.')],
    'biztonsag-es-csalasok': [('<h2>Ha baj történt', 'Ábra: egy csaló üzenet három figyelmeztető jellel: ő ír elsőként, sürget, és a kódot kéri.', csalo, 190, 'Három jel egyetlen üzenetben. Bármelyik elég ahhoz, hogy ne válaszolj.')],
    'szabalyozas-es-adozas': [('<h2>Nyilvántartás', 'Ábra: tartásnál és kriptócserénél nincs adó, pénzre váltásnál és vásárlásnál a nyereség után 15% szja jár.', ado, 200, 'Egyszerűsített ábra magánszemélyeknek. A részletek fent és a Szabályozás oldalon.')],
    'ethereum': [('<h2>Kockázatok', 'Ábra: az alkalmazások a második rétegre, az pedig az ethereum fő láncára épül.', retegek, 198, 'A második réteg olcsóbban dolgozik, de a fő lánc biztonságára támaszkodik.')],
    'altcoinok-stablecoinok-rwa': [('', 'Ábra: a valódi eszközből a kibocsátón keresztül lesz token, minden lépésnél van mit ellenőrizni.', rwa, 190, 'Balra az út az eszköztől a tokenig, jobbra az, amire minden lépésnél érdemes rákérdezni.')],
    'defi': [('<h2>Kockázatok', 'Ábra: a felhasználó USDC-t ad a poolnak és ETH-t kap, a poolt más felhasználók töltik fel díjért cserébe.', pool, 198, 'Egy csere a decentralizált tőzsdén: nem egy cég, hanem a közös pool adja a tokent.')],
    'piaci-ciklusok': [('<h2>Bitcoin-dominancia', 'Oszlopdiagram: a blokkjutalom 50, 25, 12,5, 6,25, majd 2024 óta 3,125 bitcoin.', jutalom, 196, 'A bányászok jutalma minden felezéskor a felére csökken. Most 3,125 BTC jár egy blokkért.')],
    'etf-intezmenyi-penz': [('<h2>Hogyan olvasd', 'Ábra: beáramláskor az alap bitcoint vesz, kiáramláskor bitcoint ad el.', etf, 190, 'Beáramláskor az alap jellemzően bitcoint vesz, kiáramláskor elad.')],
    'grafikonolvasas': [('<h2>Mozgóátlag', 'Példagrafikon: az ár a támasz és az ellenállás között mozog, majd letöri a támaszt, amely ezután ellenállásként viselkedik.', tamasz, 210, 'Az ár kétszer is visszafordul a támasznál. Miután letöri, alulról már nem jut vissza fölé (kitalált példa).'),
                        ('<p>Egyetlen jel sosem elég', 'Két grafikon ugyanarról a növekedésről: lineáris skálán a végén kilő, logaritmikus skálán egyenes.', skala, 178, 'Ugyanaz az emelkedés 10-ről 10 000-re. Logaritmikus skálán minden tízszerezés ugyanakkora lépés.')],
    'kockazatkezeles-dca': [('<h2>Mit nem tud a DCA?', 'Oszlopdiagram: 20 millió forintos árnál 0,000500, 16 milliónál 0,000625, 25 milliónál 0,000400 bitcoin jut 10 000 forintért.', dca, 194, 'Ugyanaz a példa rajzban: amikor olcsóbb a bitcoin, ugyanannyi pénzért többet kapsz.')],
    'open-interest-es-funding': [('<p>A tőzsdék jellemzően néhány', 'Ábra: pozitív fundingnál a longok fizetnek a shortoknak, negatívnál fordítva.', funding, 186, 'Jellemzően az erősebb oldal fizet a másiknak. A kis pozitív érték viszont a szokásos alapállapot.')],
    'felelem-es-kapzsisag-index': [('<p>Érdemes az aznapi', 'Ábra: félkör alakú skála 0-tól 100-ig, a mutató példaként 20-on, a rendkívüli félelem sávjában áll.', ora, 200, 'A skála bal vége a félelem, a jobb a kapzsiság. A mutató állása csak példa.')],
    'balnafigyeles': [('<h2>A korlátai', 'Példaábra: a Csúcsragadozók és az Élesek nettó shortok, a Tömeg nettó long.', balnak, 172, 'Kitalált példa: a nyerő csoportok és a tömeg ellentétes oldalon állnak. Ilyenkor érdemes jobban figyelni.')],
    'btc-forgatokonyvek': [('<h2>„Hol tart most az ár?”', 'Ábra: öt szint egymás alatt: fordulat, pattanás, alap sáv, első és második támasz.', szintek, 220, 'A szintek sorrendje felülről lefelé. A fehér vonal egy kitalált ármozgás.')],
    'makronaptar': [('', 'Két grafikon: ha az adat megfelel a vártnak, kicsi a mozgás, ha eltér tőle, nagy.', meglepetes, 180, 'Kitalált példa: a szaggatott vonal az adat megjelenése. Nem a szám mozgat, hanem az eltérés a várttól.')],
}


def beszur(slug, torzs):
    for horgony, leiras, rajz, mag, alairas in ABRAK.get(slug, []):
        svg = rajz().replace('-' + '0.0', '0.0')
        abra = (f'<figure class="abra"><svg viewBox="0 0 {W} {mag}" role="img" aria-label="{html.escape(leiras)}">{svg}</svg>'
                f'<figcaption>{html.escape(alairas)}</figcaption></figure>\n')
        if horgony:
            assert torzs.count(horgony) == 1, f'{slug}: a horgony nem egyértelmű: {horgony}'
            torzs = torzs.replace(horgony, abra + horgony, 1)
        else:
            torzs = torzs.rstrip() + '\n' + abra
    return torzs
