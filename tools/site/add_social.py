"""Add an Instagram follow button to the footer of every live page.

Runs after the site builds (like add_ga.py). Each run replaces the block it
added before, marked <!--tvsoc--> ... <!--/tvsoc-->.
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SKIP = ('.git', 'tools', 'data', 'preview-site', 'node_modules')
URL = 'https://www.instagram.com/travisotravel/'

GLYPH = ('<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" '
         'stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/>'
         '<circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1.1" fill="currentColor" stroke="none"/></svg>')

STYLE = ('<style>.tvsoc{display:flex;align-items:center;gap:10px;margin:16px 0 16px}'
         '.tvsoc a.tvig{display:inline-flex!important;align-items:center;gap:10px;padding:0!important;'
         'border:0!important;text-decoration:none!important;color:inherit!important;font-weight:600}'
         '.tvsoc .tvigc{display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;'
         'border-radius:50%;border:1px solid currentColor;transition:background .2s,color .2s}'
         '.tvsoc a.tvig:hover .tvigc{background:#b8925a;border-color:#b8925a;color:#fff}'
         '.tvsoc.dk{margin:0}.tvsoc.dk a.tvig{color:#fff!important}</style>')


def block(dark=False):
    cls = 'tvsoc dk' if dark else 'tvsoc'
    return (f'<!--tvsoc-->{STYLE}<div class="{cls}"><a class="tvig" href="{URL}" target="_blank" '
            f'rel="noopener" aria-label="Follow Traviso Travel on Instagram">'
            f'<span class="tvigc">{GLYPH}</span><span>Follow @travisotravel</span></a></div><!--/tvsoc-->')


OLD = re.compile(r'<!--tvsoc-->.*?<!--/tvsoc-->', re.S)


def patch(s):
    s = OLD.sub('', s)
    f = s.find('<footer')
    if f < 0:
        return s, None
    foot = s[f:]
    img = foot.find('<img')
    end = foot.find('</footer>')
    if 0 <= img < end:
        p = foot.find('</p>', img)
        if 0 <= p < end:
            at = f + p + 4
            return s[:at] + block() + s[at:], 'column'
    m = re.search(r'<span>Copyright[^<]*</span>', foot)
    if m and m.start() < end:
        at = f + m.end()
        return s[:at] + block(dark=True) + s[at:], 'dark'
    return s, None


def run():
    done, miss = {}, []
    for r, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(r, ROOT)
        if rel.split(os.sep)[0] in SKIP:
            dirs[:] = []
            continue
        for n in files:
            if not n.endswith('.html'):
                continue
            p = os.path.join(r, n)
            s = open(p, encoding='utf-8').read()
            if '<footer' not in s:
                continue
            new, kind = patch(s)
            if kind is None:
                miss.append(os.path.relpath(p, ROOT))
                continue
            done[kind] = done.get(kind, 0) + 1
            if new != s:
                open(p, 'w', encoding='utf-8').write(new)
    print('Instagram button:', done, 'no spot found:', miss[:10])


if __name__ == '__main__':
    run()
