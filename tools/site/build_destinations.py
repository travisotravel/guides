"""Rebuild the Destinations page (map + "Just added" + guides by region) and the map data from every published guide.

Published guides = the original 36 (tools/site/guides_original.json) + new guides listed in tools/site/published.json
({slug: "YYYY-MM-DD"}; the date drives the "New" badges, shown for 30 days).
    python3 tools/site/build_destinations.py
Then run tools/site/build_launch.py to publish.
"""
import datetime, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
e = lambda t: html.escape(str(t), quote=True)
NEW_DAYS = 30
SECTIONS = [('europe', 'Europe'), ('africa-the-middle-east', 'Africa &amp; the Middle East'),
            ('asia-the-pacific', 'Asia &amp; the Pacific'), ('the-americas-antarctica', 'The Americas &amp; the Poles')]
SEC_OF = {'Europe': 'europe', 'Africa & Middle East': 'africa-the-middle-east', 'Asia & Pacific': 'asia-the-pacific',
          'The Americas': 'the-americas-antarctica', 'Polar': 'the-americas-antarctica'}
IMG = lambda pid, w: (pid if pid.startswith('http') else 'https://images.unsplash.com/' + pid) + f'?auto=format&fit=crop&w={w}&q=70'


def published():
    f = P('tools', 'site', 'published.json')
    return json.load(open(f)) if os.path.exists(f) else {}


def all_guides():
    out = []
    for o in json.load(open(P('tools', 'site', 'guides_original.json'))):
        out.append(dict(o, added=None))
    for slug, day in published().items():
        sp = json.load(open(P('tools', 'site', 'specs', slug + '.json')))
        first = re.split(r'(?<=[.!?])\s', sp['lede'])[0]
        out.append(dict(s=slug, n=sp['name'], card=first, img=sp['hero'], pick=False, e=sp['eyebrow'], l=first,
                        c=sp['map'].get('countries', []), p=[sp['map']['lat'], sp['map']['lng']], r=sp['region'],
                        sec=SEC_OF[sp['region']], added=day))
    return out


def is_new(g, today):
    return bool(g['added']) and (today - datetime.date.fromisoformat(g['added'])).days < NEW_DAYS


def card(g, today):
    badge = '<span class="pick">TRAVISO PICK</span>' if g['pick'] else ('<span class="pick newb">NEW GUIDE</span>' if is_new(g, today) else '')
    return (f'<a class="dest" href="../{g["s"]}/" style="background-image:url(\'{IMG(g["img"], 900)}\')"><div class="t">{badge}'
            f'<h3>{e(g["n"])}</h3><p>{e(g["card"])}</p></div></a>')


