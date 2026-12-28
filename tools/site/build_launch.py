"""Publish the new travisotravel.com pages from preview-site/ to their final addresses.

  preview-site/home/            -> /                      (home page)
  preview-site/destinations/    -> /destinations/
  preview-site/<guide>/         -> /destinations/<guide>/
  preview-site/insider-offers/  -> /insider-offers/
  preview-site/privacy|terms/   -> /privacy/ and /terms/

Shared files (CSS, JS, images, fonts) stay in preview-site/assets/ and preview-site/home/img/,
so nothing is duplicated. Run from the repo root after editing any preview page:
    python3 tools/site/build_launch.py
Never hand-edit the published copies; edit preview-site/ and run this again.
"""
import os, re, glob, datetime, json

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, 'preview-site')
SITE = 'https://travisotravel.com'
SPECIAL = {'home': '/', 'destinations': '/destinations/', 'insider-offers': '/insider-offers/', 'trip-styles': '/trip-styles/', 'blog': '/blog/',
           'privacy': '/privacy/', 'terms': '/terms/', 'faq': '/faq/', 'cruises': '/cruises/', 'safari': '/safari/', 'wave': '/wave/'}
SKIP = {'assets', 'home-b', 'cruises', 'map'}
_PUB = os.path.join(ROOT, 'tools', 'site', 'published.json')
_ORIG = os.path.join(ROOT, 'tools', 'site', 'guides_original.json')
# Only the original guides plus new guides approved in published.json go live; other preview guides stay noindex drafts.
GUIDES = sorted({g['s'] for g in json.load(open(_ORIG))} | set(json.load(open(_PUB)) if os.path.exists(_PUB) else {}))


def target(name):
    if name == 'assets':
        return '/preview-site/assets/'
    if name in SPECIAL:
        return SPECIAL[name]
    if name in GUIDES:
        return '/destinations/' + name + '/'
    return None


def rewrite(html, page):
    html = html.replace('<meta name="robots" content="noindex">\n', '').replace('<meta name="robots" content="noindex">', '')
    html = html.replace('https://guides.travisotravel.com/', SITE + '/')
    # shared images used by the home page
    html = re.sub(r'(\.\./|/preview-site/)home/img/', '/preview-site/home/img/', html)
    if page == 'home':  # the home page's own relative images
        html = re.sub(r'''(["'(`])img/''', r'\1/preview-site/home/img/', html)
    # JS-built guide links on the home page
    html = html.replace("../${k}/", "/destinations/${k}/").replace("`../${k}/`", '`/destinations/${k}/`').replace("'../'+k+'/'", "'/destinations/'+k+'/'")
    html = html.replace("'../'+", "'/destinations/'+").replace('return "../"+s+"/"', 'return "/destinations/"+s+"/"')

    def sub(m):
        t = target(m.group(2))
        return t if t else m.group(0)
    html = re.sub(r'(\.\./|/preview-site/)(?!home/img/)([a-z0-9-]+)/', sub, html)
    html = re.sub(r'(href=")\.\./home/?(")', r'\1/\2', html)
    html = re.sub(r'(<a\b[^>]*?href=")https://travisotravel\.com/', r'\1/', html)
    html = html.replace('href="/insider-offers"', 'href="/insider-offers/"')
    return html


def out_path(name):
    rel = target(name).strip('/')
    return os.path.join(ROOT, rel, 'index.html') if rel else os.path.join(ROOT, 'index.html')


