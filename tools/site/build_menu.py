"""Rewrite the Destinations dropdown (mega menu) on every preview page and the cruise build header.
Shows Traviso picks + top guides per region + "All N guides" and "Explore the map". Run after adding guides:
    python3 tools/site/build_menu.py
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
COLS = [('Europe', 'europe', ['amalfi-coast', 'lake-como', 'tuscany', 'rome', 'paris', 'french-riviera', 'greek-islands', 'switzerland', 'london', 'iceland']),
        ('The Americas', 'the-americas-antarctica', ['new-york-city', 'california-road-trip', 'miami', 'caribbean', 'turks-caicos', 'mexico', 'costa-rica', 'alaska', 'whistler', 'patagonia-peru']),
        ('Asia &amp; Pacific', 'asia-the-pacific', ['japan', 'bali', 'maldives', 'thailand', 'vietnam-cambodia', 'australia', 'french-polynesia', 'hawaii']),
        ('Africa &amp; Middle East', 'africa-the-middle-east', ['morocco', 'egypt-nile', 'kenya-tanzania', 'cape-town-winelands', 'dubai-abu-dhabi', 'jordan'])]
THEME = [('walt-disney-world', 'Walt Disney World'), ('universal-orlando', 'Universal Orlando'), ('disneyland-resort', 'Disneyland'), ('disneyland-paris', 'Disneyland Paris'), ('tokyo-disney-universal-japan', 'Tokyo Disney &amp; Universal Japan')]
PAT = re.compile(r'<div class="picks">.*?(?=<div class="side">)', re.S)


def mega(pre, G):
    a = lambda s: f'<a href="{pre}{s}/">{html.escape(G[s])}</a>' if s in G else ''
    more = lambda href, t: f'<a href="{href}" style="font-weight:600;color:var(--gold-d)">{t}</a>'
    out = ['<div class="picks"><h4>Traviso picks</h4>' + a('madeira') + a('azores') + a('portugal')
           + '<p style="color:var(--muted);font-size:13px;margin:8px 0 0">The places I know best and send clients back to.</p>'
           + more(f'{pre}destinations/', f'All {len(G)} destination guides →').replace('font-weight', 'margin-top:10px;font-weight')
           + more(f'{pre}destinations/#map', 'Explore the map →')
           + '<h4 style="margin-top:18px">Theme parks</h4>'
           + ''.join(f'<a href="{pre}{s}/" style="font:inherit;font-size:15px;padding:3px 0">{t}</a>' for s, t in THEME)
           + f'<a href="{pre}trip-styles/theme-parks/" style="font:inherit;font-size:15px;font-weight:600;padding:3px 0">All theme parks →</a></div>']
    for t, anc, ss in COLS[:2]:
        out.append(f'<div><h4>{t}</h4>' + ''.join(a(s) for s in ss) + more(f'{pre}destinations/#{anc}', f'All {t} →') + '</div>')
    (t1, a1, s1), (t2, a2, s2) = COLS[2], COLS[3]
    out.append(f'<div><h4>{t1}</h4>' + ''.join(a(s) for s in s1) + more(f'{pre}destinations/#{a1}', f'All {t1} →')
               + f'<h4 style="margin-top:16px">{t2}</h4>' + ''.join(a(s) for s in s2) + more(f'{pre}destinations/#{a2}', f'All {t2} →') + '</div>')
    return '\n     '.join(out) + '\n     '


def main():
    G = {g['s']: g['n'] for g in json.load(open(P('preview-site', 'assets', 'map', 'guides.json')))}
    files = glob.glob(P('preview-site', '*', 'index.html')) + glob.glob(P('preview-site', 'trip-styles', '*', 'index.html')) + glob.glob(P('preview-site', 'blog', '*', 'index.html')) + [P('tools', 'cruise_build', 'hdr.html')]
    n = 0
    for f in files:
        s = open(f).read()
        m = PAT.search(s)
        if not m:
            continue
        pm = re.search(r'<a href="([^"]*?)madeira/">', m.group(0))
        if not pm:
            continue
        s = s[:m.start()] + mega(pm.group(1), G) + s[m.end():]
        open(f, 'w').write(s)
        n += 1
    h = P('preview-site', 'home', 'index.html')
    t = open(h).read()
    open(h, 'w').write(re.sub(r'All \d+ destination guides →', f'All {len(G)} destination guides →', t))
    print(n, 'menus updated')


if __name__ == '__main__':
    main()
