"""Turns index.html and cheatsheet/index.html into the installable app in ../ride-the-wave."""
import hashlib, json, pathlib, re, urllib.request
SRC = pathlib.Path(__file__).parent
OUT = SRC.parent / 'ride-the-wave'
(OUT / 'fonts').mkdir(parents=True, exist_ok=True)
FONTS = 'https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700&family=Yeseva+One&display=swap'

def get(url):
    ua = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36'
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': ua}), timeout=30).read()

if not (OUT / 'fonts/fonts.css').exists():
    css, done = '', {}
    for name, block in re.findall(r'/\* ([\w-]+) \*/\s*(@font-face \{.*?\})', get(FONTS).decode(), re.S):
        if name != 'latin':
            continue
        url = re.search(r'url\((https://fonts\.gstatic\.com/[^)]+)\)', block).group(1)
        if url not in done:
            done[url] = f'font{len(done) + 1}.woff2'
            (OUT / 'fonts' / done[url]).write_bytes(get(url))
        css += block.replace(url, done[url]) + '\n'
    assert css
    (OUT / 'fonts/fonts.css').write_text(css)

HEAD = '''<link rel="stylesheet" href="fonts/fonts.css">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png">
<meta name="theme-color" content="#07353a">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Ride the Wave">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta property="og:title" content="Ride the Wave Baccarat"><meta property="og:description" content="Practice baccarat with a betting coach. Play money only.">
<meta property="og:image" content="https://quinning18.github.io/Casino-Games/ride-the-wave/preview.jpg"><meta name="twitter:card" content="summary_large_image">'''

# art.png -> icons, opening screen and link preview
from PIL import Image
ART = Image.open(SRC / 'art.png').convert('RGB')
def icon(name, size, scale):
    im, n = Image.new('RGB', (size, size), '#000'), round(size * scale)
    im.paste(ART.resize((n, n), Image.LANCZOS), ((size - n) // 2,) * 2)
    im.save(OUT / name, optimize=True)
for size in (180, 192, 512):
    icon(f'icon-{size}.png', size, .97)  # a sliver of black, so rounded masks keep the gold edge
icon('icon-maskable.png', 512, .74)  # Android may crop to a circle
ART.resize((900, 900), Image.LANCZOS).save(OUT / 'art.jpg', quality=84, optimize=True, progressive=True)
card = Image.new('RGB', (1200, 630), '#000'); card.paste(ART.resize((610, 610), Image.LANCZOS), (295, 10)); card.save(OUT / 'preview.jpg', quality=86, optimize=True)

def page(src, title, css, edits=()):
    s = src.read_text()
    def r(a, b):
        nonlocal s
        assert s.count(a) == 1, (s.count(a), a)
        s = s.replace(a, b)
    r(re.search(r'<link rel="stylesheet"[^>]*>', s).group(0), HEAD)
    r(re.search(r'<title>.*?</title>', s).group(0), f'<title>{title}</title>')
    s = re.sub(r'<meta name="claude:search"[^>]*>\n', '', s)
    r('content="width=device-width,initial-scale=1"', 'content="width=device-width,initial-scale=1,viewport-fit=cover"')
    r('</style>', css + '</style>')
    for a, b in edits:
        r(a, b)
    return s

# iOS blurs a strip just below the clock in home screen apps, so start up to 30px lower where there is an inset
SAFE = 'body{padding:calc(env(safe-area-inset-top) + min(env(safe-area-inset-top),30px)) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}a{color:#ffd15c}\n'
SPLASH = '''button{touch-action:manipulation}
#splash{border:0;padding:0;margin:0;width:100%;height:100%;max-width:none;max-height:none;background:#000;color:#fff}#splash[open]{display:grid;place-content:center;justify-items:center;gap:22px}
#splash img{width:min(92vw,68vh,560px);height:auto;display:block}#splash button{background:#ffd15c;color:#2b1c00;border:0;font-size:20px;font-weight:700;min-height:54px;padding:10px 64px}#splash p{font-size:14px;color:#cfd8e3}
'''
game = page(SRC / 'index.html', 'Ride the Wave', SAFE + SPLASH, [
    ('<h1>Baccarat practice', '<h1>Ride the Wave'),
    ('<section id="how"><h2>How ride the wave works</h2>', '<section id="how"><h2>How ride the wave works</h2><p><a href="cheatsheet.html">Open the cheat sheet</a></p>'),
    ('</body>', '''<footer><section><p class="note">A practice game with play money only. If gambling stops being fun, call 1-800-GAMBLER (US) for free, confidential help.</p></section></footer>
<dialog id="splash" aria-label="Ride the Wave Baccarat"><img src="art.jpg" width="900" height="900" alt="Ride the Wave Baccarat"><button id="play">Play</button><p>Practice with play money</p></dialog>
<script>{ // opening screen, once per launch
  const d=document.getElementById('splash');let seen;try{seen=sessionStorage.splash;sessionStorage.splash=1}catch{}
  document.getElementById('play').onclick=()=>d.close();if(!seen&&d.showModal)d.showModal()}</script>
<script>if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{})</script>
</body>'''),
])
sheet = page(SRC / 'cheatsheet/index.html', 'Ride the Wave cheat sheet', SAFE + 'nav{background:var(--felt);padding:6px max(18px,calc(50vw - 440px))}nav a{display:inline-block;padding:10px 0;font-weight:700}\n',
             [('<body>', '<body><nav><a href="./">Back to the table</a></nav>')])
(OUT / 'index.html').write_text(game)
(OUT / 'cheatsheet.html').write_text(sheet)
(OUT / 'manifest.webmanifest').write_text(json.dumps({
    'id': './', 'name': 'Ride the Wave', 'short_name': 'Ride the Wave', 'description': 'A baccarat practice table with a betting coach. Play money only.',
    'start_url': './', 'scope': './', 'display': 'standalone', 'background_color': '#000000', 'theme_color': '#07353a',
    'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
              {'src': 'icon-maskable.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, indent=1))
files = ['./', 'cheatsheet.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'art.jpg', 'fonts/fonts.css'] + sorted(f'fonts/{p.name}' for p in (OUT / 'fonts').glob('*.woff2'))
ver = hashlib.sha256((game + sheet).encode() + ART.tobytes()).hexdigest()[:10]
(OUT / 'sw.js').write_text(f'''// Keeps a copy of the app on the phone so it opens without internet.
const NAME = 'ride-the-wave-{ver}', FILES = {json.dumps(files)};
self.addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(FILES.map(f => new Request(f, {{cache: 'reload'}})))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('ride-the-wave-') && k != NAME).map(k => caches.delete(k)))).then(() => self.clients.claim())));
// Pages come from the network when there is one, so updates arrive; everything falls back to the saved copy.
self.addEventListener('fetch', e => {{
  if (e.request.method != 'GET' || new URL(e.request.url).origin != location.origin) return;
  const saved = () => caches.match(e.request, {{ignoreSearch: true}});
  e.respondWith(e.request.mode == 'navigate' ? fetch(e.request).then(r => r.ok ? r : saved().then(s => s || r)).catch(saved) : saved().then(r => r || fetch(e.request)));
}});
''')
(OUT / 'README.md').write_text('''# Ride the Wave

A baccarat practice table with a coach for the "ride the wave" betting ladder. Play money only. It installs to a phone's home screen and works offline.

**iPhone:** open the app's link in Safari, tap Share, then Add to Home Screen.
**Android:** open it in Chrome, tap the menu, then Install app or Add to Home screen.

No betting system beats the house over time. This is for practice.
''')
print('built', ver, sorted(p.name for p in OUT.iterdir()))
