"""Build destination guide pages from JSON specs (tools/site/specs/<slug>.json).

Layout = the original 36 guides (Madeira is the reference). Output: preview-site/<slug>/index.html (noindex);
tools/site/build_launch.py then publishes them to /destinations/<slug>/.
Hotels are only labelled Fora Reserve (with a portal photo) when the spec marks them "reserve": true and gives "photo".
    python3 tools/site/build_guides.py [slug ...]
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPECS = os.path.join(ROOT, 'tools', 'site', 'specs')
TEMPLATE = os.path.join(ROOT, 'preview-site', 'madeira', 'index.html')
SITE = 'https://travisotravel.com'
FAYE = ('https://www.withfaye.com/quote/offer?utm_campaign=RyanAliForaTravel&amp;utm_source=ForaTravel'
        '&amp;utm_medium=bd-traveladvisors&amp;utm_term=glinda')
e = lambda t: html.escape(str(t), quote=True)



def region_link(slug):
    """The guide's cruise-region page when it has one (cruise_regions_content.REGIONS), else the date search."""
    from cruise_regions_content import REGIONS
    for gk, R in REGIONS.items():
        if slug in R['guides']:
            return f'<a class="more" href="/cruises/{gk}/">{e(R.get("short", R["name"]))} cruises by month →</a>'
    return '<a class="more" href="/cruises/#dates">See all sailings →</a>'

def u(photo, w):
    pid = photo['id'] if isinstance(photo, dict) else photo
    pid = pid.split('?')[0].replace('https://images.unsplash.com/', '')
    return f'https://images.unsplash.com/{pid}?auto=format&fit=crop&w={w}&q=70'


def load_sailings():
    idx = json.load(open(os.path.join(ROOT, 'data', 'sailings', 'index.json')))
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'sailings', '20*.json'))):
        rows += json.load(open(f))
    return idx, rows


def cruises(spec, idx, rows):
    keys = [k.lower() for k in spec.get('ports', [])]
    if not keys:
        return ''
    hits = [r for r in rows if r[0] >= '2027-01-01' and r[0] < '2028-01-01'
            and any(k in (p.lower()) for p in r[10] for k in keys)]
    if not hits:
        return ''
    lines = idx['lines']

    def price(r):
        return min((f[1] for f in r[7] if f[1]), default=10**9)
    # premium and luxury lines first, one card per line, 5+ nights preferred
    rank = {n: i for i, n in enumerate(['Explora Journeys', 'Regent Seven Seas', 'Silversea', 'Seabourn', 'Ritz-Carlton Yachts',
            'Four Seasons Yachts', 'Oceania', 'Viking Ocean', 'Viking River', 'Viking Expeditions', 'Ponant', 'AmaWaterways',
            'Uniworld', 'Scenic', 'Windstar', 'Crystal', 'Lindblad–National Geographic', 'HX Expeditions', 'Cunard',
            'Celebrity', 'Virgin Voyages', 'Holland America', 'Princess'])}
    hits = [r for r in hits if not re.search(r'-Night\s*$', r[5].strip() + ' ') and r[5].strip()]
    pool = [r for r in hits if r[2] >= 5 and price(r) < 10**9] or [r for r in hits if price(r) < 10**9]
    best, seen = [], set()
    for r in sorted(pool, key=lambda r: (rank.get(lines[r[3]] if r[3] < len(lines) else '', 99), price(r), r[0])):
        if r[3] in seen:
            continue
        seen.add(r[3]); best.append(r)
        if len(best) == 4:
            break
    best.sort(key=lambda r: r[0])
    out = []
    for r in best:
        line = lines[r[3]] if isinstance(r[3], int) and r[3] < len(lines) else ''
        stops = r[6].split(' · ')
        meta = ' · '.join(stops if len(stops) <= 6 else stops[:3] + ['…'] + stops[-2:])
        out.append(f'''   <div class="sail"><div class="map" style="background-image:url('{u(spec['hero'], 600)}')"></div><div><div class="ln">{e(line.upper())} · {e(r[4].upper())}</div><h3>{e(r[5])}</h3><div class="meta">{e(r[1])} · {e(meta)}</div></div><div class="pr"><span class="meta">from, per person</span><b>${price(r):,}</b><a class="more" href="{e(r[8])}">See the ship →</a></div></div>''')
    name = spec['name']
    return f'''<section id="cruises">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Prefer to arrive by sea?</p><h2>Cruises that call at {e(spec.get('cruise_name', name))}</h2><p>{e(spec.get('cruise_intro', ''))} A few 2027 options with live Fora fares from the Traviso cruise finder ({len(hits):,} sailing{'' if len(hits) == 1 else 's'} in 2027). Fares are per person, double occupancy, including taxes and fees, as of {e(idx['asof'])}.</p></div>{region_link(spec['slug'])}</div>
  <div style="display:flex;flex-direction:column;gap:12px">
{chr(10).join(out)}
  </div>
 </div>
</section>
'''


