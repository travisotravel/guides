"""Wave Season links on every page: announcement bar, Cruises menu, phone menu. Safe to run again.
    python3 tools/site/add_wave_links.py   (also runs at the end of build_launch.py)
Turn off after wave season by setting ON = False and running it (the bar goes back to Insider Offers)."""
import os, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ON = True
BAR = '<div class="promo"><a href="/wave/"><b>Wave Season:</b> cruise deals from 42 lines, with savings, onboard credit and upgrades →</a></div>'
OLD_BAR = '<div class="promo"><a href="/insider-offers/"><b>New Insider Offers:</b> up to two free nights at Rosewood Little Dix Bay, plus yacht and cruise perks →</a></div>'
MENU = '<a href="/wave/" data-wv><b>Wave Season deals</b><small>Cruise offers, book by the dates shown</small></a>\n     '
MM = '<a href="/wave/" data-wv>Wave Season deals</a>'


BANNER = ('<!--wvb--><section style="padding:28px 22px;background:#FDFBF6"><a href="/wave/" style="display:flex;max-width:1180px;margin:0 auto;'
          'background:#161616;color:#fff;border-radius:18px;overflow:hidden;text-decoration:none;flex-wrap:wrap">'
          '<img src="/preview-site/assets/wave/silversea-18.webp" alt="" loading="lazy" width="800" height="500" style="flex:1 1 300px;max-width:100%;min-height:200px;width:340px;height:auto;max-height:260px;object-fit:cover">'
          '<span style="flex:2 1 320px;padding:30px 32px;display:flex;flex-direction:column;justify-content:center;gap:10px">'
          '<span style="font:400 13px \'Fjalla One\',Arial,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:#C9A24D">Wave Season 2027</span>'
          '<span style="font:400 clamp(26px,3.4vw,38px)/1.1 \'Fjalla One\',Arial,sans-serif;text-transform:uppercase;letter-spacing:.03em">Cruise deals from 42 lines</span>'
          '<span style="color:#D9D1BF;font-size:16px;line-height:1.55">Savings, onboard credit, free upgrades and more on ocean, river, expedition and yacht cruises. Many end soon.</span>'
          '<span style="align-self:flex-start;margin-top:6px;font:400 14px \'Fjalla One\',Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;background:#fff;color:#161616;border-radius:999px;padding:13px 24px">See the deals</span>'
          '</span></a></section><!--/wvb-->')
HERO = '<a class="nh-btn o" href="/wave/" data-wv>See cruise deals</a>'
SPOTS = ['<section class="nh-light" id="ships">', '<div class="obar">', '<section class="tvsec" aria-label="Cruise styles">']


def fix(s):
    s = re.sub(r'<!--wvb-->.*?<!--/wvb-->', '', s, flags=re.S)
    if ON:
        for sp in SPOTS:
            if sp in s:
                s = s.replace(sp, BANNER + sp, 1)
                break
    s = re.sub(r'(<p class="nh-deals">Just want the deals\? <a href=")[^"]*(">)[^<]*(</a>)', r'\1/wave/\2See all Wave Season deals\3' if ON else r'\1/insider-offers/?type=cruises\2See them all\3', s)
    s = s.replace(HERO, '')
    if ON:
        s = s.replace('<a class="nh-btn w" href="#plan">Plan my trip</a>', '<a class="nh-btn w" href="#plan">Plan my trip</a>' + HERO, 1)
    n = re.sub(r'<div class="promo">.*?</div>', BAR if ON else OLD_BAR, s, count=1, flags=re.S)
    n = re.sub(r'<a href="[^"]*wave/"(?: data-wv)?><b>Wave Season deals</b><small>[^<]*</small></a>\n     ', '', n)
    n = n.replace(MM, '')
    if ON:
        n = re.sub(r'(<a href="[^"]*cruises/#dates"><b>Search by date</b>)', lambda m: MENU + m.group(1), n, count=1)
        n = re.sub(r'(<nav[^>]*>(?:(?!</nav>).)*?<a [^>]*href="[^"]*cruises/"[^>]*>Cruises</a>)', lambda m: m.group(1) + MM, n, count=1, flags=re.S)
    return n


def run():
    files = glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)
    files += [os.path.join(ROOT, 'tools', 'cruise_build', 'hdr.html')]
    c = 0
    for f in set(files):
        if '/.git/' in f or not os.path.exists(f):
            continue
        s = open(f).read()
        if '<div class="promo">' not in s and 'Search by date</b>' not in s and '<!--wvb-->' not in s:
            continue
        n = fix(s)
        if n != s:
            open(f, 'w').write(n); c += 1
    print('wave links updated in', c, 'files')


if __name__ == '__main__':
    run()