def main():
    today = datetime.date.today()
    G = all_guides()
    # map data
    json.dump([dict(s=g['s'], n=g['n'], e=g['e'], l=g['l'], i=IMG(g['img'], 640).replace('q=70', 'q=60'), c=g['c'], p=g['p'],
                    r=g['r'], pick=g['pick'], added=g['added']) for g in G],
              open(P('preview-site', 'assets', 'map', 'guides.json'), 'w'), ensure_ascii=False)
    # destinations page
    f = P('preview-site', 'destinations', 'index.html')
    s = open(f).read()
    n = len(G)
    s = re.sub(r'<p class="eyebrow">\d+ guides and counting</p>', f'<p class="eyebrow">{n} guides and counting</p>', s)
    s = re.sub(r'All \d+ destination guides', f'All {n} destination guides', s)
    if 'map.css' not in s:
        s = s.replace('</head>', '<link rel="stylesheet" href="../assets/map/map.css?v=3">\n</head>', 1)
    start = s.find('<div style="background:#fff;border-bottom:1px solid #e8e3da;">')
    end = s.find('<section id="plan"')
    nav = ('<div style="background:#fff;border-bottom:1px solid #e8e3da;"><div class="wrap regnav" style="display:flex;gap:22px;flex-wrap:wrap;'
           'padding:14px 24px;font:500 14px var(--cond);letter-spacing:.08em"><a href="#map">MAP</a>'
           + ''.join(f'<a href="#{k}">{v.upper()}</a>' for k, v in SECTIONS) + '</div></div>')
    mapsec = '''<section class="mapsec" id="map" style="padding-top:34px"><div class="mhead" style="text-align:center;color:#fff;padding:0 22px"><p class="eyebrow" style="color:#E9CF94">Explore by map</p><h2 style="color:#fff;margin:4px 0 6px;text-transform:uppercase">Where do you want to go?</h2><p style="color:#D9D1BF;margin:0 auto;max-width:620px">Hover over a gold country to preview its guide, or tap a pin. Gold pins are Traviso picks; white pins are new guides.</p></div>
 <div class="mchips" id="chips"><button class="mchip on" data-r="">Whole world</button><button class="mchip" data-r="Europe">Europe</button><button class="mchip" data-r="Africa &amp; Middle East">Africa &amp; Middle East</button><button class="mchip" data-r="Asia &amp; Pacific">Asia &amp; Pacific</button><button class="mchip" data-r="The Americas">The Americas</button><button class="mchip" data-r="Polar">Polar</button></div>
 <div class="mwrap" id="mwrap"><svg id="world" viewBox="0 0 1320 660" role="img" aria-label="World map of Traviso destination guides"><g id="g"></g></svg>
  <div class="gcard" id="card"><button class="x" aria-label="Close">×</button><div class="ph"></div><div class="bd"></div></div></div>
 <div class="legend"><span><i style="background:#8A6D2C"></i>Countries with a guide</span><span><i style="background:#C9A24D;border-radius:6px"></i>Traviso pick</span><span><i style="background:#fff;border-radius:6px"></i>New guide</span><span><i style="background:#E8D5A8;border-radius:6px"></i>Island &amp; regional guides</span></div>
 <p class="hint" id="hint">Hover a country or pin. On a phone, tap.</p>
</section>'''
    fresh = sorted([g for g in G if is_new(g, today)], key=lambda g: g['added'], reverse=True)[:9]  # stable: published.json order breaks ties
    just = ''
    if fresh:
        just = ('<section id="new" class="cream"><div class="wrap"><div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Just added</p>'
                '<h2>New destination guides</h2><p>The latest guides from Ryan, with sample itineraries, hotels and perks.</p></div></div>'
                '<div class="grid3">' + ''.join(card(g, today) for g in fresh) + '</div></div></section>')
    regions = []
    for i, (k, v) in enumerate(SECTIONS):
        gs = [g for g in G if g['sec'] == k]
        cls = ' class="cream"' if (i % 2 == (0 if fresh else 1)) else ''
        regions.append(f'<section id="{k}"{cls}><div class="wrap"><div class="sec-h"><div><h2>{v}</h2></div></div><div class="grid3">'
                       + ''.join(card(g, today) for g in gs) + '</div></div></section>')
    style = ('<style>.dest .newb{background:#fff;color:#161616}.mapsec .mhead h2{font-size:clamp(30px,4vw,44px)}'
             '#map{scroll-margin-top:80px}</style>')
    s = s[:start] + nav + mapsec + just + ''.join(regions) + style + s[end:]
    s = re.sub(r'<script src="\.\./assets/map/[^"]+"></script>', '', s)
    s = re.sub(r'<script>window\.TV_MAP=.*?</script>', '', s)
    s = s.replace('</body>', '<script>window.TV_MAP={assets:"../assets/map/",guide:function(s){return "../"+s+"/"}};</script>'
                  '<script src="../assets/map/d3-array.min.js"></script><script src="../assets/map/d3-geo.min.js"></script>'
                  '<script src="../assets/map/topojson-client.min.js"></script><script src="../assets/map/map.js?v=3"></script>\n</body>', 1)
    open(f, 'w').write(s)
    print(n, 'guides on the Destinations page;', len(fresh), 'new')


if __name__ == '__main__':
    main()
