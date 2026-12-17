// CRGG Akadémia – a szintjelvények képeinek (1200×630 PNG) elkészítése Playwright-tal.
// Futtatás a tároló gyökeréből:  node eszkozok/jelvenyek.js   (Playwright és Chromium kell hozzá)
// Kimenet: akademia/jelveny/szint-1.png … szint-4.png (utána 256 színre tömörítve, Pillow-val: kb. 470 KB → 130 KB). Csak akkor kell újra futtatni, ha a dizájn vagy a szintek neve változik.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const GY = process.cwd();
const SZINTEK = { 1: ['Alapok', '#3dffa8'], 2: ['Haladó', '#e2b84b'], 3: ['Piacolvasás', '#ff9f6b'], 4: ['Gyakorlat', '#6bc7ff'] };
const b64 = f => fs.readFileSync(path.join(GY, f)).toString('base64');
const LATIN = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212';
const EXT = 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+A720-A7FF';
// A betűtípus két részletben van (latin és latin-ext, pl. ő, ű): mindkettőt betöltjük a saját karaktertartományával.
const font = (n, alap) => [['latin', LATIN], ['latin-ext', EXT]].map(([r, u]) =>
  `@font-face{font-family:"${n}";src:url(data:font/woff2;base64,${b64(`fonts/${alap}-${r}.woff2`)}) format("woff2");unicode-range:${u}}`).join('\n');
const ikon = 'data:image/svg+xml;base64,' + b64('ikon.svg');

const html = (sz, [nev, szin]) => `<!doctype html><html><head><meta charset="utf-8"><style>
${font('Unbounded', 'Unbounded-700')}
${font('Plex', 'IBMPlexSans-500')}
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;background:#07100d;color:#e8f3ee;font-family:Plex,sans-serif;overflow:hidden;position:relative;
 background-image:radial-gradient(700px 420px at 18% 50%,${szin}2a,transparent 70%),radial-gradient(600px 300px at 100% 0%,#e2b84b14,transparent 70%)}
.racs{position:absolute;inset:0;background-image:linear-gradient(#1c3a2f55 1px,transparent 1px),linear-gradient(90deg,#1c3a2f55 1px,transparent 1px);background-size:40px 40px;mask-image:linear-gradient(90deg,#000,transparent 75%)}
.erem{position:absolute;left:90px;top:115px;width:400px;height:400px;border-radius:50%;
 background:conic-gradient(from 200deg,#f7e3a1,#e2b84b,#8a6a1c,#e2b84b,#f7e3a1,#b88a2a,#f7e3a1);padding:18px;box-shadow:0 0 80px ${szin}55}
.belso{width:100%;height:100%;border-radius:50%;background:radial-gradient(circle at 50% 35%,#13281f,#07100d 75%);border:3px solid ${szin};
 display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px}
.szam{font-family:Unbounded;font-size:170px;line-height:1;color:${szin};text-shadow:0 0 30px ${szin}88}
.szo{font-family:Unbounded;font-size:26px;letter-spacing:.2em;color:#f7e3a1}
.csillag{display:flex;gap:10px;margin-top:6px}.csillag i{width:16px;height:16px;transform:rotate(45deg);background:${szin}}
.csillag i.ki{background:#1c3a2f}
.jobb{position:absolute;left:560px;top:118px;right:70px}
.mark{display:flex;align-items:center;gap:14px;font-family:Unbounded;font-size:26px;color:#e2b84b}
.mark img{width:62px;height:62px}
h1{font-family:Unbounded;font-size:60px;line-height:1.08;margin:34px 0 16px;color:#fff}
h1 span{color:${szin}}
.nev{font-size:34px;color:#cfe2d9}
.lab{position:absolute;left:560px;right:40px;bottom:62px;font-size:21px;color:#8fa89d}
.lab b{color:#3dffa8;font-weight:500}
</style></head><body><div class="racs"></div>
<div class="erem"><div class="belso"><div class="szam">${sz}</div><div class="szo">SZINT</div>
<div class="csillag">${[1, 2, 3, 4].map(i => `<i class="${i <= sz ? '' : 'ki'}"></i>`).join('')}</div></div></div>
<div class="jobb"><div class="mark"><img src="${ikon}">CRGG Akadémia</div>
<h1>${sz}. szint<br><span>teljesítve</span></h1><div class="nev">${nev}</div></div>
<div class="lab">Ingyenes kripto tananyag magyarul · <b>crggradar.hu/akademia</b></div>
</body></html>`;

(async () => {
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  fs.mkdirSync(path.join(GY, 'akademia', 'jelveny'), { recursive: true });
  for (const [sz, adat] of Object.entries(SZINTEK)) {
    await p.setContent(html(+sz, adat), { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(GY, 'akademia', 'jelveny', `szint-${sz}.png`) });
  }
  await b.close();
  console.log('Jelvények elkészültek: akademia/jelveny/szint-1..4.png');
})();
