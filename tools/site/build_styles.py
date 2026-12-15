"""Build trip-style pages (preview-site/trip-styles/<slug>/) and the hub (preview-site/trip-styles/) from
tools/site/styles/<slug>.json. Published by build_launch.py to /trip-styles/.
    python3 tools/site/build_styles.py
"""
import glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_guides import u, e, hotel, TEMPLATE, SITE  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
ORDER = ['honeymoons', 'family', 'theme-parks', 'groups-weddings', 'celebrations', 'ocean-cruises', 'river-expedition', 'solo',
         'lgbtq-travel', 'all-inclusive', 'villas']


def guide_index():
    gs = {g['s']: g for g in json.load(open(P('preview-site', 'assets', 'map', 'guides.json')))}
    return gs


def shell(tpl, title, desc, url, img, ld):
    head = tpl[:tpl.find('</head>')]
    head = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(desc), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + e(title), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + e(desc), head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + img, head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>', head, flags=re.S)
    # one level deeper than a guide: ../ -> ../../
    nav = tpl[tpl.find('<body'):tpl.find('<section class="hero"')]
    foot = tpl[tpl.find('<footer'):]
    return head + '</head>\n', nav, foot


def deeper(s):
    return re.sub(r'(["\'(])\.\./', r'\1../../', s)


def dest_cards(slugs, G):
    cards = []
    for s in slugs:
        g = G.get(s)
        if not g:
            continue
        cards.append(f'<a class="dest" href="../../{s}/" style="background-image:url(\'{g["i"].replace("w=640", "w=900")}\')"><div class="t">'
                     f'<h3>{e(g["n"])}</h3><p>{e(g["l"])}</p></div></a>')
    return ''.join(cards[:6])