def hotel(h, fallback):
    if h.get('reserve') and h.get('photo'):
        img, badge, perk = f"../assets/hotels/{h['photo']}", '<span class="resv">FORA RESERVE</span>', '✦ FORA RESERVE PERKS WITH TRAVISO'
    else:
        img, badge, perk = u(fallback, 900), '', '✦ TRAVISO PERKS WHEN AVAILABLE'
    return (f'<div class="hotel"><div class="img" role="img" aria-label="{e(h["name"])}" style="background-image:url(\'{img}\')">{badge}</div>'
            f'<div class="b"><h3>{e(h["name"])}</h3><p>{e(h["text"])}</p><div class="perkline">{perk}</div></div></div>')


def page(spec, tpl, idx, rows):
    s, name = spec['slug'], spec['name']
    url = f'{SITE}/destinations/{s}/'
    head_end = tpl.find('</head>')
    head = tpl[:head_end]
    head = re.sub(r'<title>.*?</title>', f'<title>{e(spec["title"])}</title>', head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(spec['meta_description']), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + e(f'{name} Travel Guide | Traviso Travel'), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + e(spec['og_description']), head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + u(spec['hero'], 1200), head)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "TouristDestination", "@id": url + "#place", "name": spec.get('place_name', name), "description": spec['ld_description'],
         **({"containedInPlace": {"@type": "Country", "name": spec['country']}} if spec.get('country') else {}),
         "includesAttraction": [{"@type": "TouristAttraction", "name": a} for a in spec.get('attractions', [])]},
        {"@type": "Article", "headline": f"{name} travel guide: when to go, itineraries and hotels",
         "author": {"@type": "Person", "name": "Ryan Ali", "url": f"{SITE}/#ryan"},
         "publisher": {"@type": "TravelAgency", "name": "Traviso Travel", "url": f"{SITE}/"},
         "about": {"@id": url + "#place"}, "dateModified": "2026-12-13"},
        {"@type": "ItemList", "name": f"Luxury hotels in {name}", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {"@type": "Hotel", "name": h['name']}} for i, h in enumerate(spec['hotels'])]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Destinations", "item": f"{SITE}/destinations/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in spec['faq']]}]}
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>', head, flags=re.S)

    nav_start = tpl.find('<body')
    nav = tpl[nav_start:tpl.find('<section class="hero"')]
    foot = tpl[tpl.find('<footer'):]
    credits = ', '.join(dict.fromkeys(spec.get('photo_credits', [])))
    foot = re.sub(r'Destination photos via Unsplash:[^<]*', lambda m: f'Destination photos via Unsplash: {e(credits)}.', foot, count=1)

    glance = ''.join(f'<li><span>{e(k)}</span><span>{e(v)}</span></li>' for k, v in spec['glance'])
    regions = '\n'.join(f'''   <div class="card pic"><div class="cimg" style="background-image:url('{u(r['photo'], 800)}')"></div><h3>{e(r['name'])}</h3><p>{e(r['text'])}</p></div>''' for r in spec['regions'])
    n = len(spec['seasons'])
    seasons = '\n'.join(f'''   <div class="card"><p class="eyebrow" style="color:var(--gold-d)">{e(x['months'])}</p><h3>{e(x['title'])}</h3><p>{e(x['text'])}</p></div>''' for x in spec['seasons'])
    itins = []
    for it in spec['itineraries']:
        days = ''.join(f'<li><b>{e(d[0])}:</b> {e(d[1])}</li>' if d[0] else f'<li>{e(d[1])}</li>' for d in it['days'])
        pts = json.dumps([[p[0], p[1], p[2]] for p in it['points']], ensure_ascii=False).replace("'", '&#39;')
        itins.append(f'''   <div class="card itin"><div class="cimg tall" style="background-image:url('{u(it['photo'], 900)}')"></div><p class="eyebrow" style="color:var(--gold-d);margin:0 20px">{e(it['nights'])}</p><h3>{e(it['title'])}</h3>
    <ul class="why" style="margin:0;padding-left:18px;font-size:15px;color:#333">{days}</ul>
    <div class="rmap" data-pts='{pts}'></div><a class="more" href="#plan" style="margin-top:auto">Plan this trip →</a></div>''')
    hotels = ''.join(hotel(h, spec['regions'][i % len(spec['regions'])]['photo']) for i, h in enumerate(spec['hotels']))
    tips = ''.join(f'<li>{e(t)}</li>' for t in spec['tips'])
    faq = '\n'.join(f'  <details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(spec['faq']))
    about = ''.join(f'<p>{e(p)}</p>' for p in spec['about'])
    fs = spec.get('fora_story')
    story = (f'<p class="fstory" style="margin:16px 0 0;font-size:15px"><b style="font-size:12px;letter-spacing:.12em;color:var(--gold-d)">FROM RYAN\'S TRAVELS</b><br>'
             f'<a href="{e(fs["url"])}" target="_blank" rel="noopener" style="color:inherit;text-decoration:underline">{e(fs["title"])}</a> → read Ryan\'s trip report on Fora</p>') if fs else ''
    body = f'''<section class="hero" style="padding:0;min-height:600px;background-image:url('{u(spec['hero'], 2000)}')">
 <div class="in">
  <div class="crumbs"><a href="../home/">Home</a> › <a href="../destinations/">Destinations</a> › {e(name)}</div>
  <p class="eyebrow">{e(spec['eyebrow'])}</p>
  <h1>{e(name)} travel guide</h1>
  <p class="lede">{e(spec['lede'])} Where to go, when to go, and how Ryan plans it.</p>
  <div class="btns"><a class="btn solid" href="#plan">Plan my {e(spec.get('short', name))} trip</a><a class="btn" href="#itineraries">Itineraries</a></div>
 </div>
</section>

<section>
 <div class="wrap two">
  <div class="prose">
   <h2>About {e(spec.get('about_name', name))}</h2>
   {about}{story}
   <div class="ttips" style="border:1.5px solid #E8D5A8;border-radius:12px;padding:16px 18px;margin:20px 0;background:#F9F3E3"><b style="font-size:12px;letter-spacing:.12em;color:var(--gold-d)">TRAVISO INSIDER TIPS</b><ul style="margin:8px 0 0;padding-left:18px;font-size:15px;line-height:1.55">{tips}</ul></div>
  </div>
  <aside class="aside">
   <h3>{e(spec.get('short', name))} at a glance</h3>
   <ul class="facts">
    {glance}
   </ul>
   <div class="btns" style="margin-top:18px"><a class="btn dark" href="#plan">Plan my trip</a></div>
  </aside>
 </div>
 <div class="wrap" style="margin-top:36px">
  <div class="grid3">
{regions}
  </div>
 </div>
</section>

<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">When to go</p><h2>The best time to visit {e(spec.get('short', name))}</h2><p>{e(spec['when_intro'])}</p></div></div>
  <div class="grid{5 if n == 5 else 4 if n == 4 else 3}">
{seasons}
  </div>
 </div>
</section>

<section id="itineraries">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Itineraries</p><h2>Ways to do {e(spec.get('short', name))}</h2><p>Starting points, not packages. Ryan tailors each one to your dates, pace and hotels, and adds the perks.</p></div></div>
  <div class="grid3">
{chr(10).join(itins)}
  </div>
 </div>
</section>

<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Where to stay</p><h2>Ryan's {e(spec.get('short', name))} hotels</h2><p>Wherever possible, Ryan features <b>Fora Reserve</b> hotels: Fora's hand-picked partner collection, where booking through Traviso adds VIP perks such as upgrades when available, daily breakfast and a hotel credit. Perks vary by property.</p></div></div>
  <div class="grid3">{hotels}</div>
 </div>
</section>

{cruises(spec, idx, rows)}
<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Questions</p><h2>{e(spec.get('short', name))} FAQ</h2></div></div>
{faq}
 </div>
</section>

<section id="plan" class="dark">
 <div class="wrap contact">
  <div><p class="eyebrow">Plan with Ryan</p><h2 style="font-size:40px;text-transform:uppercase">Ready for {e(spec.get('short', name))}?</h2><p style="color:#d9d4ca;font-size:17px">Tell us when you'd like to go and who's traveling. Ryan will build the trip, add hotel perks and handle flights, transfers and touring.</p><div class="btns" style="margin-top:18px"><a class="btn gold" href="https://calendar.app.google/tvFMJVp1KqiW3yre7">Book a planning call</a></div>'''
    plan_tail = tpl[tpl.find('<a class="faye"', tpl.find('<section id="plan"')):tpl.find('<footer')]
    return head + '</head>\n' + nav + body + plan_tail + foot


def main(only):
    tpl = open(TEMPLATE).read()
    idx, rows = load_sailings()
    files = sorted(glob.glob(os.path.join(SPECS, '*.json')))
    n = 0
    for f in files:
        spec = json.load(open(f))
        if only and spec['slug'] not in only:
            continue
        out = os.path.join(ROOT, 'preview-site', spec['slug'], 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write(page(spec, tpl, idx, rows))
        n += 1
    print(n, 'guides built')


if __name__ == '__main__':
    main(set(sys.argv[1:]))