def main():
    pages = ['home', 'destinations', 'insider-offers', 'privacy', 'terms', 'faq', 'wave'] + GUIDES
    if os.path.exists(os.path.join(P, 'trip-styles', 'index.html')):
        pages.append('trip-styles')
    if os.path.exists(os.path.join(P, 'blog', 'index.html')):
        pages.append('blog')
    if os.path.exists(os.path.join(P, 'safari', 'index.html')):
        pages.append('safari')
    urls = []
    for name in pages:
        html = rewrite(open(os.path.join(P, name, 'index.html')).read(), name)
        dst = out_path(name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w').write(html)
        urls.append(SITE + target(name))
    # trip-style pages: preview-site/trip-styles/<slug>/ -> /trip-styles/<slug>/
    for f in glob.glob(os.path.join(P, 'trip-styles', '*', 'index.html')):
        slug = os.path.basename(os.path.dirname(f))
        h = open(f).read().replace('../../', '../').replace('href="../"', 'href="/trip-styles/"')
        h = rewrite(h, slug)
        dst = os.path.join(ROOT, 'trip-styles', slug, 'index.html')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w').write(h)
        urls.append(f'{SITE}/trip-styles/{slug}/')
    # safari itineraries: preview-site/safari/<slug>/ -> /safari/<slug>/
    sf_slugs = []
    for f in glob.glob(os.path.join(P, 'safari', '*', 'index.html')):
        slug = os.path.basename(os.path.dirname(f))
        sf_slugs.append(slug)
        h = open(f).read().replace('../../', '../').replace('href="../"', 'href="/safari/"').replace('href="../#finder"', 'href="/safari/#finder"')
        h = rewrite(h, slug)
        dst = os.path.join(ROOT, 'safari', slug, 'index.html')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w').write(h)
        urls.append(f'{SITE}/safari/{slug}/')
    # the Safari Finder's first address (/safari-finder/) forwards to /safari/, keeping any #section
    for slug in [''] + sf_slugs:
        new = '/safari/' + (slug + '/' if slug else '')
        d = os.path.join(ROOT, 'safari-finder', slug) if slug else os.path.join(ROOT, 'safari-finder')
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(
            f'<!DOCTYPE html><meta charset="utf-8"><title>Traviso Safari Finder</title><link rel="canonical" href="{SITE}{new}">'
            f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={new}"><script>location.replace("{new}"+location.hash)</script>')
    # blog posts: preview-site/blog/<slug>/ -> /blog/<slug>/
    for f in glob.glob(os.path.join(P, 'blog', '*', 'index.html')):
        slug = os.path.basename(os.path.dirname(f))
        h = open(f).read().replace('../../', '../').replace('href="../"', 'href="/blog/"')
        h = rewrite(h, slug)
        dst = os.path.join(ROOT, 'blog', slug, 'index.html')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w').write(h)
        urls.append(f'{SITE}/blog/{slug}/')
    # old GoDaddy addresses
    for old, new in {'disney-cruise-ships': '/disney/', 'current-trips': '/'}.items():
        os.makedirs(os.path.join(ROOT, old), exist_ok=True)
        open(os.path.join(ROOT, old, 'index.html'), 'w').write(
            f'<!DOCTYPE html><meta charset="utf-8"><title>Traviso Travel</title><link rel="canonical" href="{SITE}{new}">'
            f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={new}"><script>location.replace("{new}")</script>')
    # cruise and ship pages: point their canonical addresses at travisotravel.com
    for f in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True):
        if '/preview-site/' in f or '/tools/' in f:
            continue
        s = open(f).read()
        n = s.replace('https://guides.travisotravel.com/', SITE + '/')
        if n != s:
            open(f, 'w').write(n)
        rel = os.path.relpath(os.path.dirname(f), ROOT)
        u = SITE + '/' + ('' if rel == '.' else rel + '/')
        if 'noindex' not in n[:3000] and u not in urls:
            urls.append(u)
    today = datetime.date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>' for u in sorted(set(urls))]
    sm.append('</urlset>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('\n'.join(sm) + '\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    print(len(pages), 'pages published;', len(set(urls)), 'URLs in sitemap')
    import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import add_ga; add_ga.run(); import add_social; add_social.run(); import add_wave_links; add_wave_links.run()


if __name__ == '__main__':
    main()
