"""Ways into the Wild Match Safari Finder from the rest of the site. Safe to run again: every insert is marked.

  - Destinations mega menu: a link at the end of the Africa & Middle East column, and a card in "Not sure where yet?"
  - Mobile menu and footer: a "Safari Finder" link
  - Safari and bush-to-beach guides: a "Find your Wild Match" banner above their itineraries

build_launch.py runs this before publishing, so a rebuilt guide or menu gets the links back.
    python3 tools/site/safari_links.py
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, 'preview-site')
BANNER_GUIDES = ['kenya-tanzania', 'rwanda', 'botswana-victoria-falls', 'namibia', 'cape-town-winelands', 'zanzibar', 'seychelles', 'mauritius']
COPY = {'zanzibar': 'Pair your beach days with the right safari.', 'seychelles': 'Pair your beach days with the right safari.',
        'mauritius': 'Pair your beach days with the right safari.'}


def banner(pre, slug):
    lede = COPY.get(slug, 'Pick your month and the animals you most want to see.')
    return f'''<!--SF-BANNER-->
<style>.sfb{{padding:0!important;background:#161616;color:#F2EADC}}.sfb .wrap{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);align-items:stretch;gap:0}}.sfb .ph{{background:#333 url({pre}assets/img/safari/cats.webp) center/cover;min-height:280px}}.sfb .tx{{padding:44px 48px}}.sfb .kick{{color:#E9CF94}}.sfb h2{{color:#fff;margin:6px 0 10px;font-size:clamp(28px,3vw,40px)}}.sfb p{{color:#D9D1BF;margin:0 0 22px;max-width:520px}}.sfb .btn{{background:#F0E3C2;border-color:#F0E3C2;color:#161616}}.sfb .tiers{{display:flex;gap:10px;align-items:center;margin:0 0 22px;font-size:13px;color:#B9B09C}}.sfb .tiers img{{width:34px;height:34px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 2px #E8D5A8}}@media(max-width:800px){{.sfb .wrap{{grid-template-columns:1fr;padding:0}}.sfb .ph{{min-height:200px}}.sfb .tx{{padding:28px 22px 34px}}}}</style>
<section class="sfb" aria-label="Wild Match Safari Finder"><div class="wrap">
 <div class="ph" role="img" aria-label="Leopard resting on an acacia branch"></div>
 <div class="tx"><p class="kick">Wild Match · Safari Finder</p><h2>Not sure which safari is yours?</h2>
  <p>{lede} Six quick questions match you with sample safaris, lodges, the best months and an honest price range.</p>
  <div class="tiers"><img src="{pre}assets/img/safari/tier-lion.webp" alt=""><img src="{pre}assets/img/safari/tier-rhino.webp" alt=""><img src="{pre}assets/img/safari/tier-gor.webp" alt=""><span>From The Lion to The Gorilla</span></div>
  <a class="btn" href="{pre}safari-finder/">Find my Wild Match</a></div>
</div></section>
<!--/SF-BANNER-->
'''


def add_links(s):
    m = re.search(r'<a href="([^"]*?)madeira/">', s)
    if not m:
        return s
    pre = m.group(1)
    sf = pre + 'safari-finder/'
    # mega menu: end of the Africa & Middle East column
    if 'data-sf="mega"' not in s:
        s = re.sub(r'(<h4 style="margin-top:16px">Africa &amp; Middle East</h4>.*?)(<a href="[^"]*destinations/#africa-the-middle-east")',
                   lambda x: x.group(1) + f'<a data-sf="mega" href="{sf}" style="font-weight:600;color:var(--gold-d)">Safari Finder: find your Wild Match →</a>' + x.group(2), s, count=1, flags=re.S)
    # "Not sure where yet?" card
    if 'data-sf="side"' not in s:
        s = re.sub(r'(<a class="card" href="[^"]*#styles"><b>Browse by trip style</b>.*?</a>)',
                   lambda x: x.group(1) + f'<a class="card" data-sf="side" href="{sf}"><b>Safari Finder</b><br><span style="color:var(--muted)">Match your must-see animals to a safari</span></a>', s, count=1, flags=re.S)
    # thumbnails on the "Not sure where yet?" cards
    if 'class="card th"' not in s:
        def th(x):
            href, inner = x.group(1), x.group(2)
            key = 'safari' if 'safari-finder' in href else ('when' if '#when' in href else ('styles' if '#styles' in href else None))
            if not key:
                return x.group(0)
            return (f'<a class="card th"{x.group(3) or ""} href="{href}"><img src="{pre}assets/img/menu/{key}.webp" alt="" width="56" height="56" loading="lazy">'
                    f'<span>{inner}</span></a>')
        side = re.search(r'<div class="side">.*?</div>', s, re.S)
        if side:
            new = re.sub(r'<a class="card"((?: data-sf="side")?) href="([^"]+)">(.*?)</a>', lambda x: th(type('m', (), {'group': lambda self, i: [x.group(0), x.group(2), x.group(3), x.group(1)][i]})()), side.group(0), flags=re.S)
            s = s[:side.start()] + new + s[side.end():]
    # mobile menu
    if 'data-sf="mm"' not in s:
        s = re.sub(r'(<details class="mm">.*?<a href="[^"]*trip-styles/">Trip Styles</a>)', lambda x: x.group(1) + f'<a data-sf="mm" href="{sf}">Safari Finder</a>', s, count=1, flags=re.S)
    # footer, Destinations column
    if 'data-sf="ft"' not in s:
        s = re.sub(r'(<footer>.*?<h4>Destinations</h4>.*?)(</div>)', lambda x: x.group(1) + f'<a data-sf="ft" href="{sf}">Safari Finder</a>' + x.group(2), s, count=1, flags=re.S)
    return s


def run():
    files = glob.glob(os.path.join(P, '*', 'index.html')) + glob.glob(os.path.join(P, 'trip-styles', '*', 'index.html')) \
        + glob.glob(os.path.join(P, 'blog', '*', 'index.html')) + glob.glob(os.path.join(P, 'safari-finder', '*', 'index.html'))
    hdr = os.path.join(ROOT, 'tools', 'cruise_build', 'hdr.html')
    if os.path.exists(hdr):
        files.append(hdr)
    n = b = 0
    for f in files:
        s = open(f).read()
        t = add_links(s)
        slug = os.path.basename(os.path.dirname(f))
        if slug in BANNER_GUIDES and '<!--SF-BANNER-->' not in t and '<section id="itineraries">' in t:
            pre = re.search(r'<a href="([^"]*?)madeira/">', t).group(1)
            t = t.replace('<section id="itineraries">', banner(pre, slug) + '\n<section id="itineraries">', 1)
            b += 1
        if t != s:
            open(f, 'w').write(t)
            n += 1
    print('safari links:', n, 'files updated,', b, 'banners added')


if __name__ == '__main__':
    run()
