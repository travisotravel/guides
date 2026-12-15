"""Build the Traviso blog (preview-site/blog/ and preview-site/blog/<slug>/) from tools/site/blog/*.md.
Each post: a front-matter block (slug, title, h1, meta, hero = a guide slug for the photo, date, card) and a
Markdown body. Published by build_launch.py to /blog/.
    python3 tools/site/build_blog.py
"""
import datetime, glob, json, os, re, sys
import markdown
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_guides import e, TEMPLATE, SITE  # noqa: E402
from build_styles import shell, deeper  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
CSS = ('<style>.post{max-width:760px;margin:0 auto}.post .by{color:#7a7166;font-size:14px;margin:0 0 26px}'
       '.post table{width:100%;border-collapse:collapse;margin:8px 0 22px;font-size:15px}'
       '.post th,.post td{border-bottom:1px solid #e8e3da;padding:10px 12px;text-align:left;vertical-align:top}'
       '.post th{background:#F9F3E3;font-weight:600}.post ol{padding-left:22px}.post ol li{margin:10px 0;font-size:16px}'
       '.post a{color:#8A6D2C}.post h3{margin-top:30px}'
       '.blogcards .dest h3{font-size:22px;line-height:1.15}.blogcards .dest p{font-size:14px}'
       '@media(max-width:700px){.post table{font-size:13px}.post th,.post td{padding:8px 6px}}</style>')


def photos():
    return {g['s']: g['i'] for g in json.load(open(P('preview-site', 'assets', 'map', 'guides.json')))}


def img(url, w):
    return re.sub(r'w=\d+', f'w={w}', url).replace('q=60', 'q=70')


def load():
    posts = []
    for f in sorted(glob.glob(P('tools', 'site', 'blog', '*.md'))):
        raw = open(f, encoding='utf-8').read()
        fm, body = raw.split('---', 2)[1:]
        meta = {}
        for line in fm.strip().splitlines():
            k, v = line.split(':', 1)
            meta[k.strip()] = v.strip().strip('"')
        meta['html'] = markdown.markdown(body.strip(), extensions=['tables'])
        posts.append(meta)
    return posts


def nice(d):
    return datetime.date.fromisoformat(d).strftime('%B %-d, %Y')


def plan(tpl, heading):
    tail = tpl[tpl.find('<a class="faye"', tpl.find('<section id="plan"')):tpl.find('<footer')]
    return (f'<section id="plan" class="dark">\n <div class="wrap contact">\n  <div><p class="eyebrow">Plan with Ryan</p>'
            f'<h2 style="font-size:40px;text-transform:uppercase">{e(heading)}</h2><p style="color:#d9d4ca;font-size:17px">'
            "Tell us your dates, who's traveling and what you have in mind. Ryan will shape the trip, add hotel perks and handle "
            'flights, transfers and the details.</p><div class="btns" style="margin-top:18px"><a class="btn gold" '
            'href="https://calendar.app.google/tvFMJVp1KqiW3yre7">Book a planning call</a></div>' + tail)


def page(p, tpl, ph, others):
    url = f'{SITE}/blog/{p["slug"]}/'
    hero = ph[p['hero']]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "headline": p['h1'], "description": p['meta'], "image": img(hero, 1200),
         "datePublished": p['date'], "dateModified": p['date'], "mainEntityOfPage": url,
         "author": {"@type": "Person", "name": "Ryan Ali", "url": SITE + '/'},
         "publisher": {"@type": "TravelAgency", "name": "Traviso Travel", "url": SITE + '/'}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + '/'},
            {"@type": "ListItem", "position": 2, "name": "Travel journal", "item": SITE + '/blog/'},
            {"@type": "ListItem", "position": 3, "name": p['h1'], "item": url}]}]}
    head, nav, foot = shell(tpl, p['title'] + ' | Traviso Travel', p['meta'], url, img(hero, 1200), ld)
    head = head.replace('</head>', CSS + '</head>')
    foot = re.sub(r'Destination photos via Unsplash:[^<]*', 'Photos via Unsplash.', foot, count=1)
    more = ''.join(f'<a class="dest" href="../{o["slug"]}/" style="background-image:url(\'{img(ph[o["hero"]], 900)}\')">'
                   f'<div class="t"><h3>{e(o["h1"])}</h3><p>{e(o["card"])}</p></div></a>' for o in others[:3])
    body = f'''<section class="hero" style="padding:0;min-height:440px;background-image:url('{img(hero, 2000)}')">
 <div class="in">
  <div class="crumbs"><a href="../../home/">Home</a> › <a href="../">Travel journal</a></div>
  <p class="eyebrow">Traviso travel journal</p>
  <h1 style="font-size:clamp(34px,5vw,58px)">{e(p['h1'])}</h1>
 </div>
</section>
<section>
 <div class="wrap"><article class="post prose">
  <p class="by">By Ryan Ali, Traviso Travel · {nice(p['date'])}</p>
  {p['html']}
 </article></div>
</section>
<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Keep reading</p><h2>More from the journal</h2></div><a class="more" href="../">All posts →</a></div>
  <div class="grid3 blogcards">{more}</div>
 </div>
</section>
'''
    return deeper(head + nav) + body + deeper(plan(tpl, 'Ready to plan your trip?') + foot)


def hub(posts, tpl, ph):
    url = f'{SITE}/blog/'
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Traviso Travel journal", "url": url,
          "blogPost": [{"@type": "BlogPosting", "headline": p['h1'], "url": f'{url}{p["slug"]}/', "datePublished": p['date']} for p in posts]}
    head, nav, foot = shell(tpl, 'Travel Journal: Luxury Travel Tips, Cruise Advice & Where to Go | Traviso Travel',
                            'Luxury travel advice from Ryan Ali of Traviso Travel: hotel perks, choosing a cruise, Madeira vs the Azores, where to travel in 2027 and more.',
                            url, img(ph[posts[-1]['hero']], 1200), ld)
    head = head.replace('</head>', CSS + '</head>')
    foot = re.sub(r'Destination photos via Unsplash:[^<]*', 'Photos via Unsplash.', foot, count=1)
    cards = ''.join(f'<a class="dest" href="{p["slug"]}/" style="background-image:url(\'{img(ph[p["hero"]], 900)}\')">'
                    f'<div class="t"><h3>{e(p["h1"])}</h3><p>{e(p["card"])}</p></div></a>' for p in reversed(posts))
    body = f'''<section class="hero" style="padding:0;min-height:420px;background-image:url('{img(ph[posts[-1]['hero']], 2000)}')"><div class="in"><div class="crumbs"><a href="../home/">Home</a> › Travel journal</div><p class="eyebrow">Traviso travel journal</p><h1>Travel advice, straight from Ryan</h1><p class="lede">How to get more from luxury hotels and cruises, where to go next, and how to plan it well.</p><div class="btns"><a class="btn solid" href="#plan">Plan my trip</a><a class="btn" href="../destinations/">Destination guides</a></div></div></section>
<section><div class="wrap"><div class="grid3 blogcards">{cards}</div></div></section>
'''
    return head + nav + body + plan(tpl, 'Have a trip in mind?') + foot


def main():
    tpl = open(TEMPLATE).read()
    ph = photos()
    posts = load()
    for i, p in enumerate(posts):
        others = [o for o in reversed(posts) if o is not p]
        out = P('preview-site', 'blog', p['slug'], 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write(page(p, tpl, ph, others))
    open(P('preview-site', 'blog', 'index.html'), 'w').write(hub(posts, tpl, ph))
    print(len(posts), 'blog posts built')


if __name__ == '__main__':
    main()