def page(sp, tpl, G):
    url = f'{SITE}/trip-styles/{sp["slug"]}/'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": sp['name'] + ' with Traviso Travel', "serviceType": sp['name'], "description": sp['meta_description'],
         "provider": {"@type": "TravelAgency", "name": "Traviso Travel", "url": SITE + '/'}, "areaServed": "Worldwide"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + '/'},
            {"@type": "ListItem", "position": 2, "name": "Trip styles", "item": SITE + '/trip-styles/'},
            {"@type": "ListItem", "position": 3, "name": sp['name'], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in sp['faq']]}]}
    head, nav, foot = shell(tpl, sp['title'], sp['meta_description'], url, u(sp['hero'], 1200), ld)
    credits = ', '.join(dict.fromkeys(sp.get('photo_credits', [])))
    foot = re.sub(r'Destination photos via Unsplash:[^<]*', lambda m: f'Photos via Unsplash: {e(credits)}.', foot, count=1)
    how = '\n'.join(f'   <div class="card"><p class="eyebrow" style="color:var(--gold-d)">Step {i + 1}</p><h3>{e(h["title"])}</h3><p>{e(h["text"])}</p></div>' for i, h in enumerate(sp['how']))
    perks = ''.join(f'<li>{e(p)}</li>' for p in sp['perks'])
    itins = []
    for it in sp['itineraries']:
        days = ''.join(f'<li><b>{e(d[0])}:</b> {e(d[1])}</li>' if d[0] else f'<li>{e(d[1])}</li>' for d in it['days'])
        pts = json.dumps([[p[0], p[1], p[2]] for p in it['points']], ensure_ascii=False).replace("'", '&#39;')
        itins.append(f'''   <div class="card itin"><div class="cimg tall" style="background-image:url('{u(it['photo'], 900)}')"></div><p class="eyebrow" style="color:var(--gold-d);margin:0 20px">{e(it['nights'])}</p><h3>{e(it['title'])}</h3>
    <ul class="why" style="margin:0;padding-left:18px;font-size:15px;color:#333">{days}</ul>
    <div class="rmap" data-pts='{pts}'></div><a class="more" href="#plan" style="margin-top:auto">Plan this trip →</a></div>''')
    hotels = ''.join(hotel(h, it['photo']) for h, it in zip(sp['hotels'], sp['itineraries'] * 2))
    tips = ''.join(f'<li>{e(t)}</li>' for t in sp['tips'])
    faq = '\n'.join(f'  <details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(sp['faq']))
    intro = ''.join(f'<p>{e(p)}</p>' for p in sp['intro'])
    dc = dest_cards(sp['destinations'], G)
    body = f'''<section class="hero" style="padding:0;min-height:560px;background-image:url('{u(sp['hero'], 2000)}')">
 <div class="in">
  <div class="crumbs"><a href="../home/">Home</a> › <a href="../trip-styles/">Trip styles</a> › {e(sp['name'])}</div>
  <p class="eyebrow">Trip styles</p>
  <h1>{e(sp['h1'])}</h1>
  <p class="lede">{e(sp['lede'])}</p>
  <div class="btns"><a class="btn solid" href="#plan">Start planning</a><a class="btn" href="#itineraries">Itineraries</a></div>
 </div>
</section>

<section>
 <div class="wrap two">
  <div class="prose">
   <h2>{e(sp['intro_heading'])}</h2>
   {intro}
   <div class="ttips" style="border:1.5px solid #E8D5A8;border-radius:12px;padding:16px 18px;margin:20px 0;background:#F9F3E3"><b style="font-size:12px;letter-spacing:.12em;color:var(--gold-d)">TRAVISO INSIDER TIPS</b><ul style="margin:8px 0 0;padding-left:18px;font-size:15px;line-height:1.55">{tips}</ul></div>
  </div>
  <aside class="aside">
   <h3>What you get with Traviso</h3>
   <ul class="why" style="padding-left:18px;margin:0;font-size:15px;line-height:1.6">{perks}</ul>
   <div class="btns" style="margin-top:18px"><a class="btn dark" href="#plan">Plan my trip</a></div>
  </aside>
 </div>
</section>

<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">How it works</p><h2>How Traviso plans {e(sp['short'])}</h2><p>{e(sp['how_intro'])}</p></div></div>
  <div class="grid4">
{how}
  </div>
 </div>
</section>

<section id="where">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Where to go</p><h2>{e(sp['where_heading'])}</h2><p>{e(sp['where_intro'])}</p></div><a class="more" href="../destinations/">All destination guides →</a></div>
  <div class="grid3">{dc}</div>
 </div>
</section>

<section id="itineraries" class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Itineraries</p><h2>{e(sp['itin_heading'])}</h2><p>Starting points, not packages. Ryan tailors each one to your dates, pace and hotels, and adds the perks.</p></div></div>
  <div class="grid3">
{chr(10).join(itins)}
  </div>
 </div>
</section>

<section>
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Where to stay</p><h2>{e(sp['hotels_heading'])}</h2><p>Wherever possible, Ryan books <b>Fora Reserve</b> hotels, where booking through Traviso adds VIP perks such as upgrades when available, daily breakfast and a hotel credit. Perks vary by property.</p></div></div>
  <div class="grid3">{hotels}</div>
 </div>
</section>

<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Questions</p><h2>{e(sp['short'].capitalize() if sp['short'][:1].islower() else sp['short'])} FAQ</h2></div></div>
{faq}
 </div>
</section>

<section id="plan" class="dark">
 <div class="wrap contact">
  <div><p class="eyebrow">Plan with Ryan</p><h2 style="font-size:40px;text-transform:uppercase">{e(sp['cta'])}</h2><p style="color:#d9d4ca;font-size:17px">Tell us your dates, who's traveling and what you have in mind. Ryan will shape the trip, add hotel perks and handle flights, transfers and the details.</p><div class="btns" style="margin-top:18px"><a class="btn gold" href="https://calendar.app.google/tvFMJVp1KqiW3yre7">Book a planning call</a></div>'''
    if sp.get('where_first'):
        m = re.search(r'\n<section id="where">.*?</section>\n', body, re.S)
        if m:
            w = m.group(0)
            body = body.replace(w, '\n', 1)
            k = body.find('</section>') + len('</section>')
            body = body[:k] + w + body[k:]
            body = body.replace('<a class="btn" href="#itineraries">Itineraries</a>', '<a class="btn" href="#where">' + e(sp.get('where_button', 'Where to go')) + '</a>', 1)
    plan_tail = tpl[tpl.find('<a class="faye"', tpl.find('<section id="plan"')):tpl.find('<footer')]
    return deeper(head + nav) + body.replace('href="../home/"', 'href="../../home/"').replace('href="../trip-styles/"', 'href="../"').replace('href="../destinations/"', 'href="../../destinations/"') + deeper(plan_tail + foot)


def hub(specs, tpl):
    url = f'{SITE}/trip-styles/'
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Trip styles", "url": url}
    head, nav, foot = shell(tpl, 'Trip Styles: Honeymoons, Family, Groups, Cruises & More | Traviso Travel',
                            'Honeymoons, family trips, group celebrations, cruises, solo travel and more: how Traviso Travel plans each style of trip, with itineraries and hotels.',
                            url, u(specs[0]['hero'], 1200), ld)
    foot = re.sub(r'Destination photos via Unsplash:[^<]*', 'Photos via Unsplash.', foot, count=1)
    cards = ''.join(f'<a class="dest" href="{s["slug"]}/" style="background-image:url(\'{u(s["hero"], 900)}\')"><div class="t"><h3>{e(s["name"])}</h3><p>{e(s["card"])}</p></div></a>' for s in specs)
    body = f'''<section class="hero" style="padding:0;min-height:480px;background-image:url('{u(specs[0]['hero'], 2000)}')"><div class="in"><div class="crumbs"><a href="../home/">Home</a> › Trip styles</div><p class="eyebrow">Trip styles</p><h1>How do you want to travel?</h1><p class="lede">Every trip style, planned the Traviso way: what's included, how Ryan plans it, itineraries and the hotels to book.</p><div class="btns"><a class="btn solid" href="#plan">Plan my trip</a></div></div></section>
<section><div class="wrap"><div class="grid3">{cards}</div></div></section>
<section id="plan" class="dark"><div class="wrap" style="text-align:center"><h2 style="text-transform:uppercase">Not sure which style fits?</h2><p style="color:#d9d4ca;max-width:640px;margin:12px auto 24px">Tell Ryan what you have in mind and he'll suggest the right kind of trip, places and hotels.</p><a class="btn gold" href="https://calendar.app.google/tvFMJVp1KqiW3yre7">Book a planning call</a></div></section>
'''
    return head + nav + body + foot


def main():
    tpl = open(TEMPLATE).read()
    G = guide_index()
    specs = [json.load(open(f)) for f in glob.glob(P('tools', 'site', 'styles', '*.json'))]
    specs.sort(key=lambda s: ORDER.index(s['slug']) if s['slug'] in ORDER else 99)
    for sp in specs:
        out = P('preview-site', 'trip-styles', sp['slug'], 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write(page(sp, tpl, G))
    if specs:
        open(P('preview-site', 'trip-styles', 'index.html'), 'w').write(hub(specs, tpl))
    print(len(specs), 'trip-style pages built')


if __name__ == '__main__':
    main()
